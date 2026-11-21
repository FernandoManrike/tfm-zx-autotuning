"""Compilación con Qiskit en un proceso hijo con tiempo y memoria limitados.

Parte de Qiskit está escrita en Rust y no atiende señales, de modo que la única
forma segura de cortar un pase que no termina es terminar el proceso, como
hacen Malkowski et al. (2026) en ``run_one.py``. Cada compilación se ejecuta
en un proceso hijo persistente que recibe órdenes en JSON por la entrada
estándar y responde por la salida estándar; si supera el tiempo máximo, el
proceso padre lo termina y lo vuelve a crear.

Órdenes que admite el proceso hijo:

* ``{"cmd": "load", "qasm": ...}``: carga el circuito de trabajo.
* ``{"cmd": "full", "level": n}``: nivel ``n`` completo de Qiskit.
* ``{"cmd": "noinit"}``: solo la traducción en la etapa init, seguida de las etapas posteriores.
* ``{"cmd": "cfg", "config": id}``: configuración ``id`` en la etapa init, traducción y etapas posteriores.

Las etapas posteriores son las del nivel 3 de Qiskit sin su etapa init
(disposición, enrutamiento, traducción y optimización) sobre el grafo
heavy-hex de 57 cúbits, con la semilla fija. Como son deterministas, su
resultado se guarda en caché por circuito idéntico a la salida de init.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import select
import subprocess
import sys
import time

from .settings import BASIS_GATES, CONFIG_CSV, HEAVY_HEX_DISTANCE, JOB_MEMORY_GB, JOB_TIMEOUT_S, SEED


# ---------------------------------------------------------------------------
# Proceso hijo
# ---------------------------------------------------------------------------
def serve(memory_gb: float) -> None:
    """Bucle del proceso hijo: atiende órdenes hasta que se cierra la entrada estándar."""
    import resource

    limit = int(memory_gb * 2**30)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))

    from qiskit import qasm2
    from qiskit.transpiler import CouplingMap
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

    from . import malkowski
    from .circuits import count_cx, count_non_clifford

    translate = malkowski.build_translation_pass_manager(malkowski.TARGET_BASIS)
    coupling_map = CouplingMap.from_heavy_hex(HEAVY_HEX_DISTANCE)
    post_stages = generate_preset_pass_manager(
        optimization_level=3, coupling_map=coupling_map, basis_gates=BASIS_GATES, seed_transpiler=SEED
    )
    post_stages.init = None  # la etapa init la aporta cada configuración
    configurations = {c.config_id: c for c in malkowski.load_configurations(CONFIG_CSV)}
    circuit = None
    post_cache: dict[str, dict] = {}

    def run_post_stages(init_output) -> dict:
        key = hashlib.sha1(qasm2.dumps(init_output).encode()).hexdigest()
        if key not in post_cache:
            start = time.perf_counter()
            final = post_stages.run(init_output)
            post_cache[key] = {
                "final_cx": count_cx(final),
                "final_depth": final.depth(),
                "post_sec": time.perf_counter() - start,
                "post_key": key,
            }
        return post_cache[key]

    for line in sys.stdin:
        message = json.loads(line)
        try:
            command = message["cmd"]
            if command == "load":
                circuit = qasm2.loads(message["qasm"], custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
                reply = {"ok": True}
            elif command == "full":
                start = time.perf_counter()
                pass_manager = generate_preset_pass_manager(
                    optimization_level=message["level"],
                    coupling_map=coupling_map,
                    basis_gates=BASIS_GATES,
                    seed_transpiler=SEED,
                )
                final = pass_manager.run(circuit)
                reply = {
                    "ok": True,
                    "final_cx": count_cx(final),
                    "final_depth": final.depth(),
                    "sec": time.perf_counter() - start,
                }
            elif command == "noinit":
                init_output = translate.run(circuit.copy())
                reply = {"ok": True, "init_cx": count_cx(init_output)}
                reply.update(run_post_stages(init_output))
            elif command == "cfg":
                start = time.perf_counter()
                pass_manager = malkowski.build_pass_manager(configurations[message["config"]].active_qiskit_passes)
                init_output = translate.run(pass_manager.run(circuit))
                reply = {
                    "ok": True,
                    "init_cx": count_cx(init_output),
                    "init_depth": init_output.depth(),
                    "init_nonclifford": count_non_clifford(init_output),
                    "init_sec": time.perf_counter() - start,
                }
                reply.update(run_post_stages(init_output))
            else:
                reply = {"ok": False, "error": "unknown cmd"}
        except MemoryError:
            reply = {"ok": False, "error": "memory"}
        except Exception as exc:  # noqa: BLE001 - el error se registra en la fila
            reply = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


# ---------------------------------------------------------------------------
# Proceso padre
# ---------------------------------------------------------------------------
class CompilerProcess:
    """Proceso hijo persistente que se vuelve a crear si supera el tiempo o termina de forma anómala.

    Si una orden no responde en ``timeout`` segundos, el proceso se termina y la
    fila se registra con ``{"ok": False, "error": "timeout"}``. Si el proceso
    termina por sí solo (por ejemplo, al superar la memoria), se registra
    ``killed(<código>)``. La siguiente orden crea un proceso nuevo y vuelve a
    cargar el circuito de trabajo.
    """

    def __init__(self, timeout: float = JOB_TIMEOUT_S, memory_gb: float = JOB_MEMORY_GB) -> None:
        self.timeout = timeout
        self.memory_gb = memory_gb
        self.process: subprocess.Popen | None = None
        self.qasm: str | None = None

    def _start(self) -> None:
        self.process = subprocess.Popen(
            [sys.executable, "-W", "ignore", "-m", "zxsel.compiler", "--memory-gb", str(self.memory_gb)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        if self.qasm is not None:
            self._send({"cmd": "load", "qasm": self.qasm}, timeout=300)

    def _send(self, message: dict, timeout: float) -> dict:
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        ready, _, _ = select.select([self.process.stdout], [], [], timeout)
        if not ready:
            self.close()
            return {"ok": False, "error": "timeout"}
        line = self.process.stdout.readline()
        if not line:
            code = self.process.wait()
            self.process = None
            return {"ok": False, "error": f"killed({code})"}
        return json.loads(line)

    def close(self) -> None:
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process = None

    def load(self, qasm: str) -> None:
        """Fija el circuito de trabajo (en OpenQASM 2) y reinicia el proceso hijo."""
        self.qasm = qasm
        self.close()
        self._start()

    def ask(self, message: dict) -> dict:
        """Envía una orden con el tiempo máximo de una compilación y devuelve la respuesta."""
        if self.process is None:
            self._start()
        return self._send(message, self.timeout)

    def __enter__(self) -> "CompilerProcess":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Proceso hijo de compilación (uso interno).")
    parser.add_argument("--memory-gb", type=float, default=JOB_MEMORY_GB)
    serve(parser.parse_args().memory_gb)

"""Ejecuta el espacio de configuraciones ampliado (opciones Z0, Z1 y Z2) sobre un circuito.

Para cada opción y cada una de las 62 configuraciones de la etapa init de
Malkowski et al. (2026):

1. la opción ZX (PyZX) se aplica al circuito sin mediciones y su salida se
   verifica con MQT QCEC (Z0 es el circuito original);
2. se ejecutan la configuración de la etapa init y la traducción fija a
   {Rz, SX, X, CX} del trabajo original (métrica al final de init);
3. se aplican las etapas posteriores del nivel 3 de Qiskit (disposición,
   enrutamiento, traducción y optimización) sobre el grafo heavy-hex de 57
   cúbits (métrica del circuito final).

Calcula además las referencias: niveles 1 a 3 completos de Qiskit y la
configuración sin optimización en init (solo traducción) seguida de las etapas
posteriores. El resultado se guarda en ``resultados/compilaciones/<circuito>.json``
con 186 filas (opción × configuración).

Uso: python scripts/02_ejecutar_circuito.py <circuito> [--salida DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from qiskit import qasm2

from zxsel import malkowski
from zxsel.circuits import count_cx, load_circuit
from zxsel.compiler import CompilerProcess
from zxsel.pipeline import add_limit_arguments, compile_configurations, setup_logging
from zxsel.settings import CONFIG_CSV, RUNS_DIR, ZX_OPTIONS
from zxsel.zx_stage import run_zx_stage


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("circuit", help="nombre del circuito, p. ej. qft_indep_qiskit_8")
    parser.add_argument("--salida", type=Path, default=RUNS_DIR, help="carpeta de resultados")
    add_limit_arguments(parser)
    args = parser.parse_args()
    setup_logging()

    start = time.perf_counter()
    original = load_circuit(args.circuit)
    result: dict = {"circuit": args.circuit, "num_qubits": original.num_qubits, "zx": {}, "rows": [], "refs": {}}
    translate = malkowski.build_translation_pass_manager(malkowski.TARGET_BASIS)
    result["baseline_cx"] = count_cx(translate.run(original.copy()))
    config_ids = [c.config_id for c in malkowski.load_configurations(CONFIG_CSV)]

    result["zx"], zx_circuits = run_zx_stage(original, {o: o for o in ZX_OPTIONS}, args.zx_timeout, args.qcec_timeout)
    inputs = {"Z0": original, **zx_circuits}

    with CompilerProcess(args.job_timeout, args.job_memory_gb) as compiler:
        compiler.load(qasm2.dumps(original))
        for level in (1, 2, 3):
            result["refs"][f"O{level}"] = compiler.ask({"cmd": "full", "level": level})
        result["refs"]["noinit"] = compiler.ask({"cmd": "noinit"})
        result["rows"] = compile_configurations(compiler, inputs, config_ids, args.circuit)

    result["unique_post_runs"] = len({r["post_key"] for r in result["rows"] if r.get("post_key")})
    result["total_sec"] = time.perf_counter() - start
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / f"{args.circuit}.json").write_text(json.dumps(result))


if __name__ == "__main__":
    main()

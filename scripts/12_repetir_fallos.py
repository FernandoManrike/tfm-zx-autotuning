"""Vuelve a ejecutar, con los mismos límites, una lista de compilaciones fallidas.

Tiene dos órdenes:

* ``tareas``: crea la lista de tareas. Con ``--circuitos-z`` y
  ``--circuitos-e`` incluye todas las compilaciones fallidas de las opciones
  Z0-Z2 y E0-E2 de esos circuitos; con ``--desde`` incluye las repeticiones de
  una pasada anterior que terminaron por un motivo distinto del tiempo máximo
  (memoria o cierre anómalo del proceso hijo).
* ``ejecutar``: ejecuta una lista de tareas.

Cada tarea es un trío ``[circuito, opción, configuración]``. Para cada
circuito y opción se reconstruye el circuito de entrada exactamente como en
``02_ejecutar_circuito.py`` y ``03_ejecutar_elide.py`` (ElidePermutations si
la opción empieza por E y la opción ZX si termina en 1 o 2) y se compila cada
configuración pendiente en el proceso hijo. Cada resultado se añade como una
línea JSON en ``<salida>/parte_<pid>.jsonl``. El programa se puede
interrumpir y volver a lanzar: no repite las tareas que ya tienen resultado.
``13_fusionar_repeticiones.py`` incorpora después los resultados a los JSON.

Uso:
  python scripts/12_repetir_fallos.py tareas <tareas.json> --circuitos-z LISTA --circuitos-e LISTA
  python scripts/12_repetir_fallos.py tareas <tareas.json> --desde CARPETA_PASADA
  python scripts/12_repetir_fallos.py ejecutar <tareas.json> <carpeta_salida> [--procesos N]
"""

from __future__ import annotations

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

from qiskit import qasm2

from zxsel.circuits import apply_elide_permutations, load_circuit, read_circuit_list, reattach, split_measurements
from zxsel.compiler import CompilerProcess
from zxsel.pipeline import add_limit_arguments, log, setup_logging
from zxsel.settings import RUNS_DIR, RUNS_ELIDE_DIR
from zxsel.zx_stage import apply_zx_option


def input_circuit(circuit: str, option: str):
    """Circuito de entrada de una opción (Z0, Z1, Z2, E0, E1 o E2)."""
    circuit_in = load_circuit(circuit)
    if option.startswith("E"):
        circuit_in = apply_elide_permutations(circuit_in)
    if option[1] != "0":
        core, tail = split_measurements(circuit_in)
        circuit_in = reattach(apply_zx_option("Z" + option[1], core), circuit_in, tail)
    return circuit_in


def run_group(job: tuple) -> tuple[str, str, int]:
    """Compila las configuraciones pendientes de un circuito y una opción."""
    (circuit, option, config_ids), out_dir, timeout, memory_gb = job
    out_file = Path(out_dir) / f"parte_{os.getpid()}.jsonl"
    with CompilerProcess(timeout, memory_gb) as compiler:
        compiler.load(qasm2.dumps(input_circuit(circuit, option)))
        for config_id in config_ids:
            start = time.perf_counter()
            row = compiler.ask({"cmd": "cfg", "config": config_id})
            row.update(circuit=circuit, zx=option, config=config_id, wall=time.perf_counter() - start)
            with out_file.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
    return circuit, option, len(config_ids)


def done_tasks(out_dir: Path) -> set[tuple]:
    done = set()
    for path in out_dir.glob("parte_*.jsonl"):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            done.add((row["circuit"], row["zx"], row["config"]))
    return done


def failed_tasks(circuits_z: list[str], circuits_e: list[str]) -> list[list]:
    """Compilaciones fallidas de las opciones Z de ``circuits_z`` y E de ``circuits_e``."""
    tasks = []
    for folder, circuits in ((RUNS_DIR, circuits_z), (RUNS_ELIDE_DIR, circuits_e)):
        for circuit in circuits:
            result = json.loads((folder / f"{circuit}.json").read_text())
            tasks += [[circuit, r["zx"], r["config"]] for r in result.get("rows", []) if not r.get("ok")]
    return tasks


def abnormal_tasks(previous_pass: Path) -> list[list]:
    """Repeticiones de una pasada anterior que fallaron por un motivo distinto del tiempo máximo."""
    tasks = []
    for path in sorted(previous_pass.glob("parte_*.jsonl")):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            if not row.get("ok") and row.get("error") != "timeout":
                tasks.append([row["circuit"], row["zx"], row["config"]])
    return sorted(tasks)


def command_tasks(args: argparse.Namespace) -> None:
    if args.desde is not None:
        tasks = abnormal_tasks(args.desde)
    else:
        tasks = failed_tasks(read_circuit_list(args.circuitos_z), read_circuit_list(args.circuitos_e))
    args.tareas.write_text(json.dumps(tasks))
    print(f"{len(tasks)} tareas en {args.tareas}")


def command_run(args: argparse.Namespace) -> None:
    setup_logging()
    tasks = json.loads(args.tareas.read_text())
    args.salida.mkdir(parents=True, exist_ok=True)
    done = done_tasks(args.salida)
    groups: dict[tuple[str, str], list[int]] = {}
    for circuit, option, config_id in tasks:
        if (circuit, option, config_id) not in done:
            groups.setdefault((circuit, option), []).append(config_id)
    pending = sorted(groups.items(), key=lambda item: -len(item[1]))
    finished = len(tasks) - sum(len(v) for _, v in pending)
    log.info("Pendientes: %d de %d", len(tasks) - finished, len(tasks))
    jobs = [((c, o, ids), args.salida, args.job_timeout, args.job_memory_gb) for (c, o), ids in pending]
    with Pool(args.procesos) as pool:
        for circuit, option, count in pool.imap_unordered(run_group, jobs):
            finished += count
            log.info("%d de %d (%s %s)", finished, len(tasks), circuit, option)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("tareas", help="crea la lista de tareas")
    create.add_argument("tareas", type=Path, help="archivo JSON de salida")
    source = create.add_mutually_exclusive_group(required=True)
    source.add_argument("--circuitos-z", type=Path, help="circuitos cuyas opciones Z fallidas se repiten")
    source.add_argument("--desde", type=Path, help="carpeta de una pasada anterior")
    create.add_argument("--circuitos-e", type=Path, help="circuitos cuyas opciones E fallidas se repiten")
    create.set_defaults(func=command_tasks)
    run = commands.add_parser("ejecutar", help="ejecuta una lista de tareas")
    run.add_argument("tareas", type=Path, help="archivo JSON con la lista de tareas")
    run.add_argument("salida", type=Path, help="carpeta de resultados de la repetición")
    run.add_argument("--procesos", type=int, default=2, help="grupos que se compilan a la vez")
    add_limit_arguments(run)
    run.set_defaults(func=command_run)
    args = parser.parse_args()
    if args.command == "tareas" and args.circuitos_z is not None and args.circuitos_e is None:
        parser.error("--circuitos-z requiere --circuitos-e")
    args.func(args)


if __name__ == "__main__":
    main()

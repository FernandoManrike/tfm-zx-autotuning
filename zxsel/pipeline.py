"""Funciones comunes a los programas que compilan circuitos."""

from __future__ import annotations

import argparse
import logging
import time

from qiskit import QuantumCircuit, qasm2

from .compiler import CompilerProcess
from .settings import JOB_MEMORY_GB, JOB_TIMEOUT_S, QCEC_TIMEOUT_S, ZX_TIMEOUT_S

log = logging.getLogger("zxsel")


def setup_logging() -> None:
    """Muestra en la salida de errores los mensajes de progreso de los programas."""
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    log.propagate = False


def add_limit_arguments(parser: argparse.ArgumentParser) -> None:
    """Añade los argumentos de los límites de tiempo y memoria."""
    parser.add_argument(
        "--zx-timeout", type=int, default=ZX_TIMEOUT_S, help=f"segundos por opción ZX (por defecto {ZX_TIMEOUT_S})"
    )
    parser.add_argument(
        "--qcec-timeout",
        type=float,
        default=QCEC_TIMEOUT_S,
        help=f"segundos de los métodos completos de QCEC (por defecto {QCEC_TIMEOUT_S:g})",
    )
    parser.add_argument(
        "--job-timeout",
        type=float,
        default=JOB_TIMEOUT_S,
        help=f"segundos por compilación (por defecto {JOB_TIMEOUT_S:g})",
    )
    parser.add_argument(
        "--job-memory-gb",
        type=float,
        default=JOB_MEMORY_GB,
        help=f"memoria por compilación en GB (por defecto {JOB_MEMORY_GB:g})",
    )


def compile_configurations(
    compiler: CompilerProcess, inputs: dict[str, QuantumCircuit], config_ids: list[int], circuit_name: str
) -> list[dict]:
    """Compila cada circuito de entrada con todas las configuraciones.

    ``inputs`` asocia el nombre de cada opción a su circuito. Devuelve una fila
    por opción y configuración, con las claves ``zx`` (opción) y ``config``.
    """
    rows = []
    for option, circuit in inputs.items():
        compiler.load(qasm2.dumps(circuit))
        for config_id in config_ids:
            start = time.perf_counter()
            row = compiler.ask({"cmd": "cfg", "config": config_id})
            row.update(zx=option, config=config_id)
            log.info("%s %s %s %s %.2fs", circuit_name, option, config_id, row.get("ok"), time.perf_counter() - start)
            rows.append(row)
    return rows

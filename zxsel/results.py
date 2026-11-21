"""Lectura de los archivos de resultados por circuito.

Cada circuito tiene dos archivos JSON:

* ``resultados/compilaciones/<circuito>.json`` (programa ``02_ejecutar_circuito.py``):
  opciones Z0, Z1 y Z2, verificación de la etapa ZX y referencias de Qiskit.
* ``resultados/compilaciones_elide/<circuito>.json`` (programa ``03_ejecutar_elide.py``):
  opciones E0, E1 y E2. Si ``ElidePermutations`` no cambia el circuito
  (``"changed": false``), el archivo no contiene filas y las opciones E0, E1 y
  E2 coinciden con Z0, Z1 y Z2.

Una opción ZX está disponible en un circuito si la etapa ZX terminó y MQT QCEC
demostró la equivalencia de su salida; Z0 y E0 siempre lo están. Una fila
(opción y configuración) se usa si su compilación terminó (``"ok": true``).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .settings import PROVEN_EQUIVALENT, RUNS_DIR, RUNS_ELIDE_DIR


@lru_cache(maxsize=None)
def _read(path: Path) -> dict:
    return json.loads(path.read_text())


def load_run(circuit: str, runs_dir: Path = RUNS_DIR) -> dict:
    """Resultados de las opciones Z0, Z1 y Z2 de un circuito."""
    return _read(Path(runs_dir) / f"{circuit}.json")


def load_elide_run(circuit: str, runs_dir: Path = RUNS_ELIDE_DIR) -> dict:
    """Resultados de las opciones E0, E1 y E2 de un circuito."""
    return _read(Path(runs_dir) / f"{circuit}.json")


def is_proven(zx_info: dict) -> bool:
    """La etapa ZX terminó y QCEC demostró la equivalencia de su salida."""
    return zx_info.get("status") == "ok" and zx_info.get("equivalence") in PROVEN_EQUIVALENT


def available_options(run: dict, base: str) -> set[str]:
    """Opciones disponibles en un archivo de resultados (``base`` es ``"Z0"`` o ``"E0"``)."""
    return {base} | {name for name, info in run["zx"].items() if is_proven(info)}


def option_rows(
    circuit: str, spaces: tuple[str, ...] = ("Z", "E"), runs_dir: Path = RUNS_DIR, elide_dir: Path = RUNS_ELIDE_DIR
) -> list[dict]:
    """Filas utilizables (compilación terminada y opción disponible) de un circuito.

    ``spaces`` indica qué grupos de opciones se incluyen: ``"Z"`` (Z0, Z1, Z2)
    y ``"E"`` (E0, E1, E2). Cada fila es el diccionario guardado por el
    programa de compilación con la clave ``zx`` igual al nombre de la opción.
    """
    run = load_run(circuit, runs_dir)
    usable = available_options(run, "Z0")
    z_rows = [dict(r) for r in run["rows"] if r.get("ok") and r["zx"] in usable]
    rows = list(z_rows) if "Z" in spaces else []
    if "E" in spaces:
        elide = load_elide_run(circuit, elide_dir)
        if elide["changed"]:
            usable_e = available_options(elide, "E0")
            rows += [dict(r) for r in elide["rows"] if r.get("ok") and r["zx"] in usable_e]
        else:
            rows += [dict(r, zx="E" + r["zx"][1]) for r in z_rows]
    return rows

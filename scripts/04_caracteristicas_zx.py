"""Calcula las variables de cada circuito que se añaden a los modelos de ordenación.

Para cada circuito:

* seis características de su diagrama ZX (``zxsel.zx_stage.diagram_features``):
  arañas, aristas, proporción de aristas de Hadamard, arañas no Clifford,
  arañas por cúbit y aristas por araña;
* el número de CNOT del circuito que entra en la etapa init con cada opción
  (``cx_in_Z0`` ... ``cx_in_E2``), que puede conocerse sin compilar: para Z0 y
  E0 se cuenta tras la traducción a la base; para las opciones ZX se toma de
  los archivos de resultados (CNOT de la salida de PyZX). Si
  ElidePermutations no cambia el circuito, E1 y E2 toman los valores de Z1 y Z2.

Escribe ``resultados/analisis/caracteristicas_zx.csv``.

Uso: python scripts/04_caracteristicas_zx.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from zxsel import malkowski
from zxsel.circuits import apply_elide_permutations, count_cx, load_circuit, read_circuit_list, split_measurements
from zxsel.pipeline import log, setup_logging
from zxsel.results import load_elide_run, load_run
from zxsel.settings import CIRCUITS_FILE, ZX_FEATURES_CSV
from zxsel.zx_stage import diagram_features


def circuit_record(circuit: str, translate) -> dict:
    original = load_circuit(circuit)
    core, _ = split_measurements(original)
    record: dict = {"circuit": circuit}
    try:
        record.update(diagram_features(core))
    except Exception as exc:  # noqa: BLE001 - se registra el tipo de error y se sigue
        record["zx_error"] = type(exc).__name__
    record["cx_in_Z0"] = count_cx(translate.run(original.copy()))
    record["cx_in_E0"] = count_cx(translate.run(apply_elide_permutations(original).copy()))
    run = load_run(circuit)
    for option in ("Z1", "Z2"):
        record[f"cx_in_{option}"] = run["zx"].get(option, {}).get("zx_cx")
    elide = load_elide_run(circuit)
    for option in ("E1", "E2"):
        record[f"cx_in_{option}"] = (
            elide["zx"].get(option, {}).get("zx_cx") if elide["changed"] else record[f"cx_in_Z{option[1]}"]
        )
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--circuitos", type=Path, default=CIRCUITS_FILE)
    parser.add_argument("--salida", type=Path, default=ZX_FEATURES_CSV)
    args = parser.parse_args()
    setup_logging()

    translate = malkowski.build_translation_pass_manager(malkowski.TARGET_BASIS)
    records = []
    for circuit in read_circuit_list(args.circuitos):
        records.append(circuit_record(circuit, translate))
        log.info(circuit)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(args.salida, index=False)


if __name__ == "__main__":
    main()

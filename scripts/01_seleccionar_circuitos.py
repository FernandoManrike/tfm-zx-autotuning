"""Selecciona los circuitos evaluados a partir del corpus de Malkowski et al. (2026).

Criterios (apartado «Punto de partida y conjunto de datos» de la memoria):

1. circuitos de hasta 20 cúbits (391 archivos de 31 familias);
2. se descartan los archivos vacíos (``qft_indep_qiskit_5``), con lo que quedan 390;
3. se excluyen los 17 cuyo número de CNOT de referencia (columna
   ``baseline_cx_O0`` de los resultados publicados) supera 2000.

Las listas se ordenan por número de CNOT de referencia, número de cúbits y
nombre. Escribe ``datos/circuitos.txt`` (373 circuitos) y ``datos/excluidos.txt`` (17).

Uso: python scripts/01_seleccionar_circuitos.py
"""

from __future__ import annotations

import argparse

import pandas as pd

from zxsel.circuits import family, qasm_path
from zxsel.settings import BASELINES_CSV, CIRCUITS_FILE, EXCLUDED_FILE, EXPLANATORY_CSV, MAX_BASELINE_CX, MAX_QUBITS


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.parse_args()

    qubits = (
        pd.read_csv(EXPLANATORY_CSV, usecols=["circuit_id", "num_qubits"])
        .drop_duplicates("circuit_id")
        .set_index("circuit_id")["num_qubits"]
    )
    baseline = pd.read_csv(BASELINES_CSV).set_index("circuit_id")["baseline_cx_O0"]

    small = [c for c in qubits.index if qubits[c] <= MAX_QUBITS]
    print(f"Circuitos de hasta {MAX_QUBITS} cúbits: {len(small)} de {len({family(c) for c in small})} familias")
    empty = [c for c in small if qasm_path(c).stat().st_size == 0]
    print(f"Archivos vacíos: {empty}")
    candidates = [c for c in small if c not in empty]

    def order(c: str) -> tuple:
        return baseline[c], qubits[c], c

    selected = sorted((c for c in candidates if baseline[c] <= MAX_BASELINE_CX), key=order)
    excluded = sorted((c for c in candidates if baseline[c] > MAX_BASELINE_CX), key=order)
    CIRCUITS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CIRCUITS_FILE.write_text("\n".join(selected) + "\n")
    EXCLUDED_FILE.write_text("\n".join(excluded) + "\n")
    print(
        f"Seleccionados: {len(selected)} circuitos de {len({family(c) for c in selected})} familias "
        f"(CNOT de referencia entre {baseline[selected].min():.0f} y {baseline[selected].max():.0f})"
    )
    print(
        f"Excluidos: {len(excluded)} (CNOT de referencia entre {baseline[excluded].min():.0f} "
        f"y {baseline[excluded].max():.0f})"
    )


if __name__ == "__main__":
    main()

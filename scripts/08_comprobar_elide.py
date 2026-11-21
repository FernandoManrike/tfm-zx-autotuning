"""Comprueba por simulación que ElidePermutations conserva la distribución de los resultados medidos.

ElidePermutations elimina puertas SWAP y traslada la permutación de cúbits a
las mediciones finales. Para cada circuito que el pase modifica y que tiene
como máximo 16 cúbits, calcula la distribución exacta de los bits clásicos
medidos (simulación del vector de estado del circuito sin mediciones,
marginalizada en los cúbits que se miden, en el orden de los bits clásicos)
antes y después de aplicar el pase, y registra la mayor diferencia absoluta
entre las dos distribuciones.

Escribe ``resultados/comprobaciones/elide.csv`` con una fila por circuito modificado.

Uso: python scripts/08_comprobar_elide.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from zxsel.circuits import apply_elide_permutations, family, load_circuit, read_circuit_list, split_measurements
from zxsel.pipeline import log, setup_logging
from zxsel.results import load_elide_run
from zxsel.settings import CHECKS_DIR, CIRCUITS_FILE

MAX_SIMULATED_QUBITS = 16
TOLERANCE = 1e-9


def measured_distribution(circuit: QuantumCircuit) -> np.ndarray:
    """Distribución exacta de los bits clásicos medidos al final del circuito."""
    core, tail = split_measurements(circuit)
    qubit_of_clbit = {
        circuit.find_bit(i.clbits[0]).index: circuit.find_bit(i.qubits[0]).index
        for i in tail
        if i.operation.name == "measure"
    }
    order = [qubit_of_clbit[k] for k in sorted(qubit_of_clbit)]
    return Statevector(core).probabilities(qargs=order)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--circuitos", type=Path, default=CIRCUITS_FILE)
    parser.add_argument("--salida", type=Path, default=CHECKS_DIR / "elide.csv")
    args = parser.parse_args()
    setup_logging()

    records = []
    for c in read_circuit_list(args.circuitos):
        if not load_elide_run(c)["changed"]:
            continue
        original = load_circuit(c)
        record = {"circuit": c, "family": family(c), "qubits": original.num_qubits, "max_abs_diff": np.nan}
        if original.num_qubits <= MAX_SIMULATED_QUBITS:
            elided = apply_elide_permutations(original)
            diff = np.abs(measured_distribution(original) - measured_distribution(elided)).max()
            record["max_abs_diff"] = float(diff)
            log.info("%s %.3g", c, diff)
        records.append(record)
    table = pd.DataFrame(records)
    table["same_distribution"] = table["max_abs_diff"] <= TOLERANCE
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.salida, index=False)
    checked = table["max_abs_diff"].notna()
    print(
        f"Circuitos modificados: {len(table)}; simulados: {int(checked.sum())}; "
        f"con la misma distribución: {int(table.loc[checked, 'same_distribution'].sum())}"
    )


if __name__ == "__main__":
    main()

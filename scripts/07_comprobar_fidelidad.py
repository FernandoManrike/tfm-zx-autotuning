"""Comprueba por simulación las salidas ZX que MQT QCEC no declaró equivalentes.

Selecciona las opciones ZX (Z1, Z2, E1 y E2) cuyo resultado de QCEC es
``not_equivalent`` o ``probably_not_equivalent``. Para cada una, prepara tres
estados de entrada aleatorios (una puerta U con ángulos uniformes en [0, 2π)
en cada cúbit, generador ``numpy.random.default_rng(1)``), simula el circuito
original sin mediciones y la salida de PyZX, y calcula la fidelidad entre los
dos estados de salida, |<ψ|φ>|², que vale 1 si coinciden salvo una fase global.

Escribe ``resultados/comprobaciones/fidelidad.csv`` con una fila por caso.

Uso: python scripts/07_comprobar_fidelidad.py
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
from zxsel.results import load_elide_run, load_run
from zxsel.settings import CHECKS_DIR, CIRCUITS_FILE
from zxsel.zx_stage import apply_zx_option

NOT_PROVEN_DIFFERENT = ("not_equivalent", "probably_not_equivalent")
N_STATES = 3
RNG_SEED = 1


def fidelities(core: QuantumCircuit, candidate: QuantumCircuit) -> list[float]:
    rng = np.random.default_rng(RNG_SEED)
    values = []
    for _ in range(N_STATES):
        prep = QuantumCircuit(core.num_qubits)
        for q in range(core.num_qubits):
            prep.u(*rng.uniform(0, 2 * np.pi, 3), q)
        a = Statevector(prep.compose(core))
        b = Statevector(prep.compose(candidate))
        values.append(float(abs(np.vdot(a.data, b.data)) ** 2))
    return values


def cases(circuits: list[str]) -> list[tuple[str, str, str]]:
    found = []
    for c in circuits:
        for name, info in load_run(c)["zx"].items():
            if info.get("equivalence") in NOT_PROVEN_DIFFERENT:
                found.append((c, name, info["equivalence"]))
        elide = load_elide_run(c)
        for name, info in elide["zx"].items():
            if info.get("equivalence") in NOT_PROVEN_DIFFERENT:
                found.append((c, name, info["equivalence"]))
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--circuitos", type=Path, default=CIRCUITS_FILE)
    parser.add_argument("--salida", type=Path, default=CHECKS_DIR / "fidelidad.csv")
    args = parser.parse_args()
    setup_logging()

    records = []
    for circuit, option, equivalence in cases(read_circuit_list(args.circuitos)):
        original = load_circuit(circuit)
        if option.startswith("E"):
            original = apply_elide_permutations(original)
        core, _ = split_measurements(original)
        values = fidelities(core, apply_zx_option("Z" + option[1], core))
        records.append(
            {
                "circuit": circuit,
                "family": family(circuit),
                "option": option,
                "qubits": core.num_qubits,
                "qcec": equivalence,
                **{f"fidelity_{i + 1}": v for i, v in enumerate(values)},
                "fidelity_mean": float(np.mean(values)),
            }
        )
        log.info("%s %s %s %s", circuit, option, equivalence, [round(v, 4) for v in values])
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).sort_values(["qcec", "circuit", "option"]).to_csv(args.salida, index=False)


if __name__ == "__main__":
    main()

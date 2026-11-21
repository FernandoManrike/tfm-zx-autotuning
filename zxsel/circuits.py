"""Operaciones sobre circuitos comunes a todos los programas."""

from __future__ import annotations

import math
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import ElidePermutations

from . import malkowski
from .settings import QASM_DIR


def family(circuit_name: str) -> str:
    """Familia de MQT Bench a la que pertenece un circuito (p. ej. ``qft`` para ``qft_indep_qiskit_8``)."""
    return circuit_name.split("_indep")[0]


def read_circuit_list(path: Path) -> list[str]:
    """Lee una lista de nombres de circuito, uno por línea."""
    return Path(path).read_text().split()


def qasm_path(circuit_name: str) -> Path:
    return QASM_DIR / f"{circuit_name}.qasm"


def load_circuit(circuit_name: str) -> QuantumCircuit:
    """Carga un circuito del corpus con el lector del trabajo original."""
    return malkowski.load_qasm_circuit(str(qasm_path(circuit_name)))


def count_cx(circuit: QuantumCircuit) -> int:
    """Número de puertas de dos cúbits, contado con la función del trabajo original."""
    return malkowski.count_two_qubit_gates(circuit)


def count_non_clifford(circuit: QuantumCircuit) -> int:
    """Rotaciones Rz cuyo ángulo no es múltiplo de pi/2 (puertas no Clifford).

    Se aplica a circuitos ya traducidos a la base {Rz, SX, X, CX}.
    """
    count = 0
    for instruction in circuit.data:
        if instruction.operation.name == "rz":
            turns = (float(instruction.operation.params[0]) / (math.pi / 2)) % 1.0
            if min(turns, 1 - turns) > 1e-8:
                count += 1
    return count


def apply_elide_permutations(circuit: QuantumCircuit) -> QuantumCircuit:
    """Aplica el pase ElidePermutations de Qiskit con un gestor de pases propio."""
    return PassManager([ElidePermutations()]).run(circuit)


def split_measurements(circuit: QuantumCircuit):
    """Separa el bloque final de mediciones y barreras del resto del circuito.

    Devuelve ``(core, tail)``: ``core`` es un circuito sin mediciones ni
    barreras con los mismos cúbits y la misma fase global, y ``tail`` la lista
    de instrucciones finales. Si hay mediciones o reinicializaciones antes del
    bloque final, la etapa ZX no es aplicable y se devuelve ``(None, None)``.
    """
    data = list(circuit.data)
    k = len(data)
    while k > 0 and data[k - 1].operation.name in ("measure", "barrier"):
        k -= 1
    body, tail = data[:k], data[k:]
    if any(inst.operation.name in ("measure", "reset") for inst in body):
        return None, None
    core = QuantumCircuit(circuit.num_qubits)
    core.global_phase = circuit.global_phase
    for inst in body:
        if inst.operation.name != "barrier":
            core.append(inst.operation, [circuit.find_bit(q).index for q in inst.qubits])
    return core, tail


def reattach(core: QuantumCircuit, template: QuantumCircuit, tail) -> QuantumCircuit:
    """Vuelve a añadir a ``core`` los registros de ``template`` y las instrucciones finales ``tail``."""
    out = template.copy_empty_like()
    out.compose(core, qubits=list(range(core.num_qubits)), inplace=True)
    for inst in tail:
        out.append(inst)
    return out

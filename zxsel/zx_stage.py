"""Etapa ZX: opciones Z1 y Z2 con PyZX, verificación con MQT QCEC y características del diagrama.

Z1: ``full_reduce`` + ``extract_circuit`` + ``to_basic_gates`` + ``basic_optimization``.
Z2: ``teleport_reduce`` + ``Circuit.from_graph`` + ``split_phase_gates`` + ``basic_optimization``.

La etapa se aplica al circuito sin el bloque final de mediciones; la salida se
verifica frente a ese mismo circuito y después se le vuelven a añadir las
mediciones (véase :func:`run_zx_stage`).
"""

from __future__ import annotations

import signal
import time
from fractions import Fraction

import pyzx as zx
from mqt import qcec
from qiskit import QuantumCircuit, qasm2, transpile

from .circuits import count_cx, reattach, split_measurements
from .settings import QCEC_TIMEOUT_S, ZX_BASIS_GATES, ZX_TIMEOUT_S


class ZXTimeout(Exception):
    """La opción ZX superó su tiempo máximo."""


def _raise_timeout(signum, frame):
    raise ZXTimeout()


def to_pyzx(core: QuantumCircuit) -> zx.Circuit:
    """Traduce el circuito a {CX, H, Rz, X} sin optimizar y lo pasa a PyZX (sin fase global)."""
    basic = transpile(core, basis_gates=ZX_BASIS_GATES, optimization_level=0)
    basic.global_phase = 0
    return zx.Circuit.from_qasm(qasm2.dumps(basic))


def apply_zx_option(option: str, core: QuantumCircuit) -> QuantumCircuit:
    """Aplica la opción ``Z1`` o ``Z2`` a un circuito sin mediciones y devuelve un circuito de Qiskit."""
    graph = to_pyzx(core).to_graph()
    if option == "Z1":
        zx.full_reduce(graph)
        out = zx.basic_optimization(zx.extract_circuit(graph.copy()).to_basic_gates())
    elif option == "Z2":
        graph = zx.teleport_reduce(graph)
        out = zx.basic_optimization(zx.Circuit.from_graph(graph).split_phase_gates().to_basic_gates())
    else:
        raise ValueError(f"Opción ZX desconocida: {option}")
    result = qasm2.loads(out.to_basic_gates().to_qasm(), custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    if result.num_qubits != core.num_qubits:
        raise RuntimeError(f"PyZX devolvió {result.num_qubits} cúbits en lugar de {core.num_qubits}")
    return result


def verify(original: QuantumCircuit, candidate: QuantumCircuit, timeout: float = QCEC_TIMEOUT_S) -> tuple[str, float]:
    """Comprueba la equivalencia con MQT QCEC (configuración por defecto).

    Devuelve el nombre del resultado (``equivalent``, ``not_equivalent``,
    ``no_information``...) y el tiempo empleado en segundos.
    """
    start = time.perf_counter()
    try:
        result = qcec.verify(original, candidate, timeout=timeout)
        return result.equivalence.name, time.perf_counter() - start
    except Exception as exc:  # noqa: BLE001 - se registra cualquier fallo de QCEC
        return f"error:{type(exc).__name__}:{str(exc)[:150]}", time.perf_counter() - start


def run_zx_stage(
    circuit: QuantumCircuit,
    options: dict[str, str],
    zx_timeout: int = ZX_TIMEOUT_S,
    qcec_timeout: float = QCEC_TIMEOUT_S,
):
    """Aplica varias opciones ZX a un circuito y verifica cada salida.

    ``options`` asocia el nombre con el que se registra cada opción a la opción
    que se aplica (``{"Z1": "Z1", "Z2": "Z2"}`` o ``{"E1": "Z1", "E2": "Z2"}``).
    Devuelve ``(info, circuits)``: ``info[nombre]`` describe el resultado de la
    etapa y de la verificación, y ``circuits[nombre]`` es el circuito de salida
    con las mediciones finales, solo para las opciones que terminaron.
    """
    info: dict[str, dict] = {}
    circuits: dict[str, QuantumCircuit] = {}
    core, tail = split_measurements(circuit)
    for name, option in options.items():
        entry: dict = {}
        if core is None:
            entry["status"] = "mid_circuit_measurement"
        else:
            signal.signal(signal.SIGALRM, _raise_timeout)
            signal.alarm(zx_timeout)
            start = time.perf_counter()
            try:
                zx_core = apply_zx_option(option, core)
                signal.alarm(0)
                entry.update(status="ok", sec=time.perf_counter() - start)
                entry["equivalence"], entry["verify_sec"] = verify(core, zx_core, qcec_timeout)
                entry["zx_cx"] = count_cx(zx_core)
                circuits[name] = reattach(zx_core, circuit, tail)
            except ZXTimeout:
                entry.update(status="timeout", sec=time.perf_counter() - start)
            except Exception as exc:  # noqa: BLE001 - se registra el error y se sigue
                signal.alarm(0)
                entry.update(status=f"error:{type(exc).__name__}:{str(exc)[:200]}", sec=time.perf_counter() - start)
        info[name] = entry
    return info, circuits


def diagram_features(core: QuantumCircuit) -> dict[str, float]:
    """Características del diagrama ZX de un circuito sin mediciones.

    El circuito se convierte en diagrama, se lleva a forma de grafo con aristas
    de Hadamard y se fusionan las arañas, sin complementación local ni pivoteo.
    """
    graph = to_pyzx(core).to_graph()
    zx.simplify.to_gh(graph)
    zx.simplify.spider_simp(graph)
    spiders = [v for v in graph.vertices() if graph.type(v) != zx.VertexType.BOUNDARY]
    edges = list(graph.edges())
    hadamard = sum(1 for e in edges if graph.edge_type(e) == zx.EdgeType.HADAMARD)
    non_clifford = sum(1 for v in spiders if (Fraction(graph.phase(v)) * 2).denominator != 1)
    return {
        "zx_spiders": len(spiders),
        "zx_edges": len(edges),
        "zx_hadamard_frac": hadamard / len(edges) if edges else 0.0,
        "zx_nonclifford": non_clifford,
        "zx_spiders_per_qubit": len(spiders) / max(core.num_qubits, 1),
        "zx_edges_per_spider": len(edges) / max(len(spiders), 1),
    }

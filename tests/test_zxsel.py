"""Pruebas de las funciones comunes y de la reproducción de un circuito completo.

Ejecución: python -m pytest tests
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys

import numpy as np
import pytest

from zxsel.circuits import family, load_circuit, reattach, split_measurements
from zxsel.results import load_run, option_rows
from zxsel.settings import ROOT
from zxsel.zx_stage import apply_zx_option, verify


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_family():
    assert family("qwalk-v-chain_indep_qiskit_9") == "qwalk-v-chain"
    assert family("groundstate_large_indep_qiskit_14") == "groundstate_large"


def test_split_and_reattach_keep_measurements():
    circuit = load_circuit("ghz_indep_qiskit_5")
    core, tail = split_measurements(circuit)
    assert core.num_qubits == circuit.num_qubits
    assert all(i.operation.name != "measure" for i in core.data)
    rebuilt = reattach(core, circuit, tail)
    assert rebuilt.count_ops().get("measure") == circuit.count_ops().get("measure")


@pytest.mark.parametrize("option", ["Z1", "Z2"])
def test_zx_option_is_equivalent(option):
    core, _ = split_measurements(load_circuit("dj_indep_qiskit_5"))
    equivalence, _ = verify(core, apply_zx_option(option, core))
    assert equivalence in {"equivalent", "equivalent_up_to_global_phase"}


def test_relevance_levels():
    relevance = load_script("06_entrenar_modelos").relevance
    label = np.array([10, 12, 12, 15, 7, 7])
    groups = np.array(["a", "a", "a", "a", "b", "b"])
    # a: rangos densos (menos CNOT = mejor) 2, 1, 1, 0 -> niveles floor(r / 2 * 4); b: todas empatan
    assert relevance(label, groups, 5).tolist() == [4, 2, 2, 0, 4, 4]


def test_option_rows_without_swap_duplicate_z_options():
    rows = option_rows("ghz_indep_qiskit_5")
    z = [r for r in rows if r["zx"].startswith("Z")]
    e = [r for r in rows if r["zx"].startswith("E")]
    assert len(z) == len(e) and {r["zx"][1] for r in z} == {r["zx"][1] for r in e}


def test_reproduces_stored_circuit(tmp_path):
    circuit = "dj_indep_qiskit_5"
    subprocess.run(
        [
            sys.executable,
            "-W",
            "ignore",
            str(ROOT / "scripts" / "02_ejecutar_circuito.py"),
            circuit,
            "--salida",
            str(tmp_path),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )
    strip = load_script("11_comprobar_reproduccion").strip
    new = json.loads((tmp_path / f"{circuit}.json").read_text())
    assert strip(new) == strip(load_run(circuit))

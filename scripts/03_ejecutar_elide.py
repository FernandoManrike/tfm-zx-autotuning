"""Ejecuta las opciones con ElidePermutations (E0, E1 y E2) sobre un circuito.

Aplica el pase ElidePermutations de Qiskit al circuito original. Si el
circuito no cambia (no tiene puertas SWAP que eliminar), las opciones E0, E1 y
E2 coinciden con Z0, Z1 y Z2 y solo se guarda ``"changed": false``. Si cambia,
repite el flujo de ``02_ejecutar_circuito.py`` sobre el circuito resultante:

* E0 = ElidePermutations;
* E1 = ElidePermutations + Z1;
* E2 = ElidePermutations + Z2;

cada una con las 62 configuraciones de la etapa init y las etapas posteriores
del nivel 3 sobre heavy-hex. La salida ZX se verifica con QCEC frente al
circuito tras ElidePermutations. El resultado se guarda en
``resultados/compilaciones_elide/<circuito>.json``.

Uso: python scripts/03_ejecutar_elide.py <circuito> [--salida DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from qiskit import qasm2

from zxsel import malkowski
from zxsel.circuits import apply_elide_permutations, load_circuit
from zxsel.compiler import CompilerProcess
from zxsel.pipeline import add_limit_arguments, compile_configurations, setup_logging
from zxsel.settings import CONFIG_CSV, ELIDE_OPTIONS, RUNS_ELIDE_DIR
from zxsel.zx_stage import run_zx_stage


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("circuit", help="nombre del circuito, p. ej. qft_indep_qiskit_8")
    parser.add_argument("--salida", type=Path, default=RUNS_ELIDE_DIR, help="carpeta de resultados")
    add_limit_arguments(parser)
    args = parser.parse_args()
    setup_logging()

    start = time.perf_counter()
    original = load_circuit(args.circuit)
    elided = apply_elide_permutations(original)
    result: dict = {
        "circuit": args.circuit,
        "changed": qasm2.dumps(elided) != qasm2.dumps(original),
        "swaps_removed": original.count_ops().get("swap", 0) - elided.count_ops().get("swap", 0),
        "zx": {},
        "rows": [],
    }
    if result["changed"]:
        config_ids = [c.config_id for c in malkowski.load_configurations(CONFIG_CSV)]
        result["zx"], zx_circuits = run_zx_stage(elided, ELIDE_OPTIONS, args.zx_timeout, args.qcec_timeout)
        inputs = {"E0": elided, **zx_circuits}
        with CompilerProcess(args.job_timeout, args.job_memory_gb) as compiler:
            result["rows"] = compile_configurations(compiler, inputs, config_ids, args.circuit)
        result["total_sec"] = time.perf_counter() - start

    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / f"{args.circuit}.json").write_text(json.dumps(result))


if __name__ == "__main__":
    main()

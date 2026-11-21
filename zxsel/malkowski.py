"""Acceso al código de Malkowski et al. (2026).

El trabajo reutiliza, sin modificarlas, las funciones del repositorio original
que construyen los gestores de pases de cada configuración, traducen los
circuitos a la base de puertas y cuentan las puertas de dos cúbits. Así las
configuraciones se aplican exactamente igual que en ese trabajo. El repositorio
no es un paquete instalable, por lo que su carpeta ``src`` se añade a la ruta
de importación una sola vez, aquí.
"""

from __future__ import annotations

import logging
import sys

from .settings import MALKOWSKI_DIR

_SRC = MALKOWSKI_DIR / "src"
if not (_SRC / "data_pipeline").is_dir():
    raise ImportError(f"No se encuentra el código de Malkowski et al. en {_SRC}. Ejecute: git submodule update --init")
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from data_pipeline.baseline import (  # noqa: E402
    TARGET_BASIS,
    build_translation_pass_manager,
    count_two_qubit_gates,
)
from data_pipeline.config_loader import load_configurations  # noqa: E402
from data_pipeline.explanatory_variables_calculator import load_qasm_circuit  # noqa: E402
from transpiler.pass_manager_builder import build_pass_manager  # noqa: E402

# El código original configura el registro raíz a nivel INFO al importarse y
# Qiskit registra cada pase a ese nivel; solo se muestran avisos y errores.
logging.getLogger().setLevel(logging.WARNING)

__all__ = [
    "TARGET_BASIS",
    "build_pass_manager",
    "build_translation_pass_manager",
    "count_two_qubit_gates",
    "load_configurations",
    "load_qasm_circuit",
]

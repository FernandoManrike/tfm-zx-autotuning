"""Rutas del proyecto y parámetros fijos del experimento.

Todos los parámetros que afectan a los resultados se definen aquí, con los
valores descritos en la metodología de la memoria (capítulo 3).
"""

from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]

# Repositorio de Malkowski et al. (2026), submódulo fijado en la confirmación 37ade06.
MALKOWSKI_DIR = ROOT / "external" / "malkowski"
PUBLISHED_DIR = MALKOWSKI_DIR / "results" / "20260630-162414-dc84d5"
QASM_DIR = MALKOWSKI_DIR / "data" / "raw"
CONFIG_CSV = PUBLISHED_DIR / "configurations" / "compiled_configurations_t3.csv"
BASELINES_CSV = PUBLISHED_DIR / "baselines" / "qiskit_baselines.csv"
EXPLANATORY_CSV = PUBLISHED_DIR / "dataset" / "explanatory_variables.csv"
TEST_CIRCUITS_CSV = PUBLISHED_DIR / "evaluation" / "tables" / "test_circuits.csv"
PUBLISHED_GATECOUNT_CSV = PUBLISHED_DIR / "evaluation" / "tables" / "per_circuit_gatecount.csv"

DATA_DIR = ROOT / "datos"
CIRCUITS_FILE = DATA_DIR / "circuitos.txt"
EXCLUDED_FILE = DATA_DIR / "excluidos.txt"
DUPLICATES_FILE = DATA_DIR / "duplicados.csv"  # pares de circuitos idénticos y circuito que se retira
RETRY_DIR = DATA_DIR / "repeticiones"

RESULTS_DIR = ROOT / "resultados"
RUNS_DIR = RESULTS_DIR / "compilaciones"  # un JSON por circuito: Z0, Z1 y Z2
RUNS_ELIDE_DIR = RESULTS_DIR / "compilaciones_elide"  # un JSON por circuito: E0, E1 y E2
ANALYSIS_DIR = RESULTS_DIR / "analisis"
MODELS_DIR = RESULTS_DIR / "modelos"
CHECKS_DIR = RESULTS_DIR / "comprobaciones"
FIGURES_DIR = RESULTS_DIR / "figuras"
ZX_FEATURES_CSV = ANALYSIS_DIR / "caracteristicas_zx.csv"

# ---------------------------------------------------------------------------
# Selección de circuitos
# ---------------------------------------------------------------------------
MAX_QUBITS = 20
MAX_BASELINE_CX = 2000  # columna baseline_cx_O0 de los resultados publicados

# ---------------------------------------------------------------------------
# Compilación
# ---------------------------------------------------------------------------
SEED = 42  # semilla del transpilador (la del trabajo original)
HEAVY_HEX_DISTANCE = 5  # CouplingMap.from_heavy_hex(5): 57 cúbits físicos
BASIS_GATES = ["rz", "sx", "x", "cx"]
ZX_BASIS_GATES = ["cx", "h", "rz", "x"]  # base con la que se pasa el circuito a PyZX

# Límites por defecto (segundos y gigabytes)
ZX_TIMEOUT_S = 120  # cada opción ZX (PyZX)
QCEC_TIMEOUT_S = 60.0  # métodos completos de MQT QCEC
JOB_TIMEOUT_S = 30.0  # cada compilación (init + traducción + etapas posteriores)
JOB_MEMORY_GB = 3.0  # memoria del proceso hijo que compila

# ---------------------------------------------------------------------------
# Opciones de preprocesado
# ---------------------------------------------------------------------------
ZX_OPTIONS = ("Z1", "Z2")
ELIDE_OPTIONS = {"E1": "Z1", "E2": "Z2"}
ALL_OPTIONS = ("Z0", "Z1", "Z2", "E0", "E1", "E2")

# Resultados de MQT QCEC que demuestran la equivalencia
PROVEN_EQUIVALENT = {"equivalent", "equivalent_up_to_global_phase", "equivalent_up_to_phase"}

# ---------------------------------------------------------------------------
# Modelos de ordenación
# ---------------------------------------------------------------------------
MODEL_SEEDS = (42, 1, 2, 3, 4)
OPTUNA_TRIALS = 30
CV_FOLDS = 5
# Familias variacionales de ángulos aleatorios, que se informan también por separado
VARIATIONAL_FAMILIES = ("realamprandom", "su2random", "twolocalrandom")
# Orden de desempate entre opciones con la misma puntuación y configuración
OPTION_ORDER = {"Z0": 0, "E0": 1, "Z2": 2, "E2": 3, "Z1": 4, "E1": 5}

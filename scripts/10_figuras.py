"""Genera las figuras de la memoria en ``resultados/figuras``.

* ``figura_flujo.png``: flujo experimental (capítulo 3);
* ``figura_arquitectura.png``: arquitectura del programa principal (capítulo 4);
* ``figura_h1.png``: correlación de Spearman y exceso de CNOT al elegir en init (H1);
* ``figura_zx_familias.png``: reducción media de CNOT por familia al añadir las opciones ZX;
* ``figura_modelos.png``: reducción del total de CNOT de cada modelo y de las líneas base de opción fija frente
  al nivel 3, con todos los circuitos y sin las familias variacionales (semilla 42);
* ``figura_shap.png``: variables más influyentes del modelo completo según SHAP (semilla 42).

Uso: python scripts/10_figuras.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

from zxsel.settings import ANALYSIS_DIR, FIGURES_DIR, MODELS_DIR  # noqa: E402

BLUE = (0, 0.59, 0.80)
GREY = (0.55, 0.55, 0.55)
LIGHT_GREY = (0.6, 0.6, 0.6)
ORANGE = (0.85, 0.45, 0.10)
BACKGROUND = (0.90, 0.95, 0.98)
TEXT = (0.12, 0.22, 0.30)
DPI = 200
COMMA = FuncFormatter(lambda v, p: f"{v:g}".replace(".", ","))


# ---------------------------------------------------------------------------
# Diagramas
# ---------------------------------------------------------------------------
def _box(ax, x, y, w, h, title, body, title_size, body_size, title_dy, body_dy, fc=BACKGROUND):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=BLUE, lw=1.6))
    ax.text(
        x + w / 2, y + h - title_dy, title, ha="center", va="top", fontsize=title_size, fontweight="bold", color=TEXT
    )
    ax.text(
        x + w / 2,
        y + h - body_dy,
        body,
        ha="center",
        va="top",
        fontsize=body_size,
        color=(0.3, 0.3, 0.3),
        linespacing=1.35,
    )


def _arrow(ax, a, b, scale, width):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=scale, color=BLUE, lw=width))


def figure_flow(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 54)
    ax.axis("off")
    width, height, xs = 23, 20, [1, 29, 57, 85]
    top = [
        ("1. Datos", "373 circuitos de\nMQT Bench (2 a 20\ncúbits, nivel independiente\ndel dispositivo)"),
        (
            "2. Opciones",
            "Z0, Z1, Z2 (PyZX)\ny E0, E1, E2 (con\nElidePermutations)\n× 62 configuraciones\n= 372 opciones",
        ),
        ("3. Verificación", "Equivalencia de cada\nsalida ZX con\nMQT QCEC; solo se usan\nlas demostradas"),
        ("4. Compilación", "Etapa init de cada\nopción y nivel 3 de\nQiskit sin init hasta\nheavy-hex de 57 cúbits"),
    ]
    bottom = [
        (
            "8. Evaluación",
            "Frente a Qiskit O1–O3,\nmodelos restringidos\ny oráculo; Wilcoxon,\nuna familia fuera y SHAP",
        ),
        ("7. Ordenación", "XGBoost con variables\ndel circuito, pases,\nopción de preprocesado\ny diagrama ZX"),
        ("6. Etiquetado", "Ordenación de las\nopciones de cada\ncircuito según los\nCNOT finales"),
        ("5. Métricas", "CNOT y profundidad\nal final de init y\nen el circuito final;\ntiempos"),
    ]
    for x, (title, body) in zip(xs, top):
        _box(ax, x, 32, width, height, title, body, 11, 9, 2.4, 6.6)
    for x, (title, body) in zip(xs, bottom):
        _box(ax, x, 2, width, height, title, body, 11, 9, 2.4, 6.6)
    for i in range(3):
        _arrow(ax, (xs[i] + width + 0.8, 42), (xs[i + 1] - 0.8, 42), 14, 1.6)
        _arrow(ax, (xs[i + 1] - 0.8, 12), (xs[i] + width + 0.8, 12), 14, 1.6)
    _arrow(ax, (xs[3] + width / 2, 31.2), (xs[3] + width / 2, 22.8), 14, 1.6)
    plt.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def figure_architecture(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11, 6.8))
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 70)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc=BACKGROUND):
        _box(ax, x, y, w, h, title, body, 10.5, 8.6, 2.6, 6.4, fc)

    def arrow(a, b):
        _arrow(ax, a, b, 13, 1.5)

    ax.text(2, 67, "Proceso principal (un circuito por ejecución)", fontsize=9.5, color=BLUE, fontweight="bold")
    box(2, 46, 19, 17, "Carga", "QASM de MQT Bench\n(nivel independiente\ndel dispositivo)\nCX de referencia")
    box(
        26,
        46,
        24,
        17,
        "Etapa ZX (PyZX)",
        "se retiran mediciones\nZ1: full_reduce + extracción\nZ2: teleport_reduce\n+ optimización básica",
    )
    box(55, 46, 22, 17, "Verificación", "MQT QCEC\noriginal frente a salida ZX\nlímite de 60 s")
    box(82, 46, 26, 17, "Referencias", "niveles 1, 2 y 3 de Qiskit\nsobre heavy-hex\ny configuración sin init")
    arrow((21.5, 54.5), (25.5, 54.5))
    arrow((50.5, 54.5), (54.5, 54.5))
    arrow((77.5, 54.5), (81.5, 54.5))
    ax.text(
        108,
        33.2,
        "Proceso hijo aislado (30 s y 3 GB por trabajo; se reinicia si falla)",
        fontsize=9.5,
        color=BLUE,
        fontweight="bold",
        ha="right",
    )
    box(
        2,
        8,
        24,
        22,
        "Etapa init",
        "una de las 62\nconfiguraciones de\nMalkowski et al. (2026)\n+ traducción a\n{Rz, SX, X, CX}",
        fc=(1, 1, 1),
    )
    box(31, 8, 22, 22, "Métrica init", "CX, profundidad\ny puertas no Clifford\nal final de init", fc=(1, 1, 1))
    box(
        58,
        8,
        24,
        22,
        "Etapas posteriores",
        "nivel 3 de Qiskit sin init:\ndisposición, enrutamiento,\ntraducción y optimización\n"
        "heavy-hex de 57 cúbits\nsemilla 42",
        fc=(1, 1, 1),
    )
    box(
        87,
        8,
        21,
        22,
        "Resultado",
        "CX y profundidad\ndel circuito final\n(caché por circuito\nidéntico tras init)",
        fc=(1, 1, 1),
    )
    arrow((26.5, 19), (30.5, 19))
    arrow((53.5, 19), (57.5, 19))
    arrow((82.5, 19), (86.5, 19))
    arrow((38, 45.5), (14, 30.5))
    ax.text(36, 39, "circuito Z0, Z1 o Z2 × 62 configuraciones", fontsize=8.6, color=TEXT, ha="left")
    ax.text(
        55,
        1.5,
        "Salida: un archivo JSON por circuito con 186 filas (opción ZX × configuración) y las referencias",
        ha="center",
        fontsize=9,
        color=TEXT,
    )
    plt.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Resultados
# ---------------------------------------------------------------------------
RESULT_STYLE = {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}


def figure_h1(h1: pd.DataFrame, path: Path) -> None:
    with plt.rc_context(RESULT_STYLE):
        fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
        rho = h1["rho"].dropna()
        axs[0].hist(rho, bins=np.linspace(-1, 1, 21), color=BLUE, edgecolor="white")
        axs[0].axvline(
            rho.median(), color=ORANGE, ls="--", lw=1.5, label=f"mediana = {rho.median():.2f}".replace(".", ",")
        )
        axs[0].set_xlabel("ρ de Spearman (CNOT al final de init frente a CNOT final)")
        axs[0].set_ylabel("Número de circuitos")
        axs[0].legend(frameon=False)
        axs[0].set_title("a) Concordancia entre ordenaciones", fontsize=10, loc="left")
        axs[1].hist(100 * h1["loss_init_choice"], bins=20, color=BLUE, edgecolor="white")
        axs[1].set_xlabel("Exceso de CNOT final al elegir la mejor configuración en init (%)")
        axs[1].set_ylabel("Número de circuitos")
        axs[1].set_title("b) Coste de decidir antes del enrutamiento", fontsize=10, loc="left")
        for ax in axs:
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.xaxis.set_major_formatter(COMMA)
        plt.tight_layout()
        plt.savefig(path, dpi=DPI)
        plt.close(fig)


def figure_zx_families(families: pd.DataFrame, path: Path) -> None:
    fam = families.sort_values("zx_gain_mean")
    with plt.rc_context(RESULT_STYLE):
        fig, ax = plt.subplots(figsize=(9, 0.21 * len(fam) + 1.0))
        y = np.arange(len(fam))
        ax.barh(y, 100 * fam["zx_gain_mean"], color=[BLUE if v > 0 else GREY for v in fam["zx_gain_mean"]])
        ax.set_yticks(y, [f"{f} ({n})" for f, n in zip(fam["family"], fam["n"])])
        ax.set_xlabel("Reducción media de CNOT en el circuito final al añadir las opciones ZX (%)")
        ax.xaxis.set_major_formatter(COMMA)
        plt.tight_layout()
        plt.savefig(path, dpi=DPI)
        plt.close(fig)


def figure_models(summary: dict, path: Path) -> None:
    names = [
        ("fixed", "fija", "Opción fija\nZ0"),
        ("fixed", "fija_e", "Opción fija\nZ0 + E0"),
        ("models", "original", "Original\n(init)"),
        ("models", "qiskit", "Qiskit\n(final)"),
        ("models", "qiskit_e", "Qiskit + Elide\n(final)"),
        ("models", "completo", "Completo\n(con ZX)"),
    ]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    x = np.arange(len(names))
    width = 0.38
    low, high = 0.0, 0.0
    for ax, part, title in zip(axs, ("test", "lofo"), ("a) Conjunto de prueba", "b) Una familia fuera")):
        full = summary["models"]["completo"][part]
        series = (
            ("todos los circuitos", lambda r: r, BLUE, -width / 2, full["n"]),
            (
                "sin las familias variacionales",
                lambda r: r["sin_variacionales"],
                ORANGE,
                width / 2,
                full["sin_variacionales"]["n"],
            ),
        )
        for label, get, color, shift, n in series:
            values = [get(summary[kind][m][part])["vs_O3_total_pct"] for kind, m, _ in names]
            low, high = min(low, *values), max(high, *values)
            ax.bar(x + shift, values, width, color=color, label=f"{label} ({n})")
            for i, v in enumerate(values):
                ax.text(
                    i + shift,
                    v + (0.4 if v >= 0 else -0.4),
                    f"{v:.1f}".replace(".", ","),
                    ha="center",
                    va="bottom" if v >= 0 else "top",
                    fontsize=7.5,
                )
            oracle = get(full)
            ax.axhline(100 * (1 - oracle["oracle_total"] / oracle["O3_total"]), color=color, ls="--", lw=1.1)
        ax.axhline(0, color=LIGHT_GREY, lw=0.8)
        ax.set_xticks(x, [n for _, _, n in names], fontsize=7.8)
        ax.set_title(title, fontsize=10, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    for ax in axs:
        ax.set_ylim(min(low - 3, -3), high + 6)
    axs[0].set_ylabel("Reducción del total de CNOT\nfrente al nivel 3 de Qiskit (%)")
    axs[0].yaxis.set_major_formatter(COMMA)
    plt.tight_layout()
    plt.savefig(path, dpi=DPI)
    plt.close(fig)


SHAP_NAMES = {
    "opt_z1": "Opción Z1",
    "opt_z2": "Opción Z2",
    "opt_elide": "Opción ElidePermutations",
    "zx_edges_per_spider": "Aristas por araña (ZX)",
    "zx_hadamard_frac": "Proporción de aristas de Hadamard (ZX)",
    "zx_spiders": "Arañas (ZX)",
    "zx_edges": "Aristas (ZX)",
    "zx_nonclifford": "Arañas no Clifford (ZX)",
    "zx_spiders_per_qubit": "Arañas por cúbit (ZX)",
    "cx_in": "CNOT a la entrada de init",
}
SHAP_CIRCUIT_NAMES = {
    "liveness": "Actividad de los cúbits (liveness)",
    "swap": "Puertas SWAP del circuito",
    "entanglement_ratio": "Proporción de puertas de dos cúbits",
    "parallelism": "Paralelismo",
}
SHAP_PASSES = {
    "TemplateOptimization",
    "CollectCliffords",
    "CollectLinearFunctions",
    "HoareOptimizer",
    "CommutativeCancellation",
    "Optimize1qGatesDecomposition",
    "ConsolidateBlocks",
    "InverseCancellation",
    "RemoveDiagonalGatesBeforeMeasure",
    "OptimizeSwapBeforeMeasure",
    "Collect2qBlocks",
    "ElidePermutations",
}


def _is_pass(name: str) -> bool:
    return name in SHAP_PASSES or name[:1].isupper()


def figure_shap(shap: pd.DataFrame, path: Path) -> None:
    s = shap["mean_abs_shap"].sort_values(ascending=False).head(12)[::-1]
    colors = [ORANGE if k in SHAP_NAMES else BLUE if _is_pass(k) else LIGHT_GREY for k in s.index]
    labels = [
        SHAP_NAMES[k] if k in SHAP_NAMES else f"Pase {k}" if _is_pass(k) else SHAP_CIRCUIT_NAMES.get(k, k)
        for k in s.index
    ]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(range(len(s)), s.values, color=colors)
    ax.set_yticks(range(len(s)), labels, fontsize=9)
    for i, v in enumerate(s.values):
        ax.text(v + 0.001, i, f"{v:.3f}".replace(".", ","), va="center", fontsize=8.5)
    ax.set_xlabel("Valor SHAP medio absoluto")
    ax.xaxis.set_major_formatter(COMMA)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(
        handles=[
            Patch(color=ORANGE, label="Variables añadidas en este trabajo"),
            Patch(color=BLUE, label="Pases de la configuración"),
            Patch(color=LIGHT_GREY, label="Características del circuito (trabajo original)"),
        ],
        frameon=False,
        fontsize=8.5,
        loc="lower right",
    )
    plt.tight_layout()
    plt.savefig(path, dpi=DPI)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--analisis", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--modelos", type=Path, default=MODELS_DIR / "semilla_42")
    parser.add_argument("--salida", type=Path, default=FIGURES_DIR)
    args = parser.parse_args()
    out = args.salida
    out.mkdir(parents=True, exist_ok=True)
    figure_flow(out / "figura_flujo.png")
    figure_architecture(out / "figura_arquitectura.png")
    figure_h1(pd.read_csv(args.analisis / "h1_por_circuito.csv"), out / "figura_h1.png")
    figure_zx_families(pd.read_csv(args.analisis / "zx_por_familia.csv"), out / "figura_zx_familias.png")
    figure_models(json.loads((args.modelos / "resumen_oe5.json").read_text()), out / "figura_modelos.png")
    figure_shap(pd.read_csv(args.modelos / "shap_completo.csv", index_col=0), out / "figura_shap.png")
    print(f"Figuras escritas en {out}")


if __name__ == "__main__":
    main()

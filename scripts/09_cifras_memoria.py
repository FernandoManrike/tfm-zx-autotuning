"""Reúne todas las cifras que cita la memoria a partir de los resultados del análisis y de los modelos.

Lee las salidas de ``05_analizar.py``, ``06_entrenar_modelos.py`` (semillas
42, 1, 2, 3 y 4), ``07_comprobar_fidelidad.py``, ``08_comprobar_elide.py`` y,
si existe, ``11_comprobar_reproduccion.py``; calcula las comparaciones que no
están en esas salidas (comparaciones pareadas entre modelos, desglose por
familia, profundidad, variabilidad entre semillas...) y escribe:

* ``resultados/cifras_memoria.md``: cada cifra de la memoria, ordenada por
  capítulo y apartado, con el redondeo con el que aparece en el texto;
* ``resultados/analisis/tabla_semillas.tex``: filas de la tabla de las cinco semillas.

Uso: python scripts/09_cifras_memoria.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from zxsel.circuits import family, read_circuit_list
from zxsel.results import load_elide_run, load_run
from zxsel.settings import (
    ANALYSIS_DIR,
    BASELINES_CSV,
    CHECKS_DIR,
    CIRCUITS_FILE,
    EXCLUDED_FILE,
    EXPLANATORY_CSV,
    MAX_QUBITS,
    MODEL_SEEDS,
    MODELS_DIR,
    QASM_DIR,
    RESULTS_DIR,
    RETRY_DIR,
)

MODEL_NAMES = {
    "original": "Modelo original",
    "qiskit": "Modelo Qiskit",
    "qiskit_e": "Modelo Qiskit + Elide",
    "completo": "Modelo completo",
}
PAIRS = (
    ("qiskit", "original"),
    ("qiskit_e", "qiskit"),
    ("completo", "original"),
    ("completo", "qiskit"),
    ("completo", "qiskit_e"),
)
VARIATIONAL = ("realamprandom", "su2random", "twolocalrandom")
QFT_FAMILIES = ("qft", "qftentangled", "qpeexact", "qpeinexact", "ae")
ZX_CHOICES = ("Z1", "Z2", "E1", "E2")


# ---------------------------------------------------------------------------
# Formato (coma decimal y espacio como separador de miles, como en la memoria)
# ---------------------------------------------------------------------------
def num(value: float, decimals: int = 1) -> str:
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


def integer(value: float) -> str:
    return f"{int(round(value)):,}".replace(",", " ").replace("-", "−")


def pct(value: float, decimals: int = 1) -> str:
    return f"{num(value, decimals)} %"


def signed_pct(value: float, decimals: int = 1) -> str:
    return ("+" if value >= 0 else "−") + pct(abs(value), decimals)


def pvalue(p: float) -> str:
    return "< 0,001" if p < 0.001 else num(p, 3)


def counts(values: pd.Series) -> dict:
    """Recuento de cada valor, de mayor a menor."""
    return {k: int(v) for k, v in values.value_counts().items()}


def wtl(wins: int, ties: int, losses: int) -> str:
    return f"{wins} / {ties} / {losses}"


class Report:
    """Documento Markdown con las cifras."""

    def __init__(self) -> None:
        self.lines: list[str] = [
            "# Cifras de la memoria",
            "",
            "Generado por `scripts/09_cifras_memoria.py` a partir de `resultados/`. "
            "Cada cifra aparece con el redondeo que usa la memoria.",
            "",
        ]

    def section(self, title: str) -> None:
        self.lines += ["", f"## {title}", ""]

    def item(self, label: str, value) -> None:
        self.lines.append(f"- {label}: {value}")

    def table(self, header: list[str], rows: list[list]) -> None:
        self.lines += ["", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
        self.lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
        self.lines.append("")

    def text(self) -> str:
        return "\n".join(self.lines) + "\n"


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def choices(model_dir: Path, model: str, lofo: bool) -> pd.DataFrame:
    return pd.read_csv(model_dir / f"eleccion{'_lofo' if lofo else ''}_{model}.csv")


def final_depth(circuit: str, option: str, config: int) -> int:
    """Profundidad del circuito final de una opción y configuración."""
    if option.startswith("E"):
        elide = load_elide_run(circuit)
        if elide["changed"]:
            return next(r["final_depth"] for r in elide["rows"] if r["zx"] == option and r["config"] == config)
        option = "Z" + option[1]
    return next(r["final_depth"] for r in load_run(circuit)["rows"] if r["zx"] == option and r["config"] == config)


# ---------------------------------------------------------------------------
# Secciones
# ---------------------------------------------------------------------------
def section_dataset(rep: Report, circuits: list[str], excluded: list[str], circ: pd.DataFrame, oe5: dict) -> None:
    rep.section("Capítulo 3. Punto de partida y conjunto de datos")
    baselines = pd.read_csv(BASELINES_CSV).set_index("circuit_id")["baseline_cx_O0"]
    qubits = (
        pd.read_csv(EXPLANATORY_CSV, usecols=["circuit_id", "num_qubits"])
        .drop_duplicates("circuit_id")
        .set_index("circuit_id")["num_qubits"]
    )
    small = [c for c in qubits.index if qubits[c] <= MAX_QUBITS]
    empty = [c for c in small if (QASM_DIR / f"{c}.qasm").stat().st_size == 0]
    rep.item("Circuitos del corpus", len(list(QASM_DIR.glob("*.qasm"))))
    rep.item(
        f"Circuitos de hasta {MAX_QUBITS} cúbits y familias",
        f"{len(small)} de {len({family(c) for c in small})} familias",
    )
    rep.item("Archivos vacíos y circuitos que quedan", f"{', '.join(empty)}; {len(small) - len(empty)}")
    rep.item("Circuitos evaluados", len(circuits))
    rep.item("Familias evaluadas", circ["family"].nunique())
    rep.item("Cúbits de los circuitos evaluados", f"{circ['n'].min()} a {circ['n'].max()}")
    rep.item(
        "CNOT de referencia de los circuitos evaluados",
        f"{integer(circ['baseline_cx'].min())} a {integer(circ['baseline_cx'].max())}",
    )
    rep.item("Circuitos excluidos (más de 2000 CNOT de referencia)", len(excluded))
    rep.item("Excluidos por familia", counts(pd.Series([family(c) for c in excluded])))
    rep.item(
        "CNOT de referencia de los excluidos",
        f"{integer(baselines[excluded].min())} a {integer(baselines[excluded].max())}",
    )
    rep.item("Circuitos del conjunto de prueba", oe5["test"])
    rep.item("Circuitos restantes (entrenamiento, con los triviales)", len(circuits) - oe5["test"])
    second = read_circuit_list(RETRY_DIR / "circuitos_segundo_equipo.txt")
    first = [c for c in circuits if c not in set(second)]
    rep.item(
        "Circuitos procesados en el primer equipo (CNOT de referencia máximo) y en el segundo",
        f"{len(first)} (hasta {integer(circ.set_index('circuit').loc[first, 'baseline_cx'].max())}) y {len(second)}",
    )
    rep.item("Circuitos de entrenamiento (sin los triviales)", oe5["train"])
    rep.item("Circuitos triviales excluidos (referencia sin CNOT)", oe5["trivial_excluded"])
    rep.item("Variables de entrada (todas)", oe5["features"])
    rep.item("Variables por modelo", {MODEL_NAMES[m]: v["features"] for m, v in oe5["models"].items()})


def section_evaluated(rep: Report, ds: dict, summary: dict) -> None:
    rep.section("Capítulo 4. Conjunto evaluado")
    rep.item("Compilaciones del espacio de 186 opciones", integer(ds["compilations"]))
    rep.item("Compilaciones de la variante con ElidePermutations", integer(ds["elide_compilations"]))
    rep.item("Circuitos que modifica ElidePermutations", ds["elide_changed_circuits"])
    rep.item("Familias que modifica ElidePermutations", ", ".join(ds["elide_changed_families"]))
    rep.item("Circuitos en los que no se pudo aplicar la etapa ZX", ", ".join(ds["zx_not_applicable"]))
    rep.item("Suma de los tiempos de procesamiento por circuito (horas)", num(ds["total_hours"], 1))
    rep.item("Mediana del tiempo de procesamiento por circuito (s)", integer(summary["time"]["total_sec_median"]))
    rep.item("Compilaciones fallidas (espacio principal)", f"{ds['failed']} ({pct(ds['failed_pct'])})")
    rep.item("Fallos por motivo", ds["failed_by_error"])
    rep.item("Fallos por opción", ds["failed_by_option"])
    rep.item("Compilaciones por opción", ds["compilations_by_option"])
    top4 = list(ds["failed_by_family"].items())[:4]
    rep.item(
        "Cuatro familias con más fallos y su proporción",
        f"{', '.join(f for f, _ in top4)}: {pct(100 * sum(v for _, v in top4) / ds['failed'], 0)}",
    )
    rep.item("Referencias (niveles 1-3 y sin init) terminadas en todos los circuitos", ds["references_all_ok"])
    rep.item(
        "Compilaciones fallidas con ElidePermutations",
        f"{ds['elide_failed']} de {integer(ds['elide_compilations'])} ({pct(ds['elide_failed_pct'])})",
    )
    rep.item(
        "Mediana del tiempo por configuración, init + etapas posteriores (s)",
        {k: num(v, 2) for k, v in ds["config_sec_median"].items()},
    )
    rep.item("Media del tiempo por configuración (s)", {k: num(v, 1) for k, v in ds["config_sec_mean"].items()})
    rep.item(
        "Mediana del tiempo de la etapa ZX por circuito (s)",
        {"Z1": num(summary["time"]["Z1_sec_median"], 2), "Z2": num(summary["time"]["Z2_sec_median"], 2)},
    )
    rep.item("Máximo del tiempo de la etapa ZX (s)", {k: integer(v) for k, v in ds["zx_sec_max"].items()})
    rep.item("Horas de procesamiento de la variante con ElidePermutations", integer(ds["elide_total_hours"]))
    rep.section("Capítulo 4. Reproducción del trabajo original")
    r = summary["reproduccion"]
    rep.item("Circuitos del conjunto de prueba original evaluados", r["test_circuits"])
    rep.item(
        "Coincidencias: referencia / mejor configuración / configuración del modelo",
        f"{r['baseline_match']} / {r['oracle_match']} / {r['ranker_cfg_match']}",
    )


def section_verification(rep: Report, summary: dict, ds: dict, fid: pd.DataFrame) -> None:
    rep.section("Capítulo 4. Fiabilidad de la etapa ZX (Tabla 4.1)")
    labels = [
        ("equivalent", "Equivalente"),
        ("equivalent_up_to_global_phase", "Equivalente salvo fase global"),
        ("probably_equivalent", "Probablemente equivalente"),
        ("no_information", "Sin conclusión"),
        ("probably_not_equivalent", "Probablemente no equivalente"),
        ("not_equivalent", "No equivalente"),
        ("na", "La etapa ZX no pudo aplicarse"),
    ]
    eq = {z: summary["verification"][z]["equivalence"] for z in ("Z1", "Z2")}
    rows = [[label, eq["Z1"].get(key, 0), eq["Z2"].get(key, 0)] for key, label in labels]
    used = {z: eq[z].get("equivalent", 0) + eq[z].get("equivalent_up_to_global_phase", 0) for z in eq}
    rows.append(["Salidas utilizadas en el análisis", used["Z1"], used["Z2"]])
    rep.table(["Resultado", "Z1", "Z2"], rows)
    v = ds["verification"]
    rep.item("Comprobaciones con equivalencia demostrada", v["proven"])
    rep.item("De ellas, de menos de 0,1 s", pct(v["proven_under_0_1_s_pct"], 0))
    rep.item("Mediana del tiempo de esas comprobaciones (s)", num(v["proven_median_s"], 2))
    rep.item("Comprobaciones de más de 60 s", v["over_60_s"])
    rep.item("Máximo del tiempo de verificación (s)", integer(v["max_s"]))
    errors = fid[fid["fidelity_mean"] < 0.999]
    alarms = fid[fid["fidelity_mean"] >= 0.999]
    ne = fid[(fid["qcec"] == "not_equivalent") & fid["option"].str.startswith("Z")]
    rep.item("Casos «no equivalente» de Z1/Z2 y familias", f"{len(ne)}: {', '.join(sorted(ne['family'].unique()))}")
    rep.item(
        "Fidelidad media de esos casos (mín. y máx.)",
        f"{num(ne['fidelity_mean'].min(), 2)} a {num(ne['fidelity_mean'].max(), 2)}",
    )
    pne = fid[fid["qcec"] == "probably_not_equivalent"]
    rep.item("Casos «probablemente no equivalente»", len(pne))
    rep.item(
        "Falsas alarmas (fidelidad 1) y familias", f"{len(alarms)}: {', '.join(sorted(alarms['family'].unique()))}"
    )
    real = pne[pne["fidelity_mean"] < 0.999]
    rep.item(
        "Errores reales entre los «probablemente no equivalente»",
        "; ".join(f"{r.circuit} {r.option} ({num(r.fidelity_mean, 2)})" for r in real.itertuples()),
    )
    el = fid[fid["option"].str.startswith("E")]
    rep.item(
        "Errores de la variante con ElidePermutations",
        "; ".join(f"{r.circuit} {r.option} ({num(r.fidelity_mean, 2)})" for r in el.itertuples()),
    )
    rep.item(
        "Salidas incorrectas en total (todas de teleport_reduce: Z2 o E2)",
        f"{len(errors)} (opciones: {', '.join(sorted(errors['option'].unique()))})",
    )


def section_h1(rep: Report, summary: dict, ds: dict, h1_fam: pd.DataFrame) -> None:
    rep.section("Capítulo 4. Cambio de la ordenación tras el enrutamiento (H1)")
    h, d = summary["h1"], ds["h1"]
    rep.item("Circuitos con las 62 configuraciones Z0 terminadas", h["n"])
    rep.item("De ellos, con el mismo número de CNOT al final de init en las 62", h["init_constant"])
    rep.item("De esos, con diferencias en el circuito final", d["init_constant_final_varies"])
    rep.item("Circuitos en los que el número de CNOT varía al final de init", h["nonconst_init"])
    rep.item("Circuitos en los que se calcula la correlación de Spearman", h["rho_n"])
    rep.item("Mediana de la correlación", num(h["rho_median"], 2))
    rep.item(
        "Circuitos de las familias variacionales de ángulos aleatorios y correlación mínima",
        f"{d['variational_rho_n']} (mínimo {num(d['variational_rho_min'], 2)})",
    )
    rep.item("Resto de circuitos y mediana de la correlación", f"{d['rest_rho_n']} ({num(d['rest_rho_median'], 2)})")
    rep.item("Primer cuartil de la correlación", num(h["rho_q1"], 2))
    rep.item("Circuitos con correlación menor que 0,5", h["rho_lt_05"])
    rep.item(
        "Circuitos en los que cambia la mejor configuración", f"{h['best_changes']} ({pct(d['best_changes_pct'])})"
    )
    rep.item("Circuitos sin exceso al elegir en init", d["loss_zero"])
    rep.item("Exceso medio", pct(100 * h["loss_mean"]))
    rep.item("Circuitos con exceso de más del 25 %", d["loss_over_25pct"])
    rep.item("Exceso máximo", f"{pct(d['loss_max_pct'])} ({d['loss_max_circuit']})")
    fam = h1_fam.sort_values("loss_mean", ascending=False).head(6)
    rep.item(
        "Familias con mayor exceso medio",
        "; ".join(f"{r.family} ({r.n} circ.): {pct(100 * r.loss_mean)}" for r in fam.itertuples()),
    )
    rep.item(
        "Proporción de circuitos en los que init no distingue configuraciones",
        f"{pct(100 * h['init_constant'] / h['n'], 0)} ({h['init_constant']} de {h['n']})",
    )


def section_zx(
    rep: Report,
    summary: dict,
    best: pd.DataFrame,
    zx_fam: pd.DataFrame,
    extra: dict,
    totals: dict,
    features: pd.DataFrame,
) -> None:
    rep.section("Capítulo 4. Aportación de las estrategias ZX (H2)")
    z = summary["zx"]
    rep.item(
        "Circuitos en los que las opciones ZX mejoran el mejor resultado de Z0",
        f"{z['zx_better']} de {z['circuits']} ({pct(100 * z['zx_better'] / z['circuits'])})",
    )
    rep.item("Reducción media en esos circuitos", pct(100 * z["zx_gain_mean_when_better"]))
    rep.item("Reducción media sobre todos los circuitos", pct(100 * z["zx_gain_mean"]))
    rep.item(
        "Reducción del total de CNOT (oráculo Z0+Z1+Z2 frente a oráculo Z0)",
        pct(100 * (1 - totals["ZX"] / totals["Z0"])),
    )
    rep.item("Valor p de Wilcoxon", f"{z['wilcoxon_p']:.2e}")
    rep.item("Circuitos con reducción mayor del 35 %", int((best["zx_gain"] > 0.35).sum()))
    gains = zx_fam.sort_values("zx_gain_mean", ascending=False)
    rep.item(
        "Reducción media por familia (familias con mejora)",
        "; ".join(f"{r.family}: {pct(100 * r.zx_gain_mean)}" for r in gains.itertuples() if r.zx_better > 0),
    )
    none = gains[gains["zx_better"] == 0]["family"].tolist()
    rep.item("Familias sin ninguna mejora", f"{len(none)} de {len(zx_fam)}: {', '.join(none)}")
    three = best.loc[[c for c in best.index if family(c).startswith("qwalk") and best.loc[c, "n"] == 3]]
    rep.item(
        "Paseo cuántico de tres cúbits: mejor Z0 y mejor Z1 (CNOT finales)",
        "; ".join(f"{c}: {int(r.Z0)} y {int(r.Z1)}" for c, r in three.iterrows()),
    )
    rep.item(
        "Z1 frente a Z0 (mejor de cada una): mejora / empeora / de",
        f"{z['Z1_better_than_Z0']} / {z['Z1_worse_than_Z0']} / {z['Z1_n']}",
    )
    rep.item(
        "Z2 frente a Z0: mejora / empeora / iguala",
        f"{z['Z2_better_than_Z0']} / {z['Z2_worse_than_Z0']} / {z['Z2_equal_Z0']}",
    )
    rep.item(
        "Configuraciones en las que Z1 aumenta el CNOT final frente a la misma configuración sin preprocesado",
        pct(100 * summary["zx_effect_pairs"]["Z1"]["final_worse"]),
    )
    for o in ("Z1", "Z2"):
        nc = extra[f"{o}_noclifford"]
        rep.item(
            f"Puertas no Clifford con {o}: reduce / aumenta / iguala", f"{nc['menor']} / {nc['mayor']} / {nc['igual']}"
        )
        rep.item(
            f"Circuitos en los que {o} mejora el circuito final sin mejorar al final de init",
            f"{extra[o]['final_mejor_init_peor_o_igual']} de {extra[o]['final_mejor']}",
        )
    example = "dj_indep_qiskit_8"
    cx_in = features.loc[example]
    rep.item(
        f"{example}: CNOT del circuito de entrada con Z0 y tras la extracción de Z1",
        f"{integer(cx_in['cx_in_Z0'])} y {integer(cx_in['cx_in_Z1'])}",
    )
    rep.item(
        f"{example}: mejor CNOT final con Z0 y con Z1",
        f"{int(best.loc[example, 'Z0'])} y {int(best.loc[example, 'Z1'])}",
    )


def section_totals(rep: Report, totals: dict, annex: pd.DataFrame) -> None:
    rep.section("Capítulo 4. ElidePermutations y margen frente a Qiskit (Tabla 4.2)")
    rows = []
    for key, label in (
        ("O1", "Nivel 1 de Qiskit"),
        ("O2", "Nivel 2 de Qiskit"),
        ("O3", "Nivel 3 de Qiskit"),
        ("noinit", "Sin optimización en la etapa init"),
        ("Z0", "Oráculo Z0 (62 opciones)"),
        ("ZX", "Oráculo Z0 + Z1 + Z2 (186 opciones)"),
        ("ZE", "Oráculo Z0 + E0 (124 opciones)"),
        ("ALL", "Oráculo completo (372 opciones)"),
    ):
        diff = "--" if key == "O3" else signed_pct(totals[f"{key}_vs_O3_pct"])
        w = wtl(*totals[f"{key}_WTL_O3"]) if f"{key}_WTL_O3" in totals else "--"
        rows.append([label, integer(totals[key]), diff, w])
    rep.table(["Método", "CNOT totales", "Dif. nivel 3", "V / E / D"], rows)
    lz0 = totals["losses_Z0_families"]
    rep.item(
        "Derrotas del oráculo Z0 frente al nivel 3 en familias con QFT",
        sum(v for k, v in lz0.items() if k in QFT_FAMILIES),
    )
    rep.item("Derrotas del oráculo Z0 en otras familias", {k: v for k, v in lz0.items() if k not in QFT_FAMILIES})
    q = annex.set_index("circuit").loc["qft_indep_qiskit_8"]
    rep.item("qft_indep_qiskit_8: oráculo Z0, oráculo Z0+E0 y nivel 3", f"{q.Z0}, {q.ZE} y {q.O3}")
    rep.item("Derrotas del oráculo Z0 + E0 por familia", totals["losses_ZE_families"])
    rep.item("Derrotas que explica ElidePermutations", totals["Z0_WTL_O3"][2] - totals["ZE_WTL_O3"][2])
    gain_e = -totals["ZE_vs_O3_pct"] + totals["Z0_vs_O3_pct"]
    gain_zx = -totals["ALL_vs_O3_pct"] + totals["ZE_vs_O3_pct"]
    rep.item("Puntos que gana el oráculo con ElidePermutations", num(gain_e))
    rep.item("Puntos que añaden las opciones ZX sobre el espacio con ElidePermutations", num(gain_zx))
    rep.item(
        "Circuitos en los que las opciones ZX mejoran el espacio con ElidePermutations", totals["ALL_better_than_ZE"]
    )
    var = annex[annex["family"].isin(VARIATIONAL)]
    rep.item(
        "Familias variacionales de ángulos aleatorios: media del oráculo Z0 y del nivel 3",
        f"{num(var['Z0'].mean())} y {num(var['O3'].mean())}",
    )


def model_reduction_vs_oracle(m: dict) -> float:
    oracle_reduction = 100 * (1 - m["oracle_total"] / m["O3_total"])
    return 100 * m["vs_O3_total_pct"] / oracle_reduction


def section_models(rep: Report, oe5: dict, model_dir: Path, features_csv: Path) -> None:
    rep.section("Capítulo 4. Modelos de ordenación, semilla 42 (Tabla 4.3)")
    refs = oe5["refs_test"]
    rows = [
        [
            f"Nivel {k[1]} de Qiskit",
            integer(refs[k]),
            "--" if k == "O3" else signed_pct(100 * (refs[k] - refs["O3"]) / refs["O3"]),
        ]
        + ["--"] * 4
        for k in ("O1", "O2", "O3")
    ]
    for name, label in MODEL_NAMES.items():
        t = oe5["models"][name]["test"]
        rows.append(
            [
                label,
                integer(t["cx_total"]),
                signed_pct(-t["vs_O3_total_pct"]),
                wtl(t["wins_O3"], t["ties_O3"], t["losses_O3"]),
                pvalue(t["wilcoxon_O3_p"]),
                pct(100 * t["top1_acc"]),
                pct(t["regret_mean_pct"]),
            ]
        )
    t = oe5["models"]["completo"]["test"]
    rows.append(
        ["Oráculo completo", integer(t["oracle_total"]), signed_pct(-100 * (1 - t["oracle_total"] / t["O3_total"]))]
        + ["--"] * 4
    )
    rep.table(["Método", "CNOT", "Dif. nivel 3", "V / E / D", "p", "Exactitud", "Pérdida"], rows)

    rep.section("Capítulo 4. Una familia fuera, semilla 42")
    rep.item("Circuitos evaluados", oe5["models"]["completo"]["lofo"]["n"])
    for name, label in MODEL_NAMES.items():
        lo = oe5["models"][name]["lofo"]
        rep.item(
            label,
            f"{pct(lo['vs_O3_total_pct'])} menos que el nivel 3; V/E/D "
            f"{wtl(lo['wins_O3'], lo['ties_O3'], lo['losses_O3'])}; p = {pvalue(lo['wilcoxon_O3_p'])}",
        )

    rep.section("Capítulo 4. Comparación pareada entre modelos, semilla 42 (Tabla 4.4)")
    rows = []
    for a, b in PAIRS:
        row = [f"{MODEL_NAMES[a]} frente a {MODEL_NAMES[b]}"]
        for lofo in (False, True):
            m = choices(model_dir, a, lofo).merge(choices(model_dir, b, lofo), on="circuit")
            x, y = m["final_cx_x"], m["final_cx_y"]
            p = wilcoxon(x, y).pvalue if (x != y).any() else 1.0
            row += [
                wtl((x < y).sum(), (x == y).sum(), (x > y).sum()),
                pvalue(p),
                f"{integer(x.sum())} frente a {integer(y.sum())} ({signed_pct(100 * (x.sum() - y.sum()) / y.sum())})",
            ]
        rows.append(row)
    rep.table(
        [
            "Comparación",
            "V/E/D prueba",
            "p prueba",
            "Totales prueba",
            "V/E/D una familia fuera",
            "p una familia fuera",
            "Totales una familia fuera",
        ],
        rows,
    )
    q, o = oe5["models"]["qiskit"]["test"], oe5["models"]["original"]["test"]
    rep.item(
        "Mejora del modelo Qiskit sobre el original en el total de CNOT (prueba)",
        pct(100 * (1 - q["cx_total"] / o["cx_total"])),
    )

    rep.section("Capítulo 4. Elecciones ZX del modelo completo frente al modelo Qiskit + Elide, semilla 42")
    for lofo in (False, True):
        m = choices(model_dir, "completo", lofo).merge(choices(model_dir, "qiskit_e", lofo), on="circuit")
        zx = m[m["zx_x"].isin(ZX_CHOICES)]
        gain = zx["final_cx_y"] - zx["final_cx_x"]
        hits = counts(zx[gain > 0]["circuit"].map(family))
        rep.item(
            "Una familia fuera" if lofo else "Prueba",
            f"elige ZX en {len(zx)}; mejora {int((gain > 0).sum())}, iguala {int((gain == 0).sum())}, "
            f"empeora {int((gain < 0).sum())}; balance {integer(gain.sum())} CNOT; "
            f"ahorro {integer(gain[gain > 0].sum())}; pérdida {integer(-gain[gain < 0].sum())}; "
            f"familias de los aciertos: {hits}",
        )

    rep.section("Capítulo 4. Modelo completo frente a Qiskit + Elide por familia, una familia fuera (Tabla 4.5)")
    m = choices(model_dir, "completo", True).merge(
        choices(model_dir, "qiskit_e", True), on="circuit", suffixes=("_c", "_e")
    )
    m["family"] = m["circuit"].map(family)
    m["zx"] = m["zx_c"].isin(ZX_CHOICES)
    g = m.groupby("family").agg(
        n=("circuit", "size"), zx=("zx", "sum"), cnot_e=("final_cx_e", "sum"), cnot_c=("final_cx_c", "sum")
    )
    g["wins"] = m.assign(w=m["final_cx_c"] < m["final_cx_e"]).groupby("family")["w"].sum()
    g["losses"] = m.assign(w=m["final_cx_c"] > m["final_cx_e"]).groupby("family")["w"].sum()
    differing = g[(g["wins"] + g["losses"]) > 0]
    rep.table(
        ["Familia", "N", "ZX", "CNOT Q+E", "CNOT completo", "Dif.", "V / D"],
        [
            [
                f,
                int(r.n),
                int(r.zx),
                integer(r.cnot_e),
                integer(r.cnot_c),
                signed_pct(100 * (r.cnot_c - r.cnot_e) / r.cnot_e),
                f"{int(r.wins)} / {int(r.losses)}",
            ]
            for f, r in differing.iterrows()
        ],
    )
    rep.item("Familias con resultados distintos / iguales", f"{len(differing)} / {len(g) - len(differing)}")
    rep.item(
        "Familias en las que el completo reduce / aumenta el total",
        f"{int((differing.cnot_c < differing.cnot_e).sum())} / {int((differing.cnot_c > differing.cnot_e).sum())}",
    )
    pv = m[m["family"] == "portfoliovqe"].assign(diff=lambda d: d["final_cx_c"] - d["final_cx_e"])
    top2 = pv.sort_values("diff", ascending=False).head(2)
    rep.item(
        "portfoliovqe: dos circuitos con más CNOT de más y su suma",
        f"{', '.join(top2['circuit'])}: {integer(top2['diff'].sum())}",
    )
    worst = m.assign(diff=m["final_cx_c"] - m["final_cx_e"]).sort_values("diff", ascending=False).iloc[0]
    features = pd.read_csv(features_csv).set_index("circuit")
    rep.item(
        "Mayor pérdida: circuito, opción elegida por el completo y CNOT del circuito de entrada (Z0 y opción)",
        f"{worst.circuit}, {worst.zx_c}, {integer(features.at[worst.circuit, 'cx_in_Z0'])} y "
        f"{integer(features.at[worst.circuit, 'cx_in_' + worst.zx_c])}",
    )
    rep.item(
        "Mayor pérdida: CNOT finales del completo y del Qiskit + Elide, y diferencia",
        f"{integer(worst.final_cx_c)}, {integer(worst.final_cx_e)} y {integer(worst['diff'])}",
    )
    total_c, total_e = m["final_cx_c"].sum(), m["final_cx_e"].sum()
    rep.item(
        "Diferencia del total con y sin ese circuito",
        f"{signed_pct(100 * (total_c - total_e) / total_e)} y "
        f"{signed_pct(100 * ((total_c - worst.final_cx_c + worst.final_cx_e) - total_e) / total_e)}",
    )

    rep.section("Capítulo 4. Profundidad del circuito final, semilla 42")
    for lofo in (False, True):
        depths = {}
        for name in MODEL_NAMES:
            d = choices(model_dir, name, lofo)
            depths[name] = pd.Series(
                [final_depth(c, z, int(k)) for c, z, k in zip(d.circuit, d.zx, d.config)], index=d.circuit
            )
        circuits = depths["completo"].index
        o3 = pd.Series({c: load_run(c)["refs"]["O3"]["final_depth"] for c in circuits})
        for name, v in depths.items():
            v = v.loc[circuits]
            rep.item(
                f"{'Una familia fuera' if lofo else 'Prueba'}, {MODEL_NAMES[name]}",
                f"{integer(v.sum())} frente a {integer(o3.sum())} "
                f"({signed_pct(100 * (v.sum() - o3.sum()) / o3.sum())}); "
                f"V/E/D {wtl((v < o3).sum(), (v == o3).sum(), (v > o3).sum())}; p = {pvalue(wilcoxon(v, o3).pvalue)}",
            )

    rep.section("Capítulo 4. SHAP del modelo completo, semilla 42")
    shap = pd.read_csv(model_dir / "shap_completo.csv", index_col=0)["mean_abs_shap"].head(12)
    rep.table(["Variable", "Valor SHAP medio absoluto"], [[k, num(v, 3)] for k, v in shap.items()])

    rep.section("Capítulo 4. Valoración: parte de la reducción del oráculo que obtiene cada modelo")
    for name, label in MODEL_NAMES.items():
        mo = oe5["models"][name]
        rep.item(
            label,
            f"prueba {pct(model_reduction_vs_oracle(mo['test']))}; "
            f"una familia fuera {pct(model_reduction_vs_oracle(mo['lofo']))}",
        )


def section_seeds(rep: Report, seeds: dict[int, dict], dirs: dict[int, Path], analysis_dir: Path) -> None:
    rep.section("Capítulo 4. Cinco semillas (Tabla 4.6)")
    rows, latex = [], []
    for name, label in MODEL_NAMES.items():
        row, tex = [label], [label]
        for part in ("test", "lofo"):
            v = np.array([seeds[s]["models"][name][part]["vs_O3_total_pct"] for s in seeds])
            significant = sum(seeds[s]["models"][name][part]["wilcoxon_O3_p"] < 0.05 for s in seeds)
            row += [pct(v.mean()), f"{num(v.min())}–{num(v.max())}", f"{significant} de {len(seeds)}"]
            tex += [f"{num(v.mean())}\\,\\%", f"{num(v.min())}--{num(v.max())}", f"{significant} de {len(seeds)}"]
        rows.append(row)
        latex.append("      " + " & ".join(tex) + " \\\\")
    rep.table(
        [
            "Modelo",
            "Media prueba",
            "Rango prueba",
            "Signif. prueba",
            "Media una familia fuera",
            "Rango una familia fuera",
            "Signif. una familia fuera",
        ],
        rows,
    )
    (analysis_dir / "tabla_semillas.tex").write_text("\n".join(latex) + "\n")
    for part, label in (("test", "Prueba"), ("lofo", "Una familia fuera")):
        for key in ("completo_vs_qiskit_e", "completo_vs_qiskit", "qiskit_vs_original"):
            c = {s: seeds[s]["comparisons"][f"{part}:{key}"] for s in seeds}
            rep.item(
                f"{label}, {key}: diferencia del total y p por semilla",
                "; ".join(
                    f"{s}: {signed_pct(100 * (x['total_a'] - x['total_b']) / x['total_b'])}, "
                    f"V/D {x['wins']}/{x['losses']}, p = {pvalue(x['wilcoxon_p'])}"
                    for s, x in c.items()
                ),
            )
    worst = "grover-v-chain_indep_qiskit_9"
    picks = {s: choices(dirs[s], "completo", True).set_index("circuit").loc[worst] for s in seeds}
    rep.item(
        f"Una familia fuera, opción y CNOT finales del modelo completo en {worst} por semilla",
        "; ".join(f"{s}: {p.zx} ({integer(p.final_cx)})" for s, p in picks.items()),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--analisis", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--modelos", type=Path, default=MODELS_DIR)
    parser.add_argument("--comprobaciones", type=Path, default=CHECKS_DIR)
    parser.add_argument("--salida", type=Path, default=RESULTS_DIR / "cifras_memoria.md")
    args = parser.parse_args()

    an = args.analisis
    summary = read_json(an / "resumen.json")
    dataset = read_json(an / "conjunto.json")
    extra = read_json(an / "zx_init_final.json")
    totals = read_json(an / "totales.json")
    circ = pd.read_csv(an / "circuitos.csv")
    best = pd.read_csv(an / "mejor_por_circuito.csv", index_col=0)
    annex = pd.read_csv(an / "anexo_por_circuito.csv")
    dirs = {s: args.modelos / f"semilla_{s}" for s in MODEL_SEEDS if (args.modelos / f"semilla_{s}").exists()}
    seeds = {s: read_json(d / "resumen_oe5.json") for s, d in dirs.items()}
    oe5 = seeds[42]

    rep = Report()
    section_dataset(rep, read_circuit_list(CIRCUITS_FILE), read_circuit_list(EXCLUDED_FILE), circ, oe5)
    section_evaluated(rep, dataset, summary)
    section_verification(rep, summary, dataset, pd.read_csv(args.comprobaciones / "fidelidad.csv"))
    section_h1(rep, summary, dataset, pd.read_csv(an / "h1_por_familia.csv"))
    section_zx(
        rep,
        summary,
        best,
        pd.read_csv(an / "zx_por_familia.csv"),
        extra,
        totals,
        pd.read_csv(an / "caracteristicas_zx.csv").set_index("circuit"),
    )
    section_totals(rep, totals, annex)
    section_models(rep, oe5, dirs[42], an / "caracteristicas_zx.csv")
    section_seeds(rep, seeds, dirs, an)

    rep.section("Capítulo 4. Valoración: fallos de las opciones ZX")
    zx_failed = dataset["failed_by_option"].get("Z1", 0) + dataset["failed_by_option"].get("Z2", 0)
    rep.item(
        "Fallos de Z1 y Z2 sobre el total",
        f"{zx_failed} de {dataset['failed']} ({pct(100 * zx_failed / dataset['failed'])})",
    )
    rep.section("Capítulo 4. Comprobación de ElidePermutations por simulación")
    el = pd.read_csv(args.comprobaciones / "elide.csv")
    checked = el["max_abs_diff"].notna()
    rep.item(
        "Circuitos modificados / simulados (hasta 16 cúbits) / con la misma distribución",
        f"{len(el)} / {int(checked.sum())} / {int(el.loc[checked, 'same_distribution'].sum())}",
    )
    reproduction = args.comprobaciones / "reproduccion.csv"
    if reproduction.exists():
        r = pd.read_csv(reproduction)
        rep.section("Anexo B. Compilaciones repetidas en el primer equipo")
        rep.item(
            "Circuitos y compilaciones comparadas / con alguna diferencia",
            f"{r['circuit'].nunique()} circuitos; {int(r['compared'].sum())} / {int(r['different'].sum())}",
        )
        d = pd.read_csv(reproduction.with_name(reproduction.stem + "_diferencias.csv"))
        rows = d[~d["where"].str.startswith(("zx.", "refs."))]
        rep.item("Campos distintos en las compilaciones", counts(rows["field"]))
        depth = rows[rows["field"] == "final_depth"]
        if len(depth):
            gap = (depth["new"].astype(int) - depth["stored"].astype(int)).abs()
            rep.item(
                "Diferencia de profundidad final (capas)",
                f"{gap.min()} a {gap.max()}; "
                f"opciones {', '.join(sorted(depth['where'].str.split('/').str[0].unique()))}",
            )
        other = d[d["where"].str.startswith(("zx.", "refs."))]
        rep.item(
            "Diferencias en la etapa ZX y las referencias",
            "; ".join(
                f"{x['circuit']} {x['where']} {x['field']}: {x['stored']} (guardado) y {x['new']} (nuevo)"
                for _, x in other.iterrows()
            )
            or "ninguna",
        )
    args.salida.write_text(rep.text())
    print(f"Cifras escritas en {args.salida}")


if __name__ == "__main__":
    main()

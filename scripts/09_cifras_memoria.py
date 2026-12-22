"""Reúne todas las cifras que cita la memoria a partir de los resultados del análisis y de los modelos.

Lee las salidas de ``05_analizar.py``, ``06_entrenar_modelos.py`` (semillas
42, 1, 2, 3 y 4), ``07_comprobar_fidelidad.py``, ``08_comprobar_elide.py`` y,
si existe, ``11_comprobar_reproduccion.py``; calcula las comparaciones que no
están en esas salidas (comparaciones pareadas entre modelos, desglose por
familia, profundidad, variabilidad entre semillas...) y escribe:

* ``resultados/cifras_memoria.md``: cada cifra de la memoria, ordenada por
  capítulo y apartado, con el redondeo con el que aparece en el texto;
* ``resultados/analisis/tabla_*.tex``: filas de las Tablas 4.3 a 4.7 de la memoria (totales,
  modelos, comparaciones pareadas, desglose por familia y cinco semillas).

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
from zxsel.results import load_elide_run, load_run, option_rows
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
MODEL_SPACES = {
    "original": ("Z0",),
    "qiskit": ("Z0",),
    "qiskit_e": ("Z0", "E0"),
    "completo": ("Z0", "Z1", "Z2", "E0", "E1", "E2"),
}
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
    rep.section("Capítulo 4. Fiabilidad de la etapa ZX (Tabla 4.2)")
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
    rep.section("Capítulo 4. ElidePermutations y margen frente a Qiskit (Tabla 4.3)")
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
        o3 = key == "O3"
        diff = "--" if o3 else signed_pct(totals[f"{key}_vs_O3_pct"])
        median = "--" if o3 else signed_pct(-totals[f"{key}_median_reduction_O3_pct"])
        rest = integer(totals[f"{key}_sin_variacionales"])
        rest_diff = "--" if o3 else signed_pct(totals[f"{key}_sin_variacionales_vs_O3_pct"])
        w = wtl(*totals[f"{key}_WTL_O3"]) if f"{key}_WTL_O3" in totals else "--"
        rows.append([label, integer(totals[key]), diff, median, rest, rest_diff, w])
    rep.table(
        ["Método", "CNOT totales", "Dif. nivel 3", "Mediana por circuito", "Sin variacionales", "Dif.", "V / E / D"],
        rows,
    )
    rep.item("Circuitos sin las familias variacionales", totals["circuits_sin_variacionales"])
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
    rep.section("Capítulo 4. Modelos de ordenación y líneas base, semilla 42 (Tabla 4.4)")
    rep.item(
        "Circuitos de los modelos / de prueba / de entrenamiento", f"{oe5['circuits']} / {oe5['test']} / {oe5['train']}"
    )
    rep.item(
        "Circuitos duplicados retirados / de ellos del conjunto de prueba",
        f"{oe5['duplicates_removed']} / {oe5['duplicates_removed_from_test']}",
    )
    kept = len(read_circuit_list(CIRCUITS_FILE)) - oe5["duplicates_removed"]
    rep.item("Circuitos tras retirar los duplicados / fuera del conjunto de prueba", f"{kept} / {kept - oe5['test']}")
    refs = oe5["refs_test"]
    test_circuits = choices(model_dir, "completo", False)["circuit"]
    rest_circuits = [c for c in test_circuits if family(c) not in VARIATIONAL]
    refs_rest = {k: sum(load_run(c)["refs"][k]["final_cx"] for c in rest_circuits) for k in ("O1", "O2", "O3")}
    rows = [
        [
            f"Nivel {k[1]} de Qiskit",
            integer(refs[k]),
            "--" if k == "O3" else signed_pct(100 * (refs[k] - refs["O3"]) / refs["O3"]),
            "--",
            f"{integer(refs_rest[k])} frente a {integer(refs_rest['O3'])}"
            + ("" if k == "O3" else f" ({signed_pct(100 * (refs_rest[k] - refs_rest['O3']) / refs_rest['O3'])})"),
        ]
        + ["--"] * 5
        for k in ("O1", "O2", "O3")
    ]

    def row(label: str, t: dict) -> list:
        r = t["sin_variacionales"]
        return [
            label,
            integer(t["cx_total"]),
            signed_pct(-t["vs_O3_total_pct"]),
            signed_pct(-t["vs_O3_median_pct"]),
            f"{integer(r['cx_total'])} frente a {integer(r['O3_total'])} ({signed_pct(-r['vs_O3_total_pct'])})",
            wtl(t["wins_O3"], t["ties_O3"], t["losses_O3"]),
            pvalue(t["wilcoxon_O3_p"]) if "wilcoxon_O3_p" in t else "--",
            f"{wtl(r['wins_O3'], r['ties_O3'], r['losses_O3'])}; p = {pvalue(r.get('wilcoxon_O3_p', 1.0))}",
            pct(100 * t["top1_acc"]),
            pct(t["regret_mean_pct"]),
        ]

    for name, label in FIXED_NAMES.items():
        f = oe5["fixed"][name]
        rows.append(row(label, f["test"]))
        rep.item(
            f"{label}: opción elegida en entrenamiento y circuitos de prueba en los que no terminó",
            f"{f['option'][0]} con la configuración {f['option'][1]}; {f['test_fallbacks']}",
        )
        rep.item(
            f"{label}: opciones elegidas en la validación dejando una familia fuera",
            f"{counts(pd.Series([f'{z}/{c}' for z, c in f['lofo_options'].values()]))}; "
            f"circuitos en los que no terminó: {f['lofo_fallbacks']}",
        )
    for name, label in MODEL_NAMES.items():
        rows.append(row(label, oe5["models"][name]["test"]))
    t = oe5["models"]["completo"]["test"]
    r = t["sin_variacionales"]
    rows.append(
        [
            "Oráculo completo",
            integer(t["oracle_total"]),
            signed_pct(-100 * (1 - t["oracle_total"] / t["O3_total"])),
            "--",
            f"{integer(r['oracle_total'])} ({signed_pct(-100 * (1 - r['oracle_total'] / r['O3_total']))})",
        ]
        + ["--"] * 5
    )
    rep.table(
        [
            "Método",
            "CNOT",
            "Dif. nivel 3",
            "Mediana por circuito",
            "Sin variacionales",
            "V / E / D",
            "p",
            "Sin variacionales V/E/D y p",
            "Exactitud",
            "Pérdida",
        ],
        rows,
    )
    rep.item("Circuitos de prueba sin las familias variacionales", r["n"])
    rep.item(
        "Circuitos de la validación dejando una familia fuera sin las familias variacionales",
        oe5["models"]["completo"]["lofo"]["sin_variacionales"]["n"],
    )
    for name, label in MODEL_NAMES.items():
        d = choices(model_dir, name, False)
        space = MODEL_SPACES[name]
        oracle = pd.Series({c: min(x["final_cx"] for x in option_rows(c) if x["zx"] in space) for c in d.circuit})
        rel = (d.set_index("circuit")["final_cx"] - oracle) / oracle.where(oracle > 0)
        worst = rel.idxmax()
        rep.item(
            f"{label}: circuito con mayor pérdida relativa y pérdida media sin él",
            f"{worst} ({pct(100 * rel[worst], 0)}); {pct(100 * rel.drop(worst).mean())}",
        )

    rep.section("Capítulo 4. Regla de desempate, semilla 42 (conjunto de prueba)")
    for name, label in MODEL_NAMES.items():
        ties = oe5["models"][name].get("tie_test")
        if ties:
            rep.item(
                f"{label}: circuitos con empate en la puntuación máxima",
                f"{ties['tied_circuits']} de {ties['circuits']}",
            )
    ic = oe5["init_choice_ties_test"]
    rep.item(
        "Circuitos en los que varias configuraciones Z0 empatan en el mínimo de CNOT al final de init",
        f"{ic['tied_circuits']} de {ic['circuits']}; en {ic['tied_circuits_final_varies']} de ellos esas "
        "configuraciones dan circuitos finales distintos",
    )
    rep.item(
        "Total de CNOT finales al elegir entre esas configuraciones: menos pases (regla) / media / más pases",
        f"{integer(ic['total_rule'])} / {integer(ic['total_mean_of_tied'])} / {integer(ic['total_most_passes'])}",
    )
    rep.item(
        "Mejor y peor elección posible entre esas configuraciones (total)",
        f"{integer(ic['total_best_of_tied'])} y {integer(ic['total_worst_of_tied'])}",
    )
    rep.item("Nivel 3 en los mismos circuitos", integer(oe5["refs_test"]["O3"]))

    rep.section("Capítulo 4. Una familia fuera, semilla 42")
    rep.item("Circuitos evaluados", oe5["models"]["completo"]["lofo"]["n"])
    for kind, names in (("fixed", FIXED_NAMES), ("models", MODEL_NAMES)):
        for name, label in names.items():
            lo = oe5[kind][name]["lofo"]
            r = lo["sin_variacionales"]
            rep.item(
                label,
                f"{signed_pct(-lo['vs_O3_total_pct'])} frente al nivel 3 "
                f"(mediana {signed_pct(-lo['vs_O3_median_pct'])}); "
                f"V/E/D {wtl(lo['wins_O3'], lo['ties_O3'], lo['losses_O3'])}; "
                f"p = {pvalue(lo.get('wilcoxon_O3_p', 1.0))}; "
                f"sin variacionales {signed_pct(-r['vs_O3_total_pct'])}, "
                f"V/E/D {wtl(r['wins_O3'], r['ties_O3'], r['losses_O3'])}, "
                f"p = {pvalue(r.get('wilcoxon_O3_p', 1.0))}",
            )
    lo = oe5["models"]["completo"]["lofo"]
    rep.item(
        "Oráculo completo en la validación dejando una familia fuera",
        f"{signed_pct(-100 * (1 - lo['oracle_total'] / lo['O3_total']))}; sin variacionales "
        f"{signed_pct(-100 * (1 - lo['sin_variacionales']['oracle_total'] / lo['sin_variacionales']['O3_total']))}",
    )

    rep.section("Capítulo 4. Comparación pareada entre modelos, semilla 42 (Tabla 4.5)")
    rows = []
    for key, label in PAIR_LABELS.items():
        row = [label]
        for part in ("test", "lofo"):
            c = oe5["comparisons"][f"{part}:{key}"]
            r = c["sin_variacionales"]
            row += [
                wtl(c["wins"], c["ties"], c["losses"]),
                pvalue(c.get("wilcoxon_p", 1.0)),
                f"{integer(c['total_a'])} frente a {integer(c['total_b'])} "
                f"({signed_pct(100 * (c['total_a'] - c['total_b']) / c['total_b'])})",
                f"{signed_pct(100 * (r['total_a'] - r['total_b']) / r['total_b'])}, "
                f"{wtl(r['wins'], r['ties'], r['losses'])}, p = {pvalue(r.get('wilcoxon_p', 1.0))}",
            ]
        rows.append(row)
    rep.table(
        [
            "Comparación",
            "V/E/D prueba",
            "p prueba",
            "Totales prueba",
            "Sin variacionales prueba",
            "V/E/D una familia fuera",
            "p una familia fuera",
            "Totales una familia fuera",
            "Sin variacionales una familia fuera",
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

    rep.section("Capítulo 4. Modelo completo frente a Qiskit + Elide por familia, una familia fuera (Tabla 4.6)")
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


def section_seeds(rep: Report, seeds: dict[int, dict], dirs: dict[int, Path], features_csv: Path) -> None:
    rep.section("Capítulo 4. Cinco semillas (Tabla 4.7)")
    groups = [(n, t, "fixed") for n, t in FIXED_NAMES.items()] + [(n, t, "models") for n, t in MODEL_NAMES.items()]
    rows = []
    for name, label, kind in groups:
        row = [label]
        for part in ("test", "lofo"):
            v = np.array([seeds[s][kind][name][part]["vs_O3_total_pct"] for s in seeds])
            vr = np.array([seeds[s][kind][name][part]["sin_variacionales"]["vs_O3_total_pct"] for s in seeds])
            significant = sum(seeds[s][kind][name][part].get("wilcoxon_O3_p", 1.0) < 0.05 for s in seeds)
            row += [
                pct(v.mean()),
                f"{num(v.min())}–{num(v.max())}",
                f"{pct(vr.mean())} ({num(vr.min())}–{num(vr.max())})",
                f"{significant} de {len(seeds)}",
            ]
        rows.append(row)
    rep.table(
        [
            "Método",
            "Media prueba",
            "Rango prueba",
            "Sin variacionales prueba",
            "Signif. prueba",
            "Media una familia fuera",
            "Rango una familia fuera",
            "Sin variacionales una familia fuera",
            "Signif. una familia fuera",
        ],
        rows,
    )
    keys = [k.split(":", 1)[1] for k in seeds[42]["comparisons"] if k.startswith("test:")]
    for part, label in (("test", "Prueba"), ("lofo", "Una familia fuera")):
        for key in keys:
            c = {s: seeds[s]["comparisons"][f"{part}:{key}"] for s in seeds}
            for scope, get in (("todos", lambda x: x), ("sin variacionales", lambda x: x["sin_variacionales"])):
                rep.item(
                    f"{label}, {key}, {scope}: diferencia del total, V/E/D y p por semilla",
                    "; ".join(
                        f"{s}: {signed_pct(100 * (get(x)['total_a'] - get(x)['total_b']) / get(x)['total_b'])}, "
                        f"{wtl(get(x)['wins'], get(x)['ties'], get(x)['losses'])}, "
                        f"p = {pvalue(get(x).get('wilcoxon_p', 1.0))}"
                        for s, x in c.items()
                    ),
                )
    # Prueba: semilla con menor reducción del modelo completo y circuito que más pierde frente a Qiskit + Elide
    low = min(seeds, key=lambda s: seeds[s]["models"]["completo"]["test"]["vs_O3_total_pct"])
    t = choices(dirs[low], "completo", False).merge(choices(dirs[low], "qiskit_e", False), on="circuit")
    w = t.assign(diff=t["final_cx_x"] - t["final_cx_y"]).sort_values("diff", ascending=False).iloc[0]
    feats = pd.read_csv(features_csv).set_index("circuit")
    rep.item(
        f"Prueba, semilla {low}: circuito con mayor pérdida del modelo completo frente a Qiskit + Elide",
        f"{w.circuit}: completo {w.zx_x} config {w.config_x}, CNOT tras la extracción "
        f"{integer(feats.loc[w.circuit, 'cx_in_' + w.zx_x])} (original {integer(feats.loc[w.circuit, 'cx_in_Z0'])}), "
        f"CNOT finales {integer(w.final_cx_x)}; Qiskit + Elide {w.zx_y} config {w.config_y}, "
        f"CNOT finales {integer(w.final_cx_y)}; diferencia +{integer(w['diff'])}",
    )
    m = choices(dirs[42], "completo", True).merge(choices(dirs[42], "qiskit_e", True), on="circuit")
    worst = m.assign(diff=m["final_cx_x"] - m["final_cx_y"]).sort_values("diff", ascending=False).iloc[0].circuit
    picks = {s: choices(dirs[s], "completo", True).set_index("circuit").loc[worst] for s in seeds}
    rep.item(
        f"Una familia fuera, opción y CNOT finales del modelo completo en {worst} por semilla",
        "; ".join(f"{s}: {p.zx} ({integer(p.final_cx)})" for s, p in picks.items()),
    )


# ---------------------------------------------------------------------------
# Filas de las tablas de la memoria en LaTeX
# ---------------------------------------------------------------------------
def tex_int(value: float) -> str:
    return f"{int(round(value)):,}".replace(",", "\\,")


def tex_num(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def tex_pct(value: float, decimals: int = 1) -> str:
    return f"{tex_num(value, decimals)}\\,\\%"


def tex_signed(value: float, decimals: int = 1) -> str:
    text = tex_num(abs(value), decimals)
    if text.strip("0,") == "":
        return f"{text}\\,\\%"
    return ("+" if value > 0 else "$-$") + f"{text}\\,\\%"


def tex_p(p: float) -> str:
    return "$<$0,001" if p < 0.001 else tex_num(p, 3)


def tex_rows(rows: list[list[str]]) -> str:
    return "\n".join("      " + " & ".join(r) + " \\\\" for r in rows) + "\n"


FIXED_NAMES = {"fija": "Opción fija Z0", "fija_e": "Opción fija Z0 + E0"}
PAIR_LABELS = {
    "qiskit_vs_original": "Qiskit frente a original",
    "qiskit_e_vs_qiskit": "Qiskit + Elide frente a Qiskit",
    "completo_vs_original": "Completo frente a original",
    "completo_vs_qiskit": "Completo frente a Qiskit",
    "completo_vs_qiskit_e": "Completo frente a Qiskit + Elide",
    "original_vs_fija": "Original frente a opción fija Z0",
    "qiskit_vs_fija": "Qiskit frente a opción fija Z0",
    "qiskit_e_vs_fija_e": "Qiskit + Elide frente a opción fija Z0 + E0",
    "completo_vs_fija_e": "Completo frente a opción fija Z0 + E0",
}


def latex_tables(totals: dict, oe5: dict, seeds: dict[int, dict], model_dir: Path, out_dir: Path) -> None:
    """Escribe las filas de las Tablas 4.3 a 4.7 de la memoria."""
    # Tabla 4.3: totales de los 373 circuitos
    labels = (
        ("O1", "Nivel 1 de Qiskit"),
        ("O2", "Nivel 2 de Qiskit"),
        ("O3", "Nivel 3 de Qiskit"),
        ("noinit", "Sin optimización en \\textit{init}"),
        ("Z0", "Oráculo Z0 (62)"),
        ("ZX", "Oráculo Z0 + Z1 + Z2 (186)"),
        ("ZE", "Oráculo Z0 + E0 (124)"),
        ("ALL", "Oráculo completo (372)"),
    )
    rows = []
    for key, label in labels:
        o3 = key == "O3"
        rows.append(
            [
                label,
                tex_int(totals[key]),
                "--" if o3 else tex_signed(totals[f"{key}_vs_O3_pct"]),
                "--" if o3 else tex_signed(-totals[f"{key}_median_reduction_O3_pct"]),
                tex_int(totals[f"{key}_sin_variacionales"]),
                "--" if o3 else tex_signed(totals[f"{key}_sin_variacionales_vs_O3_pct"]),
                " / ".join(map(str, totals[f"{key}_WTL_O3"])) if f"{key}_WTL_O3" in totals else "--",
            ]
        )
    (out_dir / "tabla_totales.tex").write_text(tex_rows(rows))

    # Tabla 4.4: modelos y líneas base en el conjunto de prueba
    refs = oe5["refs_test"]
    test_circuits = choices(model_dir, "completo", False)["circuit"]
    rest_circuits = [c for c in test_circuits if family(c) not in VARIATIONAL]
    refs_rest = {k: sum(load_run(c)["refs"][k]["final_cx"] for c in rest_circuits) for k in ("O1", "O2", "O3")}

    def method_row(label: str, t: dict) -> list[str]:
        rest = t["sin_variacionales"]
        return [
            label,
            tex_int(t["cx_total"]),
            tex_signed(-t["vs_O3_total_pct"]),
            tex_signed(-t["vs_O3_median_pct"]),
            tex_signed(-rest["vs_O3_total_pct"]),
            f"{t['wins_O3']} / {t['ties_O3']} / {t['losses_O3']}",
            tex_p(t["wilcoxon_O3_p"]) if "wilcoxon_O3_p" in t else "--",
            tex_pct(100 * t["top1_acc"]),
            tex_pct(t["regret_mean_pct"]),
        ]

    test = oe5["models"]["completo"]["test"]
    rest_o3 = test["sin_variacionales"]["O3_total"]
    rows = []
    for k in ("O1", "O2", "O3"):
        rows.append(
            [
                f"Nivel {k[1]} de Qiskit",
                tex_int(refs[k]),
                "--" if k == "O3" else tex_signed(100 * (refs[k] - refs["O3"]) / refs["O3"]),
                "--",
                "--" if k == "O3" else tex_signed(100 * (refs_rest[k] - rest_o3) / rest_o3),
            ]
            + ["--"] * 4
        )
    for name, label in FIXED_NAMES.items():
        rows.append(method_row(label, oe5["fixed"][name]["test"]))
    for name, label in MODEL_NAMES.items():
        rows.append(method_row(label, oe5["models"][name]["test"]))
    rest_oracle = test["sin_variacionales"]["oracle_total"]
    rows.append(
        [
            "Oráculo completo",
            tex_int(test["oracle_total"]),
            tex_signed(-100 * (1 - test["oracle_total"] / test["O3_total"])),
            "--",
            tex_signed(-100 * (1 - rest_oracle / rest_o3)),
        ]
        + ["--"] * 4
    )
    (out_dir / "tabla_modelos.tex").write_text(tex_rows(rows))

    # Tabla 4.5: comparaciones pareadas
    rows = []
    for key, label in PAIR_LABELS.items():
        row = [label]
        for part in ("test", "lofo"):
            c = oe5["comparisons"][f"{part}:{key}"]
            row += [f"{c['wins']} / {c['ties']} / {c['losses']}", tex_p(c.get("wilcoxon_p", 1.0))]
        rows.append(row)
    (out_dir / "tabla_pares.tex").write_text(tex_rows(rows))

    # Tabla 4.6: modelo completo frente a Qiskit + Elide por familia (una familia fuera)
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
    rows = [
        [
            "\\texttt{" + f.replace("_", "\\_") + "}",
            str(int(r.n)),
            str(int(r.zx)),
            tex_int(r.cnot_e),
            tex_int(r.cnot_c),
            tex_signed(100 * (r.cnot_c - r.cnot_e) / r.cnot_e),
            f"{int(r.wins)} / {int(r.losses)}",
        ]
        for f, r in differing.iterrows()
    ]
    (out_dir / "tabla_lofofam.tex").write_text(tex_rows(rows))

    # Tabla 4.7: cinco semillas (diferencia frente al nivel 3: negativa si el método usa menos CNOT)
    def cell(x: np.ndarray) -> str:
        if round(x.min(), 1) == round(x.max(), 1):
            return tex_signed(x.mean())
        low, high = (tex_num(v).replace("-", "$-$") for v in (x.min(), x.max()))
        return f"{tex_signed(x.mean())} ({low} a {high})"

    groups = [(n, t, "fixed") for n, t in FIXED_NAMES.items()] + [(n, t, "models") for n, t in MODEL_NAMES.items()]
    for part, suffix in (("test", "prueba"), ("lofo", "lofo")):
        rows = []
        for name, label, kind in groups:
            res = [seeds[s][kind][name][part] for s in seeds]
            v = -np.array([r["vs_O3_total_pct"] for r in res])
            vr = -np.array([r["sin_variacionales"]["vs_O3_total_pct"] for r in res])
            significant = sum(r.get("wilcoxon_O3_p", 1.0) < 0.05 for r in res)
            significant_r = sum(r["sin_variacionales"].get("wilcoxon_O3_p", 1.0) < 0.05 for r in res)
            n = len(res)
            rows.append([label, cell(v), f"{significant} de {n}", cell(vr), f"{significant_r} de {n}"])
        (out_dir / f"tabla_semillas_{suffix}.tex").write_text(tex_rows(rows))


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
    section_seeds(rep, seeds, dirs, an / "caracteristicas_zx.csv")
    latex_tables(totals, oe5, seeds, dirs[42], an)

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
        rep.section("Anexo C. Compilaciones repetidas en el primer equipo")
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

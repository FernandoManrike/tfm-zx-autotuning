"""Analiza los resultados de las compilaciones (objetivos OE3 y OE4 de la memoria).

Lee los archivos JSON de ``resultados/compilaciones`` y
``resultados/compilaciones_elide`` y escribe en ``resultados/analisis``:

* ``resumen.json``: verificación de la etapa ZX, contraste de H1, aportación
  de las opciones ZX, reproducción del trabajo original y tiempos;
* ``conjunto.json``: compilaciones lanzadas, fallos y tiempos por opción;
* ``zx_init_final.json``: comparación entre la métrica al final de init y la
  del circuito final para las opciones ZX, y puertas no Clifford;
* ``totales.json``: total de CNOT del circuito final de las referencias y de
  los oráculos de cada espacio de opciones (Tabla 4.2);
* ``circuitos.csv``, ``h1_por_circuito.csv``, ``h1_por_familia.csv``,
  ``mejor_por_circuito.csv``, ``zx_por_familia.csv``, ``anexo_por_circuito.csv``:
  tablas intermedias por circuito y por familia;
* ``tabla_anexo.tex``: filas de la Tabla A.2 del anexo A.

Definiciones (apartado «Análisis de los resultados» de la memoria):

* una fila se usa si su compilación terminó y su opción está disponible
  (equivalencia demostrada por QCEC en Z1, Z2, E1 y E2);
* H1 se contrasta en los circuitos en los que terminaron las 62
  configuraciones Z0, con la correlación de Spearman entre el número de CNOT
  al final de init y en el circuito final, el cambio de la mejor configuración
  y el exceso de CNOT al elegir con la métrica de init;
* la ganancia ZX de un circuito es la reducción relativa entre el mejor
  resultado de Z0 y el mejor de Z0, Z1 y Z2;
* el oráculo de un espacio de opciones toma en cada circuito el menor número
  de CNOT final entre sus opciones disponibles.

Uso: python scripts/05_analizar.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

from zxsel.circuits import family, read_circuit_list
from zxsel.results import load_elide_run, load_run, option_rows
from zxsel.settings import ANALYSIS_DIR, CIRCUITS_FILE, PROVEN_EQUIVALENT, PUBLISHED_GATECOUNT_CSV, VARIATIONAL_FAMILIES

N_CONFIGS = 62


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
def load_tables(circuits: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tabla por circuito (referencias y etapa ZX) y tabla de filas Z0, Z1 y Z2."""
    circ, rows = [], []
    for name in sorted(circuits):
        run = load_run(name)
        c = {
            "circuit": name,
            "family": family(name),
            "n": run["num_qubits"],
            "baseline_cx": run["baseline_cx"],
            "total_sec": run["total_sec"],
        }
        for ref, value in run["refs"].items():
            c[f"{ref}_cx"] = value.get("final_cx")
            c[f"{ref}_depth"] = value.get("final_depth")
        c["noinit_init_cx"] = run["refs"].get("noinit", {}).get("init_cx")
        for option, info in run["zx"].items():
            c[f"{option}_status"] = info.get("status")
            c[f"{option}_eq"] = info.get("equivalence")
            c[f"{option}_zxsec"] = info.get("sec")
            c[f"{option}_vsec"] = info.get("verify_sec")
            c[f"{option}_zxcx"] = info.get("zx_cx")
        circ.append(c)
        rows += [dict(r, circuit=name, family=c["family"], n=c["n"]) for r in run["rows"]]
    return pd.DataFrame(circ), pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Conjunto evaluado, fallos y tiempos
# ---------------------------------------------------------------------------
def dataset_summary(C: pd.DataFrame, R_all: pd.DataFrame, circuits: list[str]) -> dict:
    failed = R_all[R_all["ok"] != True]  # noqa: E712
    refs_ok = all(load_run(c)["refs"][k].get("ok") for c in circuits for k in ("O1", "O2", "O3", "noinit"))
    elide_rows, elide_failed, elide_sec, elide_changed = 0, 0, 0.0, []
    for c in circuits:
        elide = load_elide_run(c)
        if elide["changed"]:
            elide_changed.append(c)
            elide_rows += len(elide["rows"])
            elide_failed += sum(1 for r in elide["rows"] if not r.get("ok"))
            elide_sec += elide["total_sec"]
    ok = R_all[R_all["ok"] == True].assign(sec=lambda d: d["init_sec"] + d["post_sec"])  # noqa: E712
    fam_failed = failed["family"].value_counts()
    return {
        "circuits": len(C),
        "families": int(C["family"].nunique()),
        "qubits_min": int(C["n"].min()),
        "qubits_max": int(C["n"].max()),
        "baseline_cx_max": int(C["baseline_cx"].max()),
        "zx_not_applicable": sorted(C.loc[(C["Z1_status"] != "ok") & (C["Z2_status"] != "ok"), "circuit"]),
        "compilations": int(len(R_all)),
        "failed": int(len(failed)),
        "failed_pct": float(100 * len(failed) / len(R_all)),
        "failed_by_error": failed["error"].astype(str).value_counts().to_dict(),
        "failed_by_option": failed["zx"].value_counts().to_dict(),
        "compilations_by_option": R_all["zx"].value_counts().to_dict(),
        "failed_by_family": fam_failed.to_dict(),
        "references_all_ok": bool(refs_ok),
        "elide_changed_circuits": len(elide_changed),
        "elide_changed_families": sorted({family(c) for c in elide_changed}),
        "elide_compilations": elide_rows,
        "elide_failed": elide_failed,
        "elide_failed_pct": float(100 * elide_failed / elide_rows),
        "elide_total_hours": elide_sec / 3600,
        "config_sec_median": ok.groupby("zx")["sec"].median().to_dict(),
        "config_sec_mean": ok.groupby("zx")["sec"].mean().to_dict(),
        "zx_sec_max": {z: float(C[f"{z}_zxsec"].max()) for z in ("Z1", "Z2")},
        "total_hours": float(C["total_sec"].sum() / 3600),
    }


def verification_details(C: pd.DataFrame) -> dict:
    """Tiempos de verificación: de las comprobaciones con equivalencia demostrada y de todas."""
    times = pd.concat([C["Z1_vsec"], C["Z2_vsec"]]).dropna()
    proven = pd.concat([C.loc[C[f"{z}_eq"].isin(PROVEN_EQUIVALENT), f"{z}_vsec"] for z in ("Z1", "Z2")])
    return {
        "checks": int(len(times)),
        "proven": int(len(proven)),
        "proven_under_0_1_s_pct": float(100 * (proven < 0.1).mean()),
        "proven_median_s": float(proven.median()),
        "over_60_s": int((times > 60).sum()),
        "max_s": float(times.max()),
    }


# ---------------------------------------------------------------------------
# H1
# ---------------------------------------------------------------------------
def h1_analysis(R: pd.DataFrame) -> pd.DataFrame:
    records = []
    for circuit, g in R[R["zx"] == "Z0"].groupby("circuit"):
        if len(g) < N_CONFIGS:
            continue
        init, final = g["init_cx"].to_numpy(), g["final_cx"].to_numpy()
        rec = {
            "circuit": circuit,
            "family": g["family"].iloc[0],
            "n": g["n"].iloc[0],
            "init_constant": bool(np.ptp(init) == 0),
            "final_constant": bool(np.ptp(final) == 0),
        }
        rec["rho"] = spearmanr(init, final).statistic if not (rec["init_constant"] or rec["final_constant"]) else np.nan
        best_init = g[g["init_cx"] == init.min()]
        rec["best_changes"] = bool(best_init["final_cx"].min() > final.min())
        # exceso: CNOT final medio de las mejores en init frente al mejor CNOT final
        rec["loss_init_choice"] = float(best_init["final_cx"].mean() / final.min() - 1) if final.min() > 0 else 0.0
        rec["final_spread"] = float(final.max() / final.min() - 1) if final.min() > 0 else 0.0
        records.append(rec)
    return pd.DataFrame(records)


def h1_summary(H1: pd.DataFrame) -> dict:
    valid = H1.dropna(subset=["rho"])
    return {
        "n": len(H1),
        "init_constant": int(H1["init_constant"].sum()),
        "final_constant": int(H1["final_constant"].sum()),
        "rho_n": len(valid),
        "rho_median": float(valid["rho"].median()) if len(valid) else None,
        "rho_mean": float(valid["rho"].mean()) if len(valid) else None,
        "rho_q1": float(valid["rho"].quantile(0.25)) if len(valid) else None,
        "rho_q3": float(valid["rho"].quantile(0.75)) if len(valid) else None,
        "rho_lt_05": int((valid["rho"] < 0.5).sum()),
        "best_changes": int(H1["best_changes"].sum()),
        "best_changes_nonconst_init": int(H1.loc[~H1["init_constant"], "best_changes"].sum()),
        "nonconst_init": int((~H1["init_constant"]).sum()),
        "loss_mean": float(H1["loss_init_choice"].mean()),
    }


def h1_details(H1: pd.DataFrame, variational: tuple[str, ...]) -> dict:
    valid = H1.dropna(subset=["rho"])
    var = valid[valid["family"].isin(variational)]
    rest = valid[~valid["family"].isin(variational)]
    init_const = H1[H1["init_constant"]]
    worst = H1.loc[H1["loss_init_choice"].idxmax()]
    return {
        "init_constant_final_varies": int((~init_const["final_constant"]).sum()),
        "variational_rho_n": int(len(var)),
        "variational_rho_min": float(var["rho"].min()),
        "rest_rho_n": int(len(rest)),
        "rest_rho_median": float(rest["rho"].median()),
        "best_changes_pct": float(100 * H1["best_changes"].mean()),
        "loss_zero": int((H1["loss_init_choice"] == 0).sum()),
        "loss_over_25pct": int((H1["loss_init_choice"] > 0.25).sum()),
        "loss_max_pct": float(100 * worst["loss_init_choice"]),
        "loss_max_circuit": worst["circuit"],
    }


# ---------------------------------------------------------------------------
# Aportación de las opciones ZX (H2)
# ---------------------------------------------------------------------------
def zx_contribution(R: pd.DataFrame, C: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    options = ("Z0", "Z1", "Z2")
    best = R.groupby(["circuit", "zx"])["final_cx"].min().unstack()
    best = best.join(
        C.set_index("circuit")[
            ["family", "n", "O1_cx", "O2_cx", "O3_cx", "noinit_cx", "Z1_usable", "Z2_usable", "Z1_proven", "Z2_proven"]
        ]
    )
    best["Z0_best"] = best["Z0"]
    best["all_best"] = best[[z for z in options if z in best]].min(axis=1)
    best["zx_gain"] = 1 - best["all_best"] / best["Z0_best"]
    best["zx_better"] = best["all_best"] < best["Z0_best"]
    best["which"] = best[[z for z in options if z in best]].idxmin(axis=1)
    for z in ("Z1", "Z2"):
        best[f"{z}_vs_Z0"] = np.sign(best["Z0"] - best[z])  # 1: la opción ZX mejora; -1: empeora
    best["Z0_vs_O3"] = 1 - best["Z0_best"] / best["O3_cx"]
    best["all_vs_O3"] = 1 - best["all_best"] / best["O3_cx"]
    summary = {
        "circuits": len(best),
        "zx_better": int(best["zx_better"].sum()),
        "zx_gain_mean": float(best["zx_gain"].mean()),
        "zx_gain_mean_when_better": float(best.loc[best["zx_better"], "zx_gain"].mean()),
        "zx_gain_max": float(best["zx_gain"].max()),
        "Z0_vs_O3_mean": float(best["Z0_vs_O3"].mean()),
        "all_vs_O3_mean": float(best["all_vs_O3"].mean()),
        "Z0_beats_O3": int((best["Z0_best"] < best["O3_cx"]).sum()),
        "Z0_ties_O3": int((best["Z0_best"] == best["O3_cx"]).sum()),
        "Z0_loses_O3": int((best["Z0_best"] > best["O3_cx"]).sum()),
        "all_beats_O3": int((best["all_best"] < best["O3_cx"]).sum()),
        "all_ties_O3": int((best["all_best"] == best["O3_cx"]).sum()),
    }
    for z in ("Z1", "Z2"):
        s = best[f"{z}_vs_Z0"].dropna()
        summary[f"{z}_better_than_Z0"] = int((s > 0).sum())
        summary[f"{z}_equal_Z0"] = int((s == 0).sum())
        summary[f"{z}_worse_than_Z0"] = int((s < 0).sum())
        summary[f"{z}_n"] = int(len(s))
    summary["wilcoxon_p"] = float(wilcoxon(best["Z0_best"], best["all_best"], zero_method="wilcox").pvalue)
    fam = (
        best.groupby("family")
        .agg(
            n=("Z0_best", "count"),
            zx_better=("zx_better", "sum"),
            zx_gain_mean=("zx_gain", "mean"),
            zx_gain_max=("zx_gain", "max"),
            Z0_mean=("Z0_best", "mean"),
            all_mean=("all_best", "mean"),
            O3_mean=("O3_cx", "mean"),
        )
        .reset_index()
    )
    return best, summary, fam


def zx_effect_pairs(R: pd.DataFrame) -> dict:
    """Efecto de cada opción ZX frente a Z0 con la misma configuración de Qiskit."""
    init = R.pivot_table(index=["circuit", "config"], columns="zx", values="init_cx")
    final = R.pivot_table(index=["circuit", "config"], columns="zx", values="final_cx")
    effect = {}
    for z in ("Z1", "Z2"):
        mi, mf = init[[z, "Z0"]].dropna(), final[[z, "Z0"]].dropna()
        effect[z] = {
            "pairs": len(mi),
            "init_better": float((mi[z] < mi["Z0"]).mean()),
            "init_worse": float((mi[z] > mi["Z0"]).mean()),
            "final_better": float((mf[z] < mf["Z0"]).mean()),
            "final_worse": float((mf[z] > mf["Z0"]).mean()),
        }
    return effect


def zx_init_versus_final(R: pd.DataFrame, C: pd.DataFrame) -> dict:
    """Mejor resultado de cada opción al final de init y en el circuito final, y puertas no Clifford."""
    best_init = R.groupby(["circuit", "zx"])["init_cx"].min().unstack()
    best_final = R.groupby(["circuit", "zx"])["final_cx"].min().unstack()
    out: dict = {}
    for z in ("Z1", "Z2"):
        out[z] = {
            "final_mejor": int((best_final[z] < best_final["Z0"]).sum()),
            "final_mejor_init_peor_o_igual": int(
                ((best_final[z] < best_final["Z0"]) & (best_init[z] >= best_init["Z0"])).sum()
            ),
            "init_mejor": int((best_init[z] < best_init["Z0"]).sum()),
            "init_mejor_final_no": int(((best_init[z] < best_init["Z0"]) & (best_final[z] >= best_final["Z0"])).sum()),
        }
    refs = C.set_index("circuit")[["noinit_cx", "O1_cx", "O2_cx", "O3_cx"]]
    d = refs.join(best_final["Z0"].rename("Z0best")).join(best_final.min(axis=1).rename("allbest"))
    out["Z0_vs_noinit_mejora_circ"] = int((d["Z0best"] < d["noinit_cx"]).sum())
    out["Z0_vs_noinit_media"] = float((1 - d["Z0best"] / d["noinit_cx"]).mean())
    for k in ("O1", "O2", "O3"):
        out[f"{k}_vs_noinit_media"] = float((1 - d[f"{k}_cx"] / d["noinit_cx"]).mean())
    out["all_vs_noinit_media"] = float((1 - d["allbest"] / d["noinit_cx"]).mean())
    non_clifford = R.groupby(["circuit", "zx"])["init_nonclifford"].min().unstack()
    for z in ("Z1", "Z2"):
        out[f"{z}_noclifford"] = {
            "menor": int((non_clifford[z] < non_clifford["Z0"]).sum()),
            "mayor": int((non_clifford[z] > non_clifford["Z0"]).sum()),
            "igual": int((non_clifford[z] == non_clifford["Z0"]).sum()),
        }
    return out


def reproduction_check(R: pd.DataFrame, C: pd.DataFrame) -> dict:
    """Compara Z0 al final de init con los valores publicados para el conjunto de prueba original."""
    published = pd.read_csv(PUBLISHED_GATECOUNT_CSV)
    published = published[published["circuit_id"].isin(set(C["circuit"]))]
    z0 = R[R["zx"] == "Z0"]
    rep = {"test_circuits": len(published), "oracle_match": 0, "ranker_cfg_match": 0, "baseline_match": 0}
    for p in published.itertuples():
        g = z0[z0["circuit"] == p.circuit_id]
        rep["oracle_match"] += int(g["init_cx"].min() == p.oracle_cx)
        cfg = g[g["config"] == p.ml_config_ranker]
        rep["ranker_cfg_match"] += int(len(cfg) == 1 and cfg["init_cx"].iloc[0] == p.ml_cx_ranker)
        rep["baseline_match"] += int(
            C.loc[C["circuit"] == p.circuit_id, "baseline_cx"].iloc[0] == p.baseline_2q_gate_count
        )
    return rep


# ---------------------------------------------------------------------------
# Espacio completo (372 opciones): oráculos y tabla del anexo A
# ---------------------------------------------------------------------------
def oracle_table(circuits: list[str], H1: pd.DataFrame) -> pd.DataFrame:
    spaces = {"Z0": {"Z0"}, "ZE": {"Z0", "E0"}, "ZX": {"Z0", "Z1", "Z2"}, "ALL": {"Z0", "Z1", "Z2", "E0", "E1", "E2"}}
    records = []
    for c in circuits:
        run = load_run(c)
        rows = option_rows(c)
        rec = {"circuit": c, "family": family(c), "n": run["num_qubits"], "O3": run["refs"]["O3"]["final_cx"]}
        for name, space in spaces.items():
            rec[name] = min(r["final_cx"] for r in rows if r["zx"] in space)
        records.append(rec)
    D = pd.DataFrame(records)
    D["zxwin"] = D["ALL"] < D["ZE"]
    D["gain"] = (D["ZE"] - D["ALL"]) / D["ZE"]
    return D.join(H1.set_index("circuit"), on="circuit", rsuffix="_h")


def totals(D: pd.DataFrame, C: pd.DataFrame) -> dict:
    out = {k: int(C[f"{k}_cx"].sum()) for k in ("noinit", "O1", "O2")}
    out.update({k: int(D[k].sum()) for k in ("O3", "Z0", "ZE", "ZX", "ALL")})
    for k in ("Z0", "ZE", "ZX", "ALL", "noinit", "O1", "O2"):
        out[f"{k}_vs_O3_pct"] = round(100 * (out[k] - out["O3"]) / out["O3"], 2)
    for k in ("Z0", "ZE", "ZX", "ALL"):
        out[f"{k}_WTL_O3"] = [int((D[k] < D["O3"]).sum()), int((D[k] == D["O3"]).sum()), int((D[k] > D["O3"]).sum())]
    out["ALL_better_than_ZE"] = int(D["zxwin"].sum())
    out["ALL_gain_over_ZE_pct"] = round(100 * (1 - out["ALL"] / out["ZE"]), 2)
    out["losses_Z0_families"] = D.loc[D["Z0"] > D["O3"], "family"].value_counts().to_dict()
    out["losses_ZE_families"] = D.loc[D["ZE"] > D["O3"], "family"].value_counts().to_dict()
    # Mediana por circuito de la reducción frente al nivel 3 y totales sin las familias
    # variacionales de ángulos aleatorios.
    per_circuit = D.set_index("circuit")[["family", "O3", "Z0", "ZE", "ZX", "ALL"]].join(
        C.set_index("circuit")[["noinit_cx", "O1_cx", "O2_cx"]].rename(columns=lambda k: k[:-3])
    )
    rest = per_circuit[~per_circuit["family"].isin(VARIATIONAL_FAMILIES)]
    out["circuits_sin_variacionales"] = int(len(rest))
    for k in ("noinit", "O1", "O2", "O3", "Z0", "ZE", "ZX", "ALL"):
        valid = per_circuit["O3"] > 0
        reduction = 1 - per_circuit.loc[valid, k] / per_circuit.loc[valid, "O3"]
        out[f"{k}_median_reduction_O3_pct"] = round(100 * float(reduction.median()), 2)
        out[f"{k}_sin_variacionales"] = int(rest[k].sum())
        out[f"{k}_sin_variacionales_vs_O3_pct"] = round(100 * (rest[k].sum() - rest["O3"].sum()) / rest["O3"].sum(), 2)
    return out


def latex_number(value: float, decimals: int = 1) -> str:
    """Número con coma decimal y separador de miles \\, (formato de la memoria)."""
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", "\\,")


def annex_table(D: pd.DataFrame) -> str:
    lines = []
    for fam, g in D.groupby("family"):
        excess = g["loss_init_choice"].dropna()
        name = fam.replace("_", "\\_")
        qubits = f"{g.n.min()}--{g.n.max()}" if g.n.min() != g.n.max() else f"{g.n.min()}"
        lines.append(
            f"      \\texttt{{{name}}} & {len(g)} & {qubits} & "
            f"{latex_number(g.O3.mean())} & {latex_number(g.Z0.mean())} & {latex_number(g.ZE.mean())} & "
            f"{latex_number(g.ALL.mean())} & {int(g.zxwin.sum())} & {latex_number(100 * g.gain.mean())} & "
            f"{latex_number(100 * excess.mean()) if len(excess) else '--'} \\\\"
        )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=float) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--circuitos", type=Path, default=CIRCUITS_FILE)
    parser.add_argument("--salida", type=Path, default=ANALYSIS_DIR)
    args = parser.parse_args()
    out_dir = args.salida
    out_dir.mkdir(parents=True, exist_ok=True)
    circuits = read_circuit_list(args.circuitos)

    C, R_all = load_tables(circuits)
    summary: dict = {"n_circuits": len(C), "n_families": int(C["family"].nunique()), "rows_total": len(R_all)}
    failed = R_all[R_all["ok"] != True]  # noqa: E712
    summary["rows_failed"] = int(len(failed))
    summary["rows_failed_by_error"] = failed["error"].astype(str).str.slice(0, 40).value_counts().to_dict()
    R = R_all[R_all["ok"] == True].copy()  # noqa: E712

    # Verificación de la etapa ZX
    summary["verification"] = {
        z: {
            "ok_zx": int((C[f"{z}_status"] == "ok").sum()),
            "status": C[f"{z}_status"].fillna("na").value_counts().to_dict(),
            "equivalence": C[f"{z}_eq"].fillna("na").value_counts().to_dict(),
        }
        for z in ("Z1", "Z2")
    }
    for z in ("Z1", "Z2"):
        C[f"{z}_usable"] = (C[f"{z}_status"] == "ok") & C[f"{z}_eq"].isin(PROVEN_EQUIVALENT)
        C[f"{z}_proven"] = C[f"{z}_eq"].isin(PROVEN_EQUIVALENT)
    usable = {(row.circuit, z) for row in C.itertuples() for z in ("Z1", "Z2") if getattr(row, f"{z}_usable")}
    R = R[(R["zx"] == "Z0") | R.apply(lambda x: (x["circuit"], x["zx"]) in usable, axis=1)]
    R = R.merge(C[["circuit", "baseline_cx", "noinit_cx"]], on="circuit")
    R["ratio_init"] = R["baseline_cx"] / R["init_cx"].replace(0, np.nan)
    R["ratio_final"] = R["noinit_cx"] / R["final_cx"].replace(0, np.nan)

    # H1
    H1 = h1_analysis(R)
    H1.to_csv(out_dir / "h1_por_circuito.csv", index=False)
    summary["h1"] = h1_summary(H1)
    H1.groupby("family").agg(
        n=("circuit", "count"),
        rho_median=("rho", "median"),
        best_changes=("best_changes", "sum"),
        init_constant=("init_constant", "sum"),
        loss_mean=("loss_init_choice", "mean"),
    ).reset_index().to_csv(out_dir / "h1_por_familia.csv", index=False)

    # Aportación ZX
    best, summary["zx"], fam = zx_contribution(R, C)
    best.to_csv(out_dir / "mejor_por_circuito.csv")
    fam.to_csv(out_dir / "zx_por_familia.csv", index=False)
    summary["zx_effect_pairs"] = zx_effect_pairs(R)
    summary["reproduccion"] = reproduction_check(R, C)
    summary["time"] = {
        "total_sec_sum": float(C["total_sec"].sum()),
        "total_sec_median": float(C["total_sec"].median()),
        "init_sec_median": float(R["init_sec"].median()),
        "post_sec_median": float(R["post_sec"].median()),
        "Z1_sec_median": float(C["Z1_zxsec"].median()),
        "Z2_sec_median": float(C["Z2_zxsec"].median()),
        "verify_sec_median": float(pd.concat([C["Z1_vsec"], C["Z2_vsec"]]).median()),
    }
    C.to_csv(out_dir / "circuitos.csv", index=False)
    write_json(out_dir / "resumen.json", summary)

    # Conjunto evaluado, fallos, tiempos y detalles de H1 y de la verificación
    dataset = dataset_summary(C, R_all, circuits)
    dataset["verification"] = verification_details(C)
    dataset["h1"] = h1_details(H1, ("realamprandom", "su2random", "twolocalrandom"))
    write_json(out_dir / "conjunto.json", dataset)
    write_json(out_dir / "zx_init_final.json", zx_init_versus_final(R, C))

    # Oráculos del espacio completo y tabla del anexo A
    D = oracle_table(circuits, H1)
    D.to_csv(out_dir / "anexo_por_circuito.csv", index=False)
    write_json(out_dir / "totales.json", totals(D, C))
    (out_dir / "tabla_anexo.tex").write_text(annex_table(D))
    print(f"Resultados escritos en {out_dir}")


if __name__ == "__main__":
    main()

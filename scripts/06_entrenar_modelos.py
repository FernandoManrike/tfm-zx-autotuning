"""Entrena y evalúa los modelos de ordenación de opciones (objetivo OE5 de la memoria).

Sigue el diseño de Malkowski et al. (2026, ``src/ml/ml_pipeline.py``): un
``XGBRanker`` con objetivo ``rank:ndcg``, niveles de relevancia obtenidos de
rangos densos, ajuste de hiperparámetros con Optuna (TPE, 30 pruebas) sobre
``GroupKFold`` de 5 particiones por circuito y desempate de la predicción por
número de pases, identificador de configuración y orden de la opción.

Modelos (espacio de opciones y etiqueta de entrenamiento):

* ``original``: Z0 (62 configuraciones), etiqueta = CNOT al final de init;
* ``qiskit``: Z0, etiqueta = CNOT del circuito final;
* ``qiskit_e``: Z0 y E0, etiqueta = CNOT del circuito final;
* ``completo``: Z0, Z1, Z2, E0, E1 y E2, etiqueta = CNOT del circuito final.

De cada uno de los 23 pares de circuitos idénticos de ``datos/duplicados.csv``
se retira un miembro antes de entrenar y evaluar. Como líneas base se usan
dos opciones fijas, la de menor total de CNOT finales en los circuitos de
entrenamiento entre las 62 configuraciones Z0 (``fija``) y entre Z0 y E0
(``fija_e``).

Todos se evalúan por el número de CNOT del circuito final de la opción
elegida, en el conjunto de prueba de Malkowski et al. (2026) y con validación
dejando una familia fuera (en la que la opción fija se elige con las demás
familias), en todos los circuitos y sin las familias variacionales de ángulos
aleatorios, con pruebas de Wilcoxon frente al nivel 3 y entre métodos. Se
analizan también los empates de la predicción y de la etiqueta del modelo
original. Para el modelo completo se calculan además los valores SHAP sobre
el conjunto de prueba.

Salida en ``resultados/modelos/semilla_<s>/``: ``resumen_oe5.json``,
``eleccion_<método>.csv`` (prueba), ``eleccion_lofo_<método>.csv`` (una
familia fuera), para los cuatro modelos y las dos opciones fijas,
``modelo_<modelo>.json`` (XGBoost), ``shap_completo.csv`` y
``shap_zx_por_familia.csv``. Con ``--reanudar`` se continúa desde los puntos
de control ``parcial_*.json`` de una ejecución interrumpida.

Uso: python scripts/06_entrenar_modelos.py --seed 42
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import optuna
import pandas as pd
import xgboost as xgb
from scipy.stats import rankdata, wilcoxon
from sklearn.model_selection import GroupKFold

from zxsel import malkowski
from zxsel.circuits import family, read_circuit_list
from zxsel.results import load_run, option_rows
from zxsel.settings import (
    CIRCUITS_FILE,
    CONFIG_CSV,
    CV_FOLDS,
    DUPLICATES_FILE,
    EXPLANATORY_CSV,
    MODELS_DIR,
    OPTION_ORDER,
    OPTUNA_TRIALS,
    TEST_CIRCUITS_CSV,
    VARIATIONAL_FAMILIES,
    ZX_FEATURES_CSV,
)

optuna.logging.set_verbosity(optuna.logging.WARNING)

MODELS = {
    "original": (["Z0"], "init_cx"),
    "qiskit": (["Z0"], "final_cx"),
    "qiskit_e": (["Z0", "E0"], "final_cx"),
    "completo": (["Z0", "Z1", "Z2", "E0", "E1", "E2"], "final_cx"),
}
# Líneas base de opción fija y espacio en el que se elige la opción
FIXED_BASELINES = {"fija": ["Z0"], "fija_e": ["Z0", "E0"]}
COMPARISONS = (
    ("qiskit", "original"),
    ("qiskit_e", "qiskit"),
    ("completo", "original"),
    ("completo", "qiskit"),
    ("completo", "qiskit_e"),
    ("original", "fija"),
    ("qiskit", "fija"),
    ("qiskit_e", "fija_e"),
    ("completo", "fija_e"),
)
XGB_BASE = {
    "objective": "rank:ndcg",
    "eval_metric": "ndcg",
    "tree_method": "hist",
    "n_estimators": 1500,
    "early_stopping_rounds": 50,
    "verbosity": 0,
    "n_jobs": 2,
}


# ---------------------------------------------------------------------------
# Conjunto de datos
# ---------------------------------------------------------------------------
def build_dataset(circuits: list[str], zx_features: pd.DataFrame):
    """Una fila por opción disponible de cada circuito, con sus variables de entrada.

    Devuelve ``(R, C, features)``: las filas, la tabla por circuito
    (referencias y circuitos triviales) y la lista de variables de entrada.
    """
    configurations = malkowski.load_configurations(CONFIG_CSV)
    pass_names = sorted({p for c in configurations for p in c.active_qiskit_passes})
    config_table = pd.DataFrame(
        [
            {**{p: int(bool(c.active_qiskit_passes.get(p))) for p in pass_names}, "config": c.config_id}
            for c in configurations
        ]
    )
    config_table["num_passes"] = config_table[pass_names].sum(axis=1)

    explanatory = pd.read_csv(EXPLANATORY_CSV)
    columns = list(explanatory.columns)
    circuit_features = columns[2 : columns.index("Collect1qRuns")]  # 62 variables del circuito
    explanatory = explanatory.drop_duplicates("circuit_id").set_index("circuit_id")[circuit_features]

    rows, circ = [], []
    for c in circuits:
        run = load_run(c)
        rec = {"circuit": c, "family": family(c), "n": run["num_qubits"]}
        for k in ("O1", "O2", "O3", "noinit"):
            rec[f"{k}_cx"] = run["refs"].get(k, {}).get("final_cx")
        circ.append(rec)
        for r in option_rows(c):
            rows.append(
                {
                    "circuit": c,
                    "zx": r["zx"],
                    "config": r["config"],
                    "init_cx": r["init_cx"],
                    "final_cx": r["final_cx"],
                    "final_depth": r["final_depth"],
                }
            )
    C = pd.DataFrame(circ).set_index("circuit")
    R = pd.DataFrame(rows).merge(config_table, on="config")
    R["opt_z1"] = R["zx"].str[1].eq("1").astype(int)
    R["opt_z2"] = R["zx"].str[1].eq("2").astype(int)
    R["opt_elide"] = R["zx"].str[0].eq("E").astype(int)
    R["num_passes_total"] = R["num_passes"] + R["opt_z1"] + R["opt_z2"] + R["opt_elide"]
    R["opt_order"] = R["zx"].map(OPTION_ORDER)
    zf = zx_features.set_index("circuit")
    R["cx_in"] = [zf.at[c, f"cx_in_{z}"] for c, z in zip(R["circuit"], R["zx"])]
    diagram = [k for k in zf.columns if k.startswith("zx_") and k != "zx_error"]
    R = R.join(explanatory, on="circuit").join(zf[diagram], on="circuit")
    features = circuit_features + diagram + pass_names + ["opt_z1", "opt_z2", "opt_elide", "cx_in"]
    # Circuitos sin CNOT en la referencia: todas sus opciones empatan y se excluyen.
    C["trivial"] = C["noinit_cx"].fillna(0) == 0
    R = (
        R[~R["circuit"].isin(C.index[C["trivial"]])]
        .sort_values(["circuit", "opt_order", "config"])
        .reset_index(drop=True)
    )
    return R, C, features


def model_features(name: str, features: list[str]) -> list[str]:
    """Los modelos sin opciones ZX no usan las variables ZX; original y qiskit tampoco la de Elide."""
    if name in ("original", "qiskit", "qiskit_e"):
        features = [f for f in features if not (f.startswith("zx_") or f in ("opt_z1", "opt_z2"))]
    if name in ("original", "qiskit"):
        features = [f for f in features if f != "opt_elide"]
    return features


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------
def relevance(label: np.ndarray, groups: np.ndarray, levels: int) -> np.ndarray:
    """Nivel de relevancia de cada opción dentro de su circuito.

    Las opciones se ordenan por la etiqueta (menos CNOT = más relevante) con
    rangos densos; el rango ``r`` (0 la peor, ``r_max`` la mejor) se convierte
    en ``floor(r / r_max * (levels - 1))``. Si todas empatan reciben el nivel máximo.
    """
    rel = np.zeros(len(label), dtype=int)
    for g in pd.unique(groups):
        mask = groups == g
        values = -label[mask].astype(float)
        if len(np.unique(values)) == 1:
            rel[mask] = levels - 1
            continue
        ranks = rankdata(values, method="dense") - 1
        rel[mask] = np.floor(ranks / ranks.max() * (levels - 1)).astype(int)
    return rel


def fit(params: dict, X, rel, groups, eval_set=None) -> xgb.XGBRanker:
    order = np.argsort(groups, kind="stable")
    _, sizes = np.unique(groups[order], return_counts=True)
    model = xgb.XGBRanker(**params)
    if eval_set is None:
        model.fit(X[order], rel[order], group=sizes)
    else:
        Xv, rv, gv = eval_set
        order_v = np.argsort(gv, kind="stable")
        _, sizes_v = np.unique(gv[order_v], return_counts=True)
        model.fit(
            X[order],
            rel[order],
            group=sizes,
            eval_set=[(Xv[order_v], rv[order_v])],
            eval_group=[sizes_v],
            verbose=False,
        )
    return model


def pick(df: pd.DataFrame, score: np.ndarray) -> pd.DataFrame:
    """Opción elegida en cada circuito: mayor puntuación; desempate por menos pases, configuración y opción."""
    d = df.assign(score=score).sort_values(
        ["circuit", "score", "num_passes_total", "config", "opt_order"], ascending=[True, False, True, True, True]
    )
    return d.groupby("circuit", sort=False).head(1).set_index("circuit")


def tune(D: pd.DataFrame, features: list[str], label: str, trials: int, seed: int) -> dict:
    """Ajusta hiperparámetros y número de niveles minimizando el rango medio de la opción elegida."""
    X = D[features].to_numpy(float)
    y = D[label].to_numpy(float)
    g = D["circuit"].to_numpy()
    folds = list(GroupKFold(n_splits=CV_FOLDS).split(X, y, g))

    def objective(trial: optuna.Trial) -> float:
        params = {
            **XGB_BASE,
            "random_state": seed,
            "max_depth": trial.suggest_int("max_depth", 3, 10),
            "learning_rate": trial.suggest_float("learning_rate", 1e-3, 0.3, log=True),
            "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
            "min_child_weight": trial.suggest_float("min_child_weight", 1e-2, 10.0, log=True),
            "reg_alpha": trial.suggest_float("reg_alpha", 1e-8, 1.0, log=True),
            "reg_lambda": trial.suggest_float("reg_lambda", 1e-8, 1.0, log=True),
        }
        levels = trial.suggest_int("n_rel_levels", 3, 20)
        rel = relevance(y, g, levels)
        mean_ranks, iterations = [], []
        for train_idx, valid_idx in folds:
            model = fit(
                params,
                X[train_idx],
                rel[train_idx],
                g[train_idx],
                eval_set=(X[valid_idx], rel[valid_idx], g[valid_idx]),
            )
            iterations.append(model.best_iteration + 1)
            chosen = pick(D.iloc[valid_idx], model.predict(X[valid_idx]))
            dv = D.iloc[valid_idx]
            ranks = []  # rango denso real de la opción elegida (0 = una de las mejores)
            for c, row in chosen.iterrows():
                values = np.sort(np.unique(dv.loc[dv["circuit"] == c, label]))
                ranks.append(int(np.searchsorted(values, row[label])))
            mean_ranks.append(np.mean(ranks))
        trial.set_user_attr("n_estimators", int(round(np.mean(iterations))))
        return float(np.mean(mean_ranks))

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(objective, n_trials=trials, show_progress_bar=False)
    best = dict(study.best_params)
    levels = best.pop("n_rel_levels")
    params = {**XGB_BASE, **best, "random_state": seed, "n_estimators": study.best_trial.user_attrs["n_estimators"]}
    params.pop("early_stopping_rounds")
    return {"params": params, "levels": levels, "cv_rd": study.best_value}


# ---------------------------------------------------------------------------
# Evaluación
# ---------------------------------------------------------------------------
def evaluate(P: pd.DataFrame, C: pd.DataFrame, R: pd.DataFrame, space: list[str], subsets: bool = True) -> dict:
    """Compara las opciones elegidas (``P``) con el nivel 3 y con el oráculo del espacio del modelo.

    Con ``subsets`` añade, en ``sin_variacionales``, las mismas medidas sin los circuitos de las
    familias variacionales de ángulos aleatorios (realamprandom, su2random y twolocalrandom).
    """
    idx = P.index
    oracle = R[R["zx"].isin(space)].groupby("circuit")["final_cx"].min().reindex(idx)
    o3 = C.loc[idx, "O3_cx"]
    cx = P["final_cx"]
    reduction = (1 - cx / o3).where(o3 > 0)
    out = {
        "n": int(len(idx)),
        "cx_total": int(cx.sum()),
        "O3_total": int(o3.sum()),
        "oracle_total": int(oracle.sum()),
        "vs_O3_total_pct": float(100 * (1 - cx.sum() / o3.sum())),
        "vs_O3_mean_pct": float(100 * reduction.mean()),
        "vs_O3_median_pct": float(100 * reduction.median()),
        "wins_O3": int((cx < o3).sum()),
        "ties_O3": int((cx == o3).sum()),
        "losses_O3": int((cx > o3).sum()),
        "top1_acc": float((cx == oracle).mean()),
        "regret_mean_cx": float((cx - oracle).mean()),
        "regret_mean_pct": float(100 * ((cx - oracle) / oracle.where(oracle > 0)).mean()),
    }
    if (cx != o3).any():
        out["wilcoxon_O3_p"] = float(wilcoxon(cx, o3).pvalue)
    if subsets:
        rest = [c for c in idx if family(c) not in VARIATIONAL_FAMILIES]
        out["sin_variacionales"] = evaluate(P.loc[rest], C, R, space, subsets=False)
    return out


def paired(a: pd.Series, b: pd.Series, subsets: bool = True) -> dict:
    """Comparación circuito a circuito de dos modelos (victorias, empates y derrotas de ``a``)."""
    b = b.reindex(a.index)
    out = {
        "wins": int((a < b).sum()),
        "ties": int((a == b).sum()),
        "losses": int((a > b).sum()),
        "total_a": int(a.sum()),
        "total_b": int(b.sum()),
    }
    if (a != b).any():
        out["wilcoxon_p"] = float(wilcoxon(a, b).pvalue)
    if subsets:
        rest = [c for c in a.index if family(c) not in VARIATIONAL_FAMILIES]
        out["sin_variacionales"] = paired(a.loc[rest], b, subsets=False)
    return out


def fixed_option_ranking(D: pd.DataFrame, circuits: list[str]) -> list[tuple[str, int]]:
    """Opciones ordenadas por el total de CNOT finales en ``circuits``.

    Solo se ordenan las opciones que terminaron en todos esos circuitos; la primera es la
    opción fija que elige la línea base.
    """
    d = D[D["circuit"].isin(circuits)]
    totals = d.groupby(["zx", "config"])["final_cx"].agg(["sum", "count"])
    complete = totals[totals["count"] == len(set(circuits))]
    ranked = complete.reset_index().sort_values(["sum", "zx", "config"], key=None)
    return list(zip(ranked["zx"], ranked["config"]))


def fixed_option_picks(D: pd.DataFrame, ranking: list[tuple[str, int]], circuits) -> tuple[pd.DataFrame, int]:
    """Aplica una opción fija a ``circuits``.

    Si la opción no terminó en un circuito, se usa la siguiente de la ordenación. Devuelve las
    filas elegidas y el número de circuitos en los que hizo falta.
    """
    rows, fallbacks = [], 0
    by_circuit = {c: g.set_index(["zx", "config"]) for c, g in D[D["circuit"].isin(circuits)].groupby("circuit")}
    for c in sorted(by_circuit):
        g = by_circuit[c]
        for k, option in enumerate(ranking):
            if option in g.index:
                rows.append(g.loc[option].to_frame().T.assign(circuit=c, zx=option[0], config=option[1]))
                fallbacks += int(k > 0)
                break
    P = pd.concat(rows).set_index("circuit")
    P["final_cx"] = P["final_cx"].astype(int)
    P["init_cx"] = P["init_cx"].astype(int)
    return P, fallbacks


def tie_effect(D: pd.DataFrame, score: np.ndarray) -> dict:
    """Efecto de la regla de desempate: circuitos con empate en la puntuación máxima y alternativas.

    Compara el total de CNOT finales de la regla usada (menos pases) con el de la regla contraria
    (más pases) y con el valor medio de las opciones empatadas (elección al azar entre ellas).
    """
    d = D.assign(score=score)
    top = d[d["score"] == d.groupby("circuit")["score"].transform("max")]
    sizes = top.groupby("circuit").size()
    tied = sizes[sizes > 1].index
    rule = pick(D, score)["final_cx"]
    reverse = (
        top.sort_values(["circuit", "num_passes_total", "config", "opt_order"], ascending=[True, False, False, False])
        .groupby("circuit")
        .head(1)
        .set_index("circuit")["final_cx"]
    )
    mean = top.groupby("circuit")["final_cx"].mean()
    return {
        "circuits": int(len(sizes)),
        "tied_circuits": int(len(tied)),
        "tied_options_median": float(sizes[tied].median()) if len(tied) else 0.0,
        "tied_options_max": int(sizes.max()),
        "total_rule": int(rule.sum()),
        "total_most_passes": int(reverse.sum()),
        "total_mean_of_tied": float(mean.sum()),
    }


def init_choice_ties(D: pd.DataFrame) -> dict:
    """Empates en la métrica al final de init, que es la etiqueta del modelo original.

    En cada circuito toma las opciones con el menor número de CNOT al final de init y compara
    el CNOT final de la elegida con la regla de desempate (menos pases), con la regla contraria
    (más pases) y con el valor medio de las empatadas.
    """
    best = D[D["init_cx"] == D.groupby("circuit")["init_cx"].transform("min")]
    sizes = best.groupby("circuit").size()
    rule = pick(best, np.zeros(len(best)))["final_cx"]
    reverse = (
        best.sort_values(["circuit", "num_passes_total", "config", "opt_order"], ascending=[True, False, False, False])
        .groupby("circuit")
        .head(1)
        .set_index("circuit")["final_cx"]
    )
    spread = best.groupby("circuit")["final_cx"].agg(["min", "max"])
    return {
        "circuits": int(len(sizes)),
        "tied_circuits": int((sizes > 1).sum()),
        "tied_circuits_final_varies": int(((sizes > 1) & (spread["max"] > spread["min"])).sum()),
        "total_rule": int(rule.sum()),
        "total_most_passes": int(reverse.sum()),
        "total_mean_of_tied": float(best.groupby("circuit")["final_cx"].mean().sum()),
        "total_best_of_tied": int(spread["min"].sum()),
        "total_worst_of_tied": int(spread["max"].sum()),
    }


def shap_importance(model: xgb.XGBRanker, D: pd.DataFrame, features: list[str], out_dir: Path) -> None:
    import shap

    values = shap.TreeExplainer(model).shap_values(D[features].to_numpy(float))
    importance = pd.Series(np.abs(values).mean(axis=0), index=features).sort_values(ascending=False)
    importance.to_csv(out_dir / "shap_completo.csv", header=["mean_abs_shap"])
    families = D["circuit"].map(family).to_numpy()
    zx_cols = [i for i, f in enumerate(features) if f in ("opt_z1", "opt_z2", "cx_in")]
    by_family = pd.DataFrame(np.abs(values[:, zx_cols]), columns=[features[i] for i in zx_cols]).assign(family=families)
    by_family.groupby("family").mean().to_csv(out_dir / "shap_zx_por_familia.csv")


def leave_one_family_out(D: pd.DataFrame, features: list[str], label: str, tuned: dict) -> pd.DataFrame:
    """Entrena con todas las familias menos una y elige en la que queda fuera, para cada familia."""
    picks = []
    families = D["circuit"].map(family)
    for fam in sorted(families.unique()):
        train, test = D[families != fam], D[families == fam]
        rel = relevance(train[label].to_numpy(float), train["circuit"].to_numpy(), tuned["levels"])
        model = fit(tuned["params"], train[features].to_numpy(float), rel, train["circuit"].to_numpy())
        picks.append(pick(test.reset_index(drop=True), model.predict(test[features].to_numpy(float))))
    return pd.concat(picks)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=42, help="semilla de Optuna y XGBoost")
    parser.add_argument("--circuitos", type=Path, default=CIRCUITS_FILE)
    parser.add_argument("--caracteristicas-zx", type=Path, default=ZX_FEATURES_CSV)
    parser.add_argument("--salida", type=Path, default=None, help="por defecto resultados/modelos/semilla_<s>")
    parser.add_argument("--trials", type=int, default=OPTUNA_TRIALS)
    parser.add_argument("--models", default=",".join(MODELS))
    parser.add_argument("--no-lofo", action="store_true", help="omite la validación dejando una familia fuera")
    parser.add_argument(
        "--reanudar",
        action="store_true",
        help="reutiliza los modelos ya calculados en la carpeta de salida (archivos parcial_<modelo>.json)",
    )
    args = parser.parse_args()
    out_dir = args.salida or MODELS_DIR / f"semilla_{args.seed}"
    out_dir.mkdir(parents=True, exist_ok=True)

    removed = set(pd.read_csv(DUPLICATES_FILE)["removed"])
    circuits_all = [c for c in read_circuit_list(args.circuitos) if c not in removed]
    R, C, features = build_dataset(circuits_all, pd.read_csv(args.caracteristicas_zx))
    test_ids = set(pd.read_csv(TEST_CIRCUITS_CSV)["circuit_id"])
    circuits = R["circuit"].unique()
    test = [c for c in circuits if c in test_ids]
    train = [c for c in circuits if c not in test_ids]
    summary = {
        "duplicates_removed": len(removed),
        "duplicates_removed_from_test": len(removed & test_ids),
        "circuits": int(len(circuits)),
        "train": len(train),
        "test": len(test),
        "trivial_excluded": int(C["trivial"].sum()),
        "features": len(features),
        "models": {},
    }
    picks_test, picks_lofo = {}, {}
    for name in args.models.split(","):
        checkpoint = out_dir / f"parcial_{name}.json"
        if args.reanudar and checkpoint.exists():
            summary["models"][name] = result = json.loads(checkpoint.read_text())
            picks_test[name] = pd.read_csv(out_dir / f"eleccion_{name}.csv", index_col="circuit")["final_cx"]
            if "lofo" in result:
                picks_lofo[name] = pd.read_csv(out_dir / f"eleccion_lofo_{name}.csv", index_col="circuit")["final_cx"]
            print(name, "(resultado ya calculado)", flush=True)
            continue
        space, label = MODELS[name]
        feats = model_features(name, features)
        D = R[R["zx"].isin(space)].reset_index(drop=True)
        Dtr = D[D["circuit"].isin(train)].reset_index(drop=True)
        Dte = D[D["circuit"].isin(test)].reset_index(drop=True)
        tuned = tune(Dtr, feats, label, args.trials, args.seed)
        rel = relevance(Dtr[label].to_numpy(float), Dtr["circuit"].to_numpy(), tuned["levels"])
        model = fit(tuned["params"], Dtr[feats].to_numpy(float), rel, Dtr["circuit"].to_numpy())
        score_test = model.predict(Dte[feats].to_numpy(float))
        P = pick(Dte, score_test)
        result = {
            "space": space,
            "label": label,
            "rows_train": len(Dtr),
            "features": len(feats),
            "cv_rd": tuned["cv_rd"],
            "levels": tuned["levels"],
            "params": tuned["params"],
            "test": evaluate(P, C, R, space),
            "tie_test": tie_effect(Dte, score_test),
        }
        P[["zx", "config", "final_cx", "init_cx"]].to_csv(out_dir / f"eleccion_{name}.csv")
        picks_test[name] = P["final_cx"]
        model.save_model(out_dir / f"modelo_{name}.json")
        if name == "completo":
            shap_importance(model, Dte, feats, out_dir)
        if not args.no_lofo:
            PL = leave_one_family_out(D, feats, label, tuned)
            PL[["zx", "config", "final_cx"]].to_csv(out_dir / f"eleccion_lofo_{name}.csv")
            result["lofo"] = evaluate(PL, C, R, space)
            picks_lofo[name] = PL["final_cx"]
        summary["models"][name] = result
        checkpoint.write_text(json.dumps(result, default=float))
        print(name, json.dumps(result["test"]), json.dumps(result.get("lofo", {})), flush=True)

    # Líneas base de opción fija: la opción con menos CNOT finales en total en los circuitos de
    # entrenamiento (en la validación dejando una familia fuera, en las demás familias).
    summary["fixed"] = {}
    for name, space in FIXED_BASELINES.items():
        D = R[R["zx"].isin(space)].reset_index(drop=True)
        ranking = fixed_option_ranking(D, train)
        P, fallbacks = fixed_option_picks(D, ranking, test)
        P[["zx", "config", "final_cx", "init_cx"]].to_csv(out_dir / f"eleccion_{name}.csv")
        result = {
            "space": space,
            "option": list(ranking[0]),
            "test": evaluate(P, C, R, space),
            "test_fallbacks": fallbacks,
        }
        picks_test[name] = P["final_cx"]
        if not args.no_lofo:
            families = D["circuit"].map(family)
            lofo_picks, lofo_options, lofo_fallbacks = [], {}, 0
            for fam in sorted(families.unique()):
                held_out = sorted(D.loc[families == fam, "circuit"].unique())
                rank_fam = fixed_option_ranking(D, sorted(D.loc[families != fam, "circuit"].unique()))
                P_fam, fb = fixed_option_picks(D, rank_fam, held_out)
                lofo_picks.append(P_fam)
                lofo_options[fam] = list(rank_fam[0])
                lofo_fallbacks += fb
            PL = pd.concat(lofo_picks)
            PL[["zx", "config", "final_cx"]].to_csv(out_dir / f"eleccion_lofo_{name}.csv")
            result.update(lofo=evaluate(PL, C, R, space), lofo_options=lofo_options, lofo_fallbacks=lofo_fallbacks)
            picks_lofo[name] = PL["final_cx"]
        summary["fixed"][name] = result
        print(name, json.dumps(result["test"]), flush=True)

    comparisons = {}
    for set_name, picks in (("test", picks_test), ("lofo", picks_lofo)):
        for a, b in COMPARISONS:
            if a in picks and b in picks:
                comparisons[f"{set_name}:{a}_vs_{b}"] = paired(picks[a], picks[b])
    summary["comparisons"] = comparisons
    z0_test = R[(R["zx"] == "Z0") & R["circuit"].isin(test)].reset_index(drop=True)
    summary["init_choice_ties_test"] = init_choice_ties(z0_test)
    test_refs = C.loc[test]
    summary["refs_test"] = {k: int(test_refs[f"{k}_cx"].sum()) for k in ("O1", "O2", "O3", "noinit")}
    (out_dir / "resumen_oe5.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=float))
    if set(args.models.split(",")) == set(MODELS):
        for checkpoint in out_dir.glob("parcial_*.json"):
            checkpoint.unlink()
    print(json.dumps(comparisons, indent=1))


if __name__ == "__main__":
    main()

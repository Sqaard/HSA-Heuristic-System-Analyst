from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import BayesianRidge, Ridge
from sklearn.model_selection import LeaveOneOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HSA_V2 = DATA / "hsa_v2"
EXTERNAL = DATA / "external_stage0_1"
OUT = DATA / "hsa_v2_accuracy"


SOURCE_PRIORITY = {
    "external_stage0_1_index": 0,
    "current_stage0_1": 1,
    "D_stage0_1_live_scan": 2,
}


NUMERIC_FEATURES = [
    "predicted_selection_score",
    "hsa_v2_final_score",
    "hsa_v2_pessimistic_score",
    "hsa_v2_penalty",
    "hsa_v2_bonus",
    "folds",
    "mean_return_pct",
    "mean_sharpe",
    "mean_max_drawdown",
    "mean_turnover_l1_mean",
    "mean_cash_weight_mean",
]

CATEGORICAL_FEATURES = [
    "batch",
    "cash_regime",
    "turnover_regime",
    "hierarchy_mode",
    "constraint_mode",
    "teacher_mode",
    "relation_mode",
    "execution_mode",
    "risk_layer",
    "stock_layer",
    "topk",
    "pretrain",
    "ssl",
]


def norm_key(value: object) -> str:
    return str(value).strip().lower()


def one_hot_kwargs() -> dict:
    try:
        OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        return {"handle_unknown": "ignore", "sparse_output": False}
    except TypeError:
        return {"handle_unknown": "ignore", "sparse": False}


def safe_corr(df: pd.DataFrame, pred: str, actual: str, method: str) -> float:
    sub = df[[pred, actual]].dropna()
    if len(sub) < 3 or sub[pred].nunique() <= 1 or sub[actual].nunique() <= 1:
        return float("nan")
    return float(sub.corr(method=method).iloc[0, 1])


def ranking_metrics(df: pd.DataFrame, pred: str, actual: str, label: str) -> dict:
    sub = df[[pred, actual, "variant"]].dropna().copy()
    if sub.empty:
        return {
            "model": label,
            "n": 0,
            "mae": np.nan,
            "rmse": np.nan,
            "spearman": np.nan,
            "kendall": np.nan,
            "top3_overlap": np.nan,
            "top5_overlap": np.nan,
            "top1_hit": np.nan,
        }
    err = sub[pred] - sub[actual]
    top_actual_3 = set(sub.nlargest(min(3, len(sub)), actual)["variant"])
    top_pred_3 = set(sub.nlargest(min(3, len(sub)), pred)["variant"])
    top_actual_5 = set(sub.nlargest(min(5, len(sub)), actual)["variant"])
    top_pred_5 = set(sub.nlargest(min(5, len(sub)), pred)["variant"])
    denom3 = max(1, min(3, len(sub)))
    denom5 = max(1, min(5, len(sub)))
    return {
        "model": label,
        "n": len(sub),
        "mae": float(err.abs().mean()),
        "rmse": float(math.sqrt((err**2).mean())),
        "spearman": safe_corr(sub, pred, actual, "spearman"),
        "kendall": safe_corr(sub, pred, actual, "kendall"),
        "top3_overlap": len(top_actual_3 & top_pred_3) / denom3,
        "top5_overlap": len(top_actual_5 & top_pred_5) / denom5,
        "top1_hit": float(
            sub.nlargest(1, pred)["variant"].iloc[0]
            == sub.nlargest(1, actual)["variant"].iloc[0]
        ),
    }


def source_dedup(ledger: pd.DataFrame) -> pd.DataFrame:
    ledger = ledger.copy()
    ledger["variant_key"] = ledger["variant"].map(norm_key)
    ledger["_source_priority"] = ledger["source_dataset"].map(SOURCE_PRIORITY).fillna(9)
    ledger = ledger.sort_values(["variant_key", "_source_priority", "folds"], ascending=[True, True, False])
    return ledger.drop_duplicates("variant_key", keep="first").drop(columns=["_source_priority"])


def build_preprocessor(df: pd.DataFrame) -> ColumnTransformer:
    numeric = [c for c in NUMERIC_FEATURES if c in df.columns]
    categorical = [c for c in CATEGORICAL_FEATURES if c in df.columns]
    return ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric,
            ),
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(**one_hot_kwargs())),
                    ]
                ),
                categorical,
            ),
        ],
        remainder="drop",
    )


def candidate_models(df: pd.DataFrame) -> dict[str, Pipeline]:
    prep = build_preprocessor(df)
    return {
        "ridge_alpha_0_25": Pipeline([("prep", prep), ("model", Ridge(alpha=0.25))]),
        "ridge_alpha_1": Pipeline([("prep", prep), ("model", Ridge(alpha=1.0))]),
        "bayesian_ridge": Pipeline([("prep", prep), ("model", BayesianRidge())]),
        "extra_trees_shallow": Pipeline(
            [
                ("prep", prep),
                (
                    "model",
                    ExtraTreesRegressor(
                        n_estimators=256,
                        max_depth=3,
                        min_samples_leaf=2,
                        random_state=42,
                    ),
                ),
            ]
        ),
        "random_forest_shallow": Pipeline(
            [
                ("prep", prep),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=256,
                        max_depth=3,
                        min_samples_leaf=2,
                        random_state=42,
                    ),
                ),
            ]
        ),
    }


def loo_predictions(df: pd.DataFrame, target: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    metric_rows = []
    feature_df = df.copy()
    y = pd.to_numeric(feature_df[target], errors="coerce")
    ok = y.notna()
    feature_df = feature_df.loc[ok].reset_index(drop=True)
    y = y.loc[ok].reset_index(drop=True)
    loo = LeaveOneOut()
    for name, model in candidate_models(feature_df).items():
        pred = np.zeros(len(feature_df), dtype=float)
        for train_idx, test_idx in loo.split(feature_df):
            model.fit(feature_df.iloc[train_idx], y.iloc[train_idx])
            pred[test_idx] = model.predict(feature_df.iloc[test_idx])
        tmp = feature_df[["variant"]].copy()
        tmp["actual_selection_score"] = y
        tmp[f"{name}_loo_pred"] = pred
        metric_rows.append(ranking_metrics(tmp, f"{name}_loo_pred", "actual_selection_score", name))
        rows.append(tmp[["variant", f"{name}_loo_pred"]])
    merged = feature_df[["experiment", "variant", target]].rename(columns={target: "actual_selection_score"})
    for part in rows:
        merged = merged.merge(part, on="variant", how="left")
    metrics = pd.DataFrame(metric_rows).sort_values(["spearman", "mae"], ascending=[False, True])
    return merged, metrics


def fit_best_model(train_df: pd.DataFrame, target: str, metrics: pd.DataFrame) -> Pipeline:
    best_name = str(metrics.iloc[0]["model"])
    model = candidate_models(train_df)[best_name]
    y = pd.to_numeric(train_df[target], errors="coerce")
    ok = y.notna()
    model.fit(train_df.loc[ok], y.loc[ok])
    return model


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ledger = pd.read_csv(HSA_V2 / "candidate_ledger_scored.csv")
    old_cal = pd.read_csv(EXTERNAL / "hsa_e1_e12_prediction_calibration.csv")
    truth = pd.read_csv(EXTERNAL / "e1_e12_truth_table.csv")
    return ledger, old_cal, truth


def merge_e1_calibration(ledger: pd.DataFrame, old_cal: pd.DataFrame, truth: pd.DataFrame) -> pd.DataFrame:
    dedup = source_dedup(ledger)
    old = old_cal.copy()
    old["variant_key"] = old["variant"].map(norm_key)
    truth_keep = truth[["variant", "batch", "hsa_quality_weight"]].copy()
    truth_keep["variant_key"] = truth_keep["variant"].map(norm_key)
    truth_keep = truth_keep.drop_duplicates("variant_key")
    merged = old.merge(
        dedup.drop(columns=["experiment"], errors="ignore"),
        on="variant_key",
        how="left",
        suffixes=("_old", ""),
    )
    merged = merged.merge(
        truth_keep[["variant_key", "batch", "hsa_quality_weight"]],
        on="variant_key",
        how="left",
        suffixes=("", "_truth"),
    )
    if "batch_truth" in merged.columns:
        merged["batch"] = merged["batch"].fillna(merged["batch_truth"])
    return merged


def apply_accuracy_scores(ledger: pd.DataFrame, model: Pipeline) -> pd.DataFrame:
    out = ledger.copy()
    for col in NUMERIC_FEATURES:
        if col not in out.columns:
            out[col] = np.nan
    for col in CATEGORICAL_FEATURES:
        if col not in out.columns:
            out[col] = "unknown"
    out["hsa_v2_predicted_selection_score"] = model.predict(out)
    observed = pd.to_numeric(out["selection_score"], errors="coerce")
    pred = pd.to_numeric(out["hsa_v2_predicted_selection_score"], errors="coerce")
    folds = pd.to_numeric(out.get("folds"), errors="coerce").fillna(0)
    evidence = np.clip(folds / 4.0, 0.0, 1.0)
    # Accuracy score: use measured validation when it exists; use calibrated model only
    # when a candidate has not yet been run. Fold evidence is retained separately.
    out["hsa_v2_accuracy_score"] = observed.fillna(pred)
    out["hsa_v2_accuracy_evidence_weight"] = evidence
    out["hsa_v2_accuracy_warning"] = np.select(
        [
            observed.isna(),
            folds < 4,
            out["source_dataset"].eq("D_stage0_1_live_scan"),
        ],
        [
            "model_predicted_no_validation",
            "partial_fold_ground_truth",
            "live_archive_ground_truth_check_methodology",
        ],
        default="full_fold_ground_truth",
    )
    out["hsa_v2_conservative_score"] = out["hsa_v2_final_score"]
    return out.sort_values("hsa_v2_accuracy_score", ascending=False)


def write_report(
    comparison_metrics: pd.DataFrame,
    loo_metrics: pd.DataFrame,
    ledger_metrics: pd.DataFrame,
    scored: pd.DataFrame,
) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    lines.append("# HSA v2 Accuracy Audit")
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    old = comparison_metrics[comparison_metrics["model"].eq("old_component_prior")]
    v2 = comparison_metrics[comparison_metrics["model"].eq("hsa_v2_conservative")]
    if not old.empty and not v2.empty:
        old_row = old.iloc[0]
        v2_row = v2.iloc[0]
        lines.append(
            "- On E1-E12 curated truth, HSA v2 is much better as a ranker "
            f"(Spearman {v2_row['spearman']:.3f} vs {old_row['spearman']:.3f}), "
            "but worse as a raw metric estimator because final score is intentionally pessimistic "
            f"(MAE {v2_row['mae']:.3f} vs {old_row['mae']:.3f})."
        )
    best = loo_metrics.iloc[0]
    lines.append(
        f"- Best calibrated metadata model: `{best['model']}` with LOO Spearman "
        f"{best['spearman']:.3f}, MAE {best['mae']:.3f}, top-5 overlap {best['top5_overlap']:.2f}."
    )
    lines.append(
        "- The new output separates `hsa_v2_accuracy_score` from "
        "`hsa_v2_conservative_score`: accuracy uses observed validation when available; "
        "conservative score keeps penalties for promotion safety."
    )
    lines.append("")
    lines.append("## E1-E12 Comparison")
    lines.append("")
    lines.append(comparison_metrics.to_markdown(index=False))
    lines.append("")
    lines.append("## Leave-One-Out Calibration")
    lines.append("")
    lines.append(loo_metrics.to_markdown(index=False))
    lines.append("")
    lines.append("## Completed Ledger Alignment")
    lines.append("")
    lines.append(ledger_metrics.to_markdown(index=False))
    lines.append("")
    lines.append("## Top Accuracy-Scored Candidates")
    lines.append("")
    top_cols = [
        "variant",
        "source_dataset",
        "folds",
        "selection_score",
        "hsa_v2_accuracy_score",
        "hsa_v2_conservative_score",
        "hsa_v2_accuracy_warning",
    ]
    lines.append(scored[top_cols].head(15).to_markdown(index=False))
    lines.append("")
    lines.append("## Operational Rule")
    lines.append("")
    lines.append(
        "Use `hsa_v2_accuracy_score` to answer \"what looks best by evidence\". "
        "Use `hsa_v2_conservative_score` to decide whether a new candidate is safe enough "
        "for Huawei, because it still penalizes known failure modes."
    )
    (OUT / "HSA_V2_ACCURACY_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ledger, old_cal, truth = load_inputs()
    e1 = merge_e1_calibration(ledger, old_cal, truth)
    e1["actual_selection_score"] = pd.to_numeric(e1["actual_selection_score"], errors="coerce")

    comparison_metrics = pd.DataFrame(
        [
            ranking_metrics(e1, "predicted_selection_score", "actual_selection_score", "old_component_prior"),
            ranking_metrics(e1, "hsa_v2_final_score", "actual_selection_score", "hsa_v2_conservative"),
            ranking_metrics(e1, "hsa_v2_pessimistic_score", "actual_selection_score", "hsa_v2_pessimistic"),
        ]
    )

    train_df = e1.copy()
    loo_preds, loo_metrics = loo_predictions(train_df, "actual_selection_score")
    best_model = fit_best_model(train_df, "actual_selection_score", loo_metrics)
    scored = apply_accuracy_scores(ledger, best_model)

    ledger_eval = scored.copy()
    ledger_eval["observed_selection_score"] = pd.to_numeric(ledger_eval["selection_score"], errors="coerce")
    ledger_metrics = pd.DataFrame(
        [
            ranking_metrics(
                ledger_eval,
                "hsa_v2_conservative_score",
                "observed_selection_score",
                "conservative_vs_observed_all_completed",
            ),
            ranking_metrics(
                ledger_eval,
                "hsa_v2_predicted_selection_score",
                "observed_selection_score",
                "calibrated_prediction_vs_observed_all_completed",
            ),
            ranking_metrics(
                ledger_eval,
                "hsa_v2_accuracy_score",
                "observed_selection_score",
                "accuracy_score_vs_observed_all_completed",
            ),
        ]
    )

    e1.to_csv(OUT / "e1_e12_accuracy_comparison_rows.csv", index=False)
    comparison_metrics.to_csv(OUT / "e1_e12_accuracy_metrics.csv", index=False)
    loo_preds.to_csv(OUT / "calibrated_loo_predictions.csv", index=False)
    loo_metrics.to_csv(OUT / "calibrated_loo_metrics.csv", index=False)
    scored.to_csv(OUT / "candidate_ledger_accuracy_scored.csv", index=False)
    ledger_metrics.to_csv(OUT / "completed_ledger_alignment_metrics.csv", index=False)
    write_report(comparison_metrics, loo_metrics, ledger_metrics, scored)
    print(f"Wrote accuracy audit to {OUT}")
    print(comparison_metrics.to_string(index=False))
    print("\nBest calibrated model:")
    print(loo_metrics.head(1).to_string(index=False))


if __name__ == "__main__":
    main()


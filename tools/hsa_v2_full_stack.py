from __future__ import annotations

import argparse
import csv
import json
import math
import re
import zipfile
from dataclasses import dataclass
from datetime import date
from io import TextIOWrapper
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import yaml
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import BayesianRidge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
OUT_DIR = ROOT / "data" / "hsa_v2"


TAG_PATTERNS = {
    "flat_dirichlet": ["flat_dirichlet"],
    "hierarchical": ["hierarchical", "dirtree", "sector", "groupdiag"],
    "root_split": ["root_split", "riskcash", "root_beta"],
    "pd_controller": ["_pd", "fixedpd", "equal_error_pd", "stock_k5_pd"],
    "deadzone": ["deadzone"],
    "asym_speed": ["asym_speed"],
    "learned_kp": ["learned_kp"],
    "rescorr": ["rescorr"],
    "targetcov": ["targetcov"],
    "projection": ["projection", "safety_layer"],
    "bottomup_veto": ["bottomup", "veto"],
    "meta_policy": ["meta_policy", "styles"],
    "confidence_slice": ["confidence_slice", "mild_slice", "soft_recovery"],
    "event_triggers": ["event", "trigger", "recovery", "risk_break"],
    "topk": ["topk", "top5", "top8", "sell12"],
    "group_riskaware": ["group_riskaware", "groupquality", "group_aware"],
    "two_policy": ["t2", "t3", "t4", "t5", "h1", "h2", "w1", "pm_", "trader"],
    "pretrain": ["pretrain", "teacher", "warmstart", "bc"],
    "ssl": ["p4", "p5", "p6", "p7", "p8", "p9", "p10", "p11", "p12", "vq", "ema", "concept"],
    "qcritic": ["qcritic", "q-critic"],
    "lob": ["lob", "order_book", "synthlob"],
}


def safe_float(value, default=np.nan) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except Exception:
        return default


def read_csv_safe(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def tags_for_name(name: str) -> list[str]:
    lower = str(name).lower()
    tags = []
    for tag, needles in TAG_PATTERNS.items():
        if any(needle in lower for needle in needles):
            tags.append(tag)
    return sorted(set(tags))


def classify_row(row: pd.Series) -> dict[str, str]:
    name = f"{row.get('experiment', '')} {row.get('variant', '')}".lower()
    tags = set(tags_for_name(name))
    return {
        "hierarchy_mode": "hierarchical" if tags & {"hierarchical", "root_split", "two_policy"} else "flat",
        "constraint_mode": "constrained" if tags & {"confidence_slice", "event_triggers", "projection", "bottomup_veto", "topk", "group_riskaware", "deadzone"} else "unconstrained",
        "teacher_mode": "teacher_or_pretrain" if tags & {"pretrain", "ssl", "meta_policy"} else "none",
        "relation_mode": "relation_aware" if tags & {"rescorr", "targetcov", "group_riskaware"} else "none",
        "execution_mode": "topk" if "topk" in tags else ("trader_policy" if "two_policy" in tags else "direct_weights"),
        "risk_layer": "explicit" if tags & {"root_split", "two_policy"} else "implicit",
        "stock_layer": "trader" if "two_policy" in tags else ("hierarchical" if "hierarchical" in tags else "flat"),
        "topk": "yes" if "topk" in tags else "no",
        "pretrain": "yes" if tags & {"pretrain", "ssl"} else "no",
        "ssl": "yes" if "ssl" in tags else "no",
    }


def add_regimes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    cash = pd.to_numeric(df.get("mean_cash_weight_mean"), errors="coerce")
    turnover = pd.to_numeric(df.get("mean_turnover_l1_mean"), errors="coerce")
    df["cash_regime"] = np.select(
        [cash.isna(), cash < 0.10, cash < 0.30, cash < 0.55],
        ["unknown", "very_low_cash", "low_cash", "moderate_cash"],
        default="high_cash",
    )
    df["turnover_regime"] = np.select(
        [turnover.isna(), turnover < 0.006, turnover < 0.015, turnover < 0.03],
        ["unknown", "very_low_turnover", "low_turnover", "medium_turnover"],
        default="high_turnover",
    )
    return df


def compute_selection_score(df: pd.DataFrame) -> pd.Series:
    # Prefer existing score. Fill missing with a stable risk-adjusted proxy.
    if "selection_score" in df.columns:
        score = pd.to_numeric(df["selection_score"], errors="coerce")
    else:
        score = pd.Series(np.nan, index=df.index)
    ret = pd.to_numeric(df.get("mean_return_pct"), errors="coerce")
    sharpe = pd.to_numeric(df.get("mean_sharpe"), errors="coerce")
    mdd = pd.to_numeric(df.get("mean_max_drawdown"), errors="coerce").abs()
    turnover = pd.to_numeric(df.get("mean_turnover_l1_mean"), errors="coerce").fillna(0.015)
    proxy = (
        0.35 * sharpe.fillna(0)
        + 0.35 * (ret.fillna(0) / (mdd.fillna(0.15) + 1e-6)).clip(-3, 3)
        + 0.15 * ret.fillna(0)
        - 0.15 * turnover.clip(0, 0.05) * 20.0
    )
    # Normalize proxy onto a familiar rough range.
    proxy = (proxy - proxy.min()) / (proxy.max() - proxy.min() + 1e-9)
    return score.fillna(proxy)


def load_known_aggregates() -> pd.DataFrame:
    frames = []
    for source, path in [
        ("current_stage0_1", ROOT / "data" / "current_stage0_1" / "variant_aggregate.csv"),
        ("external_stage0_1_index", ROOT / "data" / "external_stage0_1" / "variant_aggregate.csv"),
    ]:
        df = read_csv_safe(path)
        if not df.empty:
            df["source_dataset"] = source
            df["source_path"] = str(path)
            frames.append(df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True, sort=False)


def parse_validation_summary_csv(fh, source_path: str, zip_member: str | None = None) -> dict | None:
    try:
        df = pd.read_csv(fh)
    except Exception:
        return None
    if df.empty:
        return None
    row = df.iloc[0].to_dict()
    row["summary_path"] = source_path
    row["zip_member"] = zip_member
    return row


def infer_experiment_variant_fold_from_path(path: Path, member: str | None = None) -> tuple[str, str, str]:
    parts = [p for p in path.parts]
    fold = "unknown"
    for part in parts + ([member] if member else []):
        if not part:
            continue
        m = re.search(r"fold_20\d{2}", str(part))
        if m:
            fold = m.group(0)
            break
    experiment = path.parts[1] if path.drive and len(path.parts) > 1 else path.parts[0]
    variant = experiment
    if member:
        mparts = Path(member).parts
        for i, part in enumerate(mparts):
            if re.match(r"fold_20\d{2}", part) and i > 0:
                variant = mparts[i - 1]
                break
    else:
        for i, part in enumerate(parts):
            if re.match(r"fold_20\d{2}", part) and i >= 2:
                experiment = parts[i - 2]
                variant = parts[i + 1] if i + 1 < len(parts) else experiment
                break
    return experiment, variant, fold


def scan_stage0_1_summaries(root: Path, max_zips: int | None = None) -> pd.DataFrame:
    rows: list[dict] = []
    if not root.exists():
        return pd.DataFrame()

    # Direct validation summaries.
    for path in root.rglob("validation_summary.csv"):
        exp, variant, fold = infer_experiment_variant_fold_from_path(path)
        with path.open("r", encoding="utf-8", errors="ignore") as fh:
            row = parse_validation_summary_csv(fh, str(path))
        if row:
            row.update({"source_kind": "direct_file", "experiment": exp, "variant": variant, "fold": fold})
            rows.append(row)

    # Zip-contained summaries for raw Huawei packages/results.
    zips = list(root.rglob("*.zip"))
    if max_zips is not None:
        zips = zips[:max_zips]
    for zpath in zips:
        try:
            with zipfile.ZipFile(zpath) as zf:
                members = [m for m in zf.namelist() if m.endswith("validation_summary.csv")]
                for member in members:
                    with zf.open(member) as raw:
                        text_fh = TextIOWrapper(raw, encoding="utf-8", errors="ignore")
                        row = parse_validation_summary_csv(text_fh, str(zpath), member)
                    if row:
                        exp, variant, fold = infer_experiment_variant_fold_from_path(zpath, member)
                        row.update({"source_kind": "zip_member", "experiment": exp, "variant": variant, "fold": fold})
                        rows.append(row)
        except zipfile.BadZipFile:
            continue
        except Exception:
            continue
    return pd.DataFrame(rows)


def aggregate_validation_rows(df: pd.DataFrame, source_dataset: str, source_path: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    rename = {
        "return_pct": "return_pct",
        "sharpe": "sharpe",
        "max_drawdown": "max_drawdown",
        "turnover_l1_mean": "turnover_l1_mean",
        "stock_turnover_l1_mean": "stock_turnover_l1_mean",
        "transaction_cost_mean": "transaction_cost_mean",
        "cash_weight_mean": "cash_weight_mean",
        "projection_residual_l1_mean": "projection_residual_l1_mean",
        "benchmark_return_pct": "benchmark_return_pct",
        "benchmark_sharpe": "benchmark_sharpe",
        "benchmark_max_drawdown": "benchmark_max_drawdown",
    }
    for col in rename:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    groups = []
    for (experiment, variant), g in df.groupby(["experiment", "variant"], dropna=False):
        out = {
            "experiment": experiment,
            "variant": variant,
            "folds": g["fold"].nunique() if "fold" in g.columns else len(g),
            "fold_list": ";".join(sorted(map(str, g.get("fold", pd.Series([])).dropna().unique()))),
            "source_rows": len(g),
            "source_dataset": source_dataset,
            "source_path": source_path,
        }
        for col in rename:
            if col in g.columns:
                out[f"mean_{col}"] = g[col].mean()
        if "sharpe" in g.columns:
            out["sharpe_std"] = g["sharpe"].std(ddof=0)
            out["selection_score"] = g["sharpe"].mean() - 0.5 * out["sharpe_std"]
        groups.append(out)
    agg = pd.DataFrame(groups)
    if not agg.empty:
        agg["selection_score"] = compute_selection_score(agg)
    return agg


def build_candidate_ledger(d_root: Path | None = None, max_zips: int | None = None) -> pd.DataFrame:
    frames = [load_known_aggregates()]
    if d_root and d_root.exists():
        d_rows = scan_stage0_1_summaries(d_root, max_zips=max_zips)
        d_rows_path = OUT_DIR / "d_stage0_1_validation_rows.csv"
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        d_rows.to_csv(d_rows_path, index=False)
        frames.append(aggregate_validation_rows(d_rows, "D_stage0_1_live_scan", str(d_root)))

    ledger = pd.concat([f for f in frames if f is not None and not f.empty], ignore_index=True, sort=False)
    if ledger.empty:
        return ledger
    ledger["selection_score"] = compute_selection_score(ledger)
    ledger = add_regimes(ledger)
    tag_rows = []
    for _, row in ledger.iterrows():
        name = f"{row.get('experiment', '')} {row.get('variant', '')}"
        tags = tags_for_name(name)
        classes = classify_row(row)
        tag_rows.append({"component_tags": ";".join(tags), **classes})
    tag_df = pd.DataFrame(tag_rows)
    ledger = pd.concat([ledger.reset_index(drop=True), tag_df], axis=1)
    ledger["evidence_level"] = np.select(
        [ledger["folds"].fillna(0) >= 4, ledger["folds"].fillna(0) >= 2],
        ["E3_full_folds", "E2_short_run"],
        default="E1_replay_or_partial",
    )
    return ledger.drop_duplicates(subset=["source_dataset", "experiment", "variant"], keep="first")


def load_component_priors() -> pd.DataFrame:
    paths = [
        ROOT / "data" / "external_stage0_1" / "hsa_component_priors.csv",
        ROOT / "data" / "current_stage0_1" / "family_priors.csv",
    ]
    frames = [read_csv_safe(p) for p in paths if p.exists()]
    if not frames:
        return pd.DataFrame(columns=["component", "hsa_overprediction_penalty", "hsa_prior_bonus"])
    return pd.concat(frames, ignore_index=True, sort=False)


def apply_pessimistic_gate(ledger: pd.DataFrame, config: dict) -> pd.DataFrame:
    df = ledger.copy()
    priors = load_component_priors()
    penalty_map = {}
    bonus_map = {}
    if not priors.empty and "component" in priors.columns:
        for _, row in priors.iterrows():
            comp = str(row["component"])
            penalty_map[comp] = safe_float(row.get("hsa_overprediction_penalty"), 0.0)
            bonus_map[comp] = safe_float(row.get("hsa_prior_bonus"), 0.0)

    penalties = []
    bonuses = []
    warnings = []
    for _, row in df.iterrows():
        tags = str(row.get("component_tags", "")).split(";")
        p = 0.0
        b = 0.0
        warn = []
        for tag in tags:
            p += penalty_map.get(tag, 0.0)
            b += bonus_map.get(tag, 0.0)
        if row.get("folds", 0) < 4:
            p += 0.04
            warn.append("weak_fold_support")
        if row.get("relation_mode") == "relation_aware" and row.get("source_dataset") != "current_stage0_1":
            p += 0.03
            warn.append("relation_replay_truth_uncertainty")
        if row.get("topk") == "yes" and safe_float(row.get("mean_cash_weight_mean"), 0) > 0.50:
            p += 0.04
            warn.append("buy_router_or_cash_drag_risk")
        if safe_float(row.get("mean_turnover_l1_mean"), 0) > 0.025:
            p += 0.04
            warn.append("high_turnover")
        if safe_float(row.get("mean_max_drawdown"), 0) < -0.16:
            p += 0.04
            warn.append("high_drawdown")
        penalties.append(p)
        bonuses.append(b)
        warnings.append(";".join(sorted(set(warn))))

    df["hsa_v2_penalty"] = penalties
    df["hsa_v2_bonus"] = bonuses
    sharpe_std = pd.to_numeric(df.get("sharpe_std"), errors="coerce").fillna(0.0)
    df["hsa_v2_pessimistic_score"] = df["selection_score"] + df["hsa_v2_bonus"] - df["hsa_v2_penalty"] - 0.05 * sharpe_std
    df["hsa_v2_warning_tags"] = warnings
    baseline_variant = config["current_baseline"]["variant"]
    baseline_rows = df[df["variant"].astype(str).eq(baseline_variant)]
    baseline_score = float(baseline_rows["hsa_v2_pessimistic_score"].max()) if not baseline_rows.empty else float(df["hsa_v2_pessimistic_score"].max())
    df["hsa_v2_baseline_score"] = baseline_score
    df["hsa_v2_delta_vs_baseline"] = df["hsa_v2_pessimistic_score"] - baseline_score
    severe = set(config["conservative_gate"].get("severe_reject_tags", []))
    df["hsa_v2_severe_reject"] = df["hsa_v2_warning_tags"].apply(lambda s: any(tag in severe for tag in str(s).split(";")))
    df["hsa_v2_promotable"] = (df["hsa_v2_delta_vs_baseline"] >= config["conservative_gate"].get("baseline_margin", 0.0)) & ~df["hsa_v2_severe_reject"]
    df["hsa_v2_final_score"] = df["hsa_v2_pessimistic_score"] - np.where(df["hsa_v2_severe_reject"], 0.25, 0.0)
    return df.sort_values("hsa_v2_final_score", ascending=False)


def build_failure_memory(scored: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in scored.iterrows():
        tags = set(str(row.get("hsa_v2_warning_tags", "")).split(";")) - {""}
        cash = safe_float(row.get("mean_cash_weight_mean"))
        turnover = safe_float(row.get("mean_turnover_l1_mean"))
        mdd = safe_float(row.get("mean_max_drawdown"))
        ret = safe_float(row.get("mean_return_pct"))
        if cash > 0.55:
            tags.add("cash_lock_in")
        if turnover > 0.025:
            tags.add("high_turnover")
        if mdd < -0.16:
            tags.add("high_drawdown")
        if "topk" in str(row.get("component_tags", "")) and cash > 0.45:
            tags.add("buy_router")
        if ret < 0.04 and cash > 0.45:
            tags.add("cash_drag")
        for tag in sorted(tags):
            rows.append({
                "failure_tag": tag,
                "variant": row.get("variant"),
                "experiment": row.get("experiment"),
                "source_dataset": row.get("source_dataset"),
                "selection_score": row.get("selection_score"),
                "hsa_v2_final_score": row.get("hsa_v2_final_score"),
                "mean_return_pct": row.get("mean_return_pct"),
                "mean_sharpe": row.get("mean_sharpe"),
                "mean_max_drawdown": row.get("mean_max_drawdown"),
                "mean_cash_weight_mean": row.get("mean_cash_weight_mean"),
                "mean_turnover_l1_mean": row.get("mean_turnover_l1_mean"),
            })
    failure = pd.DataFrame(rows)
    if failure.empty:
        return failure
    counts = failure.groupby("failure_tag").agg(
        occurrences=("variant", "count"),
        mean_final_score=("hsa_v2_final_score", "mean"),
        worst_drawdown=("mean_max_drawdown", "min"),
        mean_cash=("mean_cash_weight_mean", "mean"),
        examples=("variant", lambda s: ";".join(map(str, list(s.head(5))))),
    ).reset_index()
    return counts.sort_values(["occurrences", "mean_final_score"], ascending=[False, True])


def build_prioritized_failure_replay(failure_memory: pd.DataFrame) -> pd.DataFrame:
    if failure_memory.empty:
        return failure_memory
    df = failure_memory.copy()
    severity = {
        "validation_or_test_leakage": 5.0,
        "teacher_leakage_risk": 4.5,
        "hidden_constraint_manager": 4.0,
        "stage_feedback_contradiction": 4.0,
        "buy_router": 3.2,
        "sell_side_weak": 3.2,
        "cash_lock_in": 3.0,
        "cash_drag": 2.6,
        "high_drawdown": 3.0,
        "high_turnover": 2.2,
        "weak_fold_support": 2.0,
    }
    df["severity"] = df["failure_tag"].map(severity).fillna(1.5)
    df["priority_weight"] = df["severity"] * np.log1p(df["occurrences"].fillna(1))
    df["replay_instruction"] = df["failure_tag"].map({
        "buy_router": "oversample days with buy flow and low sell flow; require sell-side audit",
        "cash_lock_in": "oversample bull/calm days where cash stayed high",
        "cash_drag": "oversample missed-rally windows and cash opportunity days",
        "high_drawdown": "oversample drawdown start and false rerisk windows",
        "high_turnover": "oversample high-turnover/low-alpha windows",
    }).fillna("include in failure-balanced replay batches")
    return df.sort_values("priority_weight", ascending=False)


def build_quality_diversity(scored: pd.DataFrame, config: dict) -> pd.DataFrame:
    axes = config["quality_diversity"]["archive_axes"]
    metric = config["quality_diversity"]["elite_metric"]
    min_folds = config["quality_diversity"].get("min_folds_for_elite", 1)
    df = scored[scored["folds"].fillna(0) >= min_folds].copy()
    if df.empty:
        return df
    idx = df.groupby(axes)[metric].idxmax()
    elites = df.loc[idx].copy().sort_values(metric, ascending=False)
    elites["qd_niche"] = elites[axes].astype(str).agg("|".join, axis=1)
    return elites[["qd_niche", *axes, "variant", "source_dataset", "folds", "selection_score", "hsa_v2_final_score", "hsa_v2_warning_tags"]]


def build_causal_ablation_ledger(scored: pd.DataFrame) -> pd.DataFrame:
    all_tags = sorted({tag for tags in scored["component_tags"].fillna("") for tag in str(tags).split(";") if tag})
    rows = []
    for tag in all_tags:
        has = scored[scored["component_tags"].fillna("").str.contains(fr"(?:^|;){re.escape(tag)}(?:;|$)", regex=True)]
        no = scored[~scored.index.isin(has.index)]
        if has.empty or no.empty:
            continue
        rows.append({
            "component": tag,
            "n_with": len(has),
            "n_without": len(no),
            "mean_score_with": has["selection_score"].mean(),
            "mean_score_without": no["selection_score"].mean(),
            "effect_selection_score": has["selection_score"].mean() - no["selection_score"].mean(),
            "mean_final_with": has["hsa_v2_final_score"].mean(),
            "mean_final_without": no["hsa_v2_final_score"].mean(),
            "effect_final_score": has["hsa_v2_final_score"].mean() - no["hsa_v2_final_score"].mean(),
            "best_with": has.sort_values("hsa_v2_final_score", ascending=False).iloc[0]["variant"],
            "main_risk": ";".join(sorted(set(";".join(has["hsa_v2_warning_tags"].fillna("")).split(";")) - {""}))[:240],
        })
    return pd.DataFrame(rows).sort_values("effect_final_score", ascending=False)


def build_stage_feedback_memory() -> pd.DataFrame:
    rows = []
    summary = PROJECT / "reports" / "pretrain" / "P4_TO_P12_SELF_SUPERVISED_TRADER_PRETRAIN_SUMMARY_20260611.md"
    if summary.exists():
        text = summary.read_text(encoding="utf-8", errors="ignore")
        step_re = re.compile(r"\| (P\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|")
        for match in step_re.finditer(text):
            step, question, result, use_next = [x.strip() for x in match.groups()]
            rows.append({
                "source": "P4_P12_summary",
                "step": step,
                "question": question,
                "result": result,
                "use_next": use_next,
                "hsa_rule": p_step_to_rule(step, result, use_next),
            })
    registry = ROOT / "data" / "current_stage0_1" / "stage_feedback_registry.csv"
    if registry.exists():
        try:
            df = pd.read_csv(registry)
            for _, r in df.iterrows():
                rows.append({"source": "stage_feedback_registry", **{k: r.get(k) for k in df.columns}})
        except Exception:
            pass
    return pd.DataFrame(rows)


def p_step_to_rule(step: str, result: str, use_next: str) -> str:
    rules = {
        "P4": "Promote PM+Trader warm-start as default teacher candidate; reject Trader-only warm-start if PM budget remains defensive.",
        "P5": "Do not use exact action tokens as hard labels without softening/noise handling.",
        "P6": "Use EMA action prototypes as soft action-style teacher.",
        "P7": "Use skill separability as auxiliary loss only, not sole teacher.",
        "P8": "Use hierarchical codebook for interpretation/vocabulary, not primary action teacher.",
        "P9": "Require stability regularization/screen for behavior embeddings.",
        "P10": "Attach concept tags to HSA failure labels and Stage feedback.",
        "P11": "Keep action_chunk/trade_flow logs mandatory for action intent audits.",
        "P12": "Use residual world model as behavior screen only; never as standalone P&L oracle.",
    }
    return rules.get(step, f"Review manually: {result} -> {use_next}")


def build_skill_library_v2(scored: pd.DataFrame, causal: pd.DataFrame, stage: pd.DataFrame) -> dict:
    skills = []
    for _, row in causal.head(20).iterrows():
        skills.append({
            "skill_id": f"component_{row['component']}",
            "source": "causal_ablation_ledger",
            "effect_final_score": float(row["effect_final_score"]),
            "best_variant": str(row["best_with"]),
            "main_risk": str(row["main_risk"]),
            "hsa_use": "prefer" if row["effect_final_score"] > 0 else "guard_or_avoid",
        })
    for _, row in stage.iterrows():
        if "hsa_rule" in row:
            skills.append({
                "skill_id": f"stage_{row.get('step', 'unknown')}",
                "source": row.get("source", "stage_feedback"),
                "rule": row.get("hsa_rule"),
                "hsa_use": "stage_feedback_rule",
            })
    return {
        "version": 0.2,
        "generated_at": date.today().isoformat(),
        "skills": skills,
    }


def build_surrogate(scored: pd.DataFrame, config: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    target = config["surrogate"]["target"]
    categorical = config["surrogate"]["features"]["categorical_tags"]
    numeric = config["surrogate"]["features"]["numeric"]
    cols = [c for c in categorical + numeric if c in scored.columns]
    train = scored.dropna(subset=[target]).copy()
    train = train[train["folds"].fillna(0) >= 2].copy()
    if len(train) < 5:
        raise RuntimeError("Not enough scored candidates for Bayesian surrogate")
    X = train[cols]
    y = train[target].astype(float)
    cat_cols = [c for c in categorical if c in cols]
    num_cols = [c for c in numeric if c in cols]
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), num_cols),
    ])
    model = Pipeline([("pre", pre), ("bayes", BayesianRidge())])
    model.fit(X, y)
    pred, std = model.named_steps["bayes"].predict(model.named_steps["pre"].transform(X), return_std=True)
    train_out = train[["source_dataset", "experiment", "variant", "folds", target]].copy()
    train_out["surrogate_pred"] = pred
    train_out["surrogate_std"] = std
    train_out["surrogate_error"] = train_out[target] - train_out["surrogate_pred"]
    train_out = train_out.sort_values("surrogate_pred", ascending=False)

    # Proposed HSA/W1 candidates created from the new top-10 methodology and P4-P12 evidence.
    proposed = pd.DataFrame([
        proposal("HSAv2_pessimistic_multifidelity_gate", "none", "constrained", "none", "none", "direct_weights", 4, 0.10, 1.05, -0.08, 0.010, 0.40),
        proposal("HSAv2_failure_memory_skill_library", "none", "constrained", "none", "none", "direct_weights", 4, 0.10, 1.05, -0.08, 0.010, 0.40),
        proposal("W1a_P4_PMTrader_warmstart", "two_policy", "constrained", "teacher_or_pretrain", "none", "trader_policy", 3, 0.11, 1.10, -0.08, 0.010, 0.35),
        proposal("W1b_P4_P6_soft_action_teacher", "two_policy", "constrained", "teacher_or_pretrain", "none", "trader_policy", 3, 0.11, 1.12, -0.08, 0.010, 0.34),
        proposal("W1c_P4_P6_P9_stability", "two_policy", "constrained", "teacher_or_pretrain", "none", "trader_policy", 3, 0.11, 1.12, -0.075, 0.009, 0.34),
        proposal("W1d_P4_P6_P9_P10_concept_gated_HSA", "two_policy", "constrained", "teacher_or_pretrain", "none", "trader_policy", 3, 0.11, 1.12, -0.075, 0.009, 0.34),
        proposal("W1e_relation_aware_rescorr_trader", "two_policy", "constrained", "teacher_or_pretrain", "relation_aware", "trader_policy", 3, 0.11, 1.10, -0.08, 0.010, 0.35),
        proposal("W1f_autoregressive_simplex_constraints", "two_policy", "constrained", "teacher_or_pretrain", "relation_aware", "trader_policy", 2, 0.11, 1.08, -0.075, 0.010, 0.35),
    ])
    pX = proposed[cols]
    ppred, pstd = model.named_steps["bayes"].predict(model.named_steps["pre"].transform(pX), return_std=True)
    proposed["surrogate_pred"] = ppred
    proposed["surrogate_std"] = pstd
    proposed["surrogate_lower_bound"] = proposed["surrogate_pred"] - 1.0 * proposed["surrogate_std"]
    proposed["surrogate_use"] = np.where(
        proposed["variant"].str.contains("P12", case=False, na=False),
        "behavior_screen_only",
        "rank_for_next_hsa_not_for_direct_promotion",
    )
    return train_out, proposed.sort_values("surrogate_lower_bound", ascending=False)


def proposal(variant, hierarchy_mode, constraint_mode, teacher_mode, relation_mode, execution_mode, folds, ret, sharpe, mdd, turnover, cash):
    return {
        "source_dataset": "proposed_hsa_v2",
        "experiment": variant,
        "variant": variant,
        "hierarchy_mode": hierarchy_mode,
        "constraint_mode": constraint_mode,
        "teacher_mode": teacher_mode,
        "relation_mode": relation_mode,
        "execution_mode": execution_mode,
        "risk_layer": "explicit" if hierarchy_mode in {"two_policy", "hierarchical"} else "implicit",
        "stock_layer": "trader" if execution_mode == "trader_policy" else "flat",
        "topk": "no",
        "pretrain": "yes" if teacher_mode == "teacher_or_pretrain" else "no",
        "ssl": "yes" if "P" in variant else "no",
        "folds": folds,
        "mean_return_pct": ret,
        "mean_sharpe": sharpe,
        "mean_max_drawdown": mdd,
        "mean_turnover_l1_mean": turnover,
        "mean_cash_weight_mean": cash,
    }


def build_promotion_ladder(scored: pd.DataFrame, surrogate_prop: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in scored.head(30).iterrows():
        rows.append({
            "candidate": row["variant"],
            "source": row["source_dataset"],
            "current_evidence": row["evidence_level"],
            "hsa_v2_final_score": row["hsa_v2_final_score"],
            "promotable": bool(row["hsa_v2_promotable"]),
            "next_stage": "stage_feedback" if row["hsa_v2_promotable"] else "quarantine_or_replay_calibration",
            "why": row.get("hsa_v2_warning_tags", ""),
        })
    for _, row in surrogate_prop.head(20).iterrows():
        rows.append({
            "candidate": row["variant"],
            "source": "surrogate_proposal",
            "current_evidence": "E0_proposed",
            "hsa_v2_final_score": row["surrogate_lower_bound"],
            "promotable": False,
            "next_stage": "typed_config_static_sanity_then_policy_forward",
            "why": "surrogate_only_never_direct_promotion",
        })
    return pd.DataFrame(rows)


def write_outputs(outputs: dict[str, object]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, obj in outputs.items():
        path = OUT_DIR / name
        if isinstance(obj, pd.DataFrame):
            obj.to_csv(path, index=False)
        elif isinstance(obj, dict):
            path.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True), encoding="utf-8")
        else:
            path.write_text(str(obj), encoding="utf-8")


def build_report(outputs: dict[str, object]) -> str:
    scored: pd.DataFrame = outputs["candidate_ledger_scored.csv"]  # type: ignore
    failures: pd.DataFrame = outputs["failure_memory.csv"]  # type: ignore
    qd: pd.DataFrame = outputs["quality_diversity_archive.csv"]  # type: ignore
    prop: pd.DataFrame = outputs["surrogate_proposed_candidates.csv"]  # type: ignore
    top = scored.head(10)[["variant", "source_dataset", "folds", "selection_score", "hsa_v2_final_score", "hsa_v2_warning_tags"]]
    lines = [
        "# HSA v2 Full Stack Report",
        "",
        f"Date: {date.today().isoformat()}",
        "",
        "## Implemented Top-10 HSA Improvements",
        "",
        "1. Multi-fidelity ladder: encoded in `hsa_v2_config.yaml` and `promotion_ladder_recommendations.csv`.",
        "2. Pessimistic promotion gate: `hsa_v2_pessimistic_score`, penalties, severe reject tags.",
        "3. Failure-mode memory: `failure_memory.csv` and prioritized replay weights.",
        "4. Skill library: `skill_library_v2.yaml` generated from causal and stage evidence.",
        "5. Quality-diversity archive: best candidate per mechanism/risk niche.",
        "6. Bayesian surrogate: `BayesianRidge` trained on known experiment outcomes.",
        "7. Prioritized failure replay: failure-tag weights and replay instructions.",
        "8. Causal ablation ledger: component effect estimates from existing runs.",
        "9. Stage feedback loop: P4-P12 and registry converted into HSA rules.",
        "10. Typed grammar/schema: allowed/forbidden candidate combinations in config.",
        "",
        "## Top Current Candidates By HSA v2 Final Score",
        "",
        top.to_markdown(index=False),
        "",
        "## Top Failure Modes",
        "",
        failures.head(12).to_markdown(index=False) if not failures.empty else "No failure memory rows.",
        "",
        "## Quality-Diversity Archive Size",
        "",
        f"Elites: {len(qd)}",
        "",
        "## Top Surrogate Proposals",
        "",
        prop.head(10).to_markdown(index=False),
        "",
        "## Caveat",
        "",
        "Surrogate proposals are screening signals only. Promotion still requires the multi-fidelity ladder and conservative gate.",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build full HSA v2 memory, gates, surrogate, and reports.")
    parser.add_argument("--d-stage0-root", default=r"D:\stage0_1")
    parser.add_argument("--max-zips", type=int, default=None)
    args = parser.parse_args()

    config_path = ROOT / "evaluators" / "hsa_v2_config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    ledger = build_candidate_ledger(Path(args.d_stage0_root), max_zips=args.max_zips)
    if ledger.empty:
        raise RuntimeError("No candidate ledger rows found")
    scored = apply_pessimistic_gate(ledger, config)
    failures = build_failure_memory(scored)
    prioritized = build_prioritized_failure_replay(failures)
    qd = build_quality_diversity(scored, config)
    causal = build_causal_ablation_ledger(scored)
    stage = build_stage_feedback_memory()
    skill_library = build_skill_library_v2(scored, causal, stage)
    surrogate_train, surrogate_prop = build_surrogate(scored, config)
    ladder = build_promotion_ladder(scored, surrogate_prop)

    outputs: dict[str, object] = {
        "candidate_ledger_scored.csv": scored,
        "failure_memory.csv": failures,
        "prioritized_failure_replay.csv": prioritized,
        "quality_diversity_archive.csv": qd,
        "causal_ablation_ledger.csv": causal,
        "stage_feedback_memory.csv": stage,
        "skill_library_v2.yaml": skill_library,
        "surrogate_training_fit.csv": surrogate_train,
        "surrogate_proposed_candidates.csv": surrogate_prop,
        "promotion_ladder_recommendations.csv": ladder,
    }
    report = build_report(outputs)
    outputs["HSA_V2_FULL_STACK_REPORT.md"] = report
    write_outputs(outputs)
    print(OUT_DIR)
    print(f"candidates={len(scored)} failures={len(failures)} qd_elites={len(qd)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


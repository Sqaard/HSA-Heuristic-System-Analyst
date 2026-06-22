from __future__ import annotations

import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
DATA = ROOT / "data"
OUT = DATA / "hsa_stage_loop"


FAILURE_PENALTIES = {
    "buy_router": 0.06,
    "sell_side_weak": 0.06,
    "cash_lock_in": 0.05,
    "cash_drag_risk": 0.05,
    "cash_not_defensive": 0.05,
    "high_turnover": 0.06,
    "high_turnover_low_conviction": 0.08,
    "churn_primitives_underperform": 0.08,
    "risk_up_when_vix_up": 0.07,
    "teacher_bc_not_enough": 0.04,
    "synthetic_lob_model_risk": 0.04,
    "stage4_in_sample_only": 0.03,
    "needs_frozen_test_stage4": 0.05,
    "p12_pnl_oracle_misuse": 0.12,
    "teacher_leakage_risk": 0.15,
}

POSITIVE_TAG_BONUSES = {
    "market_axis_strong": 0.03,
    "stress_defensive_but_lags_bull": 0.01,
    "viable_joint_policy": 0.02,
    "execution_only_not_final_portfolio_model": -0.02,
}


@dataclass(frozen=True)
class SSLMemory:
    p4_best_q_target: float = math.nan
    p4_best_tracking_l1: float = math.nan
    p6_val_action_nmi: float = math.nan
    p9_val_aug_cosine: float = math.nan
    p9_val_teacher_retrieval: float = math.nan
    p10_val_auc: float = math.nan
    p10_val_f1: float = math.nan
    p12_mean_behavior_improvement: float = math.nan
    p12_best_behavior_improvement: float = math.nan


def safe_read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def safe_float(value: object, default: float = math.nan) -> float:
    try:
        out = float(value)
    except Exception:
        return default
    return out if math.isfinite(out) else default


def clip01(x: float) -> float:
    if not math.isfinite(x):
        return 0.0
    return float(min(1.0, max(0.0, x)))


def norm_key(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def tag_set(*values: object) -> set[str]:
    text = " ".join("" if v is None else str(v) for v in values).lower()
    raw = re.split(r"[^a-z0-9]+", text)
    tags = {t for t in raw if t}
    phrase_tags = {
        "p4": ["p4", "warmstart", "warm_start", "pm_trader"],
        "p6": ["p6", "ema", "soft_action"],
        "p9": ["p9", "stability", "contrastive"],
        "p10": ["p10", "concept"],
        "p12": ["p12", "latent", "world_model"],
        "r6c": ["r6c", "chrl"],
        "trader": ["trader", "two_policy", "pm"],
        "topk": ["topk", "top5", "top8", "sell12"],
        "rescorr": ["rescorr", "relation", "graph"],
        "lob": ["lob", "order_book", "dlob", "synthlob"],
    }
    for name, needles in phrase_tags.items():
        if any(n in text for n in needles):
            tags.add(name)
    return tags


def first_existing(paths: Iterable[Path]) -> Path | None:
    for path in paths:
        if path.exists():
            return path
    return None


def load_ssl_memory() -> SSLMemory:
    p4 = safe_read_csv(PROJECT / "reports" / "pretrain" / "w1_p4_pm_trader_warmstart_20260611" / "aggregate_comparison.csv")
    p6 = safe_read_csv(PROJECT / "reports" / "pretrain" / "p6_ema_teacher_trader_pretrain_20260611" / "p6_run_summary.csv")
    p9 = safe_read_csv(PROJECT / "reports" / "pretrain" / "p9_primitive_stability_contrastive_20260611" / "p9_run_summary.csv")
    p10 = safe_read_csv(PROJECT / "reports" / "pretrain" / "p10_concept_alignment_20260611" / "p10_run_summary.csv")
    p12 = safe_read_csv(PROJECT / "reports" / "pretrain" / "p12_latent_policy_forward_20260611" / "p12_residual_v2_target_rmse_improvements.csv")

    if not p4.empty:
        best = p4.sort_values("tracking_l1_mean", ascending=True).head(1)
        p4_q = safe_float(best["q_target_mean"].iloc[0])
        p4_tracking = safe_float(best["tracking_l1_mean"].iloc[0])
    else:
        p4_q = math.nan
        p4_tracking = math.nan

    if not p12.empty and "target" in p12.columns:
        target = p12["target"].astype(str)
        behavior_mask = target.str.contains(
            r"trade_|action_chunk_|cash_trade_delta|risk_stress|recovery_score|confidence_|q_scheduled|incremental_topk_buy_filled",
            regex=True,
        )
        # `incremental_topk_sell_filled` is an extremely sparse target in the
        # current P12 run and dominates the mean with a misleading negative
        # outlier. Keep it out of the generic behavior screen; inspect it
        # separately when sell-side candidates are evaluated.
        behavior_mask &= ~target.eq("incremental_topk_sell_filled")
        p12_behavior = p12.loc[behavior_mask].copy()
    else:
        p12_behavior = pd.DataFrame()

    return SSLMemory(
        p4_best_q_target=p4_q,
        p4_best_tracking_l1=p4_tracking,
        p6_val_action_nmi=safe_float(p6.get("validation_nmi_action_code_next5d", pd.Series(dtype=float)).mean()),
        p9_val_aug_cosine=safe_float(p9.get("validation_positive_aug_cosine", pd.Series(dtype=float)).mean()),
        p9_val_teacher_retrieval=safe_float(p9.get("validation_retrieval_same_teacher_code", pd.Series(dtype=float)).mean()),
        p10_val_auc=safe_float(p10.get("validation_mean_auc", pd.Series(dtype=float)).mean()),
        p10_val_f1=safe_float(p10.get("validation_mean_f1", pd.Series(dtype=float)).mean()),
        p12_mean_behavior_improvement=safe_float(p12_behavior.get("improvement", pd.Series(dtype=float)).mean()),
        p12_best_behavior_improvement=safe_float(p12_behavior.get("improvement", pd.Series(dtype=float)).max()),
    )


def load_candidate_pool(max_grid_candidates: int) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []

    accuracy = safe_read_csv(DATA / "hsa_v2_accuracy" / "candidate_ledger_accuracy_scored.csv")
    if not accuracy.empty:
        acc = accuracy.copy()
        acc["candidate"] = acc["variant"]
        acc["pool_source"] = "completed_accuracy_ledger"
        acc["base_evidence_score"] = pd.to_numeric(acc["hsa_v2_accuracy_score"], errors="coerce")
        acc["base_conservative_score"] = pd.to_numeric(acc["hsa_v2_conservative_score"], errors="coerce")
        frames.append(acc)

    proposed = safe_read_csv(DATA / "hsa_v2" / "surrogate_proposed_candidates.csv")
    if not proposed.empty:
        prop = proposed.copy()
        prop["candidate"] = prop["variant"]
        prop["pool_source"] = "bare_hsa_v2_surrogate"
        prop["base_evidence_score"] = pd.to_numeric(prop["surrogate_lower_bound"], errors="coerce")
        prop["base_conservative_score"] = prop["base_evidence_score"]
        frames.append(prop)

    grid = safe_read_csv(DATA / "current_stage0_1" / "t1_twolevel_full_hsa_grid.csv")
    if not grid.empty:
        g = grid.copy()
        g["candidate"] = g["candidate_name"]
        g["variant"] = g["candidate_name"]
        g["pool_source"] = "bare_t1_grid"
        g["base_evidence_score"] = pd.to_numeric(g["hsa_score"], errors="coerce")
        g["base_conservative_score"] = pd.to_numeric(g["pessimistic_score"], errors="coerce")
        g = g.sort_values("base_conservative_score", ascending=False).head(max_grid_candidates)
        frames.append(g)

    if not frames:
        return pd.DataFrame()
    pool = pd.concat(frames, ignore_index=True, sort=False)
    pool["candidate_key"] = pool["candidate"].map(norm_key)
    return pool


def load_stage_feedback() -> pd.DataFrame:
    paths = [
        DATA / "current_stage0_1" / "stage_feedback_registry.csv",
        DATA / "hsa_v2" / "stage_feedback_memory.csv",
    ]
    frames = []
    for path in paths:
        df = safe_read_csv(path)
        if not df.empty:
            df["stage_feedback_source_path"] = str(path)
            frames.append(df)
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True, sort=False)
    source_col = "source_model" if "source_model" in out.columns else "source_experiment"
    out["candidate_key"] = out[source_col].fillna(out.get("source_experiment", "")).map(norm_key)
    return out


def is_real_r6c_rollout(candidate: str, pool_source: str) -> bool:
    key = norm_key(candidate)
    return pool_source == "completed_accuracy_ledger" and key.startswith(
        "r6c_root_k20_stock_k5_pd_mild_slice_group_riskaware"
    )


def find_stage_artifacts(candidate: str, *, allow_r6c_family_fallback: bool = False) -> dict[str, str]:
    key = norm_key(candidate)
    artifacts = {}
    stage_roots = {
        "stage1": PROJECT / "artifacts" / "stage1",
        "stage2": PROJECT / "artifacts" / "stage2",
        "stage3": PROJECT / "artifacts" / "stage3",
        "stage4": PROJECT / "artifacts" / "stage4",
        "action_vq": PROJECT / "artifacts" / "action_vq",
    }
    for stage, root in stage_roots.items():
        if not root.exists():
            continue
        candidates = []
        for path in root.iterdir():
            if not path.is_dir():
                continue
            pkey = norm_key(path.name)
            if key in pkey or pkey in key or (allow_r6c_family_fallback and "r6c" in key and "r6c" in pkey):
                candidates.append(path)
        if candidates:
            artifacts[stage] = str(sorted(candidates, key=lambda p: len(p.name))[0])
    return artifacts


def summarize_stage_feedback(row: pd.Series, stage_row: pd.Series | None) -> dict[str, object]:
    if stage_row is None:
        return {
            "stage_feedback_available": False,
            "stage1_score": 0.0,
            "stage4_score": 0.0,
            "stage_feedback_tags": "",
            "stage_feedback_action": "",
        }

    util = safe_float(stage_row.get("stage1_utilization", stage_row.get("utilization")))
    perplexity = safe_float(stage_row.get("stage1_perplexity", stage_row.get("perplexity")))
    nmi = safe_float(stage_row.get("stage1_cross_fold_nmi", stage_row.get("fold_code_nmi")))
    run = safe_float(stage_row.get("stage1_median_run_length", stage_row.get("median_run_length")))
    stage1_score = 0.0
    if math.isfinite(util):
        stage1_score += 0.25 * clip01(util)
    if math.isfinite(perplexity):
        stage1_score += 0.25 * clip01(perplexity / 8.0)
    if math.isfinite(nmi):
        stage1_score += 0.30 * clip01(nmi)
    if math.isfinite(run):
        stage1_score += 0.20 * clip01(min(run, 20.0) / 20.0)

    ret = safe_float(stage_row.get("mean_return"))
    sharpe = safe_float(stage_row.get("annualized_sharpe"))
    cash = safe_float(stage_row.get("mean_cash"))
    turnover = safe_float(stage_row.get("mean_turnover_l1"))
    pnl_score = 0.0
    if math.isfinite(sharpe):
        pnl_score += 0.45 * clip01((sharpe + 0.5) / 2.0)
    if math.isfinite(ret):
        pnl_score += 0.30 * clip01((ret + 0.02) / 0.18)
    if math.isfinite(cash):
        pnl_score += 0.10 * (1.0 - clip01(abs(cash - 0.35) / 0.65))
    if math.isfinite(turnover):
        pnl_score += 0.15 * (1.0 - clip01(turnover / 0.05))

    tags = str(stage_row.get("failure_tags", "")) + ";" + str(stage_row.get("feedback_tags", ""))
    penalty = sum(value for tag, value in FAILURE_PENALTIES.items() if tag in tags)
    bonus = sum(value for tag, value in POSITIVE_TAG_BONUSES.items() if tag in tags)
    return {
        "stage_feedback_available": True,
        "stage1_score": clip01(stage1_score),
        "stage4_score": clip01(pnl_score + bonus - penalty),
        "stage_feedback_tags": tags.strip(";"),
        "stage_feedback_action": str(stage_row.get("hsa_action", "")),
    }


def pretrain_score(tags: set[str], ssl: SSLMemory) -> tuple[float, str]:
    score = 0.0
    reasons = []
    if "p4" in tags or "warmstart" in tags or "r6c" in tags:
        track_good = 1.0 - clip01(safe_float(ssl.p4_best_tracking_l1, 0.25) / 0.25)
        q_good = 1.0 - clip01(abs(safe_float(ssl.p4_best_q_target, 0.5) - 0.80) / 0.50)
        score += 0.35 * (0.6 * track_good + 0.4 * q_good)
        reasons.append("P4_PM_Trader_warmstart")
    if "p6" in tags or "soft_action" in tags or "ssl" in tags:
        score += 0.20 * clip01(safe_float(ssl.p6_val_action_nmi, 0.0) / 0.60)
        reasons.append("P6_soft_action_teacher")
    if "p9" in tags or "stability" in tags:
        score += 0.20 * clip01(safe_float(ssl.p9_val_teacher_retrieval, 0.0))
        reasons.append("P9_stability_memory")
    if "p10" in tags or "concept" in tags:
        score += 0.15 * (0.5 * clip01(safe_float(ssl.p10_val_auc, 0.0)) + 0.5 * clip01(safe_float(ssl.p10_val_f1, 0.0)))
        reasons.append("P10_concept_tags")
    if "p12" in tags or "latent" in tags:
        score += 0.10 * clip01(safe_float(ssl.p12_mean_behavior_improvement, 0.0) / 0.25)
        reasons.append("P12_behavior_screen")
    if not reasons and ("trader" in tags or "two_policy" in tags):
        score += 0.08
        reasons.append("generic_trader_pretrain_recommended")
    return clip01(score), ";".join(reasons)


def concept_score(tags: set[str], ssl: SSLMemory) -> float:
    if "p10" in tags or "concept" in tags or "ssl" in tags or "trader" in tags:
        return clip01(0.5 * safe_float(ssl.p10_val_auc, 0.0) + 0.5 * safe_float(ssl.p10_val_f1, 0.0))
    return 0.0


def p12_behavior_score(tags: set[str], ssl: SSLMemory) -> float:
    if "p12" in tags or "latent" in tags or "trader" in tags or "ssl" in tags:
        return clip01(safe_float(ssl.p12_mean_behavior_improvement, 0.0) / 0.25)
    return 0.0


def candidate_failure_penalty(row: pd.Series, tags: set[str], stage_tags: str) -> tuple[float, str]:
    text = " ".join(str(row.get(col, "")) for col in ["risk_tags", "hsa_v2_warning_tags", "hsa_v2_accuracy_warning", "component_tags"])
    text = f"{text};{stage_tags}".lower()
    active = []
    penalty = 0.0
    for tag, value in FAILURE_PENALTIES.items():
        if tag in text:
            penalty += value
            active.append(tag)
    if "topk" in tags and "entropy" in text:
        penalty += 0.04
        active.append("topk_entropy_conflict")
    if "p12" in tags and "pnl" in text:
        penalty += FAILURE_PENALTIES["p12_pnl_oracle_misuse"]
        active.append("p12_pnl_oracle_misuse")
    return penalty, ";".join(sorted(set(active)))


def stage_coverage(
    candidate: str,
    stage_summary: dict[str, object],
    artifacts: dict[str, str],
    tags: set[str],
    *,
    pool_source: str,
) -> dict[str, object]:
    coverage = {
        "has_pretrain_candidate": bool(tags & {"p4", "p6", "p9", "p10", "p12", "r6c", "trader"}),
        "has_stage1": bool(stage_summary.get("stage_feedback_available")) or "stage1" in artifacts,
        "has_stage2": bool(stage_summary.get("stage_feedback_available")) or "stage2" in artifacts,
        "has_stage3_concepts": "p10" in tags or "stage3" in artifacts or "concept" in tags,
        "has_stage4_pnl_feedback": bool(stage_summary.get("stage4_score", 0.0) > 0) or "stage4" in artifacts,
        "has_stage5_9_or_p12": bool(tags & {"p9", "p12"}) or "action_vq" in artifacts,
    }
    coverage["stage_coverage_count"] = int(sum(bool(v) for v in coverage.values()))
    missing = [k.removeprefix("has_") for k, v in coverage.items() if k.startswith("has_") and not v]
    coverage["missing_stage_evidence"] = ";".join(missing)
    if pool_source.startswith("bare_") and ("stage1" in missing or "stage4_pnl_feedback" in missing):
        next_step = "short_proxy_or_smoke_ppo_to_generate_hidden_action_logs"
    elif "stage1" in missing:
        next_step = "extract_hidden_actions_then_stage1_codebook"
    elif "stage4_pnl_feedback" in missing:
        next_step = "run_primitive_pnl_behavior_feedback"
    elif "stage5_9_or_p12" in missing:
        next_step = "run_p9_p12_behavior_screen"
    else:
        next_step = "eligible_for_hsa_score_or_short_ppo"
    coverage["next_cheapest_stage_step"] = next_step
    return coverage


def score_candidates(pool: pd.DataFrame, stage_feedback: pd.DataFrame, ssl: SSLMemory) -> tuple[pd.DataFrame, pd.DataFrame]:
    stage_by_key: dict[str, pd.Series] = {}
    if not stage_feedback.empty:
        for _, row in stage_feedback.iterrows():
            key = str(row.get("candidate_key", ""))
            if key and key not in stage_by_key:
                stage_by_key[key] = row

    rows = []
    coverage_rows = []
    for _, row in pool.iterrows():
        candidate = str(row.get("candidate", row.get("variant", "")))
        pool_source = str(row.get("pool_source", ""))
        tags = tag_set(
            candidate,
            row.get("component_tags", ""),
            row.get("teacher_mode", ""),
            row.get("pretrain_profile", ""),
            row.get("execution_mode", ""),
            row.get("risk_tags", ""),
        )
        key = str(row.get("candidate_key", norm_key(candidate)))
        stage_row = stage_by_key.get(key)
        # R6c stages use a shortened artifact prefix; match by family tag as fallback.
        if stage_row is None and is_real_r6c_rollout(candidate, pool_source):
            for skey, srow in stage_by_key.items():
                if "r6c" in skey:
                    stage_row = srow
                    break
        artifacts = find_stage_artifacts(
            candidate,
            allow_r6c_family_fallback=is_real_r6c_rollout(candidate, pool_source),
        )
        stage_summary = summarize_stage_feedback(row, stage_row)
        pre_score, pre_reasons = pretrain_score(tags, ssl)
        concept = concept_score(tags, ssl)
        behavior = p12_behavior_score(tags, ssl)
        stage1 = safe_float(stage_summary.get("stage1_score"), 0.0)
        stage4 = safe_float(stage_summary.get("stage4_score"), 0.0)
        penalty, penalty_tags = candidate_failure_penalty(row, tags, str(stage_summary.get("stage_feedback_tags", "")))
        coverage = stage_coverage(candidate, stage_summary, artifacts, tags, pool_source=pool_source)
        coverage_bonus = 0.015 * safe_float(coverage["stage_coverage_count"], 0.0)
        if pool_source.startswith("bare_"):
            base = safe_float(row.get("base_conservative_score", row.get("base_evidence_score")), 0.0)
            base_weight = 0.48
        else:
            base = safe_float(row.get("base_evidence_score", row.get("base_conservative_score")), 0.0)
            base_weight = 0.52
        if not math.isfinite(base):
            base = safe_float(row.get("base_evidence_score"), 0.0)
        if not math.isfinite(base):
            base = safe_float(row.get("base_conservative_score"), 0.0)
        if not math.isfinite(base):
            base = 0.0
        stage_loop_score = clip01(
            base_weight * clip01(base)
            + 0.16 * pre_score
            + 0.11 * stage1
            + 0.12 * stage4
            + 0.07 * concept
            + 0.06 * behavior
            + coverage_bonus
            - penalty
        )
        promotion = "reject"
        if (not pool_source.startswith("bare_")) and stage_summary.get("stage_feedback_available") and stage_loop_score >= 0.55:
            promotion = "stage_backed_reference_or_teacher"
        elif stage_loop_score >= 0.70 and coverage["stage_coverage_count"] >= 4 and penalty < 0.10:
            promotion = "short_ppo_or_full_fold_candidate"
        elif stage_loop_score >= 0.60:
            promotion = "needs_missing_stage_evidence"
        elif pool_source.startswith("bare_") and stage_loop_score >= 0.42:
            promotion = "screened_for_short_proxy_trace"
        elif stage_loop_score >= 0.50:
            promotion = "keep_as_hypothesis"

        out = {
            "candidate": candidate,
            "pool_source": row.get("pool_source", ""),
            "base_evidence_score": safe_float(row.get("base_evidence_score")),
            "base_conservative_score": safe_float(row.get("base_conservative_score")),
            "stage_loop_score": stage_loop_score,
            "promotion_decision": promotion,
            "pretrain_readiness_score": pre_score,
            "pretrain_reasons": pre_reasons,
            "stage1_primitive_score": stage1,
            "stage4_pnl_behavior_score": stage4,
            "concept_alignment_score": concept,
            "p12_behavior_screen_score": behavior,
            "failure_penalty": penalty,
            "failure_penalty_tags": penalty_tags,
            "stage_feedback_available": stage_summary.get("stage_feedback_available", False),
            "stage_feedback_action": stage_summary.get("stage_feedback_action", ""),
            "stage_feedback_tags": stage_summary.get("stage_feedback_tags", ""),
            "next_cheapest_stage_step": coverage["next_cheapest_stage_step"],
            "missing_stage_evidence": coverage["missing_stage_evidence"],
            "artifact_stage1": artifacts.get("stage1", ""),
            "artifact_stage2": artifacts.get("stage2", ""),
            "artifact_stage3": artifacts.get("stage3", ""),
            "artifact_stage4": artifacts.get("stage4", ""),
            "artifact_action_vq": artifacts.get("action_vq", ""),
        }
        rows.append(out)
        coverage_rows.append({"candidate": candidate, **coverage, **artifacts})
    scored = pd.DataFrame(rows).sort_values("stage_loop_score", ascending=False)
    coverage_df = pd.DataFrame(coverage_rows)
    return scored, coverage_df


def write_report(scored: pd.DataFrame, coverage: pd.DataFrame, ssl: SSLMemory) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines = [
        "# HSA Stage Feedback Loop",
        "",
        "## Purpose",
        "",
        "Automate the loop from a bare candidate idea to pretrain/primitive evidence and back into HSA scoring.",
        "",
        "## SSL Memory Used",
        "",
        f"- P4 best q_target: {ssl.p4_best_q_target:.4f}; tracking_l1: {ssl.p4_best_tracking_l1:.4f}",
        f"- P6 validation action-code NMI: {ssl.p6_val_action_nmi:.4f}",
        f"- P9 validation augmented cosine: {ssl.p9_val_aug_cosine:.4f}; teacher retrieval: {ssl.p9_val_teacher_retrieval:.4f}",
        f"- P10 validation AUC: {ssl.p10_val_auc:.4f}; F1: {ssl.p10_val_f1:.4f}",
        f"- P12 mean behavior RMSE improvement: {ssl.p12_mean_behavior_improvement:.4f}; best target improvement: {ssl.p12_best_behavior_improvement:.4f}",
        "",
        "## Top Candidates By Stage Loop Score",
        "",
        scored.head(25)[
            [
                "candidate",
                "pool_source",
                "stage_loop_score",
                "promotion_decision",
                "base_conservative_score",
                "pretrain_readiness_score",
                "stage1_primitive_score",
                "stage4_pnl_behavior_score",
                "failure_penalty_tags",
                "next_cheapest_stage_step",
            ]
        ].to_markdown(index=False),
        "",
        "## Bare Idea Handling",
        "",
        "For candidates without completed PPO results, the loop uses surrogate/pessimistic HSA scores plus P4/P6/P9/P10/P12 priors. It does not treat P12 as a P&L oracle. Missing Stage 1-9 evidence becomes an explicit next-step requirement.",
        "",
        "## Coverage Summary",
        "",
        coverage[[
            "candidate",
            "stage_coverage_count",
            "missing_stage_evidence",
            "next_cheapest_stage_step",
        ]].head(30).to_markdown(index=False),
        "",
        "## Operational Rule",
        "",
        "Use this loop before spending Huawei budget on a fresh PPO idea. Promote only candidates that either have real validation evidence or a clear missing-stage plan with no forbidden shortcut.",
    ]
    (OUT / "HSA_STAGE_FEEDBACK_LOOP_REPORT.md").write_text("\n".join(lines), encoding="utf-8")


def write_bare_idea_template() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    template = pd.DataFrame(
        [
            {
                "candidate": "W_next_short_name",
                "proposal_text": "one sentence mechanism change",
                "hierarchy_mode": "two_policy",
                "constraint_mode": "constrained",
                "teacher_mode": "teacher_or_pretrain",
                "relation_mode": "none|rescorr|learned_graph",
                "execution_mode": "trader_policy|topk_flow|direct_weights",
                "pretrain_profile": "p4_pm_trader+p6_soft_action+p9_stability+p10_concepts",
                "expected_failure_tags": "buy_router;sell_side_weak",
                "base_evidence_score": "",
                "base_conservative_score": "",
            }
        ]
    )
    template.to_csv(OUT / "bare_idea_template.csv", index=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run HSA pretrain -> Stage 1-9 -> HSA feedback loop.")
    parser.add_argument("--max-grid-candidates", type=int, default=500, help="Top T1 grid candidates to include.")
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    ssl = load_ssl_memory()
    pool = load_candidate_pool(args.max_grid_candidates)
    if pool.empty:
        raise SystemExit("No HSA candidate pool found.")
    stage_feedback = load_stage_feedback()
    scored, coverage = score_candidates(pool, stage_feedback, ssl)

    scored.to_csv(OUT / "stage_loop_candidate_scores.csv", index=False)
    coverage.to_csv(OUT / "stage_loop_stage_coverage.csv", index=False)
    scored[scored["stage_feedback_available"]].to_csv(OUT / "stage_loop_feedback_memory.csv", index=False)
    scored[scored["promotion_decision"].ne("reject")].to_csv(OUT / "stage_loop_promotions.csv", index=False)
    write_bare_idea_template()
    write_report(scored, coverage, ssl)

    print(f"Wrote HSA stage feedback loop outputs to {OUT}")
    print(scored.head(12)[["candidate", "pool_source", "stage_loop_score", "promotion_decision", "next_cheapest_stage_step"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

KNOWN_FAILURE_TAGS = [
    "buy_router",
    "sell_side_weak",
    "trigger_spam",
    "cash_lock_in",
    "replay_optimism",
    "group_quality_overfit",
    "high_turnover",
    "hidden_constraint_manager",
    "methodology_mismatch",
    "teacher_leakage_risk",
    "auxiliary_overfit",
    "stage_feedback_contradiction",
    "primitive_loss_mode",
    "metric_proxy_mismatch",
    "smoke_truth_mismatch",
    "gate_too_loose",
    "gate_too_strict",
]

KEYWORD_TAGS = {
    "buy_router": ["buy-router", "buy router", "buy_requested", "sell_requested"],
    "sell_side_weak": ["weak sell", "sell-side", "sell side", "sell_requested"],
    "cash_lock_in": ["cash lock", "cash_lock", "cash drag"],
    "replay_optimism": ["replay optimism", "overpredict", "overpredicted", "replay looked promising"],
    "group_quality_overfit": ["group-quality", "group quality", "rescorr"],
    "trigger_spam": ["trigger spam", "recovery spam", "effective k"],
    "hidden_constraint_manager": ["projection crutch", "hidden portfolio manager", "controller does"],
    "stage_feedback_contradiction": ["stage feedback contradiction", "primitive loses", "stage 4"],
    "teacher_leakage_risk": ["leakage", "future label", "train-only teacher"],
}


def read_text(path: Path) -> str:
    if path.suffix.lower() in {".csv", ".tsv"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    return path.read_text(encoding="utf-8", errors="ignore")


def infer_tags(text: str) -> list[str]:
    lower = text.lower()
    tags: list[str] = []
    for tag, needles in KEYWORD_TAGS.items():
        if any(needle in lower for needle in needles):
            tags.append(tag)
    return sorted(set(tags))


def extract_metric_lines(text: str, limit: int = 40) -> list[str]:
    patterns = [
        r"sharpe",
        r"drawdown|mdd|max_dd",
        r"return",
        r"turnover",
        r"cash",
        r"selection_score",
        r"replay",
        r"truth",
        r"stage",
        r"primitive",
        r"buy",
        r"sell",
    ]
    regex = re.compile("|".join(patterns), re.IGNORECASE)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and regex.search(stripped):
            lines.append(stripped[:220])
        if len(lines) >= limit:
            break
    return lines


def evidence_level_from_args(args: argparse.Namespace, text: str) -> str:
    if args.evidence_level:
        return args.evidence_level
    lower = text.lower()
    if (
        ("frozen test confirms" in lower or "out-of-sample-backed" in lower)
        and "in_sample_only" not in lower
        and "needs_frozen_test" not in lower
        and "needs frozen test" not in lower
    ):
        return "E5_out_of_sample"
    if "stage 4" in lower or "primitive p&l" in lower or "stage feedback" in lower:
        return "E4_stage_feedback"
    if "fold_2018" in lower and "fold_2021" in lower:
        return "E3_full_folds"
    if "short" in lower or "smoke" in lower:
        return "E2_short_run"
    if "replay" in lower or "policy-forward" in lower:
        return "E1_replay"
    return "E0_anecdote"


def build_report(args: argparse.Namespace) -> str:
    source_paths = [Path(p).resolve() for p in args.inputs]
    chunks = []
    missing = []
    for path in source_paths:
        if path.exists():
            chunks.append(f"\n\n--- SOURCE: {path} ---\n" + read_text(path))
        else:
            missing.append(path)

    full_text = "\n".join(chunks)
    tags = infer_tags(full_text)
    metric_lines = extract_metric_lines(full_text)
    evidence_level = evidence_level_from_args(args, full_text)

    today = date.today().isoformat()
    case_id = args.case_id
    baseline = args.baseline or "TBD"
    candidate = args.candidate or "TBD"

    lines = [
        f"# SkillLens Audit: {case_id}",
        "",
        f"Date: {today}",
        f"Trigger: {args.trigger}",
        f"Evidence level: {evidence_level}",
        "",
        "## Baseline",
        "",
        baseline,
        "",
        "## Candidate / Family",
        "",
        candidate,
        "",
        "## Evidence Used",
        "",
    ]

    for path in source_paths:
        status = "FOUND" if path.exists() else "MISSING"
        lines.append(f"- {status}: `{path}`")

    if missing:
        lines += ["", "Missing sources must be resolved or listed as caveats before promotion."]

    lines += [
        "",
        "## Observed Delta",
        "",
        "Metric-bearing lines extracted for review:",
        "",
    ]
    lines += [f"- {line}" for line in metric_lines] if metric_lines else ["- TBD"]

    lines += [
        "",
        "## Failure Tags",
        "",
    ]
    lines += [f"- `{tag}`" for tag in tags] if tags else ["- TBD"]

    lines += [
        "",
        "## Useful Procedures",
        "",
        "- TBD",
        "",
        "## Neutral Procedures",
        "",
        "- TBD",
        "",
        "## Harmful Procedures",
        "",
        "- TBD",
        "",
        "## Replay vs Truth Assessment",
        "",
        "- TBD",
        "",
        "## Stage Feedback Assessment",
        "",
        "- TBD",
        "",
        "## Proposed Skill Deltas",
        "",
        "- TBD",
        "",
        "## Proposed Gate Deltas",
        "",
        "- TBD",
        "",
        "## Do Not Change",
        "",
        "- Do not weaken train/validation/test leakage rules.",
        "- Do not promote replay-only winners without conservative gate evidence.",
        "",
        "## Confidence Level",
        "",
        evidence_level,
        "",
        "## Next SkillOpt Candidate",
        "",
        "- TBD",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a SkillLens audit scaffold from HSA evidence files.")
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--trigger", required=True)
    parser.add_argument("--baseline")
    parser.add_argument("--candidate")
    parser.add_argument("--evidence-level", choices=[
        "E0_anecdote",
        "E1_replay",
        "E2_short_run",
        "E3_full_folds",
        "E4_stage_feedback",
        "E5_out_of_sample",
    ])
    parser.add_argument("--input", dest="inputs", action="append", required=True)
    parser.add_argument("--out")
    args = parser.parse_args()

    report = build_report(args)
    if args.out:
        out = Path(args.out)
    else:
        out = ROOT / "records" / "audits" / f"AUDIT_{date.today():%Y%m%d}_{args.case_id}_skilllens.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def save_ranker_accuracy() -> None:
    e1 = pd.read_csv(ROOT / "data" / "hsa_v2_accuracy" / "e1_e12_accuracy_metrics.csv")
    loo = pd.read_csv(ROOT / "data" / "hsa_v2_accuracy" / "calibrated_loo_metrics.csv")
    calibrated = loo.loc[loo["model"].eq("bayesian_ridge")].copy()
    calibrated["model"] = "calibrated_bayesian_ridge"
    rows = pd.concat([e1, calibrated], ignore_index=True)
    rows = rows[rows["model"].isin([
        "old_component_prior",
        "hsa_v2_conservative",
        "hsa_v2_pessimistic",
        "calibrated_bayesian_ridge",
    ])]
    labels = {
        "old_component_prior": "Old prior",
        "hsa_v2_conservative": "HSA conservative",
        "hsa_v2_pessimistic": "HSA pessimistic",
        "calibrated_bayesian_ridge": "Calibrated metadata",
    }
    rows["label"] = rows["model"].map(labels)
    colors = ["#9ca3af", "#6366f1", "#4338ca", "#16a34a"]

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    bars = ax.bar(rows["label"], rows["spearman"], color=colors[: len(rows)])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Spearman rank correlation")
    ax.set_title("HSA ranks candidate quality much better than the old prior")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    for bar, value in zip(bars, rows["spearman"]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.025, f"{value:.3f}",
                ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(ASSETS / "hsa_ranker_accuracy.png", dpi=180)
    plt.close(fig)


def save_failure_modes() -> None:
    rows = pd.read_csv(ROOT / "data" / "hsa_v2" / "failure_memory.csv").head(8)
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.barh(rows["failure_tag"][::-1], rows["occurrences"][::-1], color="#ef4444")
    ax.set_xlabel("Occurrences in HSA memory")
    ax.set_title("Failure memory: repeated traps HSA must catch")
    ax.grid(axis="x", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ASSETS / "hsa_failure_modes.png", dpi=180)
    plt.close(fig)


def save_stage_loop() -> None:
    rows = pd.read_csv(ROOT / "data" / "hsa_stage_loop" / "stage_loop_candidate_scores.csv").head(8)
    short = rows[["candidate", "stage_loop_score", "promotion_decision"]].copy()
    short["candidate_short"] = short["candidate"].str.replace("_root_K20_stock_K5_PD_", "_", regex=False)
    short["candidate_short"] = short["candidate_short"].str.slice(0, 34)

    fig, ax = plt.subplots(figsize=(9.0, 4.6))
    ax.barh(short["candidate_short"][::-1], short["stage_loop_score"][::-1], color="#0ea5e9")
    ax.set_xlabel("Stage-loop score")
    ax.set_title("Stage feedback routes candidates to the next cheapest test")
    ax.grid(axis="x", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ASSETS / "hsa_stage_loop_top_candidates.png", dpi=180)
    plt.close(fig)


def main() -> None:
    save_ranker_accuracy()
    save_failure_modes()
    save_stage_loop()
    print(f"Figures written to {ASSETS}")


if __name__ == "__main__":
    main()


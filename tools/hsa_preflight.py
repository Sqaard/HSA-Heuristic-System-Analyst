from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_DIRS = [
    ROOT
    / "artifacts"
    / "stage0_1"
    / "R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1",
    ROOT
    / "artifacts"
    / "stage0_1"
    / "R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1",
    ROOT / "artifacts" / "stage0_1" / "R3_root_K20_PD_confidence_slice_residual_stock_v1",
]
DEFAULT_RESCORR_DIR = ROOT / "artifacts" / "stage0_1" / "e9_rescorr_groups_compact"
DEFAULT_OUTPUT_DIR = ROOT / "reports" / "r_k_window_analysis" / "hsa_policy_forward_search_loop_v1"


def fail(message: str) -> None:
    print(f"[FAIL] {message}")


def ok(message: str) -> None:
    print(f"[OK] {message}")


def warn(message: str) -> None:
    print(f"[WARN] {message}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight checks for the first HSA policy-forward loop.")
    parser.add_argument("--input-dirs", nargs="+", type=Path, default=DEFAULT_INPUT_DIRS)
    parser.add_argument("--e9-rescorr-dir", type=Path, default=DEFAULT_RESCORR_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    errors = 0

    for input_dir in args.input_dirs:
        if not input_dir.exists():
            fail(f"Input directory does not exist: {input_dir}")
            errors += 1
            continue
        zips = sorted(input_dir.glob("*.zip"))
        if not zips:
            fail(f"No zip files found in input directory: {input_dir}")
            errors += 1
        else:
            ok(f"{input_dir.name}: {len(zips)} zip files")

    if not args.e9_rescorr_dir.exists():
        fail(f"Rescorr group directory does not exist: {args.e9_rescorr_dir}")
        errors += 1
    else:
        missing_folds = []
        for fold in ["fold_2018", "fold_2019", "fold_2020", "fold_2021"]:
            path = args.e9_rescorr_dir / f"cluster_assignments_{fold}.csv"
            if not path.exists():
                missing_folds.append(fold)
        if missing_folds:
            fail(f"Missing rescorr group files for: {', '.join(missing_folds)}")
            errors += 1
        else:
            ok("Rescorr group files found for folds 2018-2021")

    for path in [
        ROOT / "HS" / "data" / "external_stage0_1" / "variant_aggregate.csv",
        ROOT / "HS" / "data" / "external_stage0_1" / "e1_e12_truth_table.csv",
        ROOT / "HS" / "data" / "external_stage0_1" / "hsa_component_priors.csv",
        ROOT / "HS" / "data" / "current_stage0_1" / "mechanism_library.csv",
        ROOT / "HS" / "data" / "current_stage0_1" / "teacher_bank.csv",
        ROOT / "HS" / "data" / "current_stage0_1" / "teacher_bank_manifest.csv",
        ROOT / "HS" / "data" / "current_stage0_1" / "variant_aggregate.csv",
        ROOT / "HS" / "data" / "current_stage0_1" / "family_priors.csv",
    ]:
        if path.exists():
            ok(f"Index found: {path.relative_to(ROOT)}")
        else:
            fail(f"Missing HS index: {path.relative_to(ROOT)}")
            errors += 1

    sys.path.insert(0, str(ROOT))
    try:
        from scripts.hsa_candidates import seed_candidates
        from scripts.hsa_truth import read_ground_truth_registry
    except Exception as exc:
        fail(f"HSA import failed: {exc}")
        return 1

    try:
        candidates = seed_candidates()
        truth = read_ground_truth_registry()
    except Exception as exc:
        fail(f"HSA setup failed: {exc}")
        return 1

    if len(candidates) < 5:
        fail(f"Too few seed candidates: {len(candidates)}")
        errors += 1
    else:
        ok(f"Seed candidates: {len(candidates)}")

    if truth.empty:
        fail("Ground-truth registry is empty")
        errors += 1
    else:
        ok(f"Ground-truth registry rows: {len(truth)}")
        r7 = truth[
            truth["true_label"].astype(str)
            == "R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1"
        ]
        if r7.empty:
            fail("Missing R7 truth row for rescorr group-quality penalty")
            errors += 1
        else:
            ok("R7 truth row found for rescorr group-quality penalty")

    if args.output_dir.exists() and any(args.output_dir.iterdir()):
        warn(f"Output directory already exists and is not empty: {args.output_dir}")
        warn("Use a fresh --output-dir if you want a clean first loop.")
    else:
        ok(f"Output directory is available: {args.output_dir}")

    if errors:
        print(f"Preflight failed with {errors} error(s).")
        return 1
    print("HSA preflight OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


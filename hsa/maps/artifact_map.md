# Artifact Map

## Main Artifact Root

```text
artifacts/stage0_1/
```

## External Artifact Archive

```text
D:\stage0_1
```

This contains about 144 GB of older E-line and baseline results. HS indexes it through:

```text
HS/tools/index_stage0_external_artifacts.py
```

The compact derived index is stored in:

```text
HS/data/external_stage0_1/
```

Use the compact index for HSA calibration. Do not point HSA directly at the full 144 GB archive during ordinary search.

## Current Artifact Index

```text
artifacts/stage0_1
  -> HS/data/current_stage0_1/
```

This index captures local R-line zips such as R6c and R7. It is the preferred source for current R-line truth rows.

Important distinction:

- Full E9 rescorr rerun metrics live in `reports/r_k_window_analysis/all_existing_result_run_ranking_snapshot.csv`.
- Rescorr group assignments live in `artifacts/stage0_1/e9_rescorr_groups_compact/`.
- R7 rescorr group-quality results live in `artifacts/stage0_1/R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1/`.

Important experiment folders include:

- `R3_root_K20_PD_confidence_slice_residual_stock_v1`
- `R5_root_K20_stock_K5_PD_mild_root_slice_stock_conf_internaldays_v1`
- `R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1`
- `R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1`

## Stage 1/2 Roots

```text
artifacts/stage1/
artifacts/stage2/
artifacts/stage3/
artifacts/stage4/
```

Stage 1/2 outputs are interpretation artifacts, not training inputs unless a card explicitly defines a teacher or frozen-probe experiment.

## Common Files

- `validation_daily.csv`: validation rollout logs.
- `train_trace_daily.csv`: training trace logs when available.
- `summary.csv` / fold summaries: aggregate metrics.
- `.zip` packages: Huawei runnable jobs or compact result packages.
- `.npz`: hidden-state / rollout packages for Joseph-style Stage 1/2.

## Rule

If a future HS card depends on an artifact folder, it must name the folder and the exact files used. Avoid relying on "latest" folders.


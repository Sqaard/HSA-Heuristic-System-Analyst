# Internal Experience: External Stage 0.1 Archive

Source:

```text
D:\stage0_1
```

Indexed by:

```text
HS/tools/index_stage0_external_artifacts.py
```

Compact outputs:

```text
HS/data/external_stage0_1/inventory.csv
HS/data/external_stage0_1/validation_summaries.csv
HS/data/external_stage0_1/variant_aggregate.csv
HS/data/external_stage0_1/family_priors.csv
```

## Inventory

- Top-level experiment folders: 23
- Total indexed artifact size: about 144.1 GB
- Zip archives found: 84
- Validation summaries indexed: 81
- Aggregate variant rows: 22
- Full 4-fold aggregate rows: 19

## Strong Signals For HSA

Among full 4-fold rows in this external archive:

| Rank | Variant | Selection | Mean Sharpe | Mean Cash | Mean Turnover |
|---:|---|---:|---:|---:|---:|
| 1 | E5 asym speed + deadzone | 0.730 | 1.173 | 0.449 | 0.0140 |
| 2 | flat Dirichlet PD | 0.694 | 1.143 | 0.042 | 0.0190 |
| 3 | flat Dirichlet PID | 0.691 | 1.141 | 0.039 | 0.0173 |
| 4 | flat Dirichlet PD compact22 | 0.680 | 1.126 | 0.043 | 0.0129 |
| 5 | flat Dirichlet P | 0.677 | 1.126 | 0.042 | 0.0181 |
| 6 | flat Dirichlet PI | 0.663 | 1.113 | 0.038 | 0.0170 |
| 7 | E6 learned Kp signbounds | 0.662 | 1.085 | 0.320 | 0.0078 |
| 8 | E2b root split riskcash | 0.659 | 1.128 | 0.484 | 0.0157 |

Interpretation:

- Flat PD/PID baselines remain strong when cash is not structurally overused.
- E5's deadzone/asym-speed result is a real controller prior: it improved risk-adjusted selection while keeping turnover moderate.
- E6 learned Kp reduced turnover strongly, but with much higher cash than flat PD.
- Root-split E2/E3/E4 variants show high cash around 46-50 percent, so root cash control remained a central issue.

## Weak / Fragile Signals

- E7 sector Dirichlet-tree and E8 logistic-normal group layer were weak in this archive.
- E10/E11/E12 safety/meta layers did not beat simpler E5/flat baselines here.
- E9 rescorr in this external archive is incomplete: only fold_2018 has `validation_summary.csv` inside the indexed zips. Do not use the external E9 row as a full-fold truth result.
- `hierarchical_dirichlet_pd_256` has only 3 indexed folds, although its selection score is high. Treat it as promising but incomplete.

## Important Correction

The full E9 rescorr rerun is available in the current workspace reports, not in the external archive:

```text
reports/r_k_window_analysis/all_existing_result_run_ranking_snapshot.csv
```

That local row has:

```text
fold_count = 4
selection_score ~= 1.001
mean_sharpe ~= 1.379
cash_weight_mean ~= 0.486
```

So the correct lesson is not "rescorr is weak". The correct lesson is:

```text
rescorr discovered topology was strong in E9,
but R7's rescorr group-quality execution overlay did not beat R6c.
```

## How HSA Should Use This

1. Use `variant_aggregate.csv` as additional ground-truth memory.
2. Penalize replay candidates that resemble known weak families:
   - static sector tree with singleton risk,
   - overly flexible group distribution without better validation,
   - heuristic safety layers that act as hidden portfolio managers.
3. Prefer mechanisms that match known strong families:
   - PD execution,
   - deadzone / no-chatter behavior,
   - compact/delta features as retrain-only candidate family,
   - lower turnover without cash lock-in.
4. Enforce fold coverage. A 1-fold or 3-fold aggregate can inform hypotheses but should not be ranked equally with 4-fold results.

## HSA Implementation Status

`scripts/hsa_truth.py` now reads:

```text
HS/data/external_stage0_1/variant_aggregate.csv
```

and appends these rows to the ground-truth registry.

The index also writes:

```text
HS/data/external_stage0_1/family_priors.csv
```

This is the first mechanism-family memory for HSA. Current archive priors:

- `deadzone` best selection about 0.730.
- `flat_dirichlet` family mean selection about 0.681.
- `compact_delta` selection about 0.680.
- `learned_kp` selection about 0.662 with much lower turnover but higher cash.
- `hierarchical` family mean selection is much weaker in the full-fold archive.
- `logitnormal`, `bottomup_veto`, and `dirtree` variants need strong new evidence before promotion.

Local current-artifact indexes are stored separately:

```text
HS/data/current_stage0_1/
```

They include a full-fold R7 row and should be used to calibrate rescorr overlay behavior.


# Teacher Bank For Two-Level Pretraining

This is a registry, not yet a materialized BC dataset. It tells the next tooling which completed teachers to load, which target columns to extract, and which level they should supervise.

## Registered Teachers

### `teacher_flat_pd_stock`

- source: `flat_dirichlet_pd`
- role: `stock_allocation_bc` / level `stock`
- selection score: `0.6938965409971827`
- artifact path: `D:\stage0_1\flat_dirichlet_pd`
- targets: `target_weight_*;executed_weight_*;trade_delta_weight_*`
- pretrain loss: Dirichlet/KL on risky normalized weights + optional MSE on executed stock weights
- use: Warm-start stock scorer so it already knows broad equity allocation before PPO fine-tuning.
- caveat: Very low cash and high turnover; should teach stock selection, not root risk appetite.

### `teacher_compact22_stock_features`

- source: `flat_dirichlet_pd_compact22`
- role: `stock_feature_bc` / level `stock`
- selection score: `0.6804445366564286`
- artifact path: `D:\stage0_1\flat_dirichlet_pd_compact22`
- targets: `target_weight_*;executed_weight_*;compact/delta feature schema`
- pretrain loss: same as flat teacher, but with compact/delta feature family
- use: Feature-family teacher for delta/residual compact state design.
- caveat: Changes observation space; cannot be evaluated by replay without retraining.

### `teacher_e5_root_execution`

- source: `E5_root_split_beta_dirichlet_asym_speed_deadzone_v1`
- role: `root_and_execution_bc` / level `root_execution`
- selection score: `0.7295387878408983`
- artifact path: `D:\stage0_1\E5_root_split_beta_dirichlet_asym_speed_deadzone_v1`
- targets: `cash_target;q_target;scheduled_weight_*;executed_weight_*;target_to_exec_gap`
- pretrain loss: Beta NLL/MSE on q target + imitation of scheduled/executed exposure path
- use: Warm-start root risk/cash behavior and execution smoothing.
- caveat: Good execution metrics, but high average cash; add opportunity-cost reward before using as final behavior.

### `teacher_e6_learned_kp`

- source: `E6_root_split_beta_dirichlet_learned_kp_signbounds_v1`
- role: `execution_gate_bc` / level `execution`
- selection score: `0.6621243507378338`
- artifact path: `D:\stage0_1\E6_root_split_beta_dirichlet_learned_kp_signbounds_v1`
- targets: `z_root_gate*;z_inner_gate*;k_root_eff;k_inner_eff;executed_weight_*`
- pretrain loss: Gate factor BC if gate logs exist; otherwise imitate executed path and keep gates as PPO-only ablation.
- use: Teacher for bounded adaptive execution speed after root/stock policies improve.
- caveat: Gate can become a second portfolio manager; use only with raw-to-executed gap audits.

### `teacher_e12_style_bank`

- source: `E12_meta_policy_interpretable_styles_v1`
- role: `style_mixture_bc` / level `style`
- selection score: `0.6064073387442053`
- artifact path: `D:\stage0_1\E12_meta_policy_interpretable_styles_v1`
- targets: `style_weight_*;style_top*;target_weight_*;executed_weight_*`
- pretrain loss: Dirichlet/KL over style weights if available; otherwise weak labels from style contributions
- use: Fallback interpretable style teacher and auxiliary primitive labels.
- caveat: Style switching can overfit; use as auxiliary teacher, not as proof of final architecture.

### `teacher_r3_confidence_slice_baseline`

- source: `R3_root_K20_PD_confidence_slice_residual_stock_v1`
- role: `root_confidence_execution_trace` / level `root_stock_execution`
- selection score: `0.7103295505809137`
- artifact path: `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\artifacts\stage0_1\R3_root_K20_PD_confidence_slice_residual_stock_v1`
- targets: `confidence_*;recovery_score;risk_stress;target_weight_*;executed_weight_*;trade_delta_weight_*`
- pretrain loss: auxiliary confidence calibration + optional imitation of exposure path
- use: Use as a stable R-line baseline for confidence-slice behavior and root/stock trace labels.
- caveat: High cash and controller-heavy; do not clone as final stock alpha teacher.

### `teacher_r6c_current_best_interpretable`

- source: `R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1`
- role: `current_best_behavior_teacher` / level `root_stock_group_topk`
- selection score: `0.7320848017253323`
- artifact path: `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\artifacts\stage0_1\R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1`
- targets: `root_*;confidence_*;group_*;incremental_topk_*;trade_delta_weight_*;executed_weight_*`
- pretrain loss: multi-level auxiliary labels; BC only after separating raw policy intent from controller actions
- use: Current best interpretable teacher; best for Stage 1-4 concept labels and controller-level behavior priors.
- caveat: Contains Top-K/controller routing; cloning executed actions can copy buy-router bias.

### `teacher_r7_rescorr_groupquality_contrast`

- source: `R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1`
- role: `rescorr_group_context_contrast` / level `group_context`
- selection score: `0.7161500653320018`
- artifact path: `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\artifacts\stage0_1\R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1`
- targets: `group_residual_*;incremental_topk_group_*;trade_delta_weight_*`
- pretrain loss: contrastive/audit labels rather than direct BC
- use: Use to learn where rescorr grouping helps/hurts compared with R6c; useful for HSA pessimism.
- caveat: R7 was overestimated by policy-forward and underperformed R6c in real training; do not use as primary teacher.

### `teacher_r8_sellside_priority_ablation`

- source: `R8_root_K20_stock_K5_PD_sellside_priority_v1`
- role: `sellside_ablation_trace` / level `stock_execution`
- selection score: `0.6983518933809476`
- artifact path: `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\artifacts\stage0_1\R8_root_K20_stock_K5_PD_sellside_priority_v1`
- targets: `sell_pressure*;trade_direction_*;trade_delta_weight_*;cash_weight;executed_weight_*`
- pretrain loss: diagnostic sell-side labels only
- use: Use as a negative/diagnostic teacher for sell-side pressure and cash-lock analysis.
- caveat: Not a performance teacher; use to tag failure modes and improve reward/audit, not to imitate wholesale.

## Next Materialization Step

1. For each teacher and fold, unpack/read `validation_daily.csv` and train traces from the artifact zips.
2. Extract only train-period rows for behavior cloning to avoid validation/test leakage.
3. Build level-specific datasets: root `q_teacher`, stock `u_teacher`, execution/gate targets, and optional style weights.
4. Train supervised warm-start heads, then continue PPO with the new reward/state design.


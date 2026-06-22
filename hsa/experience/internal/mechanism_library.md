# E1-E12 Mechanism Library

Purpose: make HSA choose verified mechanisms with known caveats, not only mutate numeric knobs.

## Mechanisms

### `skill_flat_pd_stock_teacher`

- source: `B1` / `flat_dirichlet;pd_controller`
- status: `positive_teacher`
- HSA action: `teacher_bank`
- replay support: `not_replayable`
- candidate: `T1_stock_bc_from_flat_pd_teacher_v1`
- recommended use: Use target/executed stock weights as a behavior-cloning teacher for the stock policy.
- risks: `high_turnover;low_cash;teacher_not_final_policy`
- avoid unless: n/a

### `skill_compact_delta_feature_teacher`

- source: `B1` / `compact_delta_features;pd_controller`
- status: `positive_retrain_only`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1_twolevel_compact_delta_features_v1`
- recommended use: Prefer change/residual/compact features when training new root/stock policies.
- risks: `cannot_policy_forward_replay;may_drop_useful_level_information`
- avoid unless: n/a

### `skill_root_split_riskcash`

- source: `B2;B5` / `root_split;riskcash_prior`
- status: `mixed_positive`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1_root_beta_stock_dirichlet_twolevel_v1`
- recommended use: Keep explicit risk/cash Beta root, but add opportunity cost to avoid cash becoming a default answer.
- risks: `cash_bias;root_prior_can_dominate`
- avoid unless: Root reward includes calm-regime cash opportunity cost and stress-safe drawdown control.

### `skill_asym_deadzone_execution`

- source: `B4;B5` / `asym_speed;deadzone`
- status: `positive_execution_skill`
- HSA action: `seed_proxy_and_retrain_candidate`
- replay support: `proxy`
- candidate: `T1_execution_asym_deadzone_ablation_v1`
- recommended use: Use as the default low-risk execution baseline; mutate around it instead of pure daily churn.
- risks: `smooth_execution_can_hide_bad_raw_policy;cash_drag`
- avoid unless: Log raw/scheduled/executed gaps and verify sell-side is not suppressed.

### `skill_learned_kp_gate`

- source: `B6` / `learned_kp`
- status: `cautious_positive_retrain_only`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1_twolevel_learned_kp_gate_ablation_v1`
- recommended use: Use only after the root/stock rewards are fixed; gates must be stochastic action factors if trained.
- risks: `gate_can_become_second_portfolio_manager;boundary_saturation`
- avoid unless: Gate log-probs, entropy, raw-to-executed gaps, and boundary rates are logged.

### `skill_separate_feature_routes`

- source: `B3` / `separate_encoders`
- status: `positive_retrain_only`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1_twolevel_separate_root_stock_routes_v1`
- recommended use: Root should see macro/regime summaries; stock scorer should see residual stock and group context.
- risks: `higher_code_complexity;needs_observation_sanity`
- avoid unless: n/a

### `skill_daily_lob_proxy_stock_context`

- source: `Wang2021;T1/T2_HSA` / `daily_ohlcv_proxy;liquidity_urgency_context`
- status: `cautious_retrain_only`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1/T2_stock_order_book_proxy_ablation_v1`
- recommended use: Use daily OHLCV/liquidity/urgency features as stock-layer execution context when true intraday LOB data is unavailable.
- risks: `not_true_lob;can_overfit_liquidity_proxy;adds_stock_state_dimensions`
- avoid unless: Keep the action space as portfolio weights and label results as daily LOB proxy, not limit-order-book execution.

### `skill_rescorr_group_context`

- source: `B9;R7` / `discovered_groups`
- status: `partial_with_methodology_caveat`
- HSA action: `seed_proxy_and_retrain_candidate`
- replay support: `proxy`
- candidate: `T1_rescorr_group_context_v1`
- recommended use: Use residual-correlation groups as context/caps/logging lens, not as a standalone stochastic hierarchy.
- risks: `partial_folds;group_quality_can_mislead_policy_forward;leakage_audit_required`
- avoid unless: Train-only group fit and no-singleton/cap sanity checks are passed.

### `skill_meta_policy_style_teacher`

- source: `B12` / `meta_policy`
- status: `mixed_teacher`
- HSA action: `teacher_bank`
- replay support: `not_replayable`
- candidate: `T1_style_teacher_bc_or_auxiliary_v1`
- recommended use: Use as a low-dimensional style teacher or auxiliary labels, not as the main final architecture.
- risks: `style_switching_overfit;high_turnover`
- avoid unless: Style dwell time and style PnL are checked out of sample.

### `guard_no_singleton_tree`

- source: `B7;B10` / `dirtree;hierarchical`
- status: `avoid_default`
- HSA action: `penalty_only`
- replay support: `not_replayable`
- candidate: ``
- recommended use: Reject static tree candidates with singleton groups unless singleton weight caps are explicit.
- risks: `CVX_singleton_energy_failure;hidden_concentration`
- avoid unless: No singleton group can absorb a large risky allocation.

### `guard_avoid_logitnormal_groupdiag`

- source: `B8` / `logitnormal`
- status: `avoid_default`
- HSA action: `penalty_only`
- replay support: `not_replayable`
- candidate: ``
- recommended use: Do not use logistic-normal group distribution as a default next step.
- risks: `unstable_group_layer;high_turnover;weak_selection_score`
- avoid unless: Dirichlet/tree baselines are fixed and covariance benefit is audited node-by-node.

### `guard_bottomup_veto_not_manager`

- source: `B10` / `bottomup_veto`
- status: `avoid_default`
- HSA action: `penalty_only`
- replay support: `not_replayable`
- candidate: ``
- recommended use: Only use veto as rare safety feedback; do not let it become the real portfolio manager.
- risks: `feedback_active_too_often;static_sector_singleton_problem`
- avoid unless: Feedback active rate is low and raw-to-safe gaps shrink during training.

### `skill_projection_safety_caution`

- source: `B11` / `projection_safety`
- status: `mixed_caution`
- HSA action: `retrain_only_candidate`
- replay support: `retrain_only`
- candidate: `T1_projection_safety_true_qp_ablation_v1`
- recommended use: Treat old result as heuristic projection only; true QP/OSQP is a separate experiment.
- risks: `projection_crutch;action_aliasing;turnover_spike`
- avoid unless: Projection gap penalty and active-constraint logs are present.


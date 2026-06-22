# HSA v2 Full Stack Report

Date: 2026-06-11

## Implemented Top-10 HSA Improvements

1. Multi-fidelity ladder: encoded in `hsa_v2_config.yaml` and `promotion_ladder_recommendations.csv`.
2. Pessimistic promotion gate: `hsa_v2_pessimistic_score`, penalties, severe reject tags.
3. Failure-mode memory: `failure_memory.csv` and prioritized replay weights.
4. Skill library: `skill_library_v2.yaml` generated from causal and stage evidence.
5. Quality-diversity archive: best candidate per mechanism/risk niche.
6. Bayesian surrogate: `BayesianRidge` trained on known experiment outcomes.
7. Prioritized failure replay: failure-tag weights and replay instructions.
8. Causal ablation ledger: component effect estimates from existing runs.
9. Stage feedback loop: P4-P12 and registry converted into HSA rules.
10. Typed grammar/schema: allowed/forbidden candidate combinations in config.

## Top Current Candidates By HSA v2 Final Score

| variant                                                                                  | source_dataset          |   folds |   selection_score |   hsa_v2_final_score | hsa_v2_warning_tags   |
|:-----------------------------------------------------------------------------------------|:------------------------|--------:|------------------:|---------------------:|:----------------------|
| flat_dirichlet_pid                                                                       | external_stage0_1_index |       4 |          0.690706 |             0.642157 |                       |
| E5_root_split_beta_dirichlet_asym_speed_deadzone_v1                                      | D_stage0_1_live_scan    |       4 |          0.788889 |             0.63114  |                       |
| flat_dirichlet_p                                                                         | external_stage0_1_index |       4 |          0.676572 |             0.62807  |                       |
| flat_dirichlet_pi                                                                        | external_stage0_1_index |       4 |          0.663456 |             0.614982 |                       |
| weight_based_initial_grid                                                                | D_stage0_1_live_scan    |       4 |          0.64825  |             0.608504 |                       |
| W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_StrongTracking_v1                        | current_stage0_1        |       4 |          0.689597 |             0.606181 | high_turnover         |
| E6_root_split_beta_dirichlet_learned_kp_signbounds_v1                                    | D_stage0_1_live_scan    |       4 |          0.718759 |             0.605265 |                       |
| W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_StrongTracking_v1                        | current_stage0_1        |       4 |          0.682316 |             0.599211 | high_turnover         |
| flat_dirichlet_pd_compact22_v1                                                           | D_stage0_1_live_scan    |       4 |          0.740201 |             0.591543 |                       |
| R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1 | current_stage0_1        |       4 |          0.732085 |             0.589415 |                       |

## Top Failure Modes

| failure_tag                       |   occurrences |   mean_final_score |   worst_drawdown |   mean_cash | examples                                                                                                                                                                                                                                                                                               |
|:----------------------------------|--------------:|-------------------:|-----------------:|------------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| weak_fold_support                 |            30 |         -0.467215  |       -0.417149  |    0.427376 | hierarchical_dirichlet_pd_stage0style256_v1;hierarchical_dirichlet_pd_stage0style256_v1;W1_PM_BetaBudget_Trader_DeepSetStockSelector_v1;hierarchical_dirichlet_pi;W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_StrongTracking_v1                                                                    |
| high_turnover                     |            30 |         -0.0120536 |       -0.157607  |    0.474486 | W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_StrongTracking_v1;W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_StrongTracking_v1;E12_meta_policy_interpretable_styles_v1;W1_PM_BetaBudget_Trader_FullDirichlet_Inventory_v1;E12_meta_policy_interpretable_styles_v1                                 |
| cash_drag                         |            15 |         -0.540503  |       -0.153515  |    0.553581 | R3_root_K20_PD_confidence_slice_residual_stock_v2;T2_top3_iter_K20_K1_raw10_resgroup_dlob_bestmix_v1;E9_hierarchical_discovered_rescorr_dirtree_fixedpd_v1;E9_hierarchical_discovered_rescorr_dirtree_fixedpd_v1;T3_best_joint_K20_stockDaily_raw10_resgroup_bestmix_v1                                |
| cash_lock_in                      |             7 |         -0.0349932 |       -0.0873484 |    0.624778 | R8_parallel_root_K20_stock_K5_PD_sellside_no_rotation_budget_v1;R3_root_K20_PD_confidence_slice_residual_stock_v2;T4_top1_ctde_K20_K1_raw10_resgroup_bestmix_v1;T2_top3_iter_K20_K1_raw10_resgroup_dlob_bestmix_v1;R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_qcritic_v1 |
| high_drawdown                     |             3 |         -2.97399   |       -0.469685  |    0.270188 | hierarchical_dirichlet_pi;H1_R6c_PM_T5_Trader_CTDE_v1;H1_R6c_PM_T5_Trader_CTDE_v1                                                                                                                                                                                                                      |
| relation_replay_truth_uncertainty |             2 |         -0.152823  |       -0.105774  |    0.499418 | E9_hierarchical_discovered_rescorr_dirtree_fixedpd_v1;E9_hierarchical_discovered_rescorr_dirtree_fixedpd_v1                                                                                                                                                                                            |
| buy_router                        |             1 |         -0.394082  |       -0.0828696 |    0.595045 | R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_qcritic_v1                                                                                                                                                                                                                    |
| buy_router_or_cash_drag_risk      |             1 |         -0.394082  |       -0.0828696 |    0.595045 | R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_qcritic_v1                                                                                                                                                                                                                    |

## Quality-Diversity Archive Size

Elites: 21

## Top Surrogate Proposals

| source_dataset   | experiment                             | variant                                | hierarchy_mode   | constraint_mode   | teacher_mode        | relation_mode   | execution_mode   | risk_layer   | stock_layer   | topk   | pretrain   | ssl   |   folds |   mean_return_pct |   mean_sharpe |   mean_max_drawdown |   mean_turnover_l1_mean |   mean_cash_weight_mean |   surrogate_pred |   surrogate_std |   surrogate_lower_bound | surrogate_use                              |
|:-----------------|:---------------------------------------|:---------------------------------------|:-----------------|:------------------|:--------------------|:----------------|:-----------------|:-------------|:--------------|:-------|:-----------|:------|--------:|------------------:|--------------:|--------------------:|------------------------:|------------------------:|-----------------:|----------------:|------------------------:|:-------------------------------------------|
| proposed_hsa_v2  | W1f_autoregressive_simplex_constraints | W1f_autoregressive_simplex_constraints | two_policy       | constrained       | teacher_or_pretrain | relation_aware  | trader_policy    | explicit     | trader        | no     | yes        | no    |       2 |              0.11 |          1.08 |              -0.075 |                   0.01  |                    0.35 |         0.879398 |        0.30072  |                0.578678 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | W1c_P4_P6_P9_stability                 | W1c_P4_P6_P9_stability                 | two_policy       | constrained       | teacher_or_pretrain | none            | trader_policy    | explicit     | trader        | no     | yes        | yes   |       3 |              0.11 |          1.12 |              -0.075 |                   0.009 |                    0.34 |         0.818917 |        0.321706 |                0.497211 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | W1d_P4_P6_P9_P10_concept_gated_HSA     | W1d_P4_P6_P9_P10_concept_gated_HSA     | two_policy       | constrained       | teacher_or_pretrain | none            | trader_policy    | explicit     | trader        | no     | yes        | yes   |       3 |              0.11 |          1.12 |              -0.075 |                   0.009 |                    0.34 |         0.818917 |        0.321706 |                0.497211 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | W1e_relation_aware_rescorr_trader      | W1e_relation_aware_rescorr_trader      | two_policy       | constrained       | teacher_or_pretrain | relation_aware  | trader_policy    | explicit     | trader        | no     | yes        | no    |       3 |              0.11 |          1.1  |              -0.08  |                   0.01  |                    0.35 |         0.780493 |        0.292153 |                0.48834  | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | W1b_P4_P6_soft_action_teacher          | W1b_P4_P6_soft_action_teacher          | two_policy       | constrained       | teacher_or_pretrain | none            | trader_policy    | explicit     | trader        | no     | yes        | yes   |       3 |              0.11 |          1.12 |              -0.08  |                   0.01  |                    0.34 |         0.808874 |        0.321579 |                0.487294 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | W1a_P4_PMTrader_warmstart              | W1a_P4_PMTrader_warmstart              | two_policy       | constrained       | teacher_or_pretrain | none            | trader_policy    | explicit     | trader        | no     | yes        | yes   |       3 |              0.11 |          1.1  |              -0.08  |                   0.01  |                    0.35 |         0.795594 |        0.321577 |                0.474017 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | HSAv2_pessimistic_multifidelity_gate   | HSAv2_pessimistic_multifidelity_gate   | none             | constrained       | none                | none            | direct_weights   | implicit     | flat          | no     | no         | no    |       4 |              0.1  |          1.05 |              -0.08  |                   0.01  |                    0.4  |         0.715831 |        0.28351  |                0.432321 | rank_for_next_hsa_not_for_direct_promotion |
| proposed_hsa_v2  | HSAv2_failure_memory_skill_library     | HSAv2_failure_memory_skill_library     | none             | constrained       | none                | none            | direct_weights   | implicit     | flat          | no     | no         | no    |       4 |              0.1  |          1.05 |              -0.08  |                   0.01  |                    0.4  |         0.715831 |        0.28351  |                0.432321 | rank_for_next_hsa_not_for_direct_promotion |

## Caveat

Surrogate proposals are screening signals only. Promotion still requires the multi-fidelity ladder and conservative gate.

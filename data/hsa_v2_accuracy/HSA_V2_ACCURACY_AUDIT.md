# HSA v2 Accuracy Audit

## Verdict

- On E1-E12 curated truth, HSA v2 is much better as a ranker (Spearman 0.776 vs 0.216), but worse as a raw metric estimator because final score is intentionally pessimistic (MAE 0.231 vs 0.117).
- Best calibrated metadata model: `bayesian_ridge` with LOO Spearman 0.993, MAE 0.019, top-5 overlap 1.00.
- The new output separates `hsa_v2_accuracy_score` from `hsa_v2_conservative_score`: accuracy uses observed validation when available; conservative score keeps penalties for promotion safety.

## E1-E12 Comparison

| model               |   n |      mae |     rmse |   spearman |   kendall |   top3_overlap |   top5_overlap |   top1_hit |
|:--------------------|----:|---------:|---------:|-----------:|----------:|---------------:|---------------:|-----------:|
| old_component_prior |  22 | 0.117423 | 0.160948 |   0.216262 |  0.168831 |              0 |            0.4 |          0 |
| hsa_v2_conservative |  22 | 0.23054  | 0.275269 |   0.776398 |  0.61039  |              0 |            0.4 |          0 |
| hsa_v2_pessimistic  |  22 | 0.196449 | 0.219235 |   0.90175  |  0.74026  |              0 |            0.4 |          0 |

## Leave-One-Out Calibration

| model                 |   n |       mae |      rmse |   spearman |   kendall |   top3_overlap |   top5_overlap |   top1_hit |
|:----------------------|----:|----------:|----------:|-----------:|----------:|---------------:|---------------:|-----------:|
| bayesian_ridge        |  22 | 0.0187466 | 0.0291769 |   0.993224 |  0.95671  |       1        |            1   |          1 |
| ridge_alpha_0_25      |  22 | 0.0212733 | 0.0366317 |   0.981931 |  0.896104 |       0.666667 |            1   |          0 |
| ridge_alpha_1         |  22 | 0.0276696 | 0.0466918 |   0.972897 |  0.878788 |       0.666667 |            1   |          0 |
| random_forest_shallow |  22 | 0.0466343 | 0.0832145 |   0.801242 |  0.662338 |       0.666667 |            0.6 |          0 |
| extra_trees_shallow   |  22 | 0.0440239 | 0.0804197 |   0.792208 |  0.670996 |       0.333333 |            0.6 |          0 |

## Completed Ledger Alignment

| model                                           |   n |       mae |      rmse |   spearman |   kendall |   top3_overlap |   top5_overlap |   top1_hit |
|:------------------------------------------------|----:|----------:|----------:|-----------:|----------:|---------------:|---------------:|-----------:|
| conservative_vs_observed_all_completed          |  80 | 0.232972  | 0.268095  |   0.913689 |  0.780943 |       0.333333 |            0.2 |          0 |
| calibrated_prediction_vs_observed_all_completed |  80 | 0.0260703 | 0.0531806 |   0.991397 |  0.944919 |       0.666667 |            0.6 |          1 |
| accuracy_score_vs_observed_all_completed        |  80 | 0         | 0         |   1        |  1        |       0.666667 |            0.8 |          1 |

## Top Accuracy-Scored Candidates

| variant                                                                                       | source_dataset          |   folds |   selection_score |   hsa_v2_accuracy_score |   hsa_v2_conservative_score | hsa_v2_accuracy_warning                     |
|:----------------------------------------------------------------------------------------------|:------------------------|--------:|------------------:|------------------------:|----------------------------:|:--------------------------------------------|
| hierarchical_dirichlet_pd_stage0style256_v1                                                   | D_stage0_1_live_scan    |       3 |          0.947319 |                0.947319 |                    0.381961 | partial_fold_ground_truth                   |
| hierarchical_dirichlet_pd_stage0style256_v1                                                   | external_stage0_1_index |       3 |          0.864528 |                0.864528 |                    0.290892 | partial_fold_ground_truth                   |
| E5_root_split_beta_dirichlet_asym_speed_deadzone_v1                                           | D_stage0_1_live_scan    |       4 |          0.788889 |                0.788889 |                    0.63114  | live_archive_ground_truth_check_methodology |
| flat_dirichlet_pd_compact22_v1                                                                | D_stage0_1_live_scan    |       4 |          0.740201 |                0.740201 |                    0.591543 | live_archive_ground_truth_check_methodology |
| R6c_root_K20_stock_K5_PD_mild_slice_group_riskaware_top8_sell12_rotation_internaldays_v1      | current_stage0_1        |       4 |          0.732085 |                0.732085 |                    0.589415 | full_fold_ground_truth                      |
| E5_root_split_beta_dirichlet_asym_speed_deadzone_v1                                           | external_stage0_1_index |       4 |          0.729539 |                0.729539 |                    0.565855 | full_fold_ground_truth                      |
| E2b_root_split_beta_dirichlet_pd_riskcash_v1                                                  | D_stage0_1_live_scan    |       4 |          0.721547 |                0.721547 |                    0.501727 | live_archive_ground_truth_check_methodology |
| E6_root_split_beta_dirichlet_learned_kp_signbounds_v1                                         | D_stage0_1_live_scan    |       4 |          0.718759 |                0.718759 |                    0.605265 | live_archive_ground_truth_check_methodology |
| R8_parallel_root_K20_stock_K5_PD_sellside_no_rotation_budget_v1                               | current_stage0_1        |       4 |          0.717622 |                0.717622 |                    0.573803 | full_fold_ground_truth                      |
| R7_root_K20_stock_K5_PD_mild_slice_rescorr_groupquality_top10_sell12_rotation_internaldays_v1 | current_stage0_1        |       4 |          0.71615  |                0.71615  |                    0.572506 | full_fold_ground_truth                      |
| E2a_root_split_beta_dirichlet_pd_nocashprior_v1                                               | D_stage0_1_live_scan    |       4 |          0.714073 |                0.714073 |                    0.495344 | live_archive_ground_truth_check_methodology |
| R3_root_K20_PD_confidence_slice_residual_stock_v1                                             | current_stage0_1        |       4 |          0.71033  |                0.71033  |                    0.569396 | full_fold_ground_truth                      |
| R8_root_K20_stock_K5_PD_sellside_priority_v1                                                  | current_stage0_1        |       4 |          0.698352 |                0.698352 |                    0.555087 | full_fold_ground_truth                      |
| E3_root_split_beta_dirichlet_pd_separate_encoders_v1                                          | D_stage0_1_live_scan    |       4 |          0.697648 |                0.697648 |                    0.477898 | live_archive_ground_truth_check_methodology |
| flat_dirichlet_pd                                                                             | external_stage0_1_index |       4 |          0.693897 |                0.693897 |                    0.53894  | full_fold_ground_truth                      |

## Operational Rule

Use `hsa_v2_accuracy_score` to answer "what looks best by evidence". Use `hsa_v2_conservative_score` to decide whether a new candidate is safe enough for Huawei, because it still penalizes known failure modes.

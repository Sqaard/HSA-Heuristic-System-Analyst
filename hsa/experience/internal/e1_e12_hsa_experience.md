# Internal Experience: E1-E12 HSA Upgrade

Generated from `D:/stage0_1` validation summaries. The external disk remains the source of truth; HS stores only compact indexes.

## New HSA Data Files

- `HS/data/external_stage0_1/e1_e12_truth_table.csv`
- `HS/data/external_stage0_1/e1_e12_batch_summary.csv`
- `HS/data/external_stage0_1/hsa_e1_e12_prediction_calibration.csv`
- `HS/data/external_stage0_1/hsa_component_priors.csv`

## Batch Takeaways

- `B1_architecture_features`: weak_evidence; best=`hierarchical_dirichlet_pd_stage0style256_v1`; selection=0.865; cash=0.177; takeaway: Partial-fold evidence only. Large flat/hier encoders and compact delta features remain strong reference teachers.
- `B2_root_split_riskcash`: useful; best=`E2b_root_split_beta_dirichlet_pd_riskcash_v1`; selection=0.659; cash=0.484; takeaway: Root split improves interpretability but tends to high cash; reward must create opportunity cost.
- `B3_separate_encoders`: mixed; best=`E3_root_split_beta_dirichlet_pd_separate_encoders_v1`; selection=0.635; cash=0.502; takeaway: Separate routing alone did not beat root split; do not expect routing without reward/state change to solve cash.
- `B4_asym_speed`: mixed; best=`E4_root_split_beta_dirichlet_asym_speed_fixed_v1`; selection=0.619; cash=0.466; takeaway: Asymmetric execution is useful but not enough alone; combine with deadzone or better reward.
- `B5_deadzone`: useful; best=`E5_root_split_beta_dirichlet_asym_speed_deadzone_v1`; selection=0.730; cash=0.449; takeaway: Deadzone/asym is historically best E-line execution tool; HSA should keep it as a positive prior.
- `B6_learned_kp`: useful; best=`E6_root_split_beta_dirichlet_learned_kp_signbounds_v1`; selection=0.662; cash=0.320; takeaway: Learned Kp reduced turnover/cash but did not clearly beat E5; use as cautious execution candidate.
- `B7_dirtree`: weak_or_failed; best=`E7_hierarchical_riskcash_sector_dirtree_fixedpd_v1`; selection=0.330; cash=0.496; takeaway: Static sector tree underperformed, partly due singleton topology; no-singleton topology required.
- `B8_logitnormal`: weak_or_failed; best=`E8_hierarchical_riskcash_logitnormal_groupdiag_fixedpd_v1`; selection=0.283; cash=0.501; takeaway: Flexible distribution increased instability/turnover; avoid until hierarchy/reward is fixed.
- `B9_discovered_rescorr`: weak_evidence; best=`E9_hierarchical_discovered_rescorr_dirtree_fixedpd_v1`; selection=0.406; cash=0.499; takeaway: Partial-fold evidence only. Discovered rescorr evidence is promising but indexed data is partial; use as topology prior, not proof.
- `B10_bottomup_veto`: weak_or_failed; best=`E10_root_split_deterministic_bottomup_veto_v1`; selection=0.295; cash=0.501; takeaway: Veto was too weak/late and inherited bad topology; safety overlay should be penalized if it becomes manager.
- `B11_projection_safety`: mixed; best=`E11_root_split_projection_safety_layer_v1`; selection=0.613; cash=0.335; takeaway: Heuristic projection improved risk but turnover high; formal QP remains untested.
- `B12_meta_policy_styles`: mixed; best=`E12_meta_policy_interpretable_styles_v1`; selection=0.606; cash=0.132; takeaway: Style meta-policy is a useful fallback/teacher but not the primary full-structure claim.

## Strong Component Priors

- `hierarchical`: best=0.865, bonus=-0.012, overprediction_penalty=0.120; use only with no-singleton/discovered topology and explicit audit
- `dirtree`: best=0.865, bonus=-0.022, overprediction_penalty=0.120; use only with no-singleton/discovered topology and explicit audit
- `pd_controller`: best=0.865, bonus=0.001, overprediction_penalty=0.107; strong teacher/baseline prior
- `asym_speed`: best=0.730, bonus=0.012, overprediction_penalty=0.046; neutral mechanism prior
- `root_split`: best=0.730, bonus=0.006, overprediction_penalty=0.079; neutral mechanism prior
- `deadzone`: best=0.730, bonus=0.018, overprediction_penalty=0.031; positive execution prior
- `flat_dirichlet`: best=0.694, bonus=0.013, overprediction_penalty=0.017; strong teacher/baseline prior
- `pi_controller`: best=0.691, bonus=0.007, overprediction_penalty=0.081; neutral mechanism prior
- `pid_controller`: best=0.691, bonus=0.005, overprediction_penalty=0.063; neutral mechanism prior
- `compact_delta_features`: best=0.680, bonus=0.013, overprediction_penalty=0.015; strong teacher/baseline prior
- `learned_kp`: best=0.662, bonus=0.011, overprediction_penalty=0.015; cautious execution prior; watch gate collapse
- `riskcash_prior`: best=0.659, bonus=-0.013, overprediction_penalty=0.120; pessimistic prior due overprediction

## How HSA Should Use This

- Treat E1-E12 as mechanism priors, not as final architecture proof.
- Prefer deadzone/asym and compact/delta/PD teacher evidence when designing low-risk candidates.
- Penalize static hierarchy/logitnormal/veto unless topology/reward has changed.
- Use discovered/rescorr as a topology idea, but require full-fold evidence and leakage audit.
- When replay predicts a mechanism that historically overpredicts, apply pessimistic lower bound before Huawei.


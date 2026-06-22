---
name: hsa-system-analyst
description: >-
  Operating manual for the HS / HSA subproject in CHRL. Use when working on
  Heuristic System Analyst, candidate screening, pessimistic promotion
  gates, failure memory, SkillLens / SkillOpt loops, policy-forward replay,
  Huawei package decisions, or any CHRL improvement idea that must be tested
  cheaply before expensive PPO retraining. HSA is the right-to-improve layer:
  Heuristic Learning proposes ideas; HSA decides whether they deserve a real
  run.
---

# HSA Controller Search

HSA is the research-control layer around CHRL. It does not replace PPO, the
environment, or trained policies. Its job is narrower and stricter:

```text
Heuristic Learning proposes ideas.
HSA tests them cheaply.
Only gated candidates may change the trading agent.
```

Use this skill when the task is to design, evaluate, rank, gate, or promote a
candidate mechanism for the CHRL trading agent.

## Non-Negotiable Contract

Before an idea becomes code, name five things:

1. The failure it addresses.
2. The mechanism it changes.
3. How it can fail.
4. The cheapest test that can reject it.
5. The full-run metric it must improve.

If these cannot be filled, keep the idea as a hypothesis.

## Required HSA Loop

Run this sequence for every nontrivial candidate:

1. Read the relevant maps in `HS/maps/`.
2. Create or update a hypothesis card in `HS/records/hypotheses/`.
3. Classify the mechanism: risk-budget, residual stock-selection, group
   topology, execution constraint, reward/action space, text/evidence,
   primitive/pretrain, or evaluator.
4. Choose the cheapest valid evaluator.
5. Run the evaluator and record failure tags.
6. Compare with ground-truth experiments when available.
7. Apply the pessimistic gate.
8. Write a result artifact and a SkillLens learning artifact.
9. Use SkillOpt only when changing reusable rules, gates, or skills.

## Cheap-Test Ladder

Climb in order and stop at the first rejection:

```text
1 static code / config sanity
2 leakage and point-in-time checks
3 log replay
4 policy-forward replay
5 latent behavior replay, P12-style
6 primitive / concept screen
7 short proxy training
8 full walk-forward PPO
9 Huawei cloud package
```

P12 is a behavior screen, not a P&L oracle. Replay Sharpe alone is never a
promotion signal.

## Fixed Experiment Boundaries

These are not search degrees of freedom unless the user explicitly asks for a
new methodology experiment:

```text
market data
fold boundaries
transaction costs
validation / test protocol
leakage rules
frozen out-of-sample firewall
```

Controller candidates may tune parameters, confidence coefficients, triggers,
Top-K, group routing, K-windows, logging, and execution rules.

Retrain-only families include feature sets, observation spaces, action
distributions, policy network size, encoder changes, and reward changes. Do not
fake these with replay.

## Pessimistic Gate

Default posture: reject unless the candidate clears a conservative lower bound
and has no severe failure tags.

Severe tags:

```text
buy_router_risk
weak_sell_side
cash_lock_in_risk
trigger_spam
source_replay_overpredicts_real_baseline
historical_topk_overprediction_penalty
historical_rescorr_groupquality_overprediction_penalty
p12_used_as_pnl_oracle
exact_action_code_hard_teacher_without_softening
teacher_labels_use_validation_or_test_future
surrogate_only_promotion
```

The canonical warning case is R7: policy-forward replay looked promising, but
the real PPO run was weaker. The current practical reference is R6c. Treat HSA
as a strong ranker, not a perfectly calibrated estimator.

## Standard Commands

For the current HSA v2 stack:

```powershell
python HS/tools/hsa_v2_full_stack.py --d-stage0-root D:\stage0_1
python HS/tools/hsa_stage_feedback_loop.py --max-grid-candidates 500
```

Inspect:

```text
HS/data/hsa_v2/candidate_ledger_scored.csv
HS/data/hsa_v2/failure_memory.csv
HS/data/hsa_v2/quality_diversity_archive.csv
HS/data/hsa_v2/promotion_ladder_recommendations.csv
HS/data/hsa_stage_loop/stage_loop_candidate_scores.csv
HS/data/hsa_stage_loop/HSA_STAGE_FEEDBACK_LOOP_REPORT.md
```

## Required Output Shape

Every HSA answer or run should include:

```text
hypothesis_card:
  mechanism:
  target_failure:
  affected_layer:
  expected_behavior_change:
  cheapest_rejection_test:
  full_run_promotion_metric:
  known_risks:

gate_result:
  baseline:
  candidate:
  cheap_test_used:
  conservative_lower_bound:
  failure_tags:
  promotion_decision:
  caveats:
```

Promotion decision is one of:

```text
reject
keep_as_hypothesis
run_short_proxy
run_full_walk_forward
promote_to_huawei_candidate
promote_to_teacher_candidate
```

## Load References When Needed

- `references/loop_and_lifecycle.md`: candidate lifecycle and artifact contract.
- `references/gates_and_contract.md`: fixed boundaries, gate ladder, hard rejects.
- `references/memory_v2_and_accuracy.md`: HSA v2 memory, surrogate, calibration,
  SkillLens / SkillOpt.
- `references/place_in_stack.md`: how HSA fits with FinGPT, CHRL, and
  Interpretable-CHRL.



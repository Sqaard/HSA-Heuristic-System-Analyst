# Gates And Experiment Contract

Use this reference before promoting anything.

## Fixed Contract

These are fixed unless the user explicitly asks for a new methodology
experiment:

```text
market data
fold definitions
transaction costs
reward accounting
validation protocol
test protocol
leakage rules
Stage 1 / Stage 2 label protocols
```

Changing one of these silently invalidates the comparison.

## Candidate Degrees Of Freedom

Controller/search candidates may tune:

```text
controller parameters
confidence coefficients
trigger thresholds
Top-K parameters
group-routing parameters
K-window parameters
logging additions
execution rules
```

## Retrain-Only Families

These require a real run and cannot be honestly evaluated by replay alone:

```text
feature-set changes
observation-space changes
action-distribution changes
policy-network size
encoder architecture
reward-function changes
new teacher/pretrain objective
```

Replay may be used as a screen, but never as the final claim.

## Promotion Ladder

```text
replay_candidate
  -> policy_forward_candidate
  -> conservative_huawei_gate
  -> cloud_training_candidate
  -> frozen_out_of_sample_candidate
```

### Replay Candidate

Requires code sanity, explicit baseline, explicit changed mechanism, no-leakage
claim, and failure tags.

### Policy-Forward Candidate

Requires replay passed, policy-forward result, buy/sell-flow audit,
recovery-confidence calibration, comparison with known truth when available,
and a conservative lower bound.

### Conservative Huawei Gate

Requires:

```text
policy-forward passed
HSA final score ranked
non-fragile pessimistic lower bound
no severe failure tags
source-replay-truth audit or explicit caveat
Stage feedback not contradicted
run manifest / package sanity
```

Rejects on severe tags:

```text
buy_router_risk
weak_sell_side
cash_lock_in_risk
source_replay_overpredicts_real_baseline
historical_topk_overprediction_penalty
historical_rescorr_groupquality_overprediction_penalty
baseline_guard_failed
weak_fold_support
surrogate_only_promotion
```

## Leakage Rule

Any train-only statistic must be computed only on the training split and then
frozen for validation/test. Rolling or monthly statistics must state the
as-of rule.

## Metric Preferences

Higher is better:

```text
selection_score
validation_sharpe
sortino
primitive_stability
return_drawdown_ratio
```

Lower is better:

```text
max_drawdown
turnover
cash_lock_days
trigger_spam_rate
buy_router_score
replay_truth_error
```

## Concept Feedback Rejection Rules

Quarantine or reject when:

```text
claimed profitable primitive loses in its claimed regime
hidden primitive labels conflict with controller logs
"profitable" behavior is constant cash
market axis dominates with no stock-selection signal
Stage feedback contradicts replay
```



# Internal Experience: HSA / Replay Lessons

## What Works

- Replay is useful for cheap mechanism screening.
- Policy-forward replay is closer to real conditions than pure log replay.
- Ground-truth experiment registry is necessary to calibrate HSA scores.

## What Fails

- Frozen-policy replay can overestimate mechanisms that change learning incentives.
- Execution metrics can improve while validation performance worsens.
- Group-aware mechanisms can look good in routing metrics but reduce policy adaptivity.

## Required Improvement

HSA should assign failure penalties for:

- buy-router behavior,
- low sell-side activity,
- trigger spam,
- replay-only gains,
- group-quality optimism,
- high cash duration,
- degraded drawdown during rallies.

## Conservative HSA Gate

Policy-forward replay now has to pass a pessimistic gate before a candidate is
worth packaging for Huawei:

```text
raw replay score
  -> robust lower-bound score
  -> historical replay-vs-truth penalty
  -> failure-tag penalty
  -> conservative promotion decision
```

Hard failure tags are:

```text
buy_router_risk
weak_sell_side
cash_lock_in_risk
source_replay_overpredicts_real_baseline
historical_topk_overprediction_penalty
historical_rescorr_groupquality_overprediction_penalty
baseline_guard_failed
weak_fold_support
```

Soft calibration tags include:

```text
loose_recovery_gate
cash_drag_risk
```

This is intentionally pessimistic. R7 showed that a plausible controller can
look good in policy-forward replay and still underperform after PPO retraining.
The gate is supposed to reject that class of optimistic false positive.

## Recovery Confidence Calibration

`recovery_score` is not allowed to mean "confidence" by definition. It has to
be calibrated on train traces:

```text
bucket recovery_score / confidence_rerisk by quantiles
  -> future 5d and 20d residual returns
  -> drawdown after trigger
  -> profitable rerisk rate
  -> train-only thresholds
```

If high recovery score only captures a raw market bounce, HSA should tag the
candidate as `recovery_primitive_chases_market_bounce` or lower its confidence.

## Stage Feedback

HSA should not rely only on controller logs. Once Stage 1-4 artifacts exist,
use primitive-level behavior as additional evidence:

- Does a stress primitive actually protect in bear regimes?
- Does a recovery primitive earn after recovery triggers, or only chase rallies?
- Is a Top-K primitive a real buy/sell allocator, or just a buy-router?
- Are profitable codes market-rational, or only constant cash exposure?

These checks do not replace PPO metrics; they catch behavioral failure modes
that aggregate validation Sharpe can hide.

## External Archive Calibration

The external archive at `D:\stage0_1` is now indexed into `HS/data/external_stage0_1/`.

HSA should use it as a broader prior:

- PD execution and deadzone/asym-speed families are historically strong.
- Flat PD/PID baselines are hard to beat and should remain sanity baselines.
- Root-split cash-heavy variants should be penalized if they improve drawdown only by persistent high cash.
- Hierarchical/group mechanisms must be separated by role:
  - discovered topology as the action hierarchy can be strong, as seen in the local full-fold E9 rescorr rerun;
  - rescorr group-quality as a later execution overlay is weaker, as seen in R7 versus R6c.
- Incomplete fold coverage must lower confidence; do not compare a 1-fold archive row to a 4-fold candidate as equal evidence.

## Current Artifact Calibration

`HS/data/current_stage0_1/` adds a direct full-fold R7 truth row:

```text
R6c selection ~= 0.732
R7 selection ~= 0.716
```

This means HSA should not blacklist rescorr, but it should penalize rescorr overlays that add complexity without a clear improvement over R6c.


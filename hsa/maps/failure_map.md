# Failure Map

## Buy-Router Failure

Symptom:

- Buy flow is frequent and filled.
- Sell flow is near zero.
- Top-K affects only where new risk goes, not what gets reduced.

Observed in:

- R4/R6 Top-K variants.
- R7 remained close to this pattern.

Mitigation:

- Separate buy and sell priorities.
- Add residual deterioration and group-overweight sell terms.
- Require buy confirmation in recovery.
- Audit sell-side activity by fold.

## Replay Optimism

Symptom:

- Policy-forward or replay predicts a candidate should beat current best.
- Real PPO retraining underperforms.

Observed in:

- R7 versus R6c.

Likely causes:

- Frozen-policy intent does not capture retraining feedback.
- Replay under-penalizes new constraints that reduce learning signal.
- Group-quality gates improve execution metrics but hurt PPO exploration.

Mitigation:

- Calibrate replay scores against real-run truth.
- Add failure tags and pessimism penalties for known fragile mechanisms.
- Require at least one policy-forward check for high-impact controller edits.

## Cash Lock-In

Symptom:

- Strategy enters cash and re-risks too slowly.

Mitigation:

- Recovery trigger with residual confirmation.
- Avoid overly strong re-risk confidence slice.
- Track cash duration and missed rally windows.

## Trigger Spam

Symptom:

- K-window closes too often.
- Effective K collapses toward daily trading.

Mitigation:

- Persistence and cooldown.
- Separate risk-break from recovery.
- Calibrate thresholds on train traces.

## Static Singleton Topology

Symptom:

- A singleton group receives a large group allocation, effectively becoming a single-stock bet.

Observed earlier with:

- Static sector tree where Energy = CVX.

Mitigation:

- No-singleton topology.
- Merge small groups.
- Add group concentration audit.


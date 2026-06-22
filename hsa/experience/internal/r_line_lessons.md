# Internal Experience: R-Line Lessons

## Strongest Current Direction

R6c is the strongest practical candidate so far:

```text
root K20
stock K5
PD execution
mild root slice
group/risk-aware Top-K buy/sell routing
internal trading days
```

## Key Lessons

- K-window policy helps reduce daily cash accumulation and action churn.
- PD execution improved over direct equal-slice in K-window settings.
- Loose recovery triggers improved some metrics but spammed early closes.
- Strict triggers underfired.
- Confidence-slice must be asymmetric: stronger for de-risk, milder for re-risk.
- Top-K can become a buy-router if sell-side pressure is too weak.

## Current Open Problem

R7 introduced rescorr group-quality logic but underperformed. HS should treat this as a replay-calibration failure case.


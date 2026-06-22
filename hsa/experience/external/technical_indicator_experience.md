# External Experience: Technical Indicators

Project notes and technical-analysis references are useful here only when they become executable, leakage-safe features or gates.

## Useful Principles

- Prefer change/rate features over raw levels when the goal is event detection.
- Trend confirmation should not be enough for re-risk; breadth and residual confirmation matter.
- Volatility shock is asymmetric: it matters more for de-risk than for re-risk.
- A signal must be evaluated by forward calibration, not by visual plausibility.

## Translation To Confidence Logic

For de-risk:

```text
market down + VIX shock + residual deterioration + breadth shortfall
```

For re-risk:

```text
residual improvement + breadth recovery + stress below cap
```

Market-up alone should not open the gate.

## Guardrail

Technical indicators are not truth. They are candidate components. Every component must be logged and forward-calibrated.


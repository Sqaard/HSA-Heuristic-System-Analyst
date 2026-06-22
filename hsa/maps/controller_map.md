# Controller Map

## Current R-Line Structure

```text
policy
  -> root risk/cash target
  -> stock target / group-aware routing signals
  -> event triggers
  -> confidence scaling
  -> Top-K routing
  -> PD execution
  -> executed portfolio
```

## Root Layer

Purpose: decide risk exposure versus cash.

Key logs:

- `root_anchor_risk_day`
- `root_anchor_cash_day`
- `cash_trade_delta`
- `cash_trade_direction`
- `confidence_rerisk`
- `confidence_derisk`
- `risk_stress`
- `recovery_score`
- `recovery_trigger`
- `risk_break_trigger`

Known lesson: root-level event triggers can help, but loose recovery triggers create too many early window closes.

## Stock Layer

Purpose: convert risky exposure into stock-level allocation and execution.

Key logs:

- `trade_delta_weight_<ticker>`
- `trade_abs_weight_<ticker>`
- `trade_direction_<ticker>`
- `stock_buy_confidence_<ticker>`
- `stock_sell_confidence_<ticker>`

Known lesson: confidence-slice can control churn but can also slow re-risk too much.

## Group / Risk-Aware Layer

Purpose: route buys/sells through group quality, risk, and residual signals.

Known lesson: group-aware logic must be tested with real policy-forward and then PPO, because replay can overestimate group-quality improvements.

## Top-K Layer

Purpose: prioritize which stocks receive incremental buy/sell flow.

Current best practical form:

- Top-K should route incremental flow, not move all risk capital into top names.
- Buy gates should require residual/recovery confirmation.
- Sell priorities should strengthen under risk-break and residual deterioration.
- Top-K must not block de-risking when more sells are needed.

Failure mode: if the layer mostly routes buys and rarely sells, it becomes a buy-router rather than a real reallocation layer.


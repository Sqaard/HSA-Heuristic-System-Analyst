# Internal Experience: Joseph Stage Lessons

## Stage 1

KMeans was selected as the primary primitive extraction method for the current model because it produced stronger code utilization, lower reconstruction-over-variance, longer temporal coherence, and higher cross-fold NMI than the tested VQ-VAE run.

## Stage 2

The new model is easier to interpret than `custom_custom` because it logs explicit behavioral layers:

- risk/cash target and execution,
- confidence and trigger scores,
- group/routing behavior,
- stock-level buy/sell weights,
- Top-K routing.

## Stage 4 Feedback

Joseph found that some primitives earn money in train+validation, while stress primitives are defensive: they help in bear regimes and lag in bull regimes.

Current R6c KMeans Stage feedback:

- `baseline_hold`: statistically significant earner, Sharpe about `3.0`, roughly `43%` of total train+validation P&L.
- `risk_on`: Sharpe about `2.6`.
- `cash_heavier+active_trading`: Sharpe about `1.7`.
- `stress`: Sharpe about `-0.29` overall, but it is defensive: about `+0.46` in bear regimes and `-0.67` in bull regimes.
- Market axis is strong: TCAV regime AUC about `0.95`, VIX concept about `0.85`.
- Returns-based macro factor is weak: `R2 < 0.07`.

Interpretation: the primitive structure is not random. It captures market
condition and controller behavior, but the weakest part is still stock/alpha
selection. HSA should reward candidates that improve stock-selection evidence
without turning into a pure market-axis classifier.

## Current Need

Out-of-sample frozen 2022-2023 rollout has been prepared locally. Joseph still
needs to run / return frozen Stage 4 primitive P&L attribution before we claim
the structure holds outside train+validation.


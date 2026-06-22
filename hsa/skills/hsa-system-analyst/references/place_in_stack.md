# Place In The Interpretable Trading Bot Stack

HSA owns the right to improve.

```text
Portfolio-Aware Search -> FinGPT -> CHRL -> Interpretable CHRL -> HS / HSA -> capital
right to read           -> meaning -> act  -> diagnose           -> improve -> deploy
```

CHRL acts through an interpretable hierarchy. Interpretable CHRL explains
behavior through primitives, concepts, and P&L attribution. HSA turns those
explanations plus world-picture and experiment memory into the next vetted
change.

## Boundary With CHRL

HSA proposes and screens. CHRL's evaluator and frozen test confirm.

HSA may not silently change:

```text
data
folds
costs
reward accounting
validation rules
frozen test firewall
```

## Current Practical Reference

R6c is the strongest practical reference candidate. It represents the lesson
that useful constraints can improve behavior, but must not become a hidden
portfolio manager.

R7 is the warning case: policy-forward replay overestimated a group-quality
mechanism that did not survive PPO retraining as well.

## Main Failure Map

| Failure | Symptom | Guard |
|---|---|---|
| Buy-router | Buys filled, sells near zero | Separate buy/sell audit and residual deterioration sell terms |
| Weak sell-side | Model cannot unload losers | Sell budget / risk-break / deterioration triggers |
| Cash lock-in | Enters cash and misses rallies | Recovery calibration and cash-duration audit |
| Trigger spam | K-window collapses to daily | Persistence, cooldown, effective-K logging |
| Static singleton topology | One-stock group becomes a hidden bet | No-singleton grouping and concentration audit |
| Replay optimism | Replay winner fails in real PPO | Pessimistic gate and real-truth calibration |

## Relation To Companion Skills

Use companion skills for their domains:

```text
chrl-self-evolving-agent: CHRL agent, firewall, primitives, frozen test
fingpt-feature-generator: text feature generation and source discipline
fingpt-chrl-text-feature-semantic-layer: text-feature evaluation and diagnostics
hsa-controller-search: improvement search and promotion control
```

When the task is "what should we try next, and is it worth a real run?", start
with HSA.



# HSA 02. Detailed Methodology And Implementation Plan

## Goal

Build HSA as the fast research engine of the Self-Evolving Interpretable Trading
Bot. HSA should make the project faster without making it less rigorous.

## Input Memory

HSA uses four memory streams.

| Memory | Source | Use |
|---|---|---|
| External world picture | `experience/Economic World Picture`, `experience/Technical Trading Bot Picture` | mechanism priors and failure warnings |
| Internal experiment memory | E/R/T/H/W/P experiment reports | what already helped or failed |
| CHRL behavior logs | raw/scheduled/executed targets, confidence, Top-K, group pressure | layer-level failure attribution |
| Interpretable CHRL primitives | hidden/action/concept codes and P&L | behavior-level failure attribution |

Generated HSA source inventory:

`C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\experience\WORLD OF BEST TRADING BOT\_codex_work\hsa_source_inventory_20260621.json`

## Candidate Lifecycle

### Step 1. Hypothesis Card

Each idea starts as a card:

```text
mechanism:
target failure:
affected CHRL layer:
expected behavior change:
cheap rejection test:
full-run promotion metric:
known risks:
```

### Step 2. Mechanism Classification

HSA maps the idea to a skill:

- risk-budget skill;
- residual stock-selection skill;
- group-topology skill;
- execution constraint skill;
- reward/action-space skill;
- text/evidence skill;
- primitive/pretrain skill;
- validation/evaluator skill.

### Step 3. Cheap Tests

Use increasing cost:

1. static code/config sanity;
2. data leakage and point-in-time checks;
3. policy-forward replay;
4. controller replay;
5. latent behavior replay;
6. primitive/concept screen;
7. short proxy training;
8. full walk-forward.

### Step 4. Pessimistic Gate

HSA should penalize:

- cash lock-in;
- buy-router behavior;
- weak sell-side;
- excessive churn;
- rally underparticipation;
- topology artifacts;
- projection/controller hiding weak policy;
- fold fragility.

### Step 5. Promotion

A candidate is promoted only if it improves a target failure without damaging
the guardrails:

```text
return/drawdown
max drawdown
turnover
cash exposure
regime stability
primitive P&L
behavior interpretability
```

## First HSA Implementation Queue

1. Convert year-by-year notes into structured `external_experience.jsonl`.
2. Convert internal experiment summaries into `internal_experience.jsonl`.
3. Build a mechanism-skill registry with known pass/fail priors.
4. Add primitive P&L feedback as candidate score components.
5. Add P12 behavior replay only as a behavior screen, not a P&L oracle.
6. Require a fixed evaluator before any agent modification.
7. Produce a leaderboard with both score and failure tags.

## Why This Is Different From Random Search

Random search mutates parameters.

HSA mutates mechanisms under memory:

```text
idea -> mechanism -> known failure -> cheap test -> conservative promotion
```

That is why HSA is the technical bridge between human-like reasoning and safe
model improvement.


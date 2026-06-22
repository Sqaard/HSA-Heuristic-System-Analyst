# HSA 03. Skill Library And Experience Map

## Purpose

This file translates the full `experience` corpus into the skills HSA should
use when improving CHRL.

## Skill Families

### 1. Validation Firewall Skill

Use when a candidate improves metrics suspiciously.

Checks:

- point-in-time features;
- fold consistency;
- search accounting;
- benchmark comparison;
- cost/turnover stress.

Corpus basis: repeated validation/overfitting themes in technical annual and
multi-year files.

### 2. Regime Robustness Skill

Use when a candidate performs well only in one market state.

Checks:

- bull/stress/recovery split;
- VIX and trend buckets;
- residual breadth buckets;
- primitive activation by regime.

Corpus basis: economic regime dependence and CHRL regime-stability feedback.

### 3. Execution Realism Skill

Use when high return comes with turnover, slippage, or synthetic execution
assumptions.

Checks:

- daily L1 turnover;
- cost stress;
- sell-side pressure;
- forced cleanup;
- execution gap.

### 4. CHRL Layer Attribution Skill

Use when a candidate improves or fails but the cause is unclear.

Map failure to:

- risk allocation;
- group routing;
- stock selection;
- execution constraint;
- reward/action distribution.

### 5. Primitive Feedback Skill

Use when behavior primitives show a recurring weakness.

Examples:

- stress primitive protects but lags rallies;
- buy-router primitive over-buys;
- active-trading primitive churns;
- baseline-hold primitive carries P&L.

### 6. Evidence-Gate Skill

Use when text/source features are proposed.

Checks:

- source availability;
- provenance;
- text feature ablation;
- source quality vs extraction quality;
- no free-form LLM trading.

### 7. Failure Memory Skill

Use before every new candidate.

Ask:

```text
Which old failure does this resemble?
What exact guard prevents repeating it?
```

## Practical HSA Card Template

```yaml
candidate_id:
source_idea:
mechanism_skill:
target_failure:
affected_layer:
expected_log_change:
cheap_tests:
promotion_metric:
failure_tags_to_watch:
decision:
```

## Current Highest-Value HSA Targets

1. Improve sell-side without overtrading.
2. Reduce rally underparticipation without destroying drawdown control.
3. Add text/evidence signals only through source-quality gates.
4. Improve group topology without singleton or topology artifacts.
5. Use primitive feedback to tune constraints and pretrain, not to overwrite the evaluator.


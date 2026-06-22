# Loop And Candidate Lifecycle

Use this reference when turning a raw idea into an HSA candidate.

## Four Memory Streams

HSA should read these before proposing a real run:

| Memory | Local sources | Purpose |
|---|---|---|
| External world picture | `experience/`, `experience/WORLD OF BEST TRADING BOT/` | Mechanism priors and economic warnings |
| Internal experiment memory | E / R / T / H / W / P reports, `HS/experience/internal/` | What already helped or failed |
| CHRL behavior logs | target, scheduled, executed weights, confidence, triggers, Top-K, group pressure | Layer-level failure attribution |
| Interpretable primitives | Stage 1-4 hidden/action/concept/P&L outputs | Behavior-level failure attribution |

Ask first: which old failure does this idea resemble, and what guard prevents
repeating it?

## Hypothesis Card

Every candidate starts as a card:

```text
mechanism:
target failure:
affected CHRL layer:
expected behavior change:
cheap rejection test:
full-run promotion metric:
known risks:
fixed baseline:
```

No card means no trial.

## Mechanism Classification

Choose the most specific family:

```text
risk-budget
residual-stock-selection
group-topology
execution-constraint
reward-action-space
text-evidence
primitive-pretrain
validation-evaluator
```

Mechanism class controls priors, known failure tags, and which evaluator is
valid.

## Cheap-Test Ladder

```text
1 static code/config sanity
2 leakage and point-in-time checks
3 log replay
4 policy-forward replay
5 latent behavior replay
6 primitive/concept screen
7 short proxy training
8 full walk-forward
9 Huawei package
```

Stop as soon as a cheaper stage rejects. A rejected idea is still useful if it
updates failure memory.

## Trial Artifacts

Every meaningful HSA cycle leaves two artifact types:

```text
result artifact:   what happened to the candidate
learning artifact: what the HSA agent should do differently next time
```

Concrete files usually include:

```text
hypothesis_card.md
candidate_config.yaml
replay_result.json or summary.csv
failure_tags.json
promotion_decision.md
SkillLens audit
```

## Decision Vocabulary

Use one of:

```text
reject
keep_as_hypothesis
run_short_proxy
run_full_walk_forward
promote_to_huawei_candidate
promote_to_teacher_candidate
```

If the decision depends on missing evidence, say which evidence is missing and
which cheaper test should produce it.



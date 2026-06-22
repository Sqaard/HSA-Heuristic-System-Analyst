# HSA V2 Memory And Accuracy

Use this reference when scoring, calibrating, or improving the HSA system.

## HSA V2 Stack

The current HSA stack contains:

1. Multi-fidelity evaluation ladder.
2. Pessimistic promotion gate.
3. Failure-mode memory and prioritized replay.
4. Mechanism skill library.
5. Quality-diversity archive.
6. Bayesian surrogate for ranking only.
7. Causal ablation ledger.
8. Stage-feedback loop from P4-P12 SSL/pretrain artifacts.
9. Typed candidate grammar.
10. SkillLens and SkillOpt self-improvement protocol.

Main local artifacts:

```text
HS/data/hsa_v2/candidate_ledger_scored.csv
HS/data/hsa_v2/failure_memory.csv
HS/data/hsa_v2/skill_library_v2.yaml
HS/data/hsa_v2/quality_diversity_archive.csv
HS/data/hsa_v2/causal_ablation_ledger.csv
HS/data/hsa_v2/stage_feedback_memory.csv
HS/data/hsa_v2/surrogate_proposed_candidates.csv
HS/data/hsa_stage_loop/stage_loop_candidate_scores.csv
```

## Ranker Vs Estimator

HSA should be treated as a mechanism-aware ranker with conservative gates, not
as a perfect return predictor.

Use two scores:

```text
hsa_v2_accuracy_score      = what looks best by evidence
hsa_v2_conservative_score  = what is safe enough to spend cloud budget on
```

A high accuracy score with a low conservative score means promising but not yet
safe.

## Replay-Optimism Lesson

Frozen-policy replay can over-credit mechanisms that look good under the
current policy but degrade after PPO retraining. R7 is the canonical trap:
rescoring/group-quality replay looked promising, but the real PPO run was
weaker. R6c remains the practical reference.

Therefore:

```text
replay lift != promotion
surrogate rank != promotion
P12 behavior screen != P&L oracle
```

Promotion requires failure-memory checks, conservative bounds, and at least a
policy-forward or real-run confirmation depending on impact.

## SSL / Pretrain Evidence Rules

Use P4-P12 carefully:

```text
P4 PM+Trader warm-start: usable teacher candidate
P6 EMA action prototypes: soft action-style targets
P9 stability embeddings: behavior-memory regularization / screen
P10 concept tags: diagnostics and failure tags
P12 residual world model: behavior/flow screen only
P5 exact action tokens: do not use as hard labels without softening
```

All labels must be train-only and audited for leakage.

## SkillLens And SkillOpt

SkillLens observes and explains. It should produce a learning artifact after
important HSA cycles, especially when replay and truth disagree.

SkillOpt edits reusable procedure. It is allowed only when the edit improves
held-out cases or fixes a repeated failure mode without breaking gates.

Before accepting a SkillOpt edit, run:

```powershell
python HS/tools/skillopt_preflight.py HS/records/experiments/<skillopt_note>.md
```

Then update:

```text
HS/skills/skill_edit_log.md
HS/skills/skill_scoreboard.csv
```



# HS Agent Rules

This file defines how an agent should work inside the `HS/` subproject.

## Allowed

- Add or update hypothesis, experiment, result, and audit cards.
- Update maps when a new mechanism, artifact, or failure mode is discovered.
- Add HSA candidate definitions and evaluation metadata.
- Add replay/search tools that read existing logs and artifacts.
- Add narrow validation checks that make experiments easier to trust.
- Summarize external papers or project notes into `experience/external/`.
- Summarize internal experiment outcomes into `experience/internal/`.

## Not Allowed Without Explicit Request

- Change original market data or fold boundaries.
- Change reward functions or transaction costs.
- Change PPO training defaults.
- Change Stage 1/Stage 2 protocols.
- Delete artifacts that are still referenced by maps or experiment cards.
- Promote replay-only winners as real winners without a real policy-forward or PPO check.

## Required Workflow

For HSA/controller-search tasks, first load the project-local Codex skill:
`skills/hsa-controller-search/SKILL.md`. It is the canonical operating manual
for candidate lifecycle, cheap-test ladder, pessimistic gates, replay optimism,
and SkillLens / SkillOpt discipline.

1. Read the relevant maps first.
2. Write or update a hypothesis card.
3. Identify what is being changed and what stays fixed.
4. Run the cheapest valid evaluator first.
5. Compare against ground-truth experiments when available.
6. Write a result/audit card.
7. Update failed-direction memory if the idea fails.
8. Update `skills/agent_skill.md` only when a procedure is reusable.
9. Use `skills/skilllens_skillopt_protocol.md` before changing the skill itself.

## Promotion Rule

A candidate can move from replay to cloud training only if it passes the active gates in `evaluators/gates.yaml` and has an explicit caveat section.

## Leakage Rule

Any train-only statistic must be computed only on the training split and then frozen for validation/test. If a statistic is monthly or rolling, the card must specify the exact as-of rule.

## SkillLens / SkillOpt Rule

SkillLens is used after HSA loops or completed experiments to inspect experience and propose skill edits.

SkillOpt is used only when there is enough evidence to edit `skills/agent_skill.md`; the edit must pass held-out gates before it becomes the default workflow.

## Coding Agent Self-Improvement Rule

For every meaningful HSA cycle, the coding agent must leave two different kinds of artifacts:

1. A result artifact: what happened to the model or candidate.
2. A learning artifact: what the HSA agent should do differently next time.

The learning artifact is a `skillLens` audit when the result changes search behavior, exposes a failure mode, or contradicts replay. A `skillOpt` experiment is required before changing reusable skills, gates, or promotion rules.


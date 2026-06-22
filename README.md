# HSA: Heuristic System Analyst

Research-control system for improving an interpretable reinforcement-learning
trading agent without trusting raw backtest optimism.

HSA is the improvement layer of the broader interpretable trading-bot stack. It
does not place trades and does not replace PPO. It reads experiment history,
controller logs, primitive diagnostics, failure memory, and external research
notes, then decides which candidate idea is worth a real training run.

```text
Heuristic Learning proposes ideas.
HSA tests them cheaply.
Only gated candidates may change the trading agent.
```

## Abstract

I built HSA to solve a practical research problem: after dozens of CHRL trading
experiments, the bottleneck was no longer "can we invent more ideas?", but "can
we reject weak ideas before spending cloud training budget?"

HSA turns model improvement into a controlled pipeline:

1. describe the target failure;
2. map the idea to a known mechanism;
3. run the cheapest valid test first;
4. penalize known failure modes;
5. promote only if conservative gates pass.

The key result is not a new trading model by itself. The result is a system that
makes model improvement faster, more auditable, and harder to fool with replay
or surrogate optimism.

## Place In The Trading Bot Stack

```mermaid
flowchart LR
    A["Portfolio-Aware Search<br/>right to read"] --> B["FinGPT Feature Generator<br/>right to meaning"]
    B --> C["CHRL Trading Agent<br/>right to act"]
    C --> D["Interpretable CHRL<br/>right to diagnose"]
    D --> E["HSA<br/>right to improve"]
    E --> F["Cloud PPO + frozen test<br/>right to capital"]
```

HSA is the last research layer before expensive training. CHRL acts.
Interpretable CHRL explains behavior. HSA decides which proposed improvement
deserves implementation.

## Result 1: HSA Became A Much Better Ranker

On curated E1-E12 experiment truth, the older component-prior ranking was weak.
HSA v2 became much stronger as a ranker, while deliberately staying pessimistic
for promotion safety.

![HSA ranker accuracy](docs/assets/hsa_ranker_accuracy.png)

| Scoring system | Spearman rank correlation | MAE | Interpretation |
|---|---:|---:|---|
| Old component prior | 0.216 | 0.117 | Weak ranking of candidate quality |
| HSA v2 conservative | 0.776 | 0.231 | Better ranking, intentionally pessimistic |
| HSA v2 pessimistic | 0.902 | 0.196 | Strongest simple ranker |
| Calibrated metadata model | 0.993 | 0.019 | Best leave-one-out calibration, screening only |

Feynman summary: HSA is not trying to guess the exact final Sharpe. It is trying
to sort ideas so bad candidates are stopped early and promising ones reach the
next gate.

## Result 2: Failure Memory Finds The Repeated Traps

The system stores failure tags instead of letting the agent repeat old mistakes.
The most frequent traps were weak fold support, high turnover, cash drag, and
cash lock-in.

![HSA failure modes](docs/assets/hsa_failure_modes.png)

| Failure mode | Why it matters |
|---|---|
| `weak_fold_support` | Candidate works only in narrow folds |
| `high_turnover` | Apparent alpha may disappear after costs |
| `cash_drag` | Agent becomes too defensive and misses rallies |
| `cash_lock_in` | Agent exits risk but cannot re-enter quickly |
| `buy_router` | Top-K logic routes buys but does not fix sell-side behavior |

Feynman summary: HSA remembers the ways the research process fooled itself. A
new idea must explain why it is not just the same old failure with a new name.

## Result 3: Stage Feedback Turns Interpretability Into Search Signal

HSA uses primitive and behavior diagnostics from Interpretable CHRL as a search
input. The current reference teacher, CHRL R6c, is stage-backed: it has primitive
evidence, concept alignment evidence, and behavior-screen evidence. New ideas
without those traces are not rejected automatically, but they are routed to the
next cheapest missing test.

![HSA stage feedback](docs/assets/hsa_stage_loop_top_candidates.png)

| Candidate family | Stage-loop decision | Meaning |
|---|---|---|
| R6c reference teacher | stage-backed reference | usable as current interpretable teacher |
| R7 rescorr variant | keep as hypothesis | replay looked good, but real PPO was weaker |
| P4/P6/P9/P10 candidates | short proxy trace | promising, but missing own hidden/action traces |

Feynman summary: an idea is not allowed to borrow another model's
interpretability evidence. If a new candidate wants stage credit, it must
produce its own traces.

## Method In One Picture

```mermaid
flowchart TD
    A["New idea"] --> B["Hypothesis card"]
    B --> C["Mechanism class"]
    C --> D["Failure memory lookup"]
    D --> E["Cheapest valid test"]
    E --> F["Replay / policy-forward / behavior screen"]
    F --> G["Pessimistic gate"]
    G --> H{"Promote?"}
    H -- "No" --> I["Failure tag + SkillLens lesson"]
    H -- "Maybe" --> J["Short proxy / missing-stage test"]
    H -- "Yes" --> K["Huawei / PPO package"]
    K --> L["Real result"]
    L --> M["SkillOpt only if held-out evidence supports a rule change"]
    M --> D
```

## Methodology

| Question | HSA rule |
|---|---|
| What problem does this idea solve? | Name the target failure before code |
| What mechanism changes? | Classify as risk-budget, stock-selection, group-topology, execution, reward/action-space, evidence, primitive/pretrain, or evaluator |
| What is the cheapest rejection test? | Start with sanity, leakage, replay, policy-forward, behavior screen, then short proxy |
| What can go wrong? | Attach failure tags before interpreting success |
| Can it go to cloud? | Only if the conservative gate passes |

## Repository Layout

| Path | Purpose |
|---|---|
| `docs/world-picture/` | HSA world picture, methodology, skill library, and draw.io architecture |
| `hsa/skills/hsa-system-analyst/` | Project-local Codex skill / operating manual |
| `hsa/maps/` | System, artifact, mechanism, lineage, and failure maps |
| `hsa/evaluators/` | Gate and evaluator contracts |
| `data/hsa_v2/` | Compact candidate ledgers, failure memory, QD archive, promotion ladder |
| `data/hsa_v2_accuracy/` | Accuracy audit and calibration metrics |
| `data/hsa_stage_loop/` | Stage-feedback candidate scores |
| `tools/` | Local HSA scripts copied from the research workspace |
| `scripts/plot_hsa_results.py` | Rebuilds README figures from compact CSV files |

## Rebuild Figures

```bash
pip install -r requirements.txt
python scripts/plot_hsa_results.py
```

## Evidence Files

| File | Purpose |
|---|---|
| `data/hsa_v2_accuracy/HSA_V2_ACCURACY_AUDIT.md` | Ranking and calibration audit |
| `data/hsa_v2/HSA_V2_FULL_STACK_REPORT.md` | Implemented HSA v2 stack and failure memory |
| `data/hsa_stage_loop/HSA_STAGE_FEEDBACK_LOOP_REPORT.md` | Stage-feedback loop and primitive evidence routing |
| `docs/world-picture/HSA_01_WORLD_PICTURE_FOR_HEURISTIC_SYSTEM_ANALYST.md` | Role of HSA in the self-evolving bot |
| `docs/world-picture/HSA_02_DETAILED_METHODOLOGY_AND_IMPLEMENTATION_PLAN.md` | Candidate lifecycle and implementation plan |
| `docs/world-picture/HSA_03_SKILL_LIBRARY_AND_EXPERIENCE_MAP.md` | Mechanism skill families and failure checks |

## Limitations

- HSA is a research-control layer, not a live trading policy.
- Replay and surrogate scores can overestimate mechanisms that fail after PPO
  retraining.
- The calibrated metadata model is a screening tool, not a promotion authority.
- Candidate promotion still requires real policy-forward or full PPO evidence.
- The frozen out-of-sample test belongs to the CHRL / Interpretable CHRL
  firewall, not to HSA alone.

## Related Projects

- Trading model: [CHRL - Constrained Hierarchical Reinforcement Learning](https://github.com/Sqaard/CHRL-Constrained-Hierarchical-Reinforcement-Learning)
- Interpretability and intervention layer: [Interpretable CHRL](https://github.com/Sqaard/Interpretable-CHRL)
- Earlier feature-ablation project: [RL-based Feature Ablation](https://github.com/Sqaard/RL-based-Feature-Ablation)


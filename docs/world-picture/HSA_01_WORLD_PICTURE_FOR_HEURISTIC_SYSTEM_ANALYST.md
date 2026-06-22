# HSA 01. World Picture For Heuristic System Analyst

## Why This File Exists

The current best-bot architecture already mentions HSA, but HSA needs its own
world picture. In this project HSA is not a side utility. It is the system that
turns economic theory, technical trading-bot doctrine, CHRL logs, primitive
diagnostics, and failure memory into fast, bounded hypothesis tests.

Source notes:

- `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\experience\WORLD OF BEST TRADING BOT\_codex_work\hsa_year_by_year_notes_20260621.md`
- `C:\Users\ivanp\RL for Time-Series Forecasting\data_RLagent_for_Joseph\experience\WORLD OF BEST TRADING BOT\_codex_work\hsa_source_inventory_20260621.json`

Files processed for this HSA pass: `476` readable files.

## Core Definition

```text
Heuristic Learning proposes ideas.
HSA tests them cheaply before they are allowed to change the trading agent.
```

HSA is therefore the "right to improve" layer:

```text
right to read -> right to meaning -> right to action -> right to improvement -> right to capital
```

CHRL is the action system. Interpretable CHRL explains behavior. HSA decides
which proposed improvement is worth implementing.

## What HSA Must Do

1. Deep analysis.
   HSA reads experiment history, world-picture files, logs, primitive P&L, and
   failure tags to understand why a candidate might help.

2. Interpretation.
   HSA maps a new idea to a known mechanism: risk allocation, group routing,
   stock selection, execution pacing, text evidence, reward shaping, or
   primitive control.

3. Rapid testing.
   HSA uses cheap checks before expensive PPO/Huawei runs:

   - code sanity;
   - data contract checks;
   - policy-forward replay;
   - controller replay;
   - primitive/concept behavior screen;
   - P12-style latent behavior replay;
   - pessimistic lower-bound scoring;
   - failure-memory matching.

4. Promotion control.
   HSA rejects weak candidates before implementation. It promotes only
   candidates that address a known failure and pass conservative gates.

## Main HSA Knowledge From The Corpus

The economic corpus contributes:

- regime dependence;
- liquidity fragility;
- credit/backstop dynamics;
- narrative/crowding risks;
- technology truth vs investable truth.

The technical corpus contributes:

- validation firewall;
- point-in-time discipline;
- cost/slippage/capacity realism;
- execution-aware alpha;
- failure-memory-driven simplification.

The CHRL corpus contributes:

- R6c as current best interpretable teacher;
- hierarchy alone is not enough;
- constraints drove the risk-control gain;
- Top-K often becomes a buy-router;
- complex two-agent variants can fail if the training contract is weak;
- primitive feedback can identify profitable and defensive behaviors.

## HSA Operating Principle

```text
No idea becomes code until HSA can say:
1. which failure it addresses;
2. which mechanism it uses;
3. how it can fail;
4. which cheap test should reject it;
5. which full-run metric must improve.
```

## HSA Output Contract

Every HSA trial should produce:

```text
hypothesis_card.md
candidate_config.yaml
replay_result.json
failure_tags.json
promotion_decision.md
```

The decision is one of:

```text
reject
keep_as_hypothesis
run_short_proxy
run_full_walk_forward
promote_to_teacher_candidate
```


# System Map

## Layers

```text
market data / features
  -> Stage 0.1 PPO policy
  -> execution controllers and safety logic
  -> behavioral logs
  -> Stage 1 self-supervised primitives
  -> Stage 2 behavioral diagnostics
  -> Stage 3/4 primitive validation
```

HS sits around the controller and analysis loop:

```text
experiment history
  -> HSA candidate generation
  -> replay / policy-forward evaluation
  -> pessimistic gate checks
  -> recovery confidence calibration
  -> Stage 1-4 primitive feedback when available
  -> cloud PPO run when justified
  -> audit back into HS
```

## Active Code Anchors

- `src/ppo/stage0_1_weight_env.py`: environment, execution logic, reward, daily logs.
- `src/ppo/stage0_1_train.py`: fold materialization, train/eval entrypoint.
- `src/ppo/dirichlet_policy.py`: Beta/Dirichlet policy distributions.
- `src/ppo/instrumented_ppo.py`: PPO diagnostic logging.
- `scripts/counterfactual_policy_forward_replay.py`: policy-forward replay.
- `scripts/hsa_policy_forward_search_loop.py`: HSA search loop.
- `scripts/hsa_candidates.py`: candidate and mutator definitions.
- `scripts/hsa_truth.py`: ground-truth registry and scoring helpers.

## Current Bottleneck

HSA can rank candidates cheaply, but it can still overestimate mechanisms that look good under frozen-policy replay and degrade after PPO retraining. R7 is the main current example.

## Asset-Relation View

The current preferred interpretation is:

```text
root/risk-cash layer:
  reads market condition

stock layer:
  scores individual residual stock opportunity

group / graph / hierarchy layer:
  describes relations between stocks and acts as context, budget topology, and
  interpretation lens
```

Graph-like means stocks are treated as related nodes rather than independent
columns. Edges can be residual correlations, target-weight co-movement,
sector membership, liquidity similarity, or learned attention. Hierarchical
means those relations are compressed into a tree or groups, such as:

```text
market -> risk/cash -> group/cluster -> stock
```

For this project, rescorr groups should be used as topology/context for
stock routing and interpretation, not as a late overlay that hides bad stock
selection.


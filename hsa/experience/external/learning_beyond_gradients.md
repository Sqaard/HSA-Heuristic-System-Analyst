# External Experience: Learning Beyond Gradients

Source idea: heuristic learning treats the software system as the learned object.

## What Transfers Here

- The search space is not only neural weights.
- Rules, controllers, filters, logs, maps, and evaluation gates are part of the system.
- A useful agent should accumulate experience as reusable procedures and failed-strategy memory.
- The repo should expose clear surfaces for safe edits.

## Translation To This Project

Instead of only asking "which PPO model is best?", HS asks:

```text
Which controller rule, with which gates and logs, survives validation and real PPO retraining?
```

Useful output is not just a score. It is:

- a candidate,
- why it should work,
- what it changes,
- what it leaves fixed,
- what failed before,
- what evidence supports promotion.

## Current Risk

If HSA mutates too freely, it can overfit replay. Therefore HS needs:

- explicit gates,
- held-out folds,
- failure tags,
- real-run calibration.


# Experiment Lineage Map

## E-Line

- E1: architecture/features baseline checks.
- E2: root split with risk-cash prior.
- E3: separate encoders / feature routing.
- E4: asymmetric de-risk and re-risk speed.
- E5: deadzone to reduce action chatter.
- E6: learned Kp gates.
- E7: Dirichlet-tree hierarchy.
- E8: logistic-normal group/root distribution.
- E9: discovered hierarchy, residual-correlation and target-cov variants.
- E10: bottom-up safety veto.
- E11: projection safety layer.
- E12: interpretable style meta-policy.

## R-Line

- R1: K-window root update, equal-slice / PD variants.
- R2: event stop/recovery triggers.
- R3: confidence-slice with residual stock features.
- R4: Top-K Dirichlet-potential routing.
- R5: root K20 plus stock K5 with mild root slice and stock confidence.
- R6: R5 plus improved Top-K routing / rotation.
- R6c: current strongest practical candidate.
- R7: rescorr group-quality variant; policy-forward looked promising but real run was weaker.

## Current Research Question

Can HS/HSA predict when a controller mechanism will survive PPO retraining, not only improve frozen-policy replay metrics?


# Two-Level Pretrain And Iterative Training Plan

Date: 2026-06-01

## Why This Exists

The current R-line controllers made execution calmer and more interpretable, but
they did not fully solve the learner problem: the policy still often treats cash
as the easy safe action and does not reliably discover stock-level opportunity.

The next architecture should therefore separate:

```text
root policy  = portfolio manager: how much risk/cash
stock policy = professional trader: which stocks inside the risky budget
```

This matches the useful part of `Commission Fee Is Not Enough`: high-level and
low-level policies have different states, rewards, and training tasks. It also
matches our evidence: E5/E6 are useful execution teachers, while flat/compact
teachers are better stock-allocation teachers.

## Pretraining

Pretraining is behavior cloning / warm start. It does not replace PPO. It only
starts the new policy near behaviors that already worked.

### Root Pretrain

Teachers:

```text
E5_root_split_beta_dirichlet_asym_speed_deadzone_v1
E6_root_split_beta_dirichlet_learned_kp_signbounds_v1
E12_meta_policy_interpretable_styles_v1 as optional style/cash context
```

Targets:

```text
q_teacher = 1 - cash_target
cash_teacher = cash_target
scheduled/executed exposure path
```

Loss candidates:

```text
Beta negative log-likelihood if teacher q is treated as a sample
MSE(q_mean, q_teacher) for deterministic warm start
calibration loss for stress/calm cash behavior
```

Important caveat:

```text
E5 has strong execution evidence but high cash.
Do not clone it blindly. Pair root pretrain with cash opportunity reward.
```

### Stock Pretrain

Clean teachers after train-trace export:

```text
flat_dirichlet_pd
flat_dirichlet_pd_compact22_v1
```

Immediate strict train-only teacher profile:

```text
primary:
    R6c current best interpretable teacher, using raw/anchor/target risky intent

auxiliary:
    R3 confidence coordination
    R8 sell-pressure diagnostics
    R7 rescorr contrast
```

The active stock-teacher mix is defined in:

```text
HS/data/current_stage0_1/stock_teacher_mix.yaml
HS/experience/internal/stock_layer_teacher_selection.md
```

Targets:

```text
u_teacher = normalized risky target stock weights
delta_w_teacher = target/executed stock flow
group-relative winners/losers from realized train-only forward returns
```

Loss candidates:

```text
KL(teacher risky distribution || student Dirichlet mean)
MSE on normalized risky weights
ranking loss on residual winner/loser ordering
```

Stock pretrain should use only train-period traces. Validation/test traces can
be used for audit, not training.

### Execution/Gate Pretrain

Teachers:

```text
E5 fixed asym/deadzone execution
E6 learned Kp gates
```

Use:

```text
first clone the executed path / smoothness,
then only later train stochastic gates if raw root/stock intent is healthy.
```

Do not let gates become a hidden second portfolio manager.

## Iterative Training

Iterative training means the low-level stock policy is trained across many
synthetic subtasks before the full root+stock policy is fine-tuned. This is the
piece closest to Wang-style low-level pretraining.

### Low-Level Task Grid

For train-period market states, generate private tasks:

```text
risk_budget_delta:
    sell budgets: -0.30, -0.20, -0.10, -0.05
    hold budget:   0.00
    buy budgets:  +0.05, +0.10, +0.20, +0.30

remaining_days:
    1, 2, 5, 10, 20

root_direction:
    derisk, hold, rerisk

regime/context:
    calm, recovery, stress, high-vol, low-breadth
```

The stock policy sees:

```text
stock residual features
group context
risk_budget_delta
root_direction
remaining_days
opportunity_gate
risk_stress
```

The task is to allocate or trade stock flow under that root instruction.

### Alternation Schedule

Start simple:

```text
1. Train stock policy by supervised/auxiliary low-level tasks.
2. Freeze or partially freeze stock scorer.
3. Train root PPO with stock scorer active.
4. Unfreeze stock scorer and fine-tune joint PPO with small learning rate.
5. Repeat only if audits show one level is blocking the other.
```

This keeps the high-level policy from learning "cash is always enough" before
the stock policy can show it profitable opportunities.

## Where This Exists Today

Existing notes contain the pieces, but not a full implementation yet:

```text
reports/TWO_LEVEL_POLICY_REWARD_STATE_PLAN.md
HS/experience/internal/e1_e12_hsa_experience.md
HS/experience/internal/mechanism_library.md
HS/experience/internal/teacher_bank_plan.md
latent_actions_experiments/Latent Actions/LATENT_ACTIONS_PHASE2_PLAN.md
```

The current turn created the missing registries:

```text
HS/data/current_stage0_1/mechanism_library.csv
HS/data/current_stage0_1/teacher_bank.csv
```

Next code step:

```text
materialize_teacher_bc_dataset.py
    read teacher_bank
    extract per-fold train traces from zips
    build root/stock/execution supervised datasets

pretrain_twolevel_policy.py
    train root and stock heads from those datasets
    save warm-start weights
```

## HSA Role

HSA should use this plan in two ways:

```text
1. candidate generation:
   choose mechanisms from the library, not only numeric mutations

2. candidate validation:
   reject candidates that improve replay but violate known failure tags:
   cash lock-in, buy-router, weak sell-side, singleton hierarchy, gate-manager
```

The teacher bank is not a claim that old teachers are final. It is a set of
useful partial behaviors:

```text
flat/compact -> stock allocation teacher
E5           -> execution/root smoothing teacher
E6           -> cautious adaptive execution teacher
E12          -> interpretable style fallback teacher
```


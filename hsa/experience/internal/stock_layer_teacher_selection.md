# Stock Layer Teacher Selection

Date: 2026-06-01

## Decision

Use two teacher profiles:

```text
Profile A: strict_train_available_v1
    usable immediately because train_trace_daily.csv exists

Profile B: clean_stock_alpha_after_export_v1
    preferred research-clean stock teacher, but requires train-period exports
    from flat/compact teachers
```

The reason is simple: the cleanest stock-allocation teachers are `flat` and
`compact`, but the current manifest only finds their validation traces. The
R-line teachers have both validation and train traces, so they are safer for
immediate train-only behavior cloning.

## Profile A: Immediate Strict Train-Only

Primary teacher:

```text
teacher_r6c_current_best_interpretable
```

Use only:

```text
raw / anchor / target risky stock intent
trade_delta labels
confidence and group-context labels
```

Avoid cloning:

```text
executed Top-K portfolio as the main BC target
```

Why:

```text
R6c is the strongest current interpretable real-run teacher and has train traces.
But executed weights include controller and Top-K routing, so cloning executed
weights directly can copy buy-router/controller bias.
```

Auxiliary teachers:

```text
teacher_r3_confidence_slice_baseline
    root-stock confidence coordination

teacher_r8_sellside_priority_ablation
    sell-side/failure diagnostic labels

teacher_r7_rescorr_groupquality_contrast
    contrast labels for when rescorr group quality helps or hurts
```

Recommended stock pretrain loss:

```text
L_stock_pretrain =
    1.00 * L_r6c_raw_risky_intent
  + 0.20 * L_r3_confidence_coordination
  + 0.15 * L_r8_sell_pressure_aux
  + 0.10 * L_r7_rescorr_contrast
```

Do not normalize these weights as if all terms are the same kind of loss. They
should be tuned by scale after inspecting batch magnitudes.

## Profile B: Clean Stock Alpha After Export

Primary teachers:

```text
teacher_flat_pd_stock
teacher_compact22_stock_features
```

Use:

```text
normalized risky target weights
stock target deltas
stock ranking / residual winner-loser labels
```

Recommended allocation:

```text
L_stock_alpha =
    0.60 * L_flat_pd_risky_weight_BC
  + 0.40 * L_compact22_risky_weight_BC
```

Then add R-line auxiliary terms:

```text
+ 0.15 * L_r6c_behavior_aux
+ 0.10 * L_r8_sell_pressure_aux
+ 0.05 * L_r7_rescorr_contrast
```

Requirement:

```text
Export train-period flat/compact traces first.
Do not train on their validation_daily.csv if the target evaluation folds reuse
the same validation years.
```

## Excluded From Stock Teacher Role

```text
teacher_e5_root_execution
teacher_e6_learned_kp
```

These are root/execution teachers, not stock-alpha teachers. They can supervise
execution/gate behavior but should not decide which stocks are attractive.

```text
teacher_e12_style_bank
```

Useful as style/primitive auxiliary labels, but not a primary stock allocation
teacher unless style weights are explicitly exported.

## Practical Rule

For the next implementation:

```text
Use Profile A now.
In parallel, prepare flat/compact train-trace export.
Once exported, switch primary stock BC to Profile B.
```



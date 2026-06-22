# External Experience: Control And Execution Priors

## K-Window Update

Portfolio intent does not need to update every trading day. A K-window policy can reduce daily action chatter:

```text
policy anchor every K days
daily controller execution inside the window
```

## PD / Sliced Execution

PD-style execution performed better than direct equal-slice in several R-line comparisons. The practical lesson is:

```text
policy intent should be sticky, but execution can react gradually
```

## Event Triggers

Triggers should be rare and interpretable:

- risk-break can close a window early in stress,
- recovery can close a window early when re-risk evidence is strong,
- trigger spam destroys the meaning of K-window policy.

## Top-K Execution

Top-K is best viewed as routing incremental flow:

```text
how much to trade = root / confidence / controller
which names to trade = Top-K priority
```

It should not silently replace the full risky target unless the experiment explicitly says so.


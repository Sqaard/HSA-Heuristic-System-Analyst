# Internal Experience: E1-E12 Lessons

## Stable Lessons

- Root risk/cash decomposition is more interpretable than a flat cash-as-asset action.
- Feature routing matters, but execution/controller choices can dominate final behavior.
- Hard cash clipping can distort root-risk experiments.
- Deadzone and asymmetric execution can reduce churn, but they do not solve all cash behavior.
- Static singleton groups are dangerous in small universes.
- Learned or heuristic safety layers must log raw target, corrected target, and executed target separately.

## Methodological Caveats

- Some early experiments tested weaker or different variants than their ideal names implied.
- Some projection/safety variants were heuristic rather than formal QP.
- Targetcov needed a stricter frozen-teacher implementation.

## Carry Forward

Use E-line results as mechanism evidence, not final architecture evidence. Before reusing a lesson, check whether the exact implementation matched the intended hypothesis.


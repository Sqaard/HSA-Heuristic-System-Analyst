# External Experience: DeepSearch Reports 18-19 Literature Synthesis

Source files:

```text
C:/Users/ivanp/Downloads/deep-research-report (18).md
C:/Users/ivanp/Downloads/deep-research-report (19).md
C:/Users/ivanp/Downloads/РљСЂРёС‚РёС‡РµСЃРєРёР№ РѕР±Р·РѕСЂ Р»РёС‚РµСЂР°С‚СѓСЂС‹ Рё РїР»Р°РЅ СЌРєСЃРїРµСЂРёРјРµРЅС‚РѕРІ РґР»СЏ РёРЅС‚РµСЂРїСЂРµС‚РёСЂСѓРµРјРѕРіРѕ RL-Р°РіРµРЅС‚Р° СѓРїСЂР°РІР»РµРЅРёСЏ РїРѕСЂС‚С„РµР».docx
```

Date reviewed: 2026-05-31.

## Link Audit Note

The DeepSearch markdown files do not contain direct external URLs. They contain DeepSearch citation placeholders such as:

```text
turn34view0
turn3academia0
turn33view2
```

The later attached `.docx` does contain real Word hyperlinks. They were extracted and checked separately.

Detailed link map:

```text
HS/experience/external/deepsearch_reports_18_19_verified_link_map.md
```

Audit artifacts:

```text
reports/r_k_window_analysis/deepsearch_link_audit_20260531/extracted_links.csv
reports/r_k_window_analysis/deepsearch_link_audit_20260531/link_check_results.csv
```

Extraction found 49 unique hyperlink URLs. Scripted HTTP checks returned 40 direct `200 OK` responses and 9 bot-blocked or connection-reset responses. Manual/browser verification confirmed that the non-200 links are real SSRN, ScienceDirect, or institutional PDF pages.

Important correction:

```text
https://cdn.aaai.org/ojs/16144/16144-13-19638-1-2-20210518.pdf
```

is DeepTrader, not HRPM / "Commission Fee is not Enough".

Use this for HRPM:

```text
https://ojs.aaai.org/index.php/AAAI/article/view/16142
https://ojs.aaai.org/index.php/AAAI/article/download/16142/15949
```

Therefore:

```text
HRPM / Commission Fee supports K-window portfolio-over-execution.
DeepTrader supports market-condition embedding and graph/asset-relation modeling.
```

## High-Level Takeaway

Both reports converge on the same main diagnosis:

```text
The current R-line progress is real, but the next bottleneck is not "make routing smarter".
The bottleneck is action semantics, especially sell-side semantics, calibrated re-risk, and pessimistic evaluation.
```

The useful R-line direction is supported by literature:

- lower-frequency high-level intent,
- faster low-level execution,
- no-trade/deadzone regions,
- partial/PD execution,
- explicit logs of intent -> target -> executed portfolio,
- self-supervised primitives and concept probes for interpretation.

The weak part is also clear:

```text
cash can still behave as an escape hatch,
Top-K can become a buy-router,
and replay/HSA can over-promote candidates that do not survive real PPO retraining.
```

## What The Reports Say We Got Right

### Temporal Abstraction

The root K-window / stock K-window structure is consistent with hierarchical RL:

```text
slow manager / high-level portfolio intent
fast worker / lower-level execution
```

The relevant external parallels are:

- Options framework,
- Option-Critic,
- FeUdal Networks,
- hierarchical portfolio management over trade execution.

Project implication:

```text
Keep K20 root / K5 stock as a serious baseline. Do not return to daily full-portfolio re-targeting without a strong reason.
```

### Transaction Costs And No-Trade Regions

The reports strongly support PD execution, deadzones, asymmetric de-risk/re-risk, and K-window execution through transaction-cost and no-trade-region literature.

Project implication:

```text
E5-style deadzone/asym-speed and R-line K-window/PD are not just hacks.
They are practical surrogates for a frictional portfolio-control problem.
```

### Explicit Behavioral Layers

The current move from a black-box trading action to logged layers is valuable:

```text
raw policy intent
anchor target
scheduled target
executed weights
cash/risk decision
group/routing pressure
Top-K selected stocks
confidence scores
trigger state
```

Project implication:

```text
Stage 1/2/3 interpretability should combine hidden-state primitives with these behavior logs.
Behavior logs are not secondary; they are the mechanism-level explanation layer.
```

## Main Diagnosis

### 1. Cash Still Needs Economic Semantics

Cash cannot remain simultaneously:

- risk-off insurance,
- default safe action,
- leftover from throttled execution,
- correction artifact,
- uncertainty fallback.

If it does, PPO can use cash as an escape hatch.

Better framing:

```text
cash is regime-conditioned insurance with explicit opportunity cost,
not a default no-idea state.
```

Required diagnostics:

- cash by regime,
- cash during positive-trend/recovery windows,
- cash half-life after stress,
- re-risk lag,
- cash target vs executed cash,
- cash created by controller vs policy intent.

### 2. Sell-Side Is The Largest Structural Weakness

The reports are explicit: buy-routing and sell-routing are not symmetric.

Current Top-K logic can answer:

```text
where should new buy-flow go?
```

It answers less well:

```text
what should be sold first, why, how urgently, and how much?
```

Sell decisions should include:

- inventory / current holdings,
- overweight vs target,
- marginal risk contribution,
- group overpressure,
- residual deterioration,
- liquidity/impact proxy,
- deadline / target-tracking pressure,
- risk-break state.

Project implication:

```text
The next real policy experiment should introduce an explicit sell-budget stage or signed-delta action semantics.
Do not keep trying to fix buy-router behavior by only tuning Top-K buy/sell K.
```

### 3. Re-Risk Should Not Be Triggered By Raw Market-Up

The reports agree that raw market rebound is not enough evidence for re-risk.

Better re-risk evidence:

- residual breadth,
- residual momentum,
- dispersion compression,
- drawdown recovery path,
- normalized VIX surprise,
- uncertainty/calibration lower bound.

Project implication:

```text
Re-risk confidence should be calibrated as evidence of recovery,
not merely as "SP500 trend went up".
```

Required diagnostics:

- reliability plot: recovery score deciles vs forward 5d/20d returns,
- false re-risk rate,
- missed-rally rate,
- beta-adjusted rally capture,
- cash half-life after drawdowns,
- residual vs broad-market contribution.

### 4. Rescorr Groups Are Promising, But Overlay Is Weak

The reports support the project's observed result:

```text
E9 rescorr topology looked promising.
R7 rescorr group-quality overlay did not beat R6c.
```

Interpretation:

```text
Groups are useful when they define action topology or group budgets.
They are weak when added as a late-stage quality bonus.
```

Project implication:

```text
Next rescorr test should be group-budget-first topology, not another overlay score.
```

Required diagnostics:

- train-only / as-of frozen group artifacts,
- cluster stability,
- group size constraints,
- inter-group vs intra-group flows,
- group budget turnover,
- concentration and singleton checks.

### 5. Safety/Projection Layers Should Not Be Central Yet

Safe RL literature supports safety layers, but also warns about action aliasing:

```text
many raw actions can map to one projected safe action,
so the policy may not learn the desired behavior.
```

Project implication:

```text
Do not prioritize projection/veto/meta-policy before raw action semantics and recovery logic are sane.
```

Safety layers remain useful later as constraints, not as the main source of behavior.

### 6. HSA Needs Pessimistic Evaluation

Both reports agree that policy-forward replay is a triage tool, not proof.

Main issue:

```text
replay optimism under distribution shift and limited trajectory coverage
```

Recommended HSA direction:

- doubly robust OPE,
- FQE or bootstrapped FQE,
- support-overlap diagnostics,
- lower confidence bound ranking,
- replay-vs-retrain calibration history,
- failure tags as first-class scoring penalties.

Project implication:

```text
HSA should rank candidates by pessimistic lower bound and weak-fold robustness,
not by mean replay uplift.
```

## Verified Literature Anchors

### Hierarchical RL And Temporal Abstraction

- Sutton, Precup, Singh: options / temporal abstraction.
- Bacon, Harb, Precup: Option-Critic.
- Vezhnevets et al.: FeUdal Networks.
- Wang et al.: Commission Fee is not Enough, HRPM.
- Deep Stock Trading: high-level portfolio optimization plus low-level execution.

Project mapping:

```text
K20 root / K5 stock / PD execution is a defensible manager-worker design.
```

### Portfolio RL And Market Context

- Jiang, Xu, Liang: EIIE/PVM portfolio RL lineage.
- DeepTrader: market-condition embedding plus asset scoring and graph structure.
- EarnMore / maskable stock representation: self-supervised stock representations and sparse/customizable pools.

Project mapping:

```text
Market/regime features should influence risk/cash and re-risk confidence.
Stock representations and masks may be useful after action semantics are fixed.
```

### Execution, Costs, And No-Trade Regions

- Almgren-Chriss: risk/cost tradeoff in execution.
- IJCAI 2023 trade execution paper: dynamic-context overfitting and compact context representations.
- Multiperiod portfolio optimization with transaction costs: no-trade regions.
- Threshold rebalanced portfolio approach.

Project mapping:

```text
Deadzone, PD, partial execution, and compact/delta features are strongly defensible.
```

### Simplex Policies And Constraints

- Dirichlet policy for simplex allocation.
- Dirichlet factor portfolios.
- Simplex decomposition for constrained portfolio allocation.
- PyTorch TransformedDistribution / StickBreakingTransform docs.

Project mapping:

```text
Dirichlet/Beta action factors are acceptable,
but any transformed simplex/logistic-normal experiment must audit log_prob and Jacobian correctness.
```

### Clustering And Relation Structure

- HRP and HERC.
- DeepPocket graph portfolio RL.
- Dynamic multi-factor clustering.
- Partial/residual correlation approaches.

Project mapping:

```text
Rescorr should become train-only topology/group budgets, not a weak overlay.
```

### Safe RL And OPE

- Safe Exploration in Continuous Action Spaces.
- CPO / constrained RL.
- Action projection aliasing papers.
- Doubly robust OPE.
- Bootstrapped FQE.
- Conservative Q-Learning.

Project mapping:

```text
Safety layers are risky if they hide bad raw policy.
HSA should become pessimistic and lower-bound based.
```

### Interpretability

- TCAV.
- Concept Bottleneck Models.
- VQ-VAE.
- Linear probes and probe limitations.
- Mixture-of-experts interpretability.

Project mapping:

```text
Hidden-state primitives need concept validation and behavior-log alignment.
Probe accuracy alone is not causal explanation.
```

## Ranked Experiment Guidance From The Reports

### Priority 1: Sell-Budget First / Signed-Delta Sell Priority

Core hypothesis:

```text
Buy-router failure is caused by target-only action semantics and missing sell allocator.
```

Recommended implementation:

```text
1. root decides risk/cash change;
2. sell budget is computed first;
3. sell queue satisfies required risk reduction using:
   overweight,
   residual deterioration,
   group overpressure,
   marginal risk contribution,
   risk-break multiplier;
4. only remaining budget goes to buy routing.
```

Mandatory metrics:

- sell adequacy ratio,
- time-to-cash-target,
- sell queue expansion,
- risk contribution reduced per unit turnover,
- buy/sell flow balance,
- forced end-of-window liquidation rate,
- raw-to-controlled divergence.

### Priority 2: Residual Recovery Confidence With Calibration

Core hypothesis:

```text
The model is defensive enough in stress but re-risks too slowly or for the wrong reasons.
```

Recommended implementation:

```text
recovery_score =
    residual breadth
  + residual momentum
  + dispersion compression
  + drawdown recovery
  + VIX surprise normalization
  + medium-term trend confirmation
```

Then map score to re-risk size with train-only calibration.

Mandatory metrics:

- reliability curve by score decile,
- forward residual return by score decile,
- false recovery rate,
- missed recovery rate,
- cash half-life,
- beta-adjusted rally capture.

### Priority 3: Doubly Robust / FQE HSA Gate

Core hypothesis:

```text
The current HSA is useful but too optimistic.
```

Recommended implementation:

- keep policy-forward replay,
- add lower-bound OPE scoring,
- add bootstrapped FQE intervals,
- track support/coverage,
- validate ranking against historical PPO outcomes,
- promote only candidates with consistent sign across evaluator families.

Mandatory metrics:

- replay vs PPO rank correlation,
- promoted-but-failed rate,
- lower-bound score,
- confidence interval width,
- support overlap,
- weak-fold score.

### Priority 4: Rescorr Group-Budget Topology

Core hypothesis:

```text
Rescorr helps only when it changes action decomposition.
```

Recommended implementation:

```text
train-only frozen rescorr groups
group budget first
stock routing inside groups
no singleton or giant cluster
cluster stability gate
```

Mandatory metrics:

- cluster stability,
- group budgets,
- inter-group/intra-group flows,
- group-level cash/risk exposure,
- group concentration,
- topology artifact audit.

## HSA Updates Suggested By The Reports

Add these families or scoring terms:

```text
weakest_fold_priority
stress_transition_score
sell_adequacy_score
cash_half_life_penalty
missed_rally_penalty
raw_to_controlled_divergence_penalty
support_overlap_penalty
historical_replay_optimism_penalty
```

Add these failure tags:

```text
buy_router_persistence
sell_budget_unfilled
cash_escape_hatch
rerisk_beta_chasing
false_recovery
missed_recovery
topology_artifact_singleton
projection_aliasing_risk
ope_unsupported_action_region
```

## Research Hygiene Rules

The reports recommend these rules as non-negotiable:

```text
walk-forward only
train-only frozen artifacts
artifact timestamps and hashes
no validation/test leakage in clustering or calibration
raw -> target -> executed logs
per-regime disaggregation
multi-seed for final candidates
HSA/OPE as gate, not final proof
no combinatorial hypothesis bundles
```

## Practical Decision

Do not launch another "smarter Top-K router" as the next main experiment.

The next main branch should be:

```text
1. sell-budget-first / signed-delta sell priority;
2. residual calibrated recovery confidence;
3. pessimistic HSA gate;
4. rescorr group-budget topology.
```

This ordering is consistent with both DeepSearch reports and with the internal R-line evidence that R7 overlay did not beat R6c.


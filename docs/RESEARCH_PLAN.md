# Research Plan

## Objective

Test whether short-horizon cross-sectional price discovery can be converted into a cost-aware, market-neutral intraday equity strategy with a defensible point-in-time research process.

## Primary hypotheses

1. Beta-adjusted opening returns contain short-horizon continuation information across related equities.
2. Residual continuation after a material Nasdaq shock is more tradeable when cross-sectional 15/30-minute persistence has a specific intermediate-agreement structure.

## Research constraints

- no random train/test splits for time-series decisions;
- no same-bar execution;
- no overnight feature leakage;
- no uncharged liquidation;
- aggregate dollar and benchmark-beta neutrality;
- 1× public gross target;
- explicit transaction-cost and latency stress;
- retain failed model variants and selection rationale.

## Final v5.2 development candidate

The final system achieves approximately **23.45% geometric annualized return at a 1× target gross**, 4.59 daily Sharpe and -1.01% maximum drawdown over 106 post-warmup sessions at the 1 bp one-way cost assumption.

The v5.2 change—linear rank weighting in the 09:59 opening sleeve—was selected from pooled pre-June evidence. More aggressive concentration and additional sleeves were rejected when they failed robustness or interpretability checks.

## Freeze

No further February–July optimization should be used to improve the published headline. The next performance estimate belongs to a new experiment using broader/new data.

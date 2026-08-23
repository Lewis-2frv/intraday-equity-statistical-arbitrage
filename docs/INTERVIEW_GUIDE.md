# Interview Guide

## Why this project exists

CrossImpact is designed to demonstrate the workflow of empirical equity-stat-arb research: formulate a market hypothesis, build point-in-time features, construct a constrained portfolio, simulate execution, falsify weak variants and explain what remains uncertain.

## Likely questions

### Why should residual continuation exist?

The hypothesis is that common information is incorporated unevenly across related equities. After removing a rolling Nasdaq component, the remaining cross-sectional response can exhibit short-lived continuation while individual names complete price discovery.

### Why exactly 7/9 for the core?

Empirically, broad residual continuation was weak after costs, while 8/9–9/9 agreement behaved more like a common repricing or factor-model miss. Exact 7/9 was more consistent across the chronological research slices.

### Why a separate opening sleeve?

It captures a different information window: beta-adjusted cross-sectional moves accumulated during the first 30 minutes. It also uses capital when the conditional core would otherwise be inactive, without stacking gross exposure.

### What changed in v5.2?

Only the opening allocation: equal selected-name pre-neutralization weights were replaced by linear rank magnitudes. The choice was made from pooled pre-June evidence; stronger squared-rank concentration was rejected.

### Is the portfolio really long the top ranks and short the bottom ranks?

The **raw alpha vector** has that sign structure. The production portfolio is then the minimum-distance projection of that sparse vector onto exact aggregate dollar and benchmark-beta neutrality. Because the projection is not sign-constrained, an individual selected name can change sign. I document this explicitly rather than claiming hard sign preservation.

### Why not use the 5% drawdown budget?

A drawdown budget is a constraint, not a source of alpha. I tested stronger concentration and additional non-overlapping sleeves. The candidates that materially used more drawdown were less robust or structurally questionable, so I rejected them instead of forcing the strategy to a target risk number.

### Why not use ML?

A walk-forward Ridge model and other more complex variants were tested and did not improve cost-aware chronological performance. Simpler conditional structure was more robust in this sample, so complexity was rejected rather than rewarded for its own sake.

### Is 23.45% a real annual return?

No. It is a **geometric annualization of +9.27% observed over 106 post-warmup sessions**. I report both numbers and call it a development backtest.

### Is this OOS?

Not pristine OOS anymore. Earlier slices guided parts of model selection and the full February–July sample has been inspected over multiple research iterations. The next legitimate test must use new/preregistered data.

### Biggest weakness?

Short sample, narrow technology/growth universe and bar-based execution costs rather than historical NBBO/market impact.

### Most valuable failed experiment?

The overnight residual-gap sleeve. It produced a spectacular raw backtest, but leave-one-out analysis showed strong AMD dependence and normalization/constraint audits undermined the cross-sectional interpretation. Rejecting it is probably a better demonstration of quant research judgement than publishing its return.

## Best 45-second research story

> I started with generic residual continuation, which failed after costs. I found the core effect was conditional on a material Nasdaq shock and a specific cross-sectional persistence state, then added an economically separate opening price-discovery sleeve. I built actual share-level simulated execution with explicit costs, delay and liquidation. In v5.2 I increased unlevered return through a pre-June-selected rank allocation rather than leverage. Several apparently higher-return ideas were rejected, including an overnight sleeve that turned out to be AMD-dependent. The final development result is 23.45% annualized at 1× with Sharpe 4.59, but I would not call that production alpha until it survives a broader multi-year and quote-level frozen test.

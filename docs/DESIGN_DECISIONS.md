# Design Decisions and Justifications

This document records the decisions that define the published CrossImpact v5.2 research system. It exists to make the implementation auditable and to distinguish economic choices from incidental code details.

## 1. Research objective

CrossImpact is designed as an **intraday, market-neutral US-equity statistical-arbitrage research engine**. The objective is not to forecast the Nasdaq direction. It asks whether common information shocks and early-session cross-sectional residual moves are incorporated unevenly across a tightly related basket of liquid growth/technology equities.

The public result is intentionally reported at a **1.0x target gross**. Risk-scaled or levered results are not part of the published performance story because the aim is to demonstrate underlying alpha quality rather than turn a small drawdown into a large return mechanically.

## 2. One-minute regular-session data

**Decision:** use one-minute bars and restrict features/trading to the regular US session.

**Why:** one-minute resolution is fine enough to measure short-horizon signal decay and explicit execution delay while remaining practical for a reproducible research repository. Restricting the feature engine to regular trading hours prevents overnight jumps from contaminating intraday rolling statistics.

**Consequence:** this is not a tick-level or queue-position simulator. The execution model is deliberately stress-tested with latency and cost assumptions instead of claiming quote-level realism from OHLCV bars.

## 3. Point-in-time feature construction

**Decision:** every multi-bar feature resets or is protected at session boundaries; shock thresholds are shifted and estimated from prior observations only.

**Why:** intraday research is particularly vulnerable to accidental lookahead through rolling windows, bar timestamps and session joins. The code treats a signal minute as complete before any simulated fill can occur.

**Tests:** `tests/test_features.py` verifies session boundaries, opening resets, lagged shock quantiles and decision-time mapping.

## 4. Rolling Nasdaq beta residualisation

**Decision:** estimate a rolling stock-to-NAS100 beta and work with beta-adjusted residual returns rather than raw returns.

**Configuration:** 1,170-bar beta lookback with at least 390 prior bars.

**Why:** the hypothesis concerns *relative* information propagation, not a directional equity-market bet. Removing the dominant common benchmark component makes the signal more interpretable and supports aggregate beta-neutral portfolio construction.

**Rejected alternative:** adding SPX as a second factor did not improve chronological robustness and was not promoted.

## 5. Opening sleeve at 09:59 ET

**Decision:** wait for 30 minutes of regular-session trading, then rank beta-adjusted from-open residuals.

**Why:** the first part of the session contains concentrated overnight/news price discovery. Waiting until 09:59 provides a completed 30-minute observation while leaving enough horizon for continuation to be measured and traded intraday.

**Portfolio:** top-four/bottom-four selected names with **linear rank weighting** before neutralisation.

**Why rank weighting:** v5.2 tested equal, linear-rank and more aggressive concentration. Linear rank weighting improved the pooled pre-June return and Sharpe, while stronger concentration became less robust. The most extreme residuals therefore receive more capital, but only within the same 1x gross budget.

## 6. Conditional CrossImpact core

**Decision:** the later-morning core activates only when:

- the absolute Nasdaq shock exceeds the lagged 60th-percentile threshold;
- exactly seven of nine names have matching 15- and 30-minute residual direction;
- the six selected top/bottom residual names themselves satisfy persistence.

**Why exact seven:** weaker agreement did not isolate enough common information propagation; eight- or nine-name agreement behaved more like broad common repricing / factor-model misspecification than a useful cross-sectional continuation regime.

**Why q60:** weaker q50 shocks added turnover without robust net alpha. q60 retained more useful opportunities. A stricter q70 threshold is required for the early 10:29 replacement of the opening sleeve because switching capital early must justify additional turnover.

## 7. Sparse selected-support portfolios

**Decision:** unselected names remain fixed at zero during the neutrality projection.

**Why:** earlier implementations allowed the projection to reintroduce small positions in names the signal had not selected. Restricting the projection to selected support makes the portfolio sparse, interpretable and more faithful to the cross-sectional ranking hypothesis.

## 8. Aggregate dollar and beta neutrality

**Decision:** project the sparse signed alpha vector to the nearest vector satisfying:

\[
\mathbf{1}^T w = 0, \qquad \beta^T w = 0.
\]

The result is then normalized to 1x target gross.

**Why:** this removes net-dollar and benchmark-beta exposure so P&L is driven more by relative stock moves than market direction.

**Important nuance:** this is a minimum-distance aggregate exposure projection, **not** a hard per-name sign constraint. A selected name can, rarely, change sign if needed to satisfy the two exact constraints. A sign-constrained alternative was audited and was not promoted because it materially weakened earlier chronological performance. The repository describes the implemented mathematics rather than claiming a constraint that is not present.

## 9. Sequential capital reuse instead of overlapping sleeves

**Decision:** use one 1x gross capital budget sequentially:

1. 09:59 opening sleeve;
2. 10:29 optional switch only for a q70+ core signal;
3. 10:59 core or flat;
4. 11:59 core refresh;
5. intraday liquidation.

**Why:** this raises capital utilisation through distinct opportunities without stacking simultaneous books or introducing explicit leverage.

## 10. Next-minute execution

**Decision:** the headline backtest fills one minute after the completed signal bar.

**Why:** same-bar fills would create an optimistic timing assumption. The one-minute delay is explicit, and the project separately tests two-, three- and five-minute delays.

A prior five-minute-bar implementation exposed an important timestamp issue: vendor bars were labelled by bar open, so a 10:55 five-minute bar was not actually known at 10:55. Moving to minute data and enforcing signal-before-fill ordering removed this ambiguity.

## 11. Transaction-cost treatment

**Decision:** use a 1 bp one-way effective cost for the headline run and stress 0.5-4 bp, including joint cost-plus-latency scenarios.

**Why:** the public OHLCV sample does not contain historical NBBO quotes. It would be misleading to pretend the model reconstructs the realized spread. Instead, cost is treated transparently as a scenario variable.

The backtester sizes target positions against **post-cost equity**, preventing a nominal 1x target from becoming mechanically levered solely because transaction costs reduce equity.

## 12. Intraday-only inventory

**Decision:** liquidate every position before the end of the session and charge the corresponding turnover/cost.

**Why:** the signal is intraday and the data/execution assumptions are designed for intraday price discovery. Allowing free overnight carry would mix mechanisms and understate trading costs.

## 13. Chronological research discipline

**Decision:** use development, validation and later chronological slices as diagnostics, but label the entire February-July sample as **development research**.

**Why:** the strategy evolved while the full sample was accessible. Calling June-July a pristine holdout after iterative research would overstate evidence quality. The repo explicitly freezes v5.2 and specifies a future forward-test protocol instead.

## 14. Model complexity

**Decision:** prefer interpretable conditional residual signals over a more complex supervised model unless the complex model wins after costs and chronological validation.

**Rejected examples:** walk-forward Ridge forecasting, volatility-normalized continuation, alternative factor specifications, stronger concentration, earlier opening entries, late-day sleeves and a high-return overnight-gap strategy.

**Why:** complexity is not a goal. Several sophisticated-looking variants failed later chronological slices or robustness checks; they remain in the research audit trail rather than being hidden.

## 15. Why the overnight-gap result was rejected

A raw overnight residual-gap continuation sleeve produced spectacular performance, but leave-one-out analysis showed severe AMD dependence. Volatility normalization destroyed the effect, and a small selected set made neutrality interpretation problematic. It was rejected despite the attractive headline number.

This is a deliberate example of the project's governing rule: **robustness and interpretability outrank backtest cosmetics.**

## 16. Publication choice

The public repository includes code, tests, derived results, research grids, figures and report output. Third-party raw market-data CSVs are excluded; download scripts and SHA-256 manifests are retained.

**Why:** the repository should be reproducible without redistributing data whose licensing/redistribution terms belong to the provider.

## 17. Frozen next step

Do not tune February-July again. The next falsifiable experiment should broaden the universe, add QQQ/SPY/sector ETF factors, use longer history and quote/top-of-book data, and reserve a genuinely untouched forward/OOS window.

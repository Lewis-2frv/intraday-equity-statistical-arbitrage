# CrossImpact v5.2 — Quant Research Memo

## Question

Can short-horizon information propagation across related US equities generate a tradeable market-neutral residual signal after explicit costs and delayed execution?

## Hypothesis

Two mechanisms are tested:

1. **Opening price discovery:** beta-adjusted from-open moves retain cross-sectional continuation information after the first 30 minutes.
2. **Conditional cross-impact:** after a material Nasdaq shock, exactly seven of nine names exhibiting persistent 15/30-minute residual direction identifies a continuation regime that survives costs better than unconditional residual momentum.

## Frozen v5.2 specification

- 1-minute regular-hours bars.
- Nine liquid US growth/technology equities.
- Rolling, strictly lagged NAS100 beta.
- 09:59 ET opening sleeve: top/bottom four residuals with **linear rank pre-neutralization weights**.
- 10:29 ET: replace opening sleeve only for a q70+ valid core signal.
- 10:59 / 11:59 ET: standard core decisions.
- Core gate: q60+ Nasdaq shock, exactly 7/9 residual-persistence agreement, selected names themselves persistent.
- Sparse selected-support vector projected onto exact aggregate dollar and benchmark-beta neutrality.
- 1× target gross; no explicit leverage multiplier.
- Signal must be complete before the simulated fill; headline delay = 1 minute.
- Intraday liquidation; no overnight inventory.
- Headline effective cost = 1 bp one way.

## Headline development evidence

Across 106 post-warmup sessions (2 Mar–31 Jul 2026):

- **+9.27% observed net return**
- **23.45% geometric annualized**
- **4.59 annualized daily Sharpe**
- **-1.01% max drawdown**
- **+$92.7k net P&L on $1m**

This is a development result, not a live or analyst-blind OOS track record.

## Why v5.2 was promoted

Linear rank weighting was selected from the pooled pre-June period. It improved the pre-evaluation annualized result from ~17.64% to ~19.33% and Sharpe from ~4.42 to ~4.48 versus equal opening weights, while top/bottom four remained the most stable breadth.

More aggressive squared-rank concentration was worse pre-June and was rejected.

## Robustness

- 2 bp one-way cost: **16.90% annualized / 3.41 Sharpe**.
- 5-minute execution delay at 1 bp: **17.70% / 3.64**.
- Joint 2 bp + 5-minute delay: **11.44% / 2.43**.
- Earlier chronological development and validation slices remain positive.

## Why the drawdown is not forced toward 5%

The larger drawdown tolerance was treated as a maximum acceptable research risk, not an objective. Attempts to spend more unlevered risk via stronger concentration or new sleeves either weakened earlier-window robustness or created concentration/portfolio-construction concerns. Retaining ~1% observed drawdown is therefore a consequence of the accepted alpha set, not a risk-minimization trick.

## Important rejected result

An overnight residual-gap sleeve temporarily generated extremely high backtest returns and a larger drawdown. It was rejected because:

- leave-one-out analysis showed severe AMD dependence;
- lagged per-name volatility normalization destroyed the effect;
- alternate benchmark residualization did not establish robust earlier-window evidence;
- in a four-name selected book, exact dollar/beta projection could alter intended per-name signs.

Keeping this failure in the repository is part of the research evidence.

## Main limitations

- 106-session post-warmup sample.
- Full sample has been inspected during research; no longer pristine OOS.
- Nine-stock technology/growth universe.
- Public OHLCV bars rather than historical NBBO.
- Effective costs are assumptions, not reconstructed fills.
- Capacity / nonlinear impact not modeled.

## Next experiment

Freeze v5.2, expand to 50–100 names and market/sector ETF factors, use multi-year history and quote-aware execution, and preregister a final untouched evaluation period.

# Methodology

## 1. Research design

CrossImpact is a point-in-time intraday research engine. All multi-bar features reset at session boundaries, rolling statistics use only information available by the signal timestamp, trades occur strictly after the signal minute, and positions are liquidated intraday.

## 2. Rolling benchmark beta

For stock \(i\), the strategy estimates a rolling Nasdaq beta using prior regular-session bar returns:

\[
\hat\beta_{i,t}=\frac{\operatorname{Cov}(r_{i},r_M)}{\operatorname{Var}(r_M)}.
\]

The core residual is

\[
\epsilon_{i,t}=r_{i,t}-\hat\beta_{i,t}r_{M,t}.
\]

The implementation requires a minimum historical sample and never lets rolling returns cross an overnight boundary.

## 3. Opening price-discovery sleeve

At 09:59 ET, define each stock's beta-adjusted return from the 09:30 open:

\[
o_{i,t}=R^{open}_{i,t}-\hat\beta_{i,t}R^{open}_{M,t}.
\]

Rank the nine values. The bottom four and top four form the sparse selected support.

v5.2 uses **linear rank magnitudes** before neutralization: more extreme selected residuals receive larger absolute pre-neutralization weights. This is the only promoted change from v5.1.

## 4. Core CrossImpact sleeve

At each core decision, compute 15- and 30-minute beta-adjusted residuals. The core is active only when:

- the absolute Nasdaq 15-minute move exceeds the lagged q60 shock threshold;
- exactly 7/9 stock residuals have matching 15/30-minute signs;
- the selected top/bottom three names themselves satisfy persistence.

A q70+ shock is required for the special 10:29 early replacement of the opening book.

## 5. Lagged shock thresholds

Shock quantiles are calculated from strictly prior benchmark observations over the configured rolling history. The current bar is excluded from its own threshold.

## 6. Sparse aggregate neutralization

Let \(v\) be the signed sparse alpha vector on selected names, and let \(A\) contain a row of ones and the selected-name beta vector. v5.2 computes the minimum-distance projection

\[
w = v-A^T(AA^T+\lambda I)^{-1}Av,
\]

then normalizes \(\sum_i |w_i|=1\).

This gives exact aggregate

\[
\mathbf 1^T w\approx 0, \qquad \beta^T w\approx0,
\]

while unselected names remain zero.

**Important:** the projection is not a sign-constrained optimizer. Individual selected signs may be adjusted if needed to satisfy aggregate neutrality. This is tested and documented rather than hidden.

## 7. Sequential capital router

The same 1× gross capital budget is reused sequentially:

1. opening sleeve after 09:59;
2. possible q70+ core replacement after 10:29;
3. standard core decisions after 10:59 and 11:59;
4. flat when no valid sleeve is active;
5. intraday liquidation.

No independent sleeves are stacked on top of one another.

## 8. Execution and accounting

For each target change:

- calculate target notionals from current post-cost equity;
- convert to share quantities at the next permitted bar;
- charge one-way effective cost on traded notional;
- maintain cash + share inventory;
- mark positions through time;
- explicitly charge liquidation turnover.

The public headline uses a one-minute delay and 1 bp one-way cost, then stresses both dimensions separately and jointly.

## 9. Performance metrics

Reported metrics include cumulative net return, geometric annualized return, daily Sharpe/Sortino, annualized volatility, max drawdown, turnover, net bps per turnover, active rate, exposure diagnostics and share-level order count.

All public performance results are 1× / unlevered.

## 10. Research discipline

The model-selection log retains failed ideas and records why they were not promoted. v5.2's linear-rank opening allocation was chosen on pooled pre-June evidence; the later slice was checked afterward. Because the overall sample has been repeatedly inspected across project iterations, **no February–July partition is now claimed to be analyst-blind OOS**.

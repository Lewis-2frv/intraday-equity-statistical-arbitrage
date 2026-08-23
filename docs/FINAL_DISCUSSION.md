# Final Discussion

## What CrossImpact ultimately found

The most defensible result is not simply that one backtest made money. The project found a repeatable development-sample structure in which **morning cross-sectional residual information is materially more useful than generic residual momentum**, and a second, more selective CrossImpact regime contributes incremental later-morning P&L.

v5.2 improves the opening allocation without changing the gross risk budget: the most extreme residual ranks receive greater pre-neutralization weight, after which the book is projected back to exact aggregate dollar and rolling-beta neutrality.

## Headline result

The final public result is strictly the 1× strategy:

- +9.27% observed over 106 post-warmup sessions;
- 23.45% geometric annualized;
- 4.59 annualized daily Sharpe;
- -1.01% max drawdown;
- +$92.7k net P&L on a $1m research book.

There is no explicit leverage result in the publication package.

## Why accepting more drawdown did not mean forcing more drawdown

A maximum tolerable drawdown is a risk constraint, not an alpha source. The research deliberately tried to use more of the available 5% budget through:

- stronger rank concentration;
- narrower books;
- earlier intraday entry;
- late-day residual sleeves;
- overnight residual-gap continuation.

The more aggressive candidates did not meet the same robustness standard. In particular, the overnight sleeve produced a spectacular result but was highly AMD-dependent and did not survive normalization/portfolio-constraint audits. Publishing that number would have made the project look better and the research worse.

The ~1% observed drawdown is therefore not a target that was optimized downward. It is simply the drawdown of the accepted 1× alpha set in this short sample.

## What is genuinely encouraging

- Positive development and validation slices.
- Higher 1× return after a pre-June-selected allocation improvement.
- Return remains positive at 2 bp one-way costs and at 5-minute delayed fills.
- Joint 2 bp + 5-minute execution stress remains positive.
- P&L reconciles to sleeve-level market P&L and event costs.
- No overnight inventory; signal timestamps precede fills.
- Publicly retained failed experiments make the research process auditable.

## What remains unproven

The observed Sharpe and drawdown should not be extrapolated mechanically into a claim about production risk. The sample is short, concentrated in one equity style/sector complex, and has been repeatedly inspected. Historical NBBO and nonlinear market impact are not modeled.

The next credible return improvement should therefore come from **additional independent opportunities** in a broader universe and from new data, not from concentrating the same nine-stock sample until its drawdown reaches an arbitrary budget.

## Publication conclusion

CrossImpact v5.2 is ready to publish as a **development research system**. The appropriate headline is:

> 23.45% annualized unlevered development result with 4.59 Sharpe and 1.01% maximum drawdown over 106 post-warmup sessions, with explicit transaction-cost, execution-delay and model-selection stress tests.

That sentence should always be paired with the development-sample caveat.

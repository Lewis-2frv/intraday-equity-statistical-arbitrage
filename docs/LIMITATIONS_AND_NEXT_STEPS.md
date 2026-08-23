# Limitations and Next Steps

## 1. Development sample, not pristine OOS

The February–July 2026 sample has been inspected repeatedly during research. v5.2 is therefore a **development candidate**, not an analyst-blind OOS track record.

## 2. Annualization

23.45% is the geometric annualization of +9.27% observed over 106 post-warmup trading sessions. A full year can contain very different volatility, correlation and microstructure regimes.

## 3. Narrow universe

Nine related growth/technology equities are useful for studying cross-impact, but they do not establish broad cross-sectional generality. Single-name influence is explicitly tested because a small universe can make apparently general effects concentration-sensitive.

## 4. Bar-based execution

The public evaluation sample contains OHLCV bars rather than historical consolidated top-of-book quotes. The cost model is therefore an effective-cost stress assumption, not reconstructed NBBO/slippage.

## 5. Capacity

The backtest models trading costs but not a nonlinear market-impact/capacity curve. Scale-dependent results should not be inferred from the normalized 1× research book.

## 6. Low observed drawdown

The -1.01% drawdown is a sample outcome, not a stable production forecast. Attempts to use more unlevered risk via stronger concentration or extra sleeves were rejected when they failed robustness. The project intentionally does not force the book to a larger drawdown target.

## Next experiment

Freeze v5.2 and move to:

1. 50–100 liquid US equities;
2. SPY + QQQ + sector ETF factor hierarchy;
3. multi-year minute history;
4. historical quotes/top-of-book where possible;
5. capacity-aware cost model;
6. preregistered final chronological holdout or prospective forward test.

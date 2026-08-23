# CV and Interview Summary

## CV-safe project title

**CrossImpact — Intraday Equity Statistical Arbitrage & Execution Research**

## Recommended CV bullets

- Developed a point-in-time intraday statistical-arbitrage engine across liquid US equities, modelling short-horizon information propagation through beta-adjusted cross-sectional residuals, Nasdaq shocks and multi-horizon persistence; constructed sparse dollar- and beta-neutral portfolios with next-minute execution, explicit costs and intraday liquidation.
- Improved unlevered development performance through chronologically selected rank-based portfolio allocation, achieving **23.5% annualized return, 4.59 Sharpe and 1.0% max drawdown over 106 post-warmup sessions**; retained **11.4% annualized / 2.43 Sharpe** under simultaneous 2 bp one-way costs and a 5-minute execution delay.

## Caveat to know cold

The performance is a **development backtest**, not a live or pristine OOS track record. The full February–July sample was inspected during research. If space permits, use “development” in the CV bullet; if asked in interview, volunteer the limitation immediately.

## 30-second interview explanation

> I wanted to reproduce the workflow of an equity stat-arb research desk rather than just fit a price predictor. I residualized intraday stock moves against a rolling Nasdaq factor, tested when cross-sectional residual continuation was actually tradeable, built sparse dollar- and beta-neutral portfolios, and simulated share-level execution with costs and latency. The final 1× development system combines a rank-weighted opening price-discovery sleeve with a selective later CrossImpact regime. I also kept the failed experiments—one overnight signal looked spectacular but was rejected after leave-one-out and constraint audits showed it was AMD-dependent.

## What to emphasize with quant researchers

- point-in-time/session-safe feature construction;
- exact aggregate exposure control;
- chronological model selection;
- trade ledger and accounting reconciliation;
- cost + latency joint stress;
- rejection of high-return but non-robust variants;
- clear distinction between an annualized development result and live/OOS evidence.

## What not to headline

- no leveraged return numbers;
- no claim that Sharpe 4.59 is a production expectation;
- no claim that -1.01% drawdown is a stable risk forecast;
- no “AI/ML” label unless discussing rejected supervised models;
- no claim of historical NBBO execution.

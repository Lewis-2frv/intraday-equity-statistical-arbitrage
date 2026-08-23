# Project Status — Publication Release

**Status:** ready to publish as a quantitative-research portfolio project.

**Frozen strategy:** CrossImpact v5.2.

**Published performance scope:** 1x target gross only; no levered performance is used in the public narrative.

**Headline development result:** 23.45% geometric annualized return, 4.59 annualized daily Sharpe and -1.01% maximum drawdown over 106 post-warmup sessions, assuming 1 bp one-way effective costs.

**Evidence status:** development research, not live trading and not a pristine analyst-blind OOS track record.

## Included

- modular Python research/backtest engine;
- frozen YAML configuration;
- 16 unit tests and GitHub Actions CI;
- committed result-integrity validator;
- trade/interval/weight/daily ledgers;
- cost, latency, joint-stress and bootstrap outputs;
- P&L attribution and publication figures;
- HTML research report;
- methodology, architecture, design decisions and limitations;
- model-selection log and rejected experiments;
- reproducibility metadata and data hashes;
- forward-test protocol;
- CV/interview summary.

## Intentionally excluded

- third-party raw market CSVs from the GitHub release;
- live-trading claims;
- levered headline results;
- claims that the 106-session annualized result will persist in the future.

## Frozen next experiment

Broaden to 50-100 liquid equities with QQQ/SPY/sector-ETF factor hierarchy, longer history, quote/top-of-book execution data and a preregistered untouched final window.

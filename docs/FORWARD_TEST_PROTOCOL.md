# Frozen Forward Test Protocol

## Purpose

v5.2 is the final model selected from the February–July research sample. The next credible performance estimate must come from new data without further tuning.

## Frozen components

Before the next test, freeze:

- stock universe definition for that experiment;
- benchmark/factor specification;
- rolling beta windows;
- 09:59 opening signal and linear rank weighting;
- core 15/30-minute persistence features;
- exact 7/9 agreement gate;
- q60/q70 shock thresholds and routing rule;
- top/bottom breadths;
- selected-support aggregate neutrality projection;
- 1× gross cap;
- execution-delay assumption;
- cost model and reporting metrics.

## Prospective run

For each day, log:

- signal timestamp;
- feature snapshot needed to reproduce the decision;
- selected support and projected target weights;
- simulated order/fill timestamp;
- transaction cost;
- end-of-day P&L and drawdown.

Do not alter parameters based on the prospective results until the predefined evaluation window closes.

## Minimum reporting

- cumulative and annualized net return;
- Sharpe / Sortino / volatility;
- maximum drawdown;
- turnover and bps per turnover;
- gross/net/beta exposure;
- cost and latency stress;
- P&L attribution by sleeve;
- comparison with the frozen development expectation.

## When a change is allowed

A model change begins a **new experiment version**. It should not be retroactively included in the frozen v5.2 forward track record.

## Preferred v6 design

The next research programme should broaden to 50–100 equities, introduce SPY/QQQ/sector ETF factors, use multi-year data and historical quotes where possible, then reserve a final untouched chronological period.

# System Architecture

CrossImpact is intentionally structured as a small research platform rather than a single notebook.

## End-to-end flow

```text
Public / authenticated market data
        |
        v
scripts/fetch_*.py
        |
        v
data.py -> normalized, timezone-aware RTH bars
        |
        v
features.py
  - rolling benchmark beta
  - 15/30m residuals
  - lagged shock thresholds
  - from-open residual ranks
        |
        v
strategy.py
  - 09:59 opening sleeve
  - conditional core gate
  - sparse selected support
  - dollar/beta-neutral projection
        |
        v
backtest.py
  - next-minute execution
  - share/cash accounting
  - post-cost target sizing
  - sequential capital rotation
  - intraday liquidation
        |
        v
metrics.py / reporting.py
  - P&L and drawdown
  - Sharpe / Sortino / turnover
  - attribution
  - cost/latency stress
  - bootstrap
        |
        +--> results/*.csv / *.json
        +--> results/figures/*.png
        +--> results/report.html
```

## Package responsibilities

### `src/crossimpact/data.py`
Loads symbol files, normalizes timestamps, deduplicates bars and restricts observations to regular trading hours.

### `src/crossimpact/features.py`
Builds point-in-time features while protecting session boundaries. It creates rolling beta, residual returns, opening residuals, benchmark shock measures, lagged quantile thresholds and persistence counts.

### `src/crossimpact/strategy.py`
Converts features into sparse alpha vectors. It contains the opening rank-weighted sleeve, the conditional core decision and selected-support dollar/beta neutralisation.

### `src/crossimpact/backtest.py`
Runs the event-driven portfolio simulation using share quantities and cash. It enforces delayed execution, applies turnover-based costs, rotates the shared 1x capital budget and liquidates intraday.

### `src/crossimpact/metrics.py`
Computes return, volatility, Sharpe, Sortino, drawdown, turnover, exposure and related diagnostics.

### `src/crossimpact/reporting.py`
Generates publication figures and reconciled result summaries from pipeline outputs.

## Entry points

- `scripts/fetch_public_1m_samples.py` — reproduce the public demonstration data.
- `scripts/fetch_alpaca_1m.py` — authenticated Alpaca data route for future work.
- `scripts/fetch_hfdata.py` — broader historical data adapter.
- `scripts/run_pipeline.py` — canonical research run.
- `scripts/build_report.py` — regenerate report/figures.
- `scripts/validate_results.py` — validate committed result artifacts.

## Reproducibility boundary

The GitHub release commits **derived research evidence** but not third-party raw market CSVs. The raw-data boundary is explicit:

```text
data/raw/        ignored except .gitkeep
results/         committed and reproducible
research/        committed model-selection evidence
```

The run metadata fingerprints the configuration, code tree and raw-data manifest so a rerun can be compared with the published experiment.

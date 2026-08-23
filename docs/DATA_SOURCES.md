# Data sources and provenance

## 1. Bundled reproducible evaluation route

The included downloader uses GetData Finance public GitHub evaluation samples for:

- AAPL, MSFT, NVDA, AMD, META, TSLA, AMZN, GOOG, AVGO;
- NAS100;
- SPX500.

The source pattern is documented directly in `scripts/fetch_public_1m_samples.py`.

The bundled run uses the common US regular-session portion of these files from February through July 2026. The provider describes the equity sample's `volume` field as tick activity / price-update count rather than consolidated exchange share volume, so CrossImpact does **not** treat it as true share volume or use it for capacity estimation.

The pipeline records source-file SHA-256 hashes in `results/data_manifest.csv`.

## 2. HF Data Library route

`scripts/fetch_hfdata.py` supports the HF Data Library 1-minute API using `HFDATA_API_KEY`.

Project site:

`https://hfdatalibrary.com/`

API documentation:

`https://hfdatalibrary.com/pages/api`

The library publishes a broad US stock/ETF universe and documents its cleaning methodology, provenance and citation requirements. Post-March-2022 data are sourced from IEX, so a long-history experiment using this route should not be described as consolidated-tape research.

Example:

```bash
HFDATA_API_KEY=... python scripts/fetch_hfdata.py \
  --symbols QQQ SPY XLK AAPL MSFT NVDA AMD META TSLA AMZN GOOG AVGO \
  --start 2023-01-01 --end 2026-01-01 --timeframe 1min
```

Treat a long-history rerun as a **new frozen experiment** rather than merging it into the current reported backtest.

## 3. Alpaca route

`scripts/fetch_alpaca_1m.py` calls Alpaca's historical stock-bars API using environment credentials:

```bash
export ALPACA_API_KEY_ID="..."
export ALPACA_API_SECRET_KEY="..."
python scripts/fetch_alpaca_1m.py \
  --symbols AAPL,MSFT,NVDA,AMD,META,TSLA,AMZN,GOOG,AVGO,QQQ,SPY,XLK \
  --start 2024-01-01 --end 2026-01-01 --feed sip
```

The adapter supports `iex` and `sip` feed selection subject to account entitlements. A production-quality next experiment should prefer tradable benchmarks such as QQQ/SPY and, where available, consolidated historical data.

## 4. Data-provenance rules

1. Keep downloaded raw files unchanged where possible.
2. Record deterministic normalization explicitly.
3. Record SHA-256 hashes before reporting results.
4. Do not silently replace a vendor file with a later revision.
5. Keep timezone conversion explicit and test session boundaries.
6. Do not interpret tick activity as consolidated share volume.
7. Record adjustment conventions for splits/dividends before multi-year tests.
8. Keep data-vendor changes as separate experiment versions.

## 5. GitHub publishing

`data/raw/*.csv` is excluded by `.gitignore`. Publish the source code, documentation, derived research outputs and data manifest; let users reproduce raw inputs through the downloader rather than committing third-party market-data files unless the underlying license clearly permits redistribution.

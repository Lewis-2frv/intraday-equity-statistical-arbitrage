# Data

`data/raw/` contains (or can be populated with) the 1-minute public evaluation samples used by the project.

To reproduce from source:

```bash
python scripts/fetch_public_1m_samples.py
```

The pipeline expects:

`AAPL_1m.csv, MSFT_1m.csv, NVDA_1m.csv, AMD_1m.csv, META_1m.csv, TSLA_1m.csv, AMZN_1m.csv, GOOG_1m.csv, AVGO_1m.csv, NAS100_1m.csv, SPX500_1m.csv`

Required normalized columns:

`datetime, open, high, low, close, volume`

The loader also accepts source files using `time` and normalizes that field to `datetime`.

Important: the public equity sample's volume field is tick activity, not consolidated share volume. CrossImpact v5 does **not** currently use volume as an alpha feature.

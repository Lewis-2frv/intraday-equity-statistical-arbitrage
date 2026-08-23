# Reproducibility

CrossImpact treats reproducibility as part of the research result.

## Deterministic artifacts

`make reproduce` runs:

1. the 1× backtest and robustness pipeline;
2. figure/result generation;
3. the standalone HTML report;
4. the unit tests;
5. result-integrity validation.

## Run fingerprint

`results/run_metadata.json` records:

- data interval and sample bounds;
- common regular-hours bar count;
- configuration SHA-256;
- Python source/script tree SHA-256;
- Python, NumPy and pandas versions;
- bootstrap seed;
- deterministic 12-character experiment ID;
- explicit statement that public results are 1× / unlevered.

`results/data_manifest.csv` records the public raw-file hashes and sizes.

## Integrity checks

The validation script checks:

- final equity reconciles to reported metrics;
- no same-minute signal/fill ordering;
- signal and session dates agree;
- every session ends with zero inventory;
- actual rebalance targets respect the 1× gross cap;
- aggregate dollar and rolling-beta neutrality at target timestamps;
- cost and latency grids are complete;
- the 2 bp + 5-minute joint stress exists and remains positive;
- P&L attribution reconciles exactly;
- required publication figures exist;
- no levered/risk-profile result artifacts remain in the public results directory.

## Data caveat

The GitHub-ready archive excludes third-party raw market files. Use `make data` to fetch the public samples, then compare the resulting manifest before reproducing the committed results.

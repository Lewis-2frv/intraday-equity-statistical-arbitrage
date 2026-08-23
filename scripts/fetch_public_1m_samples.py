#!/usr/bin/env python3
"""Download the public 1-minute evaluation samples used by CrossImpact v5.

The files are third-party public evaluation samples. See data/README.md and
vendor repositories for licensing/provenance. The script normalizes `time` to
`datetime` where necessary so the research pipeline has one schema.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd


STOCKS = ["AAPL", "MSFT", "NVDA", "AMD", "META", "TSLA", "AMZN", "GOOG", "AVGO"]
INDEXES = ["NAS100", "SPX500"]


def url(symbol: str) -> str:
    if symbol in INDEXES:
        repo = f"{symbol.lower()}-1m-ohlcv-index-historical-data"
    else:
        repo = f"{symbol.lower()}-1m-ohlcv-stocks-historical-data"
    return f"https://raw.githubusercontent.com/getdata-finance/{repo}/main/{symbol}_1m.csv"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "data" / "raw"))
    args = p.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for symbol in STOCKS + INDEXES:
        dest = out / f"{symbol}_1m.csv"
        print(f"Downloading {symbol} -> {dest.name}")
        urlretrieve(url(symbol), dest)
        df = pd.read_csv(dest)
        if "datetime" not in df.columns and "time" in df.columns:
            df = df.rename(columns={"time": "datetime"})
            df.to_csv(dest, index=False)
        if "datetime" not in df.columns:
            raise RuntimeError(f"Unexpected schema in {dest}")
        print(f"  {len(df):,} rows: {df['datetime'].iloc[0]} -> {df['datetime'].iloc[-1]}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fetch HF Data Library 1-minute bars and convert them to CrossImpact CSVs.

Requires a free HFDATA_API_KEY environment variable. The script deliberately uses
only the Python standard library plus pandas so it does not add a runtime dependency.

Example:
    HFDATA_API_KEY=... python scripts/fetch_hfdata.py \
        --symbols QQQ AAPL MSFT NVDA AMD META TSLA AMZN GOOG AVGO \
        --start 2024-01-01 --end 2026-08-01 --timeframe 1min
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

BASE = "https://api.hfdatalibrary.com/v1/bars"


def fetch_symbol(symbol: str, start: str, end: str, version: str, api_key: str) -> pd.DataFrame:
    rows: list[dict] = []
    offset = 0
    limit = 10_000
    while True:
        query = urlencode({
            "start": start,
            "end": end,
            "version": version,
            "format": "json",
            "limit": limit,
            "offset": offset,
        })
        req = Request(f"{BASE}/{symbol}?{query}", headers={"X-API-Key": api_key})
        with urlopen(req, timeout=60) as response:
            payload = json.load(response)
        batch = payload.get("bars", [])
        rows.extend(batch)
        if len(batch) < limit:
            break
        offset += len(batch)
    if not rows:
        raise RuntimeError(f"No bars returned for {symbol}")
    df = pd.DataFrame(rows)
    required = {"datetime", "open", "high", "low", "close", "volume"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"{symbol}: API response missing columns {sorted(missing)}")
    # HF Data Library documents datetime as Eastern Time, tz-naive.
    dt = pd.to_datetime(df["datetime"], errors="raise")
    dt = dt.dt.tz_localize("America/New_York", ambiguous="infer", nonexistent="shift_forward").dt.tz_convert("UTC")
    df["datetime"] = dt
    return df[["datetime", "open", "high", "low", "close", "volume"]].sort_values("datetime")


def resample(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    if timeframe == "1min":
        return df
    if timeframe != "5min":
        raise ValueError("timeframe must be 1min or 5min")
    x = df.set_index("datetime")
    out = x.resample("5min", origin="start_day").agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
    })
    out = out.dropna(subset=["open", "high", "low", "close"]).reset_index()
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--symbols", nargs="+", required=True)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD")
    p.add_argument("--version", choices=["raw", "clean"], default="clean")
    p.add_argument("--timeframe", choices=["1min", "5min"], default="1min")
    p.add_argument("--out", default="data/raw")
    args = p.parse_args()

    api_key = os.getenv("HFDATA_API_KEY")
    if not api_key:
        raise SystemExit("Set HFDATA_API_KEY to a free HF Data Library API key.")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for symbol in args.symbols:
        raw = fetch_symbol(symbol.upper(), args.start, args.end, args.version, api_key)
        bars = resample(raw, args.timeframe)
        suffix = "1m" if args.timeframe == "1min" else "5m"
        path = out / f"{symbol.upper()}_{suffix}.csv"
        bars.to_csv(path, index=False)
        print(f"{symbol.upper()}: {len(bars):,} rows -> {path}")


if __name__ == "__main__":
    main()

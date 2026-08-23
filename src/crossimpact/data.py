from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import pandas as pd


REQUIRED_PRICE_COLUMNS = {"open", "high", "low", "close", "volume"}


@dataclass
class MarketData:
    bars: dict[str, pd.DataFrame]
    index: pd.DatetimeIndex
    timezone: str

    def field(self, symbols: list[str], name: str) -> pd.DataFrame:
        return pd.DataFrame({s: self.bars[s].reindex(self.index)[name] for s in symbols})

    def series(self, symbol: str, name: str) -> pd.Series:
        return self.bars[symbol].reindex(self.index)[name]


def _regular_hours(df: pd.DataFrame, timezone: str) -> pd.DataFrame:
    local = df.index.tz_convert(timezone)
    mask = (
        ((local.hour > 9) | ((local.hour == 9) & (local.minute >= 30)))
        & (local.hour < 16)
    )
    return df.loc[mask]


def load_symbol(path: Path, timezone: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "datetime" not in df.columns and "time" in df.columns:
        df = df.rename(columns={"time": "datetime"})
    if "datetime" not in df.columns:
        raise ValueError(f"{path.name}: expected a datetime/time column")
    missing = REQUIRED_PRICE_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"{path.name} missing columns: {sorted(missing)}")
    df["datetime"] = pd.to_datetime(df["datetime"], utc=False)
    df = df.drop_duplicates("datetime").set_index("datetime").sort_index()
    if df.index.tz is None:
        raise ValueError(f"{path.name}: datetime must be timezone-aware")
    if not df.index.is_monotonic_increasing:
        raise ValueError(f"{path.name}: datetime is not monotonic")
    return _regular_hours(df, timezone)


def load_market_data(
    data_dir: str | Path,
    symbols: list[str],
    timezone: str,
    file_suffix: str = "1m",
) -> MarketData:
    data_dir = Path(data_dir)
    bars: dict[str, pd.DataFrame] = {}
    for symbol in symbols:
        path = data_dir / f"{symbol}_{file_suffix}.csv"
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path}. Run scripts/fetch_public_1m_samples.py first."
            )
        bars[symbol] = load_symbol(path, timezone)

    common = bars[symbols[0]].index
    for symbol in symbols[1:]:
        common = common.intersection(bars[symbol].index)
    common = common.sort_values()
    if len(common) == 0:
        raise ValueError("No common timestamps across symbols")
    return MarketData(bars=bars, index=common, timezone=timezone)


def file_sha256(path: str | Path) -> str:
    h = sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def build_manifest(data_dir: str | Path, symbols: list[str], file_suffix: str) -> pd.DataFrame:
    rows = []
    for symbol in symbols:
        path = Path(data_dir) / f"{symbol}_{file_suffix}.csv"
        raw = pd.read_csv(path, usecols=lambda c: c in {"datetime", "time"})
        time_col = "datetime" if "datetime" in raw.columns else "time"
        rows.append(
            {
                "symbol": symbol,
                "file": path.name,
                "rows": len(raw),
                "first_timestamp": raw[time_col].iloc[0],
                "last_timestamp": raw[time_col].iloc[-1],
                "sha256": file_sha256(path),
            }
        )
    return pd.DataFrame(rows)

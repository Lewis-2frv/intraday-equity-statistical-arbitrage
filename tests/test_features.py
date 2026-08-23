from dataclasses import replace

import numpy as np
import pandas as pd

from crossimpact.config import StrategyConfig
from crossimpact.data import MarketData
from crossimpact.features import build_features


def market_two_sessions(minutes: int = 80) -> MarketData:
    parts = [
        pd.date_range(f"2026-01-0{d} 09:30", periods=minutes, freq="1min", tz="America/New_York")
        for d in [5, 6]
    ]
    idx = parts[0].append(parts[1]).tz_convert("UTC")
    symbols = ["A", "B", "C", "D", "NAS100", "SPX500"]
    bars = {}
    for j, symbol in enumerate(symbols):
        trend = np.linspace(0, 0.01 + j * 0.001, len(idx))
        px = (100 + j * 10) * np.exp(trend)
        px[minutes:] *= 1.2  # deliberately large overnight gap
        bars[symbol] = pd.DataFrame(
            {
                "open": px,
                "high": px * 1.001,
                "low": px * 0.999,
                "close": px,
                "volume": 1.0,
            },
            index=idx,
        )
    return MarketData(bars, idx, "America/New_York")


def cfg() -> StrategyConfig:
    return replace(
        StrategyConfig(stocks=["A", "B", "C", "D"]),
        beta_window_bars=20,
        beta_min_bars=5,
        residual_fast_bars=5,
        residual_confirm_bars=10,
        shock_lookback_bars=10,
        shock_min_bars=3,
        opening_signal_position=20,
        early_core_switch_position=30,
        core_signal_positions=(40, 50),
        agreement_count=4,
        opening_top_bottom_k=2,
        core_top_bottom_k=2,
    )


def test_multibar_features_never_cross_session_boundary():
    f = build_features(market_two_sessions(), cfg())
    second = f.session[f.session == pd.Timestamp("2026-01-06").date()].index
    assert f.benchmark_fast.loc[second[:5]].isna().all()
    assert f.residual_confirm.loc[second[:10]].isna().all().all()


def test_opening_residual_resets_at_each_session_open():
    f = build_features(market_two_sessions(), cfg())
    second = f.session[f.session == pd.Timestamp("2026-01-06").date()].index
    # At the first minute of a new session, stock and benchmark from-open returns
    # are zero. The deliberately large overnight gap must not leak into the feature.
    vals = f.opening_residual.loc[second[0]].to_numpy(dtype=float)
    assert np.allclose(vals[np.isfinite(vals)], 0.0, atol=1e-12)


def test_shock_quantile_is_strictly_lagged():
    c = replace(
        cfg(),
        residual_fast_bars=1,
        residual_confirm_bars=2,
        shock_lookback_bars=4,
        shock_min_bars=2,
    )
    f = build_features(market_two_sessions(), c)
    valid = f.benchmark_fast.dropna()
    t = valid.index[6]
    loc = f.benchmark_fast.index.get_loc(t)
    prior = f.benchmark_fast.abs().iloc[max(0, loc - 4) : loc].dropna()
    assert np.isclose(f.shock_thresholds[0.50].loc[t], prior.quantile(0.50))


def test_decision_positions_map_to_completed_minutes():
    c = replace(cfg(), opening_signal_position=29, early_core_switch_position=59, core_signal_positions=(69, 79))
    f = build_features(market_two_sessions(), c)
    first_day = f.signal_times[f.signal_times.tz_convert("America/New_York").date == pd.Timestamp("2026-01-05").date()]
    assert first_day.tz_convert("America/New_York").strftime("%H:%M").tolist() == ["09:59", "10:29", "10:39", "10:49"]

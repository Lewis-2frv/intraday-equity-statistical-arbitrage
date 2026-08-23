from dataclasses import replace

import numpy as np
import pandas as pd

from crossimpact.backtest import run_backtest
from crossimpact.config import StrategyConfig
from crossimpact.features import FeatureSet


def _features(early_shock: float = 0.0025) -> FeatureSet:
    local = pd.date_range("2026-01-05 09:30", periods=100, freq="1min", tz="America/New_York")
    idx = local.tz_convert("UTC")
    stocks = ["A", "B", "C", "D"]
    base = np.arange(len(idx), dtype=float)
    slopes = np.array([0.0012, 0.0007, -0.0007, -0.0012])
    op = pd.DataFrame({s: 100 * np.exp(base * slopes[i]) for i, s in enumerate(stocks)}, index=idx)
    residual = pd.DataFrame(np.tile([0.02, 0.01, -0.01, -0.02], (len(idx), 1)), index=idx, columns=stocks)
    beta = pd.DataFrame(0.0, index=idx, columns=stocks)
    opening = residual * 2
    sess = pd.Series(local.date, index=idx)
    pos = sess.groupby(sess).cumcount()
    bench = pd.Series(0.0035, index=idx)
    bench.iloc[19] = early_shock
    return FeatureSet(
        stock_open=op,
        stock_close=op.copy(),
        benchmark_open=pd.Series(100.0, index=idx),
        benchmark_close=pd.Series(100.0, index=idx),
        beta=beta,
        residual_fast=residual,
        residual_confirm=residual.copy(),
        opening_residual=opening,
        benchmark_fast=bench,
        shock_thresholds={
            0.50: pd.Series(0.001, index=idx),
            0.60: pd.Series(0.002, index=idx),
            0.70: pd.Series(0.003, index=idx),
        },
        agreement_count=pd.Series(4, index=idx),
        session=sess,
        session_position=pos,
        signal_times=idx[pos.isin([9, 19, 29, 49]).values],
    )


def _cfg(cost: float = 1.0, delay: int = 1) -> StrategyConfig:
    return replace(
        StrategyConfig(stocks=["A", "B", "C", "D"]),
        opening_signal_position=9,
        early_core_switch_position=19,
        core_signal_positions=(29, 49),
        final_hold_minutes=20,
        execution_delay_minutes=delay,
        agreement_count=4,
        opening_top_bottom_k=2,
        core_top_bottom_k=2,
        cost_bps_one_way=cost,
        development_start="2026-01-05",
        validation_start="2026-01-05",
        evaluation_start="2026-01-05",
        post_warmup_start="2026-01-05",
        sample_end_exclusive="2026-01-06",
    )


def test_signals_execute_after_configured_delay_and_liquidate_intraday():
    f = _features()
    r = run_backtest(f, _cfg(), "2026-01-05", "2026-01-06")
    opening = r.intervals[r.intervals.event == "opening_0959"].iloc[0]
    expected = f.stock_open.index[f.stock_open.index.get_loc(f.signal_times[0]) + 1]
    assert pd.Timestamp(opening.entry_time) == expected
    assert "daily_liquidation" in set(r.trades.reason)
    assert np.isclose(r.weights.iloc[-1][[c for c in r.weights.columns if c.startswith("w_")]].abs().sum(), 0.0)


def test_q60_early_core_does_not_interrupt_opening_but_q70_does():
    hold = run_backtest(_features(early_shock=0.0025), _cfg(), "2026-01-05", "2026-01-06")
    switch = run_backtest(_features(early_shock=0.0035), _cfg(), "2026-01-05", "2026-01-06")
    h = hold.intervals[hold.intervals.event == "early_core_1029"].iloc[0]
    s = switch.intervals[switch.intervals.event == "early_core_1029"].iloc[0]
    assert h.reason if "reason" in h.index else True
    assert h.source == "opening" and h.turnover == 0.0
    assert s.source == "core" and s.turnover > 0.0


def test_higher_cost_cannot_improve_identical_trade_path():
    f = _features()
    free = run_backtest(f, _cfg(0.0), "2026-01-05", "2026-01-06")
    costly = run_backtest(f, _cfg(3.0), "2026-01-05", "2026-01-06")
    assert costly.metrics["ending_equity_usd"] < free.metrics["ending_equity_usd"]


def test_execution_delay_preserves_point_in_time_ordering():
    f = _features()
    r = run_backtest(f, _cfg(delay=3), "2026-01-05", "2026-01-06")
    signal = f.signal_times[0]
    opening = r.intervals[r.intervals.event == "opening_0959"].iloc[0]
    i = f.stock_open.index.get_loc(signal)
    assert pd.Timestamp(opening.entry_time) == f.stock_open.index[i + 3]
    signal_rows = r.intervals[r.intervals.signal_time.notna()]
    assert (pd.to_datetime(signal_rows.entry_time, utc=True) > pd.to_datetime(signal_rows.signal_time, utc=True)).all()


def test_base_rebalance_targets_are_unlevered():
    r = run_backtest(_features(), _cfg(), "2026-01-05", "2026-01-06")
    # At actual trade targets, post-cost gross should not exceed the 1x target.
    traded_times = set(pd.to_datetime(r.trades.timestamp, utc=True))
    w = r.weights[pd.to_datetime(r.weights.timestamp, utc=True).isin(traded_times)]
    assert w.gross_exposure.max() <= 1.0 + 1e-8

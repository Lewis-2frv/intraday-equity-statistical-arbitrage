from dataclasses import replace

import numpy as np
import pandas as pd

from crossimpact.config import StrategyConfig
from crossimpact.features import FeatureSet
from crossimpact.strategy import core_decision, opening_decision


def feature_set(match_count: int = 7, flip_selected: bool = False, shock: float = 0.0035) -> FeatureSet:
    stocks = [f"S{i}" for i in range(9)]
    idx = pd.date_range("2026-01-05 15:59", periods=2, freq="1min", tz="UTC")
    frame = pd.DataFrame(100.0, index=idx, columns=stocks)
    fast = np.array([-0.04, -0.03, -0.02, -0.005, 0.0, 0.004, 0.02, 0.03, 0.04])
    confirm = fast.copy()

    # Selected names for k=3 are indices 0,1,2,6,7,8. Create mismatches in
    # middle/excluded names by default so exact-7 can still have selected persistence.
    flips_needed = 9 - match_count
    flip_order = [3, 4, 5, 0, 1, 2, 6, 7, 8]
    if flip_selected:
        flip_order = [0, 3, 4, 5, 1, 2, 6, 7, 8]
    for i in flip_order[:flips_needed]:
        confirm[i] = -confirm[i] if confirm[i] != 0 else 0.001

    rf = pd.DataFrame([fast, fast], index=idx, columns=stocks)
    rc = pd.DataFrame([confirm, confirm], index=idx, columns=stocks)
    beta = pd.DataFrame([np.linspace(0.7, 1.3, 9)] * 2, index=idx, columns=stocks)
    opening = pd.DataFrame([fast * 2, fast * 2], index=idx, columns=stocks)
    sess = pd.Series([idx[0].date()] * 2, index=idx)
    pos = pd.Series([59, 60], index=idx)
    return FeatureSet(
        stock_open=frame,
        stock_close=frame,
        benchmark_open=pd.Series(100.0, index=idx),
        benchmark_close=pd.Series(100.0, index=idx),
        beta=beta,
        residual_fast=rf,
        residual_confirm=rc,
        opening_residual=opening,
        benchmark_fast=pd.Series(shock, index=idx),
        shock_thresholds={
            0.50: pd.Series(0.001, index=idx),
            0.60: pd.Series(0.002, index=idx),
            0.70: pd.Series(0.003, index=idx),
        },
        agreement_count=pd.Series(match_count, index=idx),
        session=sess,
        session_position=pos,
        signal_times=pd.DatetimeIndex([idx[0]]),
    )


def cfg() -> StrategyConfig:
    return replace(
        StrategyConfig(),
        agreement_count=7,
        core_top_bottom_k=3,
        opening_top_bottom_k=4,
        opening_weighting="rank",
    )


def test_exact_seven_persistence_is_required():
    c = cfg()
    assert core_decision(feature_set(7).signal_times[0], feature_set(7), c).active
    assert not core_decision(feature_set(8).signal_times[0], feature_set(8), c).active
    assert not core_decision(feature_set(6).signal_times[0], feature_set(6), c).active


def test_selected_names_must_themselves_be_persistent():
    f = feature_set(7, flip_selected=True)
    assert not core_decision(f.signal_times[0], f, cfg()).active


def test_q60_and_q70_tiers_are_classified_without_leverage_sizing():
    c = cfg()
    q60 = feature_set(7, shock=0.0025)
    q70 = feature_set(7, shock=0.0035)
    d60 = core_decision(q60.signal_times[0], q60, c)
    d70 = core_decision(q70.signal_times[0], q70, c)
    assert d60.active and d60.shock_tier == "q60"
    assert d70.active and d70.shock_tier == "q70"
    assert np.isclose(np.abs(d60.target_weights).sum(), 1.0)
    assert np.isclose(np.abs(d70.target_weights).sum(), 1.0)


def test_opening_sleeve_selects_top_and_bottom_four():
    f = feature_set(7)
    d = opening_decision(f.signal_times[0], f, cfg())
    assert d.active
    assert len(d.selected) == 8
    assert np.isclose(np.abs(d.target_weights).sum(), 1.0)

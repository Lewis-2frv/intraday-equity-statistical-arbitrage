#!/usr/bin/env python3
"""Fast integrity checks for committed CrossImpact v5.2 1× research artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    base_metrics = json.loads((RESULTS / "base_1x_metrics.json").read_text())
    daily = pd.read_csv(RESULTS / "base_1x_daily.csv")
    intervals = pd.read_csv(RESULTS / "base_1x_intervals.csv")
    weights = pd.read_csv(RESULTS / "base_1x_weights.csv")
    trades = pd.read_csv(RESULTS / "base_1x_trade_ledger.csv")
    latency = pd.read_csv(RESULTS / "latency_sensitivity.csv")
    costs = pd.read_csv(RESULTS / "cost_sensitivity.csv")
    joint = pd.read_csv(RESULTS / "joint_execution_stress.csv")
    attribution = pd.read_csv(RESULTS / "pnl_attribution.csv")
    metadata = json.loads((RESULTS / "run_metadata.json").read_text())

    require(not daily.empty, "daily results are empty")
    require(daily["date"].is_unique, "duplicate daily rows")
    require(np.isfinite(daily["net_return"]).all(), "non-finite daily return")
    require(abs(float(daily.iloc[-1].equity) - float(base_metrics["ending_equity_usd"])) < 1e-6, "ending equity mismatch")
    require(base_metrics["avg_risk_leverage"] == 1.0, "base alpha contains an explicit leverage multiplier")

    sig = intervals[intervals["signal_time"].notna()].copy()
    signal_ts = pd.to_datetime(sig["signal_time"], utc=True)
    entry_ts = pd.to_datetime(sig["entry_time"], utc=True)
    require((entry_ts > signal_ts).all(), "same-minute/lookahead execution detected")
    require((sig["date"] == signal_ts.dt.tz_convert("America/New_York").dt.date.astype(str)).all(), "signal/session date mismatch")

    last = weights.sort_values("timestamp").groupby("date").tail(1)
    wcols = [c for c in weights.columns if c.startswith("w_")]
    require((last["event"] == "daily_liquidation").all(), "missing daily liquidation event")
    require(last[wcols].abs().to_numpy().max() < 1e-10, "overnight inventory detected")

    trade_times = set(pd.to_datetime(trades["timestamp"], utc=True))
    traded_weights = weights[pd.to_datetime(weights["timestamp"], utc=True).isin(trade_times)]
    require(traded_weights["gross_exposure"].max() <= 1.0 + 1e-8, "1× rebalance gross cap violated")
    target_rows = traded_weights[traded_weights["event"] != "daily_liquidation"]
    require(target_rows["net_exposure"].abs().max() < 1e-6, "dollar-neutral target violation")
    require(target_rows["beta_exposure"].abs().max() < 1e-6, "beta-neutral target violation")

    require(set(latency["execution_delay_minutes"]) == {1, 2, 3, 5}, "latency grid incomplete")
    require(set(costs["cost_bps_one_way"]) == {0.5, 1.0, 1.5, 2.0, 3.0, 4.0}, "cost grid incomplete")
    require(len(joint) == 9, "joint cost/latency grid incomplete")
    stress = joint[(joint.cost_bps_one_way == 2.0) & (joint.execution_delay_minutes == 5)]
    require(len(stress) == 1, "2bp/5min stress case missing")
    require(float(stress.iloc[0].base_annualized_return_pct) > 0.0, "2bp/5min stress result is non-positive")

    require(metadata.get("strategy") == "CrossImpact v5.2", "wrong strategy metadata")
    require(metadata.get("opening_weighting") == "rank", "v5.2 opening weighting not recorded")
    require(len(metadata.get("experiment_id", "")) == 12, "experiment fingerprint missing")
    require("unlevered" in metadata.get("base_alpha", ""), "public 1× status not explicit")

    attrib = dict(zip(attribution["component"], attribution["pnl_usd"]))
    require(abs(float(attrib["Net P&L"]) - float(base_metrics["net_pnl_usd"])) < 1e-5, "P&L attribution does not reconcile")
    require(abs(float(attrib["Opening sleeve gross P&L"]) + float(attrib["Core sleeve gross P&L"]) + float(attrib["Transaction costs"]) - float(attrib["Net P&L"])) < 1e-5, "P&L attribution identity failed")

    required_figures = {
        "results_dashboard.png", "alpha_performance.png", "pnl_attribution.png",
        "execution_robustness_heatmap.png", "exposure_profile.png", "monthly_returns.png",
        "version_progression.png", "bootstrap_uncertainty.png", "cost_sensitivity.png",
        "latency_sensitivity.png",
    }
    missing = [name for name in required_figures if not (RESULTS / "figures" / name).exists()]
    require(not missing, f"publication figures missing: {missing}")

    forbidden_public = list(RESULTS.glob("risk_*")) + list(RESULTS.glob("*voltarget*"))
    require(not forbidden_public, f"levered public result artifacts remain: {[p.name for p in forbidden_public]}")

    print("CrossImpact v5.2 result integrity checks passed")
    print(f"experiment_id={metadata['experiment_id']}")
    print(f"1x ending_equity=${base_metrics['ending_equity_usd']:,.2f}")
    print(f"1x annualized={base_metrics['annualized_compound_return_pct']:.2f}%")


if __name__ == "__main__":
    main()

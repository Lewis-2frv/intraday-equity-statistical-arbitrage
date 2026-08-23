#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crossimpact.backtest import run_backtest, with_cost, with_delay
from crossimpact.config import load_config
from crossimpact.data import build_manifest, load_market_data
from crossimpact.features import build_features
from crossimpact.reporting import (
    plot_alpha_performance,
    plot_bootstrap,
    plot_cost,
    plot_execution_heatmap,
    plot_exposure_profile,
    plot_latency,
    plot_monthly,
    plot_pnl_attribution,
    plot_results_dashboard,
    plot_version,
)


def dump(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hash(paths: list[Path]) -> str:
    h = hashlib.sha256()
    for path in sorted(paths, key=lambda p: str(p)):
        h.update(str(path.relative_to(ROOT)).encode())
        h.update(path.read_bytes())
    return h.hexdigest()


def monthly_table(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.copy()
    d["month"] = pd.to_datetime(d["date"]).dt.to_period("M").astype(str)
    return (
        d.groupby("month")["net_return"]
        .apply(lambda x: (np.prod(1 + x) - 1) * 100)
        .rename("return_pct")
        .reset_index()
    )


def bootstrap(daily: pd.DataFrame, n_resamples: int = 5000, block: int = 5) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(42)
    x = daily["net_return"].to_numpy(float)
    n = len(x)
    rows = []
    for _ in range(n_resamples):
        sample: list[float] = []
        while len(sample) < n:
            i = int(rng.integers(0, n))
            sample.extend(x[(i + j) % n] for j in range(block))
        a = np.asarray(sample[:n])
        cum = np.prod(1 + a) - 1
        ann = (1 + cum) ** (252 / n) - 1
        sd = a.std(ddof=1)
        sh = a.mean() / sd * np.sqrt(252) if sd > 0 else np.nan
        rows.append({
            "cumulative_return_pct": cum * 100,
            "annualized_return_pct": ann * 100,
            "annualized_sharpe": sh,
        })
    b = pd.DataFrame(rows)
    summary = {
        "method": "circular 5-session block bootstrap",
        "n_resamples": n_resamples,
        "annualized_return_pct_2_5": float(b.annualized_return_pct.quantile(.025)),
        "annualized_return_pct_median": float(b.annualized_return_pct.quantile(.5)),
        "annualized_return_pct_97_5": float(b.annualized_return_pct.quantile(.975)),
        "sharpe_2_5": float(b.annualized_sharpe.quantile(.025)),
        "sharpe_median": float(b.annualized_sharpe.quantile(.5)),
        "sharpe_97_5": float(b.annualized_sharpe.quantile(.975)),
        "warning": (
            "Sampling uncertainty only; it does not correct for researcher degrees of freedom, "
            "strategy selection, vendor effects, or nonlinear impact."
        ),
    }
    return b, summary


def pnl_attribution(
    intervals: pd.DataFrame,
    daily: pd.DataFrame,
    initial_capital: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reconcile gross sleeve P&L, event costs, and final net P&L."""
    end_equity = dict(zip(daily["date"].astype(str), daily["equity"].astype(float)))
    prev_day_end = float(initial_capital)
    rows: list[dict] = []
    for day, group in intervals.groupby("date", sort=False):
        prev_equity = prev_day_end
        prev_source = "flat"
        prev_event = "overnight"
        for _, row in group.reset_index(drop=True).iterrows():
            gross_pnl = float(row["equity_after_event"] - prev_equity + row["transaction_cost_usd"])
            rows.append({
                "date": str(day),
                "event": row["event"],
                "holding_source": prev_source,
                "holding_event": prev_event,
                "gross_market_pnl_usd": gross_pnl,
                "current_event_cost_usd": float(row["transaction_cost_usd"]),
            })
            prev_equity = float(row["equity_after_event"])
            prev_source = str(row["source"])
            prev_event = str(row["event"])
        prev_day_end = float(end_equity[str(day)])

    detail = pd.DataFrame(rows)
    gross_by_source = detail.groupby("holding_source", as_index=False)["gross_market_pnl_usd"].sum()
    opening = float(gross_by_source.loc[gross_by_source.holding_source == "opening", "gross_market_pnl_usd"].sum())
    core = float(gross_by_source.loc[gross_by_source.holding_source == "core", "gross_market_pnl_usd"].sum())
    costs = -float(intervals["transaction_cost_usd"].sum())
    net = opening + core + costs
    summary = pd.DataFrame([
        {"component": "Opening sleeve gross P&L", "pnl_usd": opening},
        {"component": "Core sleeve gross P&L", "pnl_usd": core},
        {"component": "Transaction costs", "pnl_usd": costs},
        {"component": "Net P&L", "pnl_usd": net},
    ])
    expected_net = float(daily["equity"].iloc[-1] - initial_capital)
    if not np.isclose(net, expected_net, rtol=0, atol=1e-5):
        raise AssertionError(f"P&L attribution mismatch: {net} vs {expected_net}")
    return summary, detail


def clean_public_results(res: Path) -> None:
    """Remove stale levered/publication artifacts before rebuilding v5.2."""
    stale_patterns = [
        "risk_*",
        "*voltarget*",
    ]
    for pattern in stale_patterns:
        for p in res.glob(pattern):
            if p.is_file():
                p.unlink()
            elif p.is_dir():
                shutil.rmtree(p)
    fig = res / "figures"
    for name in ["risk_budget_frontier.png", "equity_curve.png", "drawdown.png"]:
        q = fig / name
        if q.exists():
            q.unlink()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", default=str(ROOT / "config/default.yaml"))
    p.add_argument("--data", default=str(ROOT / "data/raw"))
    p.add_argument("--results", default=str(ROOT / "results"))
    a = p.parse_args()

    cfg = load_config(a.config)
    res = Path(a.results)
    fig = res / "figures"
    res.mkdir(parents=True, exist_ok=True)
    fig.mkdir(parents=True, exist_ok=True)
    clean_public_results(res)

    market = load_market_data(a.data, cfg.symbols, cfg.timezone, cfg.file_suffix)
    features = build_features(market, cfg)
    build_manifest(a.data, cfg.symbols, cfg.file_suffix).to_csv(res / "data_manifest.csv", index=False)

    windows = [
        ("development", cfg.development_start, cfg.validation_start),
        ("validation", cfg.validation_start, cfg.evaluation_start),
        ("evaluation", cfg.evaluation_start, cfg.sample_end_exclusive),
        ("post_warmup", cfg.post_warmup_start, cfg.sample_end_exclusive),
    ]
    win_rows: list[dict] = []
    window_results = {}
    for name, start, end in windows:
        rr = run_backtest(features, cfg, start, end)
        window_results[name] = rr
        win_rows.append({"window": name, "start": start, "end_exclusive": end, **rr.metrics})
    windows_df = pd.DataFrame(win_rows)
    windows_df.to_csv(res / "window_metrics.csv", index=False)

    base = window_results["post_warmup"]
    dump(res / "base_1x_metrics.json", base.metrics)
    base.daily.to_csv(res / "base_1x_daily.csv", index=False)
    base.intervals.to_csv(res / "base_1x_intervals.csv", index=False)
    base.trades.to_csv(res / "base_1x_trade_ledger.csv", index=False)
    base.weights.to_csv(res / "base_1x_weights.csv", index=False)

    cost_rows = []
    for cost in [.5, 1.0, 1.5, 2.0, 3.0, 4.0]:
        cc = with_cost(cfg, cost)
        ff = build_features(market, cc)
        b = run_backtest(ff, cc, cc.post_warmup_start, cc.sample_end_exclusive)
        cost_rows.append({
            "cost_bps_one_way": cost,
            "base_annualized_return_pct": b.metrics["annualized_compound_return_pct"],
            "base_sharpe": b.metrics["annualized_daily_sharpe"],
            "base_max_drawdown_pct": b.metrics["max_drawdown_pct"],
        })
    costs = pd.DataFrame(cost_rows)
    costs.to_csv(res / "cost_sensitivity.csv", index=False)

    latency_rows = []
    for delay in [1, 2, 3, 5]:
        dc = with_delay(cfg, delay)
        ff = build_features(market, dc)
        b = run_backtest(ff, dc, dc.post_warmup_start, dc.sample_end_exclusive)
        latency_rows.append({
            "execution_delay_minutes": delay,
            "base_annualized_return_pct": b.metrics["annualized_compound_return_pct"],
            "base_sharpe": b.metrics["annualized_daily_sharpe"],
            "base_max_drawdown_pct": b.metrics["max_drawdown_pct"],
        })
    latency = pd.DataFrame(latency_rows)
    latency.to_csv(res / "latency_sensitivity.csv", index=False)

    joint_rows = []
    for cost in [1.0, 2.0, 3.0]:
        for delay in [1, 3, 5]:
            sc = with_delay(with_cost(cfg, cost), delay)
            ff = build_features(market, sc)
            b = run_backtest(ff, sc, sc.post_warmup_start, sc.sample_end_exclusive)
            joint_rows.append({
                "cost_bps_one_way": cost,
                "execution_delay_minutes": delay,
                "base_annualized_return_pct": b.metrics["annualized_compound_return_pct"],
                "base_sharpe": b.metrics["annualized_daily_sharpe"],
                "base_max_drawdown_pct": b.metrics["max_drawdown_pct"],
            })
    joint = pd.DataFrame(joint_rows)
    joint.to_csv(res / "joint_execution_stress.csv", index=False)

    monthly = monthly_table(base.daily)
    monthly.to_csv(res / "monthly_returns_1x.csv", index=False)
    attribution, attribution_detail = pnl_attribution(base.intervals, base.daily, cfg.initial_capital)
    attribution.to_csv(res / "pnl_attribution.csv", index=False)
    attribution_detail.to_csv(res / "pnl_attribution_detail.csv", index=False)
    boot, bs = bootstrap(base.daily)
    boot.to_csv(res / "bootstrap_samples.csv", index=False)
    dump(res / "bootstrap_summary.json", bs)

    versions = pd.DataFrame([
        {"version": "v3 1x", "annualized_return_pct": 6.99, "sharpe": 2.88, "max_drawdown_pct": -0.60, "note": "minute core only / older schedule"},
        {"version": "v4 1x", "annualized_return_pct": 7.41, "sharpe": 3.19, "max_drawdown_pct": -0.55, "note": "morning-only core"},
        {"version": "v5.1 1x", "annualized_return_pct": 20.65, "sharpe": 4.75, "max_drawdown_pct": -0.96, "note": "equal-weight opening sleeve + core"},
        {"version": "v5.2 1x", "annualized_return_pct": base.metrics["annualized_compound_return_pct"], "sharpe": base.metrics["annualized_daily_sharpe"], "max_drawdown_pct": base.metrics["max_drawdown_pct"], "note": "linearly rank-weighted opening sleeve + frozen core"},
    ])
    versions.to_csv(res / "version_comparison.csv", index=False)

    plot_alpha_performance(base.daily, windows_df, base.metrics, fig / "alpha_performance.png", cfg.initial_capital)
    plot_cost(costs, fig / "cost_sensitivity.png")
    plot_latency(latency, fig / "latency_sensitivity.png")
    plot_execution_heatmap(joint, fig / "execution_robustness_heatmap.png")
    plot_monthly(monthly, fig / "monthly_returns.png")
    plot_bootstrap(boot, fig / "bootstrap_uncertainty.png", base.metrics["annualized_compound_return_pct"])
    plot_version(versions, fig / "version_progression.png")
    plot_pnl_attribution(attribution, fig / "pnl_attribution.png")
    plot_exposure_profile(base.weights, fig / "exposure_profile.png")
    plot_results_dashboard(base.daily, monthly, joint, attribution, windows_df, base.metrics, fig / "results_dashboard.png", cfg.initial_capital)

    code_files = list((ROOT / "src").rglob("*.py")) + list((ROOT / "scripts").glob("*.py"))
    config_path = Path(a.config).resolve()
    metadata = {
        "strategy": "CrossImpact v5.2",
        "data_interval": "1 minute",
        "data_start": str(market.index.min()),
        "data_end": str(market.index.max()),
        "common_regular_hours_bars": int(len(market.index)),
        "post_warmup_days": int(base.metrics["n_days"]),
        "headline_cost_bps_one_way": cfg.cost_bps_one_way,
        "selection_status": "development research candidate; all Feb-Jul windows have now been inspected and must not be described as analyst-blind OOS",
        "base_alpha": "1.0x target gross; no explicit leverage multiplier; all public performance outputs are unlevered",
        "opening_weighting": cfg.opening_weighting,
        "execution": f"signal on completed minute; trade after {cfg.execution_delay_minutes} minute(s); intraday liquidation; no overnight positions",
        "data_warning": "Public OHLCV evaluation sample; no historical NBBO. Effective cost is a stress assumption, not a measured spread/impact series.",
        "config_sha256": sha256_file(config_path),
        "code_tree_sha256": tree_hash(code_files),
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "bootstrap_seed": 42,
    }
    metadata["experiment_id"] = hashlib.sha256(
        (metadata["config_sha256"] + metadata["code_tree_sha256"]).encode()
    ).hexdigest()[:12]
    dump(res / "run_metadata.json", metadata)

    print("BASE 1X\n", json.dumps(base.metrics, indent=2))
    print("\nWrote", res)


if __name__ == "__main__":
    main()

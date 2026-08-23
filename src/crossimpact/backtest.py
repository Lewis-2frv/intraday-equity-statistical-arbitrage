from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from typing import Mapping

import numpy as np
import pandas as pd

from .config import StrategyConfig
from .features import FeatureSet
from .metrics import summarize
from .strategy import core_decision, opening_decision


@dataclass
class BacktestResult:
    intervals: pd.DataFrame
    daily: pd.DataFrame
    trades: pd.DataFrame
    weights: pd.DataFrame
    metrics: dict


def _current_weights(shares: np.ndarray, prices: np.ndarray, equity: float) -> np.ndarray:
    if equity <= 0:
        raise RuntimeError("Equity became non-positive")
    return shares * prices / equity


def _trade_to_target(
    timestamp: pd.Timestamp,
    symbols: list[str],
    prices: np.ndarray,
    shares: np.ndarray,
    target_weights: np.ndarray,
    equity_pre: float,
    cash: float,
    cost_bps: float,
    reason: str,
) -> tuple[np.ndarray, float, float, list[dict]]:
    """Trade to target weights using *post-cost* equity for sizing.

    A naive target_dollars = w * equity_pre makes a nominal 1x book slightly
    levered after transaction costs reduce equity. We iterate the capital base
    used for sizing until target gross is measured against post-cost equity.
    """
    w = np.asarray(target_weights, dtype=float)
    capital_base = float(equity_pre)
    target_shares = shares.copy()
    costs = np.zeros_like(shares, dtype=float)
    notionals = np.zeros_like(shares, dtype=float)
    for _ in range(4):
        target_dollars = w * capital_base
        target_shares = target_dollars / prices
        delta = target_shares - shares
        notionals = delta * prices
        costs = np.abs(notionals) * cost_bps / 1e4
        post_cost_equity = equity_pre - float(costs.sum())
        new_base = max(post_cost_equity, 1e-12)
        if abs(new_base - capital_base) <= 1e-8 * max(1.0, equity_pre):
            capital_base = new_base
            break
        capital_base = new_base

    delta = target_shares - shares
    notionals = delta * prices
    costs = np.abs(notionals) * cost_bps / 1e4
    cash_after = cash - float(notionals.sum()) - float(costs.sum())
    rows: list[dict] = []
    for j, symbol in enumerate(symbols):
        if abs(delta[j]) < 1e-10:
            continue
        rows.append({
            "timestamp": timestamp,
            "symbol": symbol,
            "side": "BUY" if delta[j] > 0 else "SELL",
            "quantity": float(abs(delta[j])),
            "signed_quantity": float(delta[j]),
            "price": float(prices[j]),
            "notional_usd": float(abs(notionals[j])),
            "cost_usd": float(costs[j]),
            "reason": reason,
        })
    turnover = float(np.abs(notionals).sum() / equity_pre) if equity_pre > 0 else 0.0
    return target_shares, cash_after, turnover, rows


def _event_time(
    idx: pd.DatetimeIndex,
    base_i: int,
    opening_pos: int,
    event_pos: int,
    delay: int,
) -> pd.Timestamp:
    return idx[base_i + (event_pos + delay - opening_pos)]


def run_backtest(
    features: FeatureSet,
    cfg: StrategyConfig,
    start: str | date,
    end_exclusive: str | date,
    daily_leverage: Mapping[str, float] | None = None,
) -> BacktestResult:
    """Run the v5 sequential multi-sleeve book.

    Schedule (ET):
      09:59 signal -> 10:00 opening-sleeve entry;
      10:29 -> switch early only for a q70+ core shock;
      10:59 -> core target or flat (natural 60m opening expiry);
      11:59 -> core refresh;
      12:59 signal-horizon end -> execution-delay-adjusted liquidation.

    The same capital is rotated between sleeves; the base strategy never stacks
    sleeves. Rebalance targets are capped at 1.0x gross. Mark-to-market gross can
    drift slightly above 1.0x between decisions as long/short legs move.
    """
    start_d = pd.Timestamp(start).date()
    end_d = pd.Timestamp(end_exclusive).date()
    idx = features.stock_open.index
    symbols = cfg.stocks

    cash = cfg.initial_capital
    shares = np.zeros(len(symbols), dtype=float)
    interval_rows: list[dict] = []
    trade_rows: list[dict] = []
    weight_rows: list[dict] = []
    daily_rows: list[dict] = []

    opening_times = idx[features.session_position.eq(cfg.opening_signal_position).values]
    for opening_t in opening_times:
        local_day = opening_t.tz_convert(cfg.timezone).date()
        if local_day < start_d or local_day >= end_d:
            continue
        base_i = idx.get_loc(opening_t)
        if np.abs(shares).sum() > 1e-8:
            raise AssertionError("Strategy crossed an overnight boundary with open shares")
        day_start_equity = cash
        lev = float(daily_leverage.get(str(local_day), 1.0)) if daily_leverage else 1.0
        source = "flat"

        event_positions = [
            ("opening_0959", cfg.opening_signal_position),
            ("early_core_1029", cfg.early_core_switch_position),
            ("core_1059", cfg.core_signal_positions[0]),
            ("core_1159", cfg.core_signal_positions[1]),
            ("daily_liquidation", cfg.core_signal_positions[-1] + cfg.final_hold_minutes),
        ]

        for event_name, signal_pos in event_positions:
            try:
                exec_time = _event_time(
                    idx, base_i, cfg.opening_signal_position, signal_pos, cfg.execution_delay_minutes
                )
            except IndexError:
                continue
            if exec_time.tz_convert(cfg.timezone).date() != local_day:
                continue
            prices = features.stock_open.loc[exec_time].to_numpy(dtype=float)
            equity_pre = float(cash + np.dot(shares, prices))
            target: np.ndarray | None = None
            active = False
            shock = q60 = q70 = np.nan
            agreement = 0
            shock_tier = "none"
            selected_count = 0
            reason = event_name

            if event_name == "opening_0959":
                d = opening_decision(opening_t, features, cfg)
                target = d.target_weights * lev if d.active else np.zeros(len(symbols))
                active = d.active
                selected_count = len(d.selected)
                source = "opening" if d.active else "flat"

            elif event_name == "early_core_1029":
                signal_t = idx[base_i + (cfg.early_core_switch_position - cfg.opening_signal_position)]
                d = core_decision(signal_t, features, cfg)
                shock, q60, q70 = d.shock_abs, d.q60, d.q70
                agreement, shock_tier, selected_count = d.agreement_count, d.shock_tier, len(d.selected)
                # Preserve the opening sleeve unless the replacement core shock
                # reaches the pre-defined q70 confidence tier.
                if d.active and d.shock_tier == "q70":
                    target = d.target_weights * lev
                    active = True
                    source = "core"
                else:
                    target = None
                    active = source != "flat"
                    reason = "hold_opening"

            elif event_name in {"core_1059", "core_1159"}:
                signal_t = idx[base_i + (signal_pos - cfg.opening_signal_position)]
                d = core_decision(signal_t, features, cfg)
                shock, q60, q70 = d.shock_abs, d.q60, d.q70
                agreement, shock_tier, selected_count = d.agreement_count, d.shock_tier, len(d.selected)
                target = d.target_weights * lev if d.active else np.zeros(len(symbols))
                active = d.active
                source = "core" if d.active else "flat"

            else:
                target = np.zeros(len(symbols), dtype=float)
                active = False
                source = "flat"

            turnover = 0.0
            entry_cost = 0.0
            if target is not None:
                # Hard gross guard applies before the post-cost sizing iteration.
                gross = float(np.abs(target).sum())
                cap = cfg.max_signal_gross * lev
                if gross > cap and gross > 1e-12:
                    target = target * (cap / gross)
                new_shares, cash, turnover, orders = _trade_to_target(
                    exec_time,
                    symbols,
                    prices,
                    shares,
                    target,
                    equity_pre,
                    cash,
                    cfg.cost_bps_one_way,
                    reason,
                )
                trade_rows.extend(orders)
                entry_cost = float(sum(x["cost_usd"] for x in orders))
                shares = new_shares

            equity_after = float(cash + np.dot(shares, prices))
            actual_w = _current_weights(shares, prices, equity_after)
            # Use current beta for the relevant completed signal minute when available.
            beta_t = opening_t
            if event_name != "opening_0959" and event_name != "daily_liquidation":
                beta_t = idx[base_i + (signal_pos - cfg.opening_signal_position)]
            beta = features.beta.loc[beta_t].to_numpy(dtype=float)

            weight_rows.append({
                "timestamp": exec_time,
                "date": str(local_day),
                "event": event_name,
                "source": source,
                "reason": reason,
                "active": active,
                "risk_leverage": lev,
                "gross_exposure": float(np.abs(actual_w).sum()),
                "net_exposure": float(actual_w.sum()),
                "beta_exposure": float(np.dot(actual_w, beta)) if np.isfinite(beta).all() else np.nan,
                **{f"w_{s}": float(actual_w[i]) for i, s in enumerate(symbols)},
            })

            interval_rows.append({
                "date": str(local_day),
                "event": event_name,
                "signal_time": opening_t if event_name == "opening_0959" else (
                    idx[base_i + (signal_pos - cfg.opening_signal_position)]
                    if event_name != "daily_liquidation" else pd.NaT
                ),
                "entry_time": exec_time,
                "source": source,
                "reason": reason,
                "active": active,
                "risk_leverage": lev,
                "benchmark_shock_abs_bps": shock * 1e4 if np.isfinite(shock) else np.nan,
                "q60_bps": q60 * 1e4 if np.isfinite(q60) else np.nan,
                "q70_bps": q70 * 1e4 if np.isfinite(q70) else np.nan,
                "shock_tier": shock_tier,
                "agreement_count": agreement,
                "selected_count": selected_count,
                "gross_exposure": float(np.abs(actual_w).sum()),
                "net_exposure": float(actual_w.sum()),
                "beta_exposure": float(np.dot(actual_w, beta)) if np.isfinite(beta).all() else np.nan,
                "turnover": turnover,
                "transaction_cost_usd": entry_cost,
                "equity_after_event": equity_after,
            })

        if np.abs(shares).sum() > 1e-8:
            raise AssertionError("Daily liquidation failed")
        equity_end = float(cash)
        daily_rows.append({
            "date": str(local_day),
            "risk_leverage": lev,
            "equity": equity_end,
            "net_pnl_usd": equity_end - day_start_equity,
            "net_return": equity_end / day_start_equity - 1.0,
        })

    intervals = pd.DataFrame(interval_rows)
    trades = pd.DataFrame(trade_rows)
    weights = pd.DataFrame(weight_rows)
    daily = pd.DataFrame(daily_rows)
    if not daily.empty:
        daily["drawdown"] = daily["equity"] / daily["equity"].cummax() - 1.0

    # The generic summarizer expects interval market P&L fields from v4; derive
    # a lightweight compatible frame without changing v5 accounting.
    if not intervals.empty:
        intervals = intervals.copy()
        intervals["market_pnl_usd"] = 0.0
        intervals["net_pnl_usd"] = 0.0
        intervals["net_return"] = 0.0
    metrics = summarize(intervals, daily, trades, weights, cfg.initial_capital)
    if metrics:
        metrics["gross_market_pnl_usd"] = float(metrics["net_pnl_usd"] + metrics["transaction_cost_usd"])
        metrics["max_gross_exposure"] = float(weights["gross_exposure"].max())
        metrics["avg_gross_exposure"] = float(weights["gross_exposure"].mean())
    return BacktestResult(intervals, daily, trades, weights, metrics)


def with_cost(cfg: StrategyConfig, cost_bps: float) -> StrategyConfig:
    return replace(cfg, cost_bps_one_way=cost_bps)


def with_delay(cfg: StrategyConfig, delay_minutes: int) -> StrategyConfig:
    return replace(cfg, execution_delay_minutes=delay_minutes)

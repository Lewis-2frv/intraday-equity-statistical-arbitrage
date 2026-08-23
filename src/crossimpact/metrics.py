from __future__ import annotations

import numpy as np
import pandas as pd


def drawdown(equity: pd.Series) -> pd.Series:
    return equity / equity.cummax() - 1.0


def summarize(
    intervals: pd.DataFrame,
    daily: pd.DataFrame,
    trades: pd.DataFrame,
    weights: pd.DataFrame,
    initial_capital: float,
) -> dict[str, float | int]:
    if intervals.empty or daily.empty:
        return {}
    daily_ret = daily["net_return"].astype(float)
    daily_std = daily_ret.std(ddof=1)
    sharpe = daily_ret.mean() / daily_std * np.sqrt(252.0) if daily_std > 0 else float("nan")
    downside = daily_ret[daily_ret < 0].std(ddof=1)
    sortino = daily_ret.mean() / downside * np.sqrt(252.0) if downside and downside > 0 else float("nan")
    eq = daily["equity"].astype(float)
    dd = drawdown(eq)
    cum = float(eq.iloc[-1] / initial_capital - 1.0)
    n = len(daily)
    annualized = float((1.0 + cum) ** (252.0 / n) - 1.0) if cum > -1 else float("nan")
    ann_vol = float(daily_std * np.sqrt(252.0))
    calmar = annualized / abs(float(dd.min())) if dd.min() < 0 else float("nan")
    cost = float(trades["cost_usd"].sum()) if not trades.empty else 0.0
    gross_market_pnl = float(intervals["market_pnl_usd"].sum())
    net_pnl = float(eq.iloc[-1] - initial_capital)
    turnover = float(intervals["turnover"].sum())

    return {
        "initial_capital_usd": float(initial_capital),
        "ending_equity_usd": float(eq.iloc[-1]),
        "net_pnl_usd": net_pnl,
        "gross_market_pnl_usd": gross_market_pnl,
        "transaction_cost_usd": cost,
        "cumulative_net_return_pct": cum * 100.0,
        "annualized_compound_return_pct": annualized * 100.0,
        "annualized_daily_volatility_pct": ann_vol * 100.0,
        "annualized_daily_sharpe": float(sharpe),
        "annualized_daily_sortino": float(sortino),
        "calmar_ratio": float(calmar),
        "max_drawdown_pct": float(dd.min() * 100.0),
        "winning_days_pct": float((daily_ret > 0).mean() * 100.0),
        "n_days": int(n),
        "n_signal_intervals": int(len(intervals)),
        "active_signal_pct": float(intervals["active"].mean() * 100.0),
        "avg_gross_exposure": float(intervals["gross_exposure"].mean()),
        "max_gross_exposure": float(intervals["gross_exposure"].max()),
        "avg_risk_leverage": float(intervals["risk_leverage"].mean()),
        "avg_turnover_per_interval": float(intervals["turnover"].mean()),
        "total_turnover": turnover,
        "return_per_turnover_bps": float(cum / turnover * 1e4) if turnover > 0 else float("nan"),
        "n_trade_orders": int(len(trades)),
        "avg_abs_net_exposure": float(weights["net_exposure"].abs().mean()),
        "avg_abs_beta_exposure": float(weights["beta_exposure"].abs().mean()),
    }

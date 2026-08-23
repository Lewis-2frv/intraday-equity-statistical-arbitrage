from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import StrategyConfig
from .data import MarketData


@dataclass
class FeatureSet:
    stock_open: pd.DataFrame
    stock_close: pd.DataFrame
    benchmark_open: pd.Series
    benchmark_close: pd.Series
    beta: pd.DataFrame
    residual_fast: pd.DataFrame
    residual_confirm: pd.DataFrame
    opening_residual: pd.DataFrame
    benchmark_fast: pd.Series
    shock_thresholds: dict[float, pd.Series]
    agreement_count: pd.Series
    session: pd.Series
    session_position: pd.Series
    signal_times: pd.DatetimeIndex


def _within_session_log_return(obj, lag: int, session: pd.Series):
    out = np.log(obj / obj.shift(lag))
    valid = session.eq(session.shift(lag))
    if isinstance(out, pd.DataFrame):
        return out.where(valid, axis=0)
    return out.where(valid)


def build_features(market: MarketData, cfg: StrategyConfig) -> FeatureSet:
    idx = market.index
    local = idx.tz_convert(cfg.timezone)
    session = pd.Series(local.date, index=idx, name="session")
    session_position = session.groupby(session).cumcount()

    stock_open = market.field(cfg.stocks, "open")
    stock_close = market.field(cfg.stocks, "close")
    bench_open = market.series(cfg.benchmark, "open")
    bench_close = market.series(cfg.benchmark, "close")

    # Intraday beta uses regular-session minute returns only; overnight gaps are
    # explicitly removed. Everything through completed minute t is observable at t.
    stock_r1 = np.log(stock_close / stock_close.shift(1))
    bench_r1 = np.log(bench_close / bench_close.shift(1))
    boundary = session.ne(session.shift(1))
    stock_r1.loc[boundary.values, :] = np.nan
    bench_r1.loc[boundary.values] = np.nan

    bench_var = bench_r1.rolling(cfg.beta_window_bars, min_periods=cfg.beta_min_bars).var()
    beta = pd.DataFrame(index=idx, columns=cfg.stocks, dtype=float)
    for symbol in cfg.stocks:
        beta[symbol] = (
            stock_r1[symbol]
            .rolling(cfg.beta_window_bars, min_periods=cfg.beta_min_bars)
            .cov(bench_r1)
            / (bench_var + 1e-12)
        )

    bench_fast = _within_session_log_return(bench_close, cfg.residual_fast_bars, session)
    bench_confirm = _within_session_log_return(bench_close, cfg.residual_confirm_bars, session)
    stock_fast = _within_session_log_return(stock_close, cfg.residual_fast_bars, session)
    stock_confirm = _within_session_log_return(stock_close, cfg.residual_confirm_bars, session)
    residual_fast = stock_fast - beta.mul(bench_fast, axis=0)
    residual_confirm = stock_confirm - beta.mul(bench_confirm, axis=0)

    # Opening sleeve: beta-adjusted return from 09:30 open to the current
    # completed minute. groupby-transform prevents crossing session boundaries.
    stock_session_open = stock_open.groupby(session).transform("first")
    bench_session_open = bench_open.groupby(session).transform("first")
    stock_from_open = np.log(stock_close / stock_session_open)
    bench_from_open = np.log(bench_close / bench_session_open)
    opening_residual = stock_from_open - beta.mul(bench_from_open, axis=0)

    # Shock thresholds are shifted one minute: today's shock cannot set its own gate.
    shock_thresholds: dict[float, pd.Series] = {}
    for q in cfg.shock_quantiles:
        shock_thresholds[float(q)] = (
            bench_fast.abs()
            .rolling(cfg.shock_lookback_bars, min_periods=cfg.shock_min_bars)
            .quantile(q)
            .shift(1)
        )

    agreement_count = np.sign(residual_fast).eq(np.sign(residual_confirm)).sum(axis=1)
    signal_times = idx[session_position.isin(cfg.decision_positions).values]

    return FeatureSet(
        stock_open=stock_open,
        stock_close=stock_close,
        benchmark_open=bench_open,
        benchmark_close=bench_close,
        beta=beta,
        residual_fast=residual_fast,
        residual_confirm=residual_confirm,
        opening_residual=opening_residual,
        benchmark_fast=bench_fast,
        shock_thresholds=shock_thresholds,
        agreement_count=agreement_count,
        session=session,
        session_position=session_position,
        signal_times=signal_times,
    )

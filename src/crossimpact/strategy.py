from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import StrategyConfig
from .features import FeatureSet


@dataclass(frozen=True)
class CoreDecision:
    active: bool
    target_weights: np.ndarray
    shock_abs: float
    q60: float
    q70: float
    shock_tier: str
    agreement_count: int
    selected: tuple[int, ...]


@dataclass(frozen=True)
class OpeningDecision:
    active: bool
    target_weights: np.ndarray
    selected: tuple[int, ...]


def _selected_neutralize(raw: np.ndarray, beta: np.ndarray, selected: np.ndarray) -> np.ndarray:
    """Dollar- and benchmark-beta-neutralise only the selected names.

    Project the selected sparse alpha vector onto the exact dollar- and
    benchmark-beta-neutral subspace while leaving unselected names at zero.

    This is a minimum-distance aggregate exposure projection. It does *not*
    impose per-name sign constraints: a selected name can change sign if that
    is required by the two neutrality constraints. That behavior is deliberate
    and is documented explicitly rather than described as a hard long/short
    sign constraint.
    """
    out = np.zeros_like(raw, dtype=float)
    sel = np.asarray(selected, dtype=int)
    if len(sel) < 3:
        return out
    v = np.asarray(raw, dtype=float)[sel]
    b = np.asarray(beta, dtype=float)[sel]
    if not np.isfinite(v).all() or not np.isfinite(b).all():
        return out
    a = np.vstack([np.ones(len(sel)), b])
    gram = a @ a.T + 1e-8 * np.eye(2)
    z = v - a.T @ np.linalg.solve(gram, a @ v)
    out[sel] = z
    gross = np.abs(out).sum()
    return out / gross if gross > 1e-12 else np.zeros_like(out)


def equal_sparse_target(score: np.ndarray, beta: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    score = np.asarray(score, dtype=float)
    beta = np.asarray(beta, dtype=float)
    if not np.isfinite(score).all() or not np.isfinite(beta).all():
        return np.zeros_like(score), np.array([], dtype=int)
    k = min(int(k), len(score) // 2)
    order = np.argsort(score)
    selected = np.r_[order[:k], order[-k:]]
    raw = np.zeros_like(score)
    raw[order[:k]] = -1.0
    raw[order[-k:]] = 1.0
    return _selected_neutralize(raw, beta, selected), selected




def rank_sparse_target(score: np.ndarray, beta: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Linearly rank-weight selected tails, then project to exact neutrality.

    Within each selected tail, the most extreme residual receives the largest
    pre-neutralization magnitude. Gross exposure is normalized back to 1.0
    after the selected-support dollar/beta projection.
    """
    score = np.asarray(score, dtype=float)
    beta = np.asarray(beta, dtype=float)
    if not np.isfinite(score).all() or not np.isfinite(beta).all():
        return np.zeros_like(score), np.array([], dtype=int)
    k = min(int(k), len(score) // 2)
    order = np.argsort(score)
    shorts = order[:k]
    longs = order[-k:]
    selected = np.r_[shorts, longs]
    raw = np.zeros_like(score)
    # argsort runs weakest to strongest. More extreme tails receive more weight.
    raw[shorts] = -np.arange(k, 0, -1, dtype=float)
    raw[longs] = np.arange(1, k + 1, dtype=float)
    return _selected_neutralize(raw, beta, selected), selected

def opening_decision(t: pd.Timestamp, features: FeatureSet, cfg: StrategyConfig) -> OpeningDecision:
    score = features.opening_residual.loc[t].to_numpy(dtype=float)
    beta = features.beta.loc[t].to_numpy(dtype=float)
    if cfg.opening_weighting == "rank":
        target, selected = rank_sparse_target(score, beta, cfg.opening_top_bottom_k)
    elif cfg.opening_weighting == "equal":
        target, selected = equal_sparse_target(score, beta, cfg.opening_top_bottom_k)
    else:
        raise ValueError(f"Unsupported opening_weighting={cfg.opening_weighting!r}")
    active = bool(len(selected) == 2 * cfg.opening_top_bottom_k and np.abs(target).sum() > 0)
    return OpeningDecision(active, target * cfg.target_gross if active else target, tuple(map(int, selected)))


def core_decision(t: pd.Timestamp, features: FeatureSet, cfg: StrategyConfig) -> CoreDecision:
    residual = features.residual_fast.loc[t].to_numpy(dtype=float)
    confirm = features.residual_confirm.loc[t].to_numpy(dtype=float)
    beta = features.beta.loc[t].to_numpy(dtype=float)
    shock = float(abs(features.benchmark_fast.loc[t]))
    q60 = float(features.shock_thresholds[0.60].loc[t])
    q70 = float(features.shock_thresholds[0.70].loc[t])
    count = int(features.agreement_count.loc[t])
    target, selected = equal_sparse_target(residual, beta, cfg.core_top_bottom_k)

    finite = np.isfinite(np.r_[residual, confirm, beta, shock, q60, q70]).all()
    shock_ok = finite and shock > q60
    agreement_ok = count == cfg.agreement_count
    selected_ok = len(selected) == 2 * cfg.core_top_bottom_k
    if selected_ok and cfg.selected_names_must_persist:
        persistent = np.sign(residual) == np.sign(confirm)
        selected_ok = bool(persistent[selected].all())
    active = bool(finite and shock_ok and agreement_ok and selected_ok and np.abs(target).sum() > 0)
    tier = "q70" if active and shock > q70 else ("q60" if active else "none")
    if active:
        target = target * cfg.target_gross
    else:
        target = np.zeros(len(cfg.stocks), dtype=float)
    return CoreDecision(active, target, shock, q60, q70, tier, count, tuple(map(int, selected)))

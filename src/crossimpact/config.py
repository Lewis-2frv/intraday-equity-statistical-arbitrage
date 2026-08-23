from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class StrategyConfig:
    """Configuration for the CrossImpact v5.2 minute-resolution engine."""

    stocks: list[str] = field(default_factory=lambda: [
        "AAPL", "MSFT", "NVDA", "AMD", "META", "TSLA", "AMZN", "GOOG", "AVGO"
    ])
    benchmark: str = "NAS100"
    diagnostic_benchmark: str = "SPX500"
    timezone: str = "America/New_York"
    bar_minutes: int = 1
    file_suffix: str = "1m"

    # v5 sequential capital-rotation schedule. All times refer to completed
    # one-minute bars by zero-based regular-session position:
    # 29=09:59, 59=10:29, 89=10:59, 149=11:59 ET.
    opening_signal_position: int = 29
    early_core_switch_position: int = 59
    core_signal_positions: tuple[int, ...] = (89, 149)
    final_hold_minutes: int = 60
    execution_delay_minutes: int = 1

    # Point-in-time factor/residual features.
    beta_window_bars: int = 1170       # 3 regular sessions
    beta_min_bars: int = 390           # at least 1 full session
    residual_fast_bars: int = 15
    residual_confirm_bars: int = 30
    shock_lookback_bars: int = 7800    # 20 regular sessions
    shock_min_bars: int = 1950         # at least 5 sessions
    shock_quantiles: tuple[float, ...] = (0.50, 0.60, 0.70)

    # Core CrossImpact sleeve. The top/bottom 3 selected names must themselves
    # be persistent and the universe-wide agreement count must equal 7/9.
    agreement_count: int = 7
    core_top_bottom_k: int = 3
    shock_floor_quantile: float = 0.60
    early_switch_quantile: float = 0.70
    selected_names_must_persist: bool = True

    # Opening price-discovery sleeve: rank-weighted sparse alpha vector on the
    # beta-adjusted return from the session open to 09:59 ET. Linear rank
    # weighting was selected on pooled pre-June development/validation data;
    # more aggressive squared-rank concentration was rejected.
    opening_top_bottom_k: int = 4
    opening_weighting: str = "rank"

    # Base alpha is strictly unlevered. Risk profiles are separate and explicit.
    target_gross: float = 1.0
    max_signal_gross: float = 1.0
    cost_bps_one_way: float = 1.0
    initial_capital: float = 1_000_000.0

    development_start: str = "2026-02-02"
    validation_start: str = "2026-04-22"
    evaluation_start: str = "2026-06-11"
    post_warmup_start: str = "2026-03-02"
    sample_end_exclusive: str = "2026-08-01"


    @property
    def symbols(self) -> list[str]:
        return self.stocks + [self.benchmark, self.diagnostic_benchmark]

    @property
    def decision_positions(self) -> tuple[int, ...]:
        return (self.opening_signal_position, self.early_core_switch_position, *self.core_signal_positions)


def load_config(path: str | Path) -> StrategyConfig:
    raw: dict[str, Any] = yaml.safe_load(Path(path).read_text())
    for key in ("core_signal_positions", "shock_quantiles"):
        if key in raw:
            raw[key] = tuple(raw[key])
    return StrategyConfig(**raw)

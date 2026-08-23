from __future__ import annotations

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
import numpy as np
import pandas as pd

# Publication-oriented palette: restrained, high contrast, light-background friendly.
NAVY = "#17324D"
TEAL = "#2A7F7F"
GREEN = "#2E8B57"
ORANGE = "#D97A3A"
RED = "#B84A4A"
GOLD = "#C69C3C"
BLUE = "#3B6EA8"
SLATE = "#6D7887"
LIGHT = "#EEF2F6"
GRID = "#D9E0E8"
TEXT = "#182230"
BG = "#FBFCFE"


def _style() -> None:
    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.edgecolor": "#BFC7D1",
        "axes.labelcolor": TEXT,
        "axes.titlecolor": TEXT,
        "xtick.color": "#4A5565",
        "ytick.color": "#4A5565",
        "text.color": TEXT,
        "font.size": 10.5,
        "axes.titlesize": 14,
        "axes.labelsize": 10.5,
        "legend.fontsize": 9.5,
        "grid.color": GRID,
        "grid.alpha": 0.6,
        "grid.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def _fmt_usd(x: float, _pos: int | None = None) -> str:
    if abs(x) >= 1_000_000:
        return f"${x / 1_000_000:.1f}m"
    if abs(x) >= 1_000:
        return f"${x / 1_000:.0f}k"
    return f"${x:,.0f}"


def _shade_research_windows(ax: plt.Axes, windows: pd.DataFrame) -> None:
    w = windows.set_index("window")
    phases = [
        ("development", "Development", "#EAF1F8"),
        ("validation", "Validation", "#EDF6F1"),
        ("evaluation", "Later research", "#F8F0E9"),
    ]
    ymin, ymax = ax.get_ylim()
    for key, label, color in phases:
        if key not in w.index:
            continue
        row = w.loc[key]
        start = pd.Timestamp(row["start"])
        end = pd.Timestamp(row["end_exclusive"])
        ax.axvspan(start, end, color=color, alpha=0.55, lw=0, zorder=0)
        mid = start + (end - start) / 2
        ax.text(mid, ymax - (ymax - ymin) * 0.045, label, ha="center", va="top",
                fontsize=8.5, color=SLATE, zorder=4)


def plot_alpha_performance(
    base: pd.DataFrame,
    windows: pd.DataFrame,
    metrics: dict,
    path: Path,
    initial: float,
) -> None:
    """Headline figure: normalized 1x NAV plus drawdown, with research-slice shading."""
    _style()
    d = base.copy()
    d["date"] = pd.to_datetime(d["date"])
    nav = d["equity"] / initial * 100.0
    dd = d["drawdown"] * 100.0

    fig = plt.figure(figsize=(11.3, 6.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[3.25, 1.0], hspace=0.08)
    ax = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharex=ax)

    ax.plot(d["date"], nav, color=NAVY, lw=2.4, zorder=3)
    ax.fill_between(d["date"], 100.0, nav, where=nav >= 100.0, color=TEAL, alpha=0.08, zorder=1)
    ax.axhline(100.0, color=SLATE, lw=1.0, ls="--", alpha=0.7)
    ax.set_ylabel("Net asset value (100 = start)")
    ax.set_title("CrossImpact v5.2 — unlevered 1× alpha performance", loc="left", fontweight="bold", pad=14)
    ax.grid(axis="y")
    _shade_research_windows(ax, windows)

    summary = (
        f"Observed +{metrics['cumulative_net_return_pct']:.2f}%   •   "
        f"Annualized {metrics['annualized_compound_return_pct']:.2f}%   •   "
        f"Sharpe {metrics['annualized_daily_sharpe']:.2f}   •   "
        f"Max DD {metrics['max_drawdown_pct']:.2f}%"
    )
    ax.text(0.0, 1.02, summary, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=10, color=SLATE)
    ax.annotate(
        f"{nav.iloc[-1]:.2f}",
        xy=(d["date"].iloc[-1], nav.iloc[-1]),
        xytext=(8, 0), textcoords="offset points", va="center", ha="left",
        fontsize=9.5, fontweight="bold", color=NAVY,
    )

    ax2.fill_between(d["date"], dd, 0, color=RED, alpha=0.22)
    ax2.plot(d["date"], dd, color=RED, lw=1.25)
    ax2.axhline(0, color=SLATE, lw=0.8)
    ax2.set_ylabel("Drawdown")
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}%"))
    ax2.grid(axis="y")
    ax2.set_xlabel("Date")
    ax2.xaxis.set_major_locator(mdates.MonthLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate(rotation=0)
    _save(fig, path)


def plot_cost(table: pd.DataFrame, path: Path) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    ax.plot(table["cost_bps_one_way"], table["base_annualized_return_pct"], marker="o", ms=5.5,
            color=NAVY, lw=2.0)
    ax.axhline(0, linewidth=0.9, color=SLATE)
    for _, r in table.iterrows():
        ax.annotate(f"{r.base_annualized_return_pct:.1f}%", (r.cost_bps_one_way, r.base_annualized_return_pct),
                    xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5, color=SLATE)
    ax.set_title("Transaction-cost sensitivity — 1× alpha", loc="left", fontweight="bold")
    ax.set_xlabel("One-way effective cost (bps)")
    ax.set_ylabel("Annualized compound return")
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.grid(axis="y")
    _save(fig, path)


def plot_latency(table: pd.DataFrame, path: Path) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    ax.plot(table["execution_delay_minutes"], table["base_annualized_return_pct"], marker="o", ms=5.5,
            color=TEAL, lw=2.0)
    for _, r in table.iterrows():
        ax.annotate(f"{r.base_annualized_return_pct:.1f}%", (r.execution_delay_minutes, r.base_annualized_return_pct),
                    xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5, color=SLATE)
    ax.set_title("Execution-delay sensitivity — 1× alpha at 1 bp", loc="left", fontweight="bold")
    ax.set_xlabel("Signal-to-fill delay (minutes)")
    ax.set_ylabel("Annualized compound return")
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xticks(table["execution_delay_minutes"].tolist())
    ax.grid(axis="y")
    _save(fig, path)


def plot_execution_heatmap(table: pd.DataFrame, path: Path) -> None:
    """Annualized 1x return under joint cost and latency stress."""
    _style()
    p = table.pivot(index="cost_bps_one_way", columns="execution_delay_minutes", values="base_annualized_return_pct")
    p = p.sort_index().sort_index(axis=1)
    vals = p.to_numpy(float)
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    im = ax.imshow(vals, cmap="RdYlGn", aspect="auto", vmin=min(0.0, float(vals.min())), vmax=float(vals.max()))
    ax.set_xticks(np.arange(len(p.columns)), [f"{int(v)} min" for v in p.columns])
    ax.set_yticks(np.arange(len(p.index)), [f"{v:g} bp" for v in p.index])
    ax.set_xlabel("Signal-to-fill delay")
    ax.set_ylabel("One-way effective cost")
    ax.set_title("Joint execution stress — annualized 1× return", loc="left", fontweight="bold")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            v = vals[i, j]
            color = "white" if v > (vals.min() + vals.max()) / 2 + 2 else TEXT
            ax.text(j, i, f"{v:.1f}%", ha="center", va="center", fontweight="bold", color=color, fontsize=10)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Annualized return")
    cbar.ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    _save(fig, path)


def plot_monthly(base_monthly: pd.DataFrame, path: Path) -> None:
    _style()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    vals = base_monthly["return_pct"].to_numpy(float)
    colors = [GREEN if v >= 0 else RED for v in vals]
    bars = ax.bar(base_monthly["month"], vals, color=colors, width=.62)
    ax.axhline(0, linewidth=.9, color=SLATE)
    ax.set_title("Monthly net return — unlevered 1× alpha", loc="left", fontweight="bold")
    ax.set_ylabel("Return")
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=1))
    ax.grid(axis="y")
    ax.bar_label(bars, labels=[f"{v:+.2f}%" for v in vals], padding=4, fontsize=9)
    ax.set_ylim(min(-0.5, vals.min() - .6), vals.max() + .9)
    _save(fig, path)


def plot_bootstrap(samples: pd.DataFrame, path: Path, observed: float | None = None) -> None:
    _style()
    x = samples["annualized_return_pct"].dropna().to_numpy(float)
    q025, q50, q975 = np.quantile(x, [0.025, 0.5, 0.975])
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    ax.hist(x, bins=48, color=BLUE, alpha=.72, edgecolor=BG)
    ax.axvspan(q025, q975, color=TEAL, alpha=.10, label="95% sampling interval")
    ax.axvline(q50, color=NAVY, lw=1.8, label=f"Bootstrap median {q50:.1f}%")
    if observed is not None:
        ax.axvline(observed, color=ORANGE, lw=1.8, ls="--", label=f"Observed annualized {observed:.1f}%")
    ax.set_title("Sampling uncertainty — 5-session circular block bootstrap", loc="left", fontweight="bold")
    ax.set_xlabel("Annualized compound return")
    ax.set_ylabel("Resamples")
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.grid(axis="y")
    ax.legend(frameon=False)
    _save(fig, path)


def plot_version(table: pd.DataFrame, path: Path) -> None:
    _style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.4))
    labels = table["version"].str.replace(" 1x", "", regex=False).tolist()
    x = np.arange(len(table))
    palette = [SLATE, BLUE, TEAL, NAVY, ORANGE]
    colors = [palette[i % len(palette)] for i in range(len(table))]
    b1 = ax1.bar(x, table["annualized_return_pct"], color=colors)
    ax1.set_xticks(x, labels)
    ax1.set_title("Annualized 1× return", loc="left", fontweight="bold")
    ax1.set_ylabel("Return")
    ax1.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax1.grid(axis="y")
    ax1.bar_label(b1, labels=[f"{v:.1f}%" for v in table["annualized_return_pct"]], padding=4, fontsize=9)

    b2 = ax2.bar(x, table["sharpe"], color=colors)
    ax2.set_xticks(x, labels)
    ax2.set_title("Annualized daily Sharpe", loc="left", fontweight="bold")
    ax2.set_ylabel("Sharpe")
    ax2.grid(axis="y")
    ax2.bar_label(b2, labels=[f"{v:.2f}" for v in table["sharpe"]], padding=4, fontsize=9)
    fig.suptitle("Underlying alpha progression — no leverage", x=.02, ha="left", fontsize=14, fontweight="bold")
    _save(fig, path)


def plot_pnl_attribution(attribution: pd.DataFrame, path: Path) -> None:
    """Waterfall from gross sleeve P&L to net P&L."""
    _style()
    lookup = attribution.set_index("component")["pnl_usd"].to_dict()
    opening = float(lookup.get("Opening sleeve gross P&L", 0.0))
    core = float(lookup.get("Core sleeve gross P&L", 0.0))
    costs = float(lookup.get("Transaction costs", 0.0))  # negative
    net = float(lookup.get("Net P&L", opening + core + costs))

    labels = ["Opening sleeve", "Core sleeve", "Transaction costs", "Net P&L"]
    values = [opening, core, costs, net]
    starts = [0, opening, opening + core, 0]
    colors = [TEAL, BLUE, RED, NAVY]

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    for i, (lab, val, start, color) in enumerate(zip(labels, values, starts, colors)):
        if i < 3:
            ax.bar(i, val, bottom=start, color=color, width=.62)
            end = start + val
            if i < 2:
                ax.plot([i + .31, i + .69], [end, end], color=SLATE, lw=.8, ls=":")
        else:
            ax.bar(i, val, color=color, width=.62)
        ypos = (start + val) if i < 3 else val
        offset = 3500 if val >= 0 else -3500
        ax.text(i, ypos + offset, _fmt_usd(val), ha="center", va="bottom" if val >= 0 else "top",
                fontsize=9.5, fontweight="bold", color=TEXT)
    ax.axhline(0, color=SLATE, lw=.9)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylabel("P&L (USD)")
    ax.yaxis.set_major_formatter(FuncFormatter(_fmt_usd))
    ax.set_title("P&L attribution — where the 1× result came from", loc="left", fontweight="bold")
    ax.grid(axis="y")
    _save(fig, path)


def plot_exposure_profile(weights: pd.DataFrame, path: Path) -> None:
    """Show where the strategy actually deploys capital during the morning."""
    _style()
    w = weights.copy()
    order = ["opening_0959", "early_core_1029", "core_1059", "core_1159", "daily_liquidation"]
    labels = {
        "opening_0959": "10:00",
        "early_core_1029": "10:30",
        "core_1059": "11:00",
        "core_1159": "12:00",
        "daily_liquidation": "13:00",
    }
    g = w.groupby("event").agg(
        avg_gross=("gross_exposure", "mean"),
        active_rate=("active", "mean"),
    ).reindex(order).dropna()
    x = np.arange(len(g))
    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    bars = ax.bar(x, g["avg_gross"] * 100, color=BLUE, alpha=.8, width=.58, label="Average gross exposure")
    ax.set_ylabel("Average gross exposure")
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xticks(x, [labels[k] for k in g.index])
    ax.set_xlabel("Execution time (ET)")
    ax.grid(axis="y")
    ax2 = ax.twinx()
    ax2.plot(x, g["active_rate"] * 100, color=ORANGE, marker="o", lw=1.8, label="Active rate")
    ax2.set_ylabel("Active rate")
    ax2.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_title("Intraday capital deployment — selective rather than continuously invested", loc="left", fontweight="bold")
    lines, labs = ax.get_legend_handles_labels(); lines2, labs2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labs + labs2, frameon=False, loc="upper right")
    ax.bar_label(bars, labels=[f"{v:.0f}%" for v in g["avg_gross"] * 100], padding=3, fontsize=8.5)
    _save(fig, path)


def plot_results_dashboard(
    base: pd.DataFrame,
    monthly: pd.DataFrame,
    joint: pd.DataFrame,
    attribution: pd.DataFrame,
    windows: pd.DataFrame,
    metrics: dict,
    path: Path,
    initial: float,
) -> None:
    """Four-panel hero figure for GitHub/readme and the standalone report."""
    _style()
    fig = plt.figure(figsize=(13.2, 8.7))
    gs = fig.add_gridspec(2, 2, hspace=.34, wspace=.24)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    d = base.copy(); d["date"] = pd.to_datetime(d["date"])
    nav = d["equity"] / initial * 100
    ax1.plot(d["date"], nav, color=NAVY, lw=2.1)
    ax1.axhline(100, color=SLATE, lw=.8, ls="--")
    ax1.set_title("1× net asset value", loc="left", fontweight="bold")
    ax1.set_ylabel("NAV (100 = start)")
    ax1.grid(axis="y")
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    vals = monthly["return_pct"].to_numpy(float)
    bars = ax2.bar(monthly["month"].str[-2:].map({"03":"Mar","04":"Apr","05":"May","06":"Jun","07":"Jul"}), vals,
                   color=[GREEN if v >= 0 else RED for v in vals], width=.62)
    ax2.axhline(0, color=SLATE, lw=.8)
    ax2.set_title("Monthly 1× return", loc="left", fontweight="bold")
    ax2.set_ylabel("Return")
    ax2.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=1))
    ax2.grid(axis="y")
    ax2.bar_label(bars, labels=[f"{v:+.1f}%" for v in vals], padding=3, fontsize=8.5)

    p = joint.pivot(index="cost_bps_one_way", columns="execution_delay_minutes", values="base_annualized_return_pct").sort_index().sort_index(axis=1)
    heat = p.to_numpy(float)
    im = ax3.imshow(heat, cmap="RdYlGn", aspect="auto", vmin=min(0.0, float(heat.min())), vmax=float(heat.max()))
    ax3.set_xticks(np.arange(len(p.columns)), [f"{int(v)}m" for v in p.columns])
    ax3.set_yticks(np.arange(len(p.index)), [f"{v:g}bp" for v in p.index])
    ax3.set_xlabel("Execution delay")
    ax3.set_ylabel("One-way cost")
    ax3.set_title("Joint execution stress — annualized 1×", loc="left", fontweight="bold")
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            ax3.text(j, i, f"{heat[i,j]:.1f}%", ha="center", va="center", fontsize=9, fontweight="bold")

    lookup = attribution.set_index("component")["pnl_usd"].to_dict()
    cats = ["Opening\ngross", "Core\ngross", "Costs", "Net"]
    pvals = [lookup.get("Opening sleeve gross P&L", 0), lookup.get("Core sleeve gross P&L", 0), lookup.get("Transaction costs", 0), lookup.get("Net P&L", 0)]
    b = ax4.bar(cats, np.array(pvals)/1000.0, color=[TEAL, BLUE, RED, NAVY], width=.62)
    ax4.axhline(0, color=SLATE, lw=.8)
    ax4.set_title("P&L attribution", loc="left", fontweight="bold")
    ax4.set_ylabel("USD thousands")
    ax4.grid(axis="y")
    ax4.bar_label(b, labels=[f"{v/1000:+.1f}k" for v in pvals], padding=3, fontsize=8.5)

    fig.suptitle("CrossImpact v5.2 — research summary", x=.055, ha="left", fontsize=18, fontweight="bold", y=.985)
    fig.text(.055, .945,
             f"Unlevered 1× • {metrics['annualized_compound_return_pct']:.2f}% annualized • Sharpe {metrics['annualized_daily_sharpe']:.2f} • "
             f"Max DD {metrics['max_drawdown_pct']:.2f}% • Net P&L {_fmt_usd(metrics['net_pnl_usd'])}",
             fontsize=10.5, color=SLATE)
    _save(fig, path)

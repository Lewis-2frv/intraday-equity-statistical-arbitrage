#!/usr/bin/env python3
"""Build the standalone CrossImpact v5.2 unlevered research report."""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIG = RESULTS / "figures"


def datauri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def table(df: pd.DataFrame) -> str:
    return df.to_html(index=False, border=0, classes="result-table", justify="left", escape=True)


def main() -> None:
    base = json.loads((RESULTS / "base_1x_metrics.json").read_text())
    boot = json.loads((RESULTS / "bootstrap_summary.json").read_text())
    metadata = json.loads((RESULTS / "run_metadata.json").read_text())
    windows = pd.read_csv(RESULTS / "window_metrics.csv")
    costs = pd.read_csv(RESULTS / "cost_sensitivity.csv")
    latency = pd.read_csv(RESULTS / "latency_sensitivity.csv")
    joint = pd.read_csv(RESULTS / "joint_execution_stress.csv")
    versions = pd.read_csv(RESULTS / "version_comparison.csv")
    attribution = pd.read_csv(RESULTS / "pnl_attribution.csv")

    wd = windows[["window", "start", "end_exclusive", "cumulative_net_return_pct", "annualized_compound_return_pct", "annualized_daily_sharpe", "max_drawdown_pct"]].copy()
    wd.columns = ["Window", "Start", "End (exclusive)", "Observed return %", "Annualized %", "Sharpe", "Max DD %"]
    for c in ["Observed return %", "Annualized %", "Sharpe", "Max DD %"]:
        wd[c] = wd[c].map(lambda x: f"{x:.2f}")

    cd = costs.copy()
    cd.columns = ["One-way cost (bp)", "Annualized %", "Sharpe", "Max DD %"]
    for c in ["Annualized %", "Sharpe", "Max DD %"]:
        cd[c] = cd[c].map(lambda x: f"{x:.2f}")

    ld = latency.copy()
    ld.columns = ["Delay (min)", "Annualized %", "Sharpe", "Max DD %"]
    for c in ["Annualized %", "Sharpe", "Max DD %"]:
        ld[c] = ld[c].map(lambda x: f"{x:.2f}")

    jd = joint.copy()
    jd.columns = ["Cost (bp)", "Delay (min)", "Annualized %", "Sharpe", "Max DD %"]
    for c in ["Annualized %", "Sharpe", "Max DD %"]:
        jd[c] = jd[c].map(lambda x: f"{x:.2f}")

    vd = versions[["version", "annualized_return_pct", "sharpe", "max_drawdown_pct", "note"]].copy()
    vd.columns = ["Version", "Annualized %", "Sharpe", "Max DD %", "Research change"]
    for c in ["Annualized %", "Sharpe", "Max DD %"]:
        vd[c] = vd[c].map(lambda x: f"{x:.2f}")

    lookup = attribution.set_index("component")["pnl_usd"].to_dict()
    opening = float(lookup["Opening sleeve gross P&L"])
    core = float(lookup["Core sleeve gross P&L"])
    costs_usd = -float(lookup["Transaction costs"])
    gross = opening + core
    cost_share = 100 * costs_usd / gross if gross else 0.0
    opening_share = 100 * opening / gross if gross else 0.0

    stress = joint[(joint.cost_bps_one_way == 2.0) & (joint.execution_delay_minutes == 5)].iloc[0]

    cards = [
        ("Observed 1× return", f"+{base['cumulative_net_return_pct']:.2f}%"),
        ("Annualized 1×", f"{base['annualized_compound_return_pct']:.2f}%"),
        ("Daily Sharpe", f"{base['annualized_daily_sharpe']:.2f}"),
        ("Max drawdown", f"{base['max_drawdown_pct']:.2f}%"),
        ("Net P&L on $1m", f"${base['net_pnl_usd']:,.0f}"),
        ("Observed sessions", f"{int(base['n_days'])}"),
    ]
    card_html = "".join(f'<div class="card"><span>{html.escape(k)}</span><strong>{html.escape(v)}</strong></div>' for k, v in cards)

    report = f'''<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CrossImpact v5.2 Research Report</title>
<style>
:root{{--ink:#182230;--muted:#667085;--line:#d7dee8;--bg:#f7f9fc;--navy:#17324d;--teal:#2a7f7f;--warn:#fff7e8;--good:#eef8f2}}
*{{box-sizing:border-box}} body{{font:15px/1.55 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--bg);margin:0}}
main{{max-width:1080px;margin:0 auto;padding:42px 30px 70px}} h1{{font-size:34px;margin:0 0 4px}} h2{{font-size:22px;margin:42px 0 13px;border-bottom:1px solid var(--line);padding-bottom:7px}} h3{{font-size:17px;margin:24px 0 9px}} .subtitle{{color:var(--muted);font-size:17px;margin-bottom:20px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:20px 0 25px}} .card{{background:#fff;border:1px solid var(--line);border-radius:11px;padding:14px 16px}} .card span{{display:block;color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}} .card strong{{font-size:22px;color:var(--navy)}}
.callout{{border-left:4px solid var(--teal);background:#eef7f7;padding:13px 16px;margin:17px 0;border-radius:4px}} .warning{{border-left-color:#c38a2c;background:var(--warn)}} .good{{border-left-color:#2e8b57;background:var(--good)}}
figure{{margin:22px 0}} img{{width:100%;display:block;border:1px solid var(--line);border-radius:10px;background:#fff}} figcaption{{font-size:13px;color:var(--muted);margin-top:7px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:18px}} .three{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px}} .kpi strong{{font-size:20px;display:block}}
.result-table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:13.5px}} .result-table th,.result-table td{{padding:8px 9px;border-bottom:1px solid var(--line);text-align:left}} .result-table th{{background:#eef2f6}}
code{{background:#edf1f5;padding:2px 5px;border-radius:4px}} li{{margin:.35em 0}}
@media(max-width:780px){{.grid,.two,.three{{grid-template-columns:1fr}}}}
footer{{margin-top:48px;padding-top:15px;border-top:1px solid var(--line);color:var(--muted);font-size:12.5px}}
</style></head><body><main>
<h1>CrossImpact v5.2</h1>
<div class="subtitle">Intraday equity price-discovery &amp; market-neutral statistical-arbitrage research</div>
<div class="callout warning"><strong>Research status:</strong> development candidate, not a live or analyst-blind out-of-sample track record. All February–July 2026 slices have now been inspected. The annualized figure is a geometric extrapolation from 106 observed post-warmup sessions.</div>
<div class="grid">{card_html}</div>

<figure><img src="{datauri(FIG/'results_dashboard.png')}" alt="CrossImpact v5.2 research summary"><figcaption>Publication summary: 1× NAV, monthly returns, joint execution stress and reconciled P&amp;L attribution. All performance shown in this report is unlevered.</figcaption></figure>

<h2>1. What changed in v5.2</h2>
<p>v5.2 keeps the v5.1 signal schedule, filters, core CrossImpact logic and 1× gross cap frozen. The only promoted alpha change is <strong>linear rank-weighting inside the 09:59 opening sleeve</strong>: more extreme cross-sectional residuals receive more pre-neutralization weight, after which the sparse vector is projected onto exact dollar- and Nasdaq-beta neutrality.</p>
<p>This choice was made from the pooled pre-June research period. Equal weighting produced about 17.64% annualized / 4.42 Sharpe in that pooled slice; linear rank weighting improved it to roughly <strong>19.33% / 4.48</strong>. More aggressive squared-rank concentration was worse pre-June and was rejected. The later June–July slice was then checked rather than used to choose the rule.</p>
<div class="callout"><strong>Why the drawdown is still small:</strong> a 5% drawdown allowance is a ceiling, not a target. We tried to spend more risk through concentration and additional non-overlapping sleeves, but the candidates that materially increased drawdown failed chronological robustness or exposed concentration/portfolio-construction problems. The accepted strategy therefore remains around 1% observed max drawdown rather than forcing risk into weaker trades.</div>

<h2>2. Headline unlevered result</h2>
<figure><img src="{datauri(FIG/'alpha_performance.png')}" alt="Unlevered CrossImpact performance and drawdown"><figcaption>1× target-gross NAV and drawdown, with chronological research slices shaded. Mark-to-market gross can drift slightly between rebalances; there is no explicit leverage multiplier.</figcaption></figure>
<div class="three">
<div class="kpi"><strong>{base['annualized_compound_return_pct']:.2f}%</strong>geometric annualized 1× return</div>
<div class="kpi"><strong>{base['annualized_daily_sharpe']:.2f}</strong>annualized daily Sharpe</div>
<div class="kpi"><strong>{base['max_drawdown_pct']:.2f}%</strong>observed maximum drawdown</div>
</div>
<p>Across 106 post-warmup sessions from 2 March through 31 July 2026, the 1× book compounded by <strong>{base['cumulative_net_return_pct']:.2f}%</strong>, finishing at <strong>${base['ending_equity_usd']:,.0f}</strong> from a $1m starting book. Average scheduled gross exposure was {base['avg_gross_exposure']:.2f}×, because the strategy is frequently flat or partially inactive.</p>
<h3>Chronological diagnostics</h3>{table(wd)}
<div class="callout warning"><strong>Interpretation:</strong> positive results across the earlier slices are useful evidence, but none of these partitions is now pristine OOS because the project evolved while the full February–July sample was available. v5.2 must be described as a development result.</div>

<h2>3. Where the P&amp;L came from</h2>
<figure><img src="{datauri(FIG/'pnl_attribution.png')}" alt="P&L attribution"><figcaption>Reconciled gross sleeve P&amp;L and modeled trading costs.</figcaption></figure>
<div class="three"><div class="kpi"><strong>${opening:,.0f}</strong>opening-sleeve gross P&amp;L</div><div class="kpi"><strong>${core:,.0f}</strong>core-sleeve gross P&amp;L</div><div class="kpi"><strong>${costs_usd:,.0f}</strong>modeled transaction costs</div></div>
<p>The opening sleeve contributes {opening_share:.1f}% of gross trading P&amp;L. Costs consume {cost_share:.1f}% of gross trading P&amp;L, leaving <strong>${base['net_pnl_usd']:,.0f}</strong> net. This is why the project treats turnover and execution assumptions as part of the alpha research rather than as an afterthought.</p>

<h2>4. Execution robustness</h2>
<figure><img src="{datauri(FIG/'execution_robustness_heatmap.png')}" alt="Joint transaction cost and execution delay stress"><figcaption>Annualized 1× return when both effective cost and signal-to-fill delay are worsened.</figcaption></figure>
<div class="two"><figure><img src="{datauri(FIG/'cost_sensitivity.png')}" alt="Cost sensitivity"><figcaption>One-way effective-cost stress.</figcaption></figure><figure><img src="{datauri(FIG/'latency_sensitivity.png')}" alt="Latency sensitivity"><figcaption>Signal-to-fill delay at the 1 bp cost assumption.</figcaption></figure></div>
<h3>Cost sensitivity</h3>{table(cd)}
<h3>Latency sensitivity</h3>{table(ld)}
<h3>Joint stress</h3>{table(jd)}
<div class="callout good"><strong>Key stress case:</strong> at 2 bp one-way effective cost plus a 5-minute execution delay, the strategy still annualizes to <strong>{stress.base_annualized_return_pct:.2f}%</strong> with Sharpe <strong>{stress.base_sharpe:.2f}</strong> and {stress.base_max_drawdown_pct:.2f}% max drawdown. This is not evidence of live profitability, but it reduces dependence on the headline one-minute fill assumption.</div>

<h2>5. Capital deployment and monthly path</h2>
<div class="two"><figure><img src="{datauri(FIG/'monthly_returns.png')}" alt="Monthly 1x returns"><figcaption>Observed post-warmup monthly returns; five months is too short to infer a stable monthly hit rate.</figcaption></figure><figure><img src="{datauri(FIG/'exposure_profile.png')}" alt="Intraday gross exposure profile"><figcaption>Capital is concentrated around defined morning research windows rather than continuously deployed.</figcaption></figure></div>

<h2>6. What was rejected while trying to spend more risk</h2>
<p>The project explicitly tested more aggressive ways to use the user's larger drawdown budget. They were not promoted merely because they raised a full-sample return:</p>
<ul>
<li><strong>Squared-rank opening concentration:</strong> worsened pooled pre-June return/Sharpe and increased fragility.</li>
<li><strong>Narrower top-1/top-2 style concentration:</strong> more regime-dependent than the broader opening book.</li>
<li><strong>Earlier 09:44/09:49/09:54 opening entries:</strong> failed the validation slice.</li>
<li><strong>Late-day residual continuation/reversal:</strong> failed the earlier chronological windows.</li>
<li><strong>Overnight residual-gap continuation:</strong> briefly generated spectacular full-sample numbers, but leave-one-out analysis showed severe AMD dependence; volatility normalization destroyed the effect, and exact dollar/beta neutralization could change intended individual signs in a four-name book. It was rejected rather than used as a headline.</li>
<li><strong>Strict sign-preserving neutrality:</strong> improved interpretability but reduced pre-June performance enough that it was not presented as an alpha improvement. The production portfolio is therefore documented accurately as a minimum-distance projection of a signed sparse alpha vector onto aggregate dollar/beta neutrality, not as hard per-name sign preservation.</li>
</ul>

<h2>7. Research progression and uncertainty</h2>
<figure><img src="{datauri(FIG/'version_progression.png')}" alt="Version progression"><figcaption>Underlying 1× research progression. v5.2 improves the opening sleeve's cross-sectional allocation; no leverage result is included.</figcaption></figure>
{table(vd)}
<figure><img src="{datauri(FIG/'bootstrap_uncertainty.png')}" alt="Bootstrap sampling uncertainty"><figcaption>Circular five-session block bootstrap; this quantifies sampling variability only.</figcaption></figure>
<p>The sampling-only bootstrap median annualized return is {boot['annualized_return_pct_median']:.2f}%, with a 95% interval of roughly {boot['annualized_return_pct_2_5']:.2f}% to {boot['annualized_return_pct_97_5']:.2f}%. That interval does <strong>not</strong> correct for researcher degrees of freedom, strategy selection or data-vendor effects.</p>

<h2>8. Final discussion</h2>
<p><strong>The project should now be judged on research quality as much as the return statistic.</strong> CrossImpact combines point-in-time/session-safe features, a falsifiable price-discovery hypothesis, sparse neutral portfolio construction, share-level simulated orders, explicit costs and delayed fills, chronological diagnostics, a retained failure log, statistical uncertainty and deterministic reproduction.</p>
<ul>
<li><strong>Encouraging:</strong> 23.45% annualized 1× development result, 4.59 Sharpe, positive earlier chronological slices, positive joint execution stress, and improved return without explicit leverage.</li>
<li><strong>Still unproven:</strong> multi-year persistence, broader-universe stability, true NBBO execution, realistic market impact/capacity, and performance on a genuinely analyst-blind future period.</li>
<li><strong>Correct next step:</strong> freeze v5.2 and test it on new data and a broader universe rather than trying to manufacture a 5% drawdown on the same sample.</li>
</ul>
<div class="callout"><strong>Publication framing:</strong> “23.45% annualized unlevered development result with Sharpe 4.59 and 1.01% max drawdown over 106 post-warmup sessions; remained positive under simultaneous transaction-cost and execution-latency stress.” Always pair that with the development-sample caveat.</div>

<footer>Experiment <strong>{html.escape(metadata['experiment_id'])}</strong> · config SHA-256 {html.escape(metadata['config_sha256'][:16])}… · code-tree SHA-256 {html.escape(metadata['code_tree_sha256'][:16])}… · all public performance in this report is 1× / unlevered.</footer>
</main></body></html>'''

    (RESULTS / "report.html").write_text(report)
    print(f"Wrote {RESULTS / 'report.html'}")


if __name__ == "__main__":
    main()

# GitHub Publishing Checklist

The repository is already structured to publish. Use this checklist when pushing the final release.

## Before the first commit

- [ ] Extract the archive so `README.md`, `pyproject.toml`, `src/`, `tests/`, `results/` and `docs/` are at the repository root.
- [ ] Confirm `data/raw/` contains only `.gitkeep`; do **not** commit third-party raw market CSVs.
- [ ] Run `python -m compileall -q src scripts`.
- [ ] Run `pytest -q` and confirm all 16 tests pass.
- [ ] Run `python scripts/validate_results.py`.
- [ ] Open `results/report.html` and inspect the figures visually.
- [ ] Confirm `results/run_metadata.json` labels the evidence as development research.

## Suggested GitHub metadata

**Repository name:** `crossimpact-equity-stat-arb`

**Description:** `Point-in-time intraday equity statistical-arbitrage research engine with market-neutral portfolio construction, execution-aware backtesting and robustness testing.`

**Topics:**

`quantitative-finance`, `statistical-arbitrage`, `equities`, `market-microstructure`, `algorithmic-trading`, `backtesting`, `python`, `quant-research`

## Initial commit

```bash
git init
git add .
git commit -m "Release CrossImpact v5.2 research platform"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

If the repository already exists, omit `git init` and add/use the existing remote instead.

## Recommended release tag

After GitHub CI passes on `main`:

```bash
git tag -a v5.2.0 -m "CrossImpact v5.2 publication release"
git push origin v5.2.0
```

## What a reviewer should see first

1. `README.md`
2. `docs/QUANT_RESEARCH_MEMO.md`
3. `results/figures/alpha_performance.png`
4. `results/figures/execution_robustness_heatmap.png`
5. `docs/MODEL_SELECTION_LOG.md`
6. `docs/DESIGN_DECISIONS.md`
7. `src/crossimpact/strategy.py` and `src/crossimpact/backtest.py`
8. `docs/TESTING_AND_VALIDATION.md`

## Public-claim guardrails

When describing the project publicly:

- call the 23.45% figure **annualized development-backtest return**, not live return;
- state that the sample contains 106 post-warmup sessions;
- keep the 1x target-gross framing explicit;
- mention the 1 bp cost assumption and quote-data limitation;
- do not call June-July a pristine holdout;
- do not imply the bootstrap range predicts future performance.

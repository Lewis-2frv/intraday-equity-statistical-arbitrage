# Testing and Validation

CrossImpact treats backtest correctness as part of the research result. The project therefore separates **unit tests**, **result-integrity checks**, **chronological research validation**, and **robustness/stress tests**.

## Automated test status

Current publication release:

- **16 unit tests passing**;
- package compiles successfully;
- committed result-integrity checks pass;
- CI runs on Python 3.11 and 3.12 for every push and pull request.

Run locally:

```bash
pip install -e ".[dev]"
python -m compileall -q src scripts
pytest -q
python scripts/validate_results.py
```

## What the unit tests protect

### Data ingestion — `tests/test_data.py`

Verifies that input bars are:

- parsed into timezone-aware timestamps;
- deduplicated;
- filtered to regular US trading hours.

This prevents duplicated bars or out-of-session observations from silently changing feature histories.

### Feature timing — `tests/test_features.py`

Verifies that:

- multi-bar features do not cross session boundaries;
- from-open residuals reset at the next session open, so overnight gaps cannot leak into the opening feature;
- rolling shock quantiles use strictly prior data;
- configured signal positions map to completed minute bars.

These tests target the most common sources of intraday lookahead bias.

### Portfolio neutrality — `tests/test_neutrality.py`

Verifies that:

- only selected names are non-zero after neutralisation;
- target weights sum to approximately zero;
- target beta exposure is approximately zero;
- gross exposure normalizes to one;
- linear rank weighting actually concentrates more weight in the most extreme selected residuals.

### Regime logic — `tests/test_regime.py`

Verifies that:

- the core requires **exactly seven** persistent names;
- the selected names themselves must satisfy persistence;
- q60 and q70 shock tiers are classified correctly;
- q60/q70 tiers do not implicitly increase gross exposure;
- the opening sleeve selects the configured top/bottom four names.

### Backtest/execution — `tests/test_backtest.py`

Verifies that:

- signals fill only after the configured delay;
- every session is liquidated intraday;
- a q60 early signal does not unnecessarily interrupt the opening position;
- a q70 early signal can trigger the intended capital rotation;
- higher transaction costs cannot improve an otherwise identical trade path;
- delayed execution still preserves signal-before-fill ordering;
- post-cost rebalance targets remain at or below the 1x gross target.

## Result-integrity validator

`scripts/validate_results.py` audits the committed publication artifacts independently of the unit-test fixtures. It checks invariants including:

- ending-equity / P&L reconciliation;
- finite returns and unique session records;
- signal timestamps precede fills;
- all inventory is liquidated intraday;
- aggregate dollar and beta exposures remain near neutral;
- rebalance targets obey the 1x gross cap;
- cost and latency sensitivity grids are complete and directionally coherent;
- P&L attribution reconciles to total net P&L;
- reproducibility metadata and experiment fingerprint are present.

## Chronological research validation

The historical sample is partitioned chronologically into development, validation and later research slices. These were used to reject parameter choices that were not stable through time.

However, because the research process evolved while the overall February-July sample was available, these slices are **diagnostic research partitions, not pristine analyst-blind OOS evidence**. The README and report state this explicitly.

The published strategy is therefore a **development candidate** and is frozen for the next experiment.

## Robustness tests

### Transaction costs

The headline assumes 1 bp one-way effective costs. The same frozen strategy is rerun at 0.5, 2, 3 and 4 bp.

Purpose: estimate how much apparent alpha is consumed by trading frictions and identify the rough break-even region.

### Execution delay

The same signal path is rerun with 1-, 2-, 3- and 5-minute delays.

Purpose: determine whether the signal is merely a one-bar timing artefact or has a measurable decay horizon.

### Joint cost + latency stress

Costs and delays are varied simultaneously.

Purpose: avoid the misleading conclusion that a strategy is robust merely because it survives each assumption independently.

### Block bootstrap

A circular five-session block bootstrap resamples the daily return sequence.

Purpose: show sampling uncertainty while partially preserving short-range dependence.

Important limitation: the bootstrap does **not** account for researcher degrees of freedom, model-selection bias, vendor effects, capacity or future regime change. It is not presented as a confidence interval for future alpha.

### Rejected-model audit

The `research/` directory retains grids and failed alternatives. Examples include:

- weaker shock thresholds;
- 8/9 and 9/9 agreement regimes;
- alternative signal horizons;
- factor-model variants;
- stronger concentration;
- early/late additional sleeves;
- the rejected overnight-gap result and its leave-one-out/normalization diagnostics.

Keeping failed research is intentional: it makes the path to the final model inspectable and reduces the temptation to present only successful experiments.

## What is *not* validated yet

The project does **not** claim to have solved:

- historical NBBO spread reconstruction;
- queue position or limit-order fill probability;
- nonlinear market impact / capacity;
- borrow availability or stock-loan costs;
- delisting/survivorship effects in a broad historical universe;
- multi-year regime stability;
- a truly untouched forward or analyst-blind OOS period;
- live trading performance.

These are documented limitations, not silently assumed away.

## Acceptance standard for publication

The current release is publishable because:

1. code and committed artifacts install/validate cleanly;
2. core timing, neutrality and accounting invariants are tested;
3. the 1x result remains positive under materially worse cost/latency assumptions;
4. failed models are retained;
5. performance is labelled development research rather than live/OOS evidence;
6. the next experiment is explicitly frozen and falsifiable.

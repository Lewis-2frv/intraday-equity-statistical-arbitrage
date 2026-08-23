# Model Selection Log

This document records the research path so the final backtest is not presented as if it appeared fully formed.

## Status language

- **Accepted:** promoted because the economic story and earlier chronological evidence supported it.
- **Rejected:** tested and not promoted.
- **Diagnostic:** useful for understanding behavior but not part of production v5.2.

## Accepted lineage

### 1. Residual continuation after Nasdaq shocks
Unconditional residual momentum lost money after costs. Conditioning on a material common shock improved the signal.

### 2. Exact 7/9 persistence
Near-unanimous 8/9–9/9 agreement was not a better continuation regime. Exact 7/9 was more consistent with cross-sectional rather than purely common-factor repricing.

### 3. Morning-only core schedule — v4
Afternoon decisions diluted return and increased turnover. Morning-only core improved earlier chronological slices and later remained positive.

### 4. Selected-support neutralization — v5
Keep unselected names at zero and enforce aggregate dollar/beta neutrality within selected support.

### 5. Selected-name persistence — v5
Require the names actually used by the core book to satisfy the 15/30-minute persistence condition.

### 6. 09:59 opening continuation — v5
Added a separate opening price-discovery sleeve to use otherwise idle capital without stacking gross exposure.

### 7. Confidence-gated capital rotation — v5
A q70+ core event can replace the opening book at 10:29; otherwise the opening sleeve completes its planned hold.

### 8. Linear-rank opening allocation — v5.2
Selected from pooled pre-June evidence. Linear rank weighting improved pre-evaluation return/Sharpe versus equal weights. Top/bottom four remained the strongest breadth.

## Rejected / not promoted

### Ungated residual momentum
Negative after realistic turnover costs.

### Weaker q50 shocks
More activity but worse later-slice and overall economics.

### 8/9 and 9/9 persistence
Did not provide robust continuation alpha; reversing these states was not stable either.

### Top-1 / top-2 opening concentration
Too regime-dependent. Broader top/bottom four was more stable pre-evaluation.

### Squared-rank opening concentration — v5.2
A deliberate attempt to spend more drawdown budget. It reduced pooled pre-June performance/Sharpe and increased fragility, so it was rejected.

### Earlier 09:44 / 09:49 / 09:54 opening entries — v5.2
Failed the validation slice.

### Late-day continuation / reversal sleeve — v5.2
Failed the earlier chronological windows.

### Overnight residual-gap continuation — v5.2
Raw top/bottom-two continuation produced an extremely attractive full-sample result and a larger drawdown. It was rejected because leave-one-out analysis showed severe AMD dependence, lagged volatility normalization destroyed the effect, alternate-benchmark robustness was poor, and exact aggregate neutralization in the four-name selected book did not preserve every intended individual sign. This is intentionally retained in `research/v5_2/` as an anti-overfitting case study.

### Strict sign-preserving neutrality — v5.2 diagnostic
More interpretable per-name direction constraints reduced pre-June performance. The production construction is therefore documented precisely as a minimum-distance projection of a sparse signed alpha vector onto aggregate dollar/beta neutrality; it is not advertised as a hard sign-preserving optimizer.

### 45-, 75- and 90-minute opening horizons
60 minutes was the most stable across chronological slices.

### Volatility-normalized per-name core continuation
Failed validation despite greater sophistication.

### Walk-forward Ridge forecast
Did not improve net cost-aware performance and was rejected.

### Nasdaq shock orthogonalized to SPX / two-factor residuals
Strong in one earlier region, failed later chronological validation.

### Dispersion / breadth / direction filters
No sufficiently stable improvement to justify extra degrees of freedom.

### More frequent / alternative core refresh schedules
30 minutes was too churn-heavy; 45 minutes looked promising earlier but failed later; longer schedules were more regime-dependent.

## Freeze rule

**v5.2 is frozen on the February–July research sample.** Any next performance improvement should be evaluated on new data or a substantially broader preregistered experiment, not another same-sample parameter search.

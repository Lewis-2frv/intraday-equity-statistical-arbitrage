# v5.2 Research Audit Trail

v5.2 was motivated by a simple question: **can the 1× strategy use more of its available risk budget without adding explicit leverage or weakening research discipline?**

The only promoted change is **linear rank weighting in the 09:59 opening sleeve**. The rule was selected from pooled pre-June development/validation evidence, not from the later June–July slice.

## Accepted

- `rank_weighting.csv` — equal vs linear-rank allocation for opening/core sleeves. Linear-rank opening + equal core improved pooled pre-evaluation return and Sharpe.
- `open_rank_breadth.csv` — top/bottom 4 remained the strongest pre-evaluation breadth; narrowing the book was more fragile.
- `rank_robustness.csv` — cost/latency stress for the accepted v5.2 candidate.

## Rejected

- `open_concentration.csv` — stronger concentration (including squared-rank weighting) did not improve the pooled pre-evaluation objective robustly.
- `early_open_sleeve.csv` — earlier 09:44/09:49/09:54 entries failed validation.
- `close_sleeve.csv` — last-hour continuation/reversal hypotheses failed the earlier chronological windows.
- `overnight_gap.csv` — raw overnight residual-gap continuation looked unusually strong but proved concentration-sensitive.
- `overnight_leave_one_out.csv` — removing AMD destroyed the overnight effect, an unacceptable single-name dependence.
- `overnight_zscore.csv` — lagged volatility normalization removed the overnight edge, suggesting the raw result was not a robust cross-sectional effect.
- `overnight_benchmark_robustness.csv` — alternate benchmark residualization did not restore robust earlier-window evidence.
- `sign_constrained_neutrality.csv` — strict per-name sign preservation is more interpretable but reduced pre-June performance; production v5.2 therefore documents its actual construction correctly as a minimum-distance projection onto aggregate dollar/beta neutrality.

The large rejected overnight number is intentionally retained. It is a useful example of why **leave-one-out tests, cross-sectional comparability, and portfolio-constraint audits matter more than a spectacular backtest statistic**.

# Results

## Headline 1× alpha

| Metric | Result |
|---|---:|
| Observed return, 106 sessions | **+9.27%** |
| Geometric annualized return | **23.45%** |
| Annualized daily Sharpe | **4.59** |
| Annualized daily volatility | 4.62% |
| Maximum drawdown | **-1.01%** |
| Net P&L on $1m | **+$92,672** |
| Total turnover | 229.61× capital |
| Net return / turnover | 4.04 bps |
| Explicit leverage multiplier | **None** |

Annualized return is an extrapolation from 106 observed post-warmup sessions, not a realized one-year track record.

## Chronological slices

| Slice | Observed | Annualized | Sharpe | Max DD |
|---|---:|---:|---:|---:|
| Development | +1.85% | 8.77% | 1.89 | -2.38% |
| Validation | +2.03% | 15.54% | 3.30 | -0.72% |
| Later research | +3.96% | 32.26% | 4.88 | -1.01% |
| Post-warmup combined | **+9.27%** | **23.45%** | **4.59** | **-1.01%** |

These are chronological diagnostics, not pristine OOS partitions.

## P&L attribution

| Component | USD |
|---|---:|
| Opening sleeve gross | +96,942 |
| Core sleeve gross | +19,621 |
| Transaction costs | -23,891 |
| **Net** | **+92,672** |

## Cost sensitivity

| One-way cost | Annualized | Sharpe | Max DD |
|---:|---:|---:|---:|
| 0.5 bp | 26.87% | 5.17 | -0.94% |
| 1.0 bp | 23.45% | 4.59 | -1.01% |
| 1.5 bp | 20.13% | 4.00 | -1.08% |
| 2.0 bp | 16.90% | 3.41 | -1.15% |
| 3.0 bp | 10.69% | 2.23 | -1.29% |
| 4.0 bp | 4.80% | 1.05 | -1.55% |

## Latency sensitivity at 1 bp

| Delay | Annualized | Sharpe | Max DD |
|---:|---:|---:|---:|
| 1 min | 23.45% | 4.59 | -1.01% |
| 2 min | 21.60% | 4.25 | -0.97% |
| 3 min | 20.98% | 4.21 | -0.92% |
| 5 min | 17.70% | 3.64 | -1.05% |

## Joint stress

The 2 bp + 5-minute case remains positive at **11.44% annualized / 2.43 Sharpe / -1.22% max DD**.

## Sampling uncertainty

Five-session circular block bootstrap (5,000 resamples):

- median annualized return: ~23.16%;
- sampling-only 95% interval: ~7.90% to ~43.21%;
- median Sharpe: ~4.57.

This does not correct for model-selection bias or researcher degrees of freedom.

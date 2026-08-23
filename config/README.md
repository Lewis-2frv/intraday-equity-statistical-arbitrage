# Configuration

`default.yaml` is the frozen CrossImpact v5.2 research specification used for committed results.

The publication strategy targets **1.0× gross** and contains no explicit leverage multiplier. Public results are unlevered only.

Important fields include:

- stock universe and benchmarks;
- minute-resolution schedule;
- rolling beta/residual windows;
- exact 7/9 persistence gate;
- lagged q60/q70 shock thresholds;
- top/bottom breadths;
- `opening_weighting: rank` for the v5.2 linear-rank opening allocation;
- one-way effective transaction cost;
- chronological research-slice boundaries.

Changing the frozen config creates a new experiment and changes the run fingerprint.

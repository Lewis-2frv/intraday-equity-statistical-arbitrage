# Data upgrade design

The next serious experiment should be frozen before downloading the target period.

## Proposed universe

- QQQ + SPY
- XLK and other sector ETFs where relevant
- 50–100 liquid constituents

## Proposed hierarchy

1. Market shock: SPY
2. Nasdaq/sector shock: QQQ / XLK residual to SPY
3. Stock residual to market + sector factors
4. Cross-sectional persistence / lead-lag features
5. Expected alpha vs quote-derived transaction cost

## Execution data

Upgrade from bar-level effective costs to:

- historical bid/ask quotes;
- realized spread;
- adverse selection after fill;
- participation and impact proxies;
- latency scenarios.

## Walk-forward protocol

- Freeze feature families and execution rules.
- Use rolling train/validation blocks.
- Keep the final period inaccessible until the configuration is locked.
- Report the full parameter/research log, not only the selected strategy.

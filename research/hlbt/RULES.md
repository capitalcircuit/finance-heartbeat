# Rules fixed before any result was seen (2026-12-26)

Data: Hyperliquid only (`fetch.py`), UTC, every perp ever listed including delisted ones. Main exchange only (no HIP-3 stock perps).

**Periods** (daily strategies): train Jun 2023 - Dec 2024, validation 2025, test 2026 (to Dec 25). Hourly strategies: Hyperliquid serves only hours since May 17 2026, so
train May 17 - Aug 31, test Sep 1 - Dec 25. **The test periods are not fully untouched:** momentum, the BTC trend and the green-candle short were first found on Binance prices that
cover the same dates. The only clean evidence is the paper log that starts on Dec 26 2026.

**Universe** (known at the time): $5M+ average daily volume over the last 30 days, 60+ days of history. **Decision** at the close of a completed candle; **entry** at the next
candle's open (daily rules: also one day late as a stress test).

**Costs per side:** taker 0.045% fee + half-spread and slippage (base 0.05% total 0.095%; stress 0.20%); maker 0.015% fee, no slippage, shown as a best case only (fills not guaranteed).
**Funding:** the real hourly rates while a position is open. Delisted coins exit at their last price. Unlevered: gross exposure 1x of capital, so no liquidation; capital $10,000, results in %, daily marked.

**Base versions** (the only ones judged; every variant is a sensitivity check and is counted):
- A. Momentum: weekly, long top 20% / short bottom 20% by 28-day return, equal weight, 0.5 + 0.5. Variants: 14/28/56 days, 10/20/30%, daily/weekly, long-only, short-only, BTC filter, one day late, coin-week cap.
- B. BTC trend: long BTC when its close is above the 50-day average, else cash. Variants: 30/50/100/200 days, long/short, and the same switch on an equal-weight basket.
- C. Green candles: after 3 green hourly candles with the close below the 7-day (168 h) average, short; +5% target, 8% stop, out after 7 days; stop counted first when both fall in one hour;
  one position per coin; at most 20 open at 5% of capital each. Variants: 2/4/5 candles, no average condition, targets/stops, 1 h delay, BTC regime, random entries on the same coins.
- D1. Funding direction: weekly, long the 20% with the lowest 7-day funding, short the 20% with the highest. Variants: 1/3/7/14 days, 10/20/30%, each leg.
- D2. Funding capture: long spot, short perp in BTC, ETH, SOL and HYPE equally, when the 7-day average funding is above 0 (else cash). Hedge price taken as the oracle (basis = premium); two legs of costs;
  capital = spot + 1x margin, so the yield is on 2x the position.
- E. Wallet following: when a wallet already up $1M+ and up over the past 30 days opens a new $100K+ position from flat, take the same side at the next hour's open; out after 7 days. Variants: 1/6/24 h delay, 1/3/7 days, 2+ wallets agreeing.

**Pass** (for "Backtest passed"): net return above 0 in train and validation, Sharpe above 0.5 in both. **"Out-of-sample passed"**: also above 0 in test, Sharpe above 0.5, better than cash (4% a year),
still above 0 with stress costs and one step late, and a block-bootstrap 90% interval for the whole-period mean that excludes 0. Anything less stays "Research" or "Failed".

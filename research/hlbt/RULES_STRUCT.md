# Structural edges: rules fixed before the data was downloaded (2026-12-26)
Someone has to be paying. Data: Hyperliquid, stock/commodity/index perps of all builder exchanges (delisted included), and the vault's own published results. Entry at the next candle's open.
Costs a side on these perps: 0.095% base, 0.20% stress (the builder exchanges charge up to double the normal fee; the real fee per market is checked before any "passed").
**Periods:** each market's life is short, so all dates are split in the middle: first half = train, second half = test. Universe: $1M+ a day over the past 30 days (known at the time), 20+ days old.
1. **House vault (HLP):** deposit and hold. Return per year and worst drop from its published profit over its balance. Pass = beats 4% cash in each of the last two years.
2. **Stock-perp funding, hedged with the real share:** short the perp, own the stock. Yield = funding received - two legs of costs, on capital 2x. Base: every market whose past 7 days averaged above 10% a year.
3. **Stock-perp funding, direction:** weekly long the lowest / short the highest fifth by past 7-day funding.
4. **Weekend gap:** stock and index perps that moved more than 1% (from Friday's close to Sunday's close, UTC): trade against it at the first hour of Monday UTC, out at Monday's close. Variants 0.5%, 2%, follow instead, out after 12 h.
5. **Same stock on two exchanges:** short the one with higher past 7-day funding, long the other; out when the gap closes.
6. **Leveraged funds:** short both the 3x and the inverse 3x fund of the same index at equal size, rebalanced weekly; and short every leveraged fund against its 1x equivalent where one is listed.
7. **Night against day:** hold index and stock perps only while the US market is closed (21:00-14:00 UTC), and only while it is open.
8. **Momentum, reversal (3 days), 90-day-high and trend (28 days) on stock perps**, as in RULES_WIDE.md.
Pass = above 0 after costs with Sharpe above 0.5 in both halves, above 0 with stress costs and one step late, bootstrap interval above 0. Everything counts towards the luck bar. Passing means "paper trade it", not "use money".

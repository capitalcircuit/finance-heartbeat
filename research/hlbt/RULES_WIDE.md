# Wider search: rules fixed before these were run (2026-12-26)
Same data, periods, universe, costs, funding and entry timing as RULES.md. Each idea has ONE base version, which is the only one judged; variants show how fragile it is, and all are counted.
**Daily:** short-term reversal, 90-day-high, low volatility, biggest-day (lottery) coins, beta, BTC-adjusted momentum, skew, volume surge, size, momentum + low funding + low volatility combined, acceleration,
channel breakout, per-coin trend, moving-average cross, breadth switch, volatility-scaled BTC, RSI dips, ETH/BTC trend and reversion, long BTC / short alts, new listings, fade or follow big days, weekend, turn of month, market funding level.
**Hourly** (since May 2026): crash buying, pump fading, 24 h movers, 3 red candles, breakouts, RSI, volume spikes, BTC lead-lag, Bollinger, distance from VWAP, average cross, session, high funding.
**Pass, daily:** the RULES.md pass (net above 0 and Sharpe above 0.5 in train, validation and test; beats 4% cash; above 0 with stress costs and a day late; bootstrap 90% interval above 0).
**Pass, hourly:** net above 0 and Sharpe above 0.5 in both periods, above 0 with stress costs and an hour late, and better than random entries in the same coins on the same side (5 random sets).
**Luck bar on top:** with this many tries the best looks good by chance. All series are resampled together with their averages set to 0; a strategy must beat the best-of-all Sharpe that luck reaches in 95% of the samples.
Passing without clearing the luck bar = "Research lead", never "passed". Hourly files cover coins still listed today, which flatters longs and hurts shorts slightly.

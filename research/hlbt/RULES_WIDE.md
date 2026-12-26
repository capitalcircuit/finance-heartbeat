# Wider search: rules fixed before these were run (2026-12-26)
Same data, periods, universe, costs, funding and entry timing as RULES.md. Each idea has ONE base version, which is the only one judged; variants show how fragile it is, and all are counted.
**Daily:** short-term reversal, 90-day-high, low volatility, biggest-day (lottery) coins, beta, BTC-adjusted momentum, skew, volume surge, size, momentum + low funding + low volatility combined, acceleration,
channel breakout, per-coin trend, moving-average cross, breadth switch, volatility-scaled BTC, RSI dips, ETH/BTC trend and reversion, long BTC / short alts, new listings, fade or follow big days, weekend, turn of month, market funding level.
**Hourly** (since May 2026): crash buying, pump fading, 24 h movers, 3 red candles, breakouts, RSI, volume spikes, BTC lead-lag, Bollinger, distance from VWAP, average cross, session, high funding.
**Pass, daily:** the RULES.md pass (net above 0 and Sharpe above 0.5 in train, validation and test; beats 4% cash; above 0 with stress costs and a day late; bootstrap 90% interval above 0).
**Pass, hourly:** net above 0 and Sharpe above 0.5 in both periods, above 0 with stress costs and an hour late, and better than random entries in the same coins on the same side (5 random sets).
**Luck bar on top:** with this many tries the best looks good by chance. All series are resampled together with their averages set to 0; a strategy must beat the best-of-all Sharpe that luck reaches in 95% of the samples.
Passing without clearing the luck bar = "Research lead", never "passed". Hourly files cover coins still listed today, which flatters longs and hurts shorts slightly.

## Second round (written before it was run, after seeing the first round)
Same periods, costs, pass marks. The luck bar now covers both rounds together. New ideas:
**Daily:** a ridge model on 12 price/volume ranks refitted every 4 weeks on past weeks only (walk-forward, first trade after 40 weeks); momentum skipping the last week; volatility-scaled 28-day trend per coin; trend on BTC+ETH+SOL;
trailing-stop trend; residual reversal against BTC; correlated-pair reversion; illiquidity; price-volume agreement; downside beta; relative strength against BTC; momentum only when coins differ a lot; squeeze breakout;
short weak coins under a falling BTC; buy the market after a -8% BTC day; strongest three coins; high-volatility shorts against BTC.
**Hindsight, so never more than a lead:** the average of the first round's near misses (volume surge, 90-day high, new listings).
**Hourly:** daily ranking by 24 h and 72 h return (follow and reverse), quiet-volume drift, failed breakout, inside-range squeeze, wick rejection, 6 red hours, BTC -2% hour rebound, weekend shorts.

**Correction after the second round's first run (2026-12-26):** the learning model was fitted without centring ranks and outcomes, a tilt that made even models trained on scrambled outcomes earn a Sharpe of 0.5. It first showed as a "lead"
(+26% / +83% / +13%, Sharpe 1.20). Centred, as it should have been, it makes +0% / +77% / +24%, Sharpe 0.99, and scrambled ones average -0.2. The centred version is the one judged. `robust.py` holds the checks (rebalance day, placebo, best coins removed).

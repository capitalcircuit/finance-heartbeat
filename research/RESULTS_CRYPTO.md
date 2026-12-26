# Crypto perps: is there an edge on Hyperliquid? (2026-12-11)

Data: Binance USD-M archive (data.binance.vision; 40 coins that were big in 2021 incl. LUNA/FTT; daily 2020-2026, hourly
2020-2026, 5-minute 2021-2026 for 8 coins) and Hyperliquid's API (daily since 2023, hourly last ~7 months for all 235
markets incl. delisted, hourly funding for the top 30). Costs: Hyperliquid 0.045% taker / 0.015% maker + slippage, funding,
spot-leg fees for carry. Settings fixed before looking; in-sample 2020-22 (Binance) / 2023-24 (Hyperliquid), out-of-sample after.

## Survived (real but modest)
- **Funding carry, BTC+ETH, always on** (short perp, hold spot): Hyperliquid 2023-26 +3.6/+19.0/+7.5/+4.2% per year on
  capital (spot + 3x margin), up on 77% of days, max drawdown -0.1% out-of-sample. Binance: positive every year 2020-26 but
  only 2-4% in 2025-26. Picking high-funding alts adds turnover and basis risk and did NOT beat plain BTC+ETH.
  Risks the backtest can't show: exchange/bridge failure, liquidation of the short leg in a spike (keep margin), funding flips.
- **Daily trend, BTC+ETH, long above the 40-60 day average, else cash**: Binance 2020-26 Sharpe 1.05-1.13 vs ~0.6 holding,
  robust across 30-150 day averages; Hyperliquid 2023-26 MA40 +29/+23/+40/+22% per year while holding went +99/+45/-15/-51.
  Still -30 to -50% drawdowns. Alts: failed out-of-sample.

## Failed
- Funding extremes (short crowded longs): nothing out-of-sample.
- Hourly: fading 3-sigma moves, 24h breakouts, 4h cross-sectional reversal, hour-of-day: all negative after costs.
- **Crash bounce** (alt -8% in 4h, hold 24h): worked on Binance majors (+1.7%/trade) but on Hyperliquid's coin mix lost
  -0.81%/trade, 44% wins, 1,421 trades. Do not trade it.
- **Grids** looked great on hourly bars (Hyperliquid: positive in 108/174 markets two-sided) but it's a bar-resolution
  artifact: the same grid on 5-minute bars with trade-through fills loses on 7/8 coins (`grid_resolution.py`).
- 5- and 15-minute: band fade (75-88% wins, still -0.08%/trade), breakouts, big-bar fades: all negative (t -3 to -24).
- High win rate != profit: every 80-90% win-rate design here lost money or was an artifact.

Scripts: hl_fetch.py, hl_fetch_1h.py, bn_fetch.py, bn_fetch_1h.py, bn_fetch_5m.py, backtest_hl.py, hl_robust.py,
backtest_short.py, crash_robust.py, high_winrate.py, hl_markets.py, hl_grid2.py, grid2_bn.py, grid_resolution.py, intraday.py.

## Green candles in a row / quick rises (2026-12-14, research/backtest_green_run.py -> green_run.txt, bot/evidence_green.json)
156 random Binance perps on 1-minute candles (Dec 2024-Nov 2026, as 5m/15m) and 873 on hourly candles (Dec 2023-Nov 2026), delisted kept, $2M+ 24h volume.
Signals: 3-6 green candles in a row (5m, 15m, 1h); +2%/+5% within 15 min, 1 h, 4 h. Measured from the next open, 1/4/24 h later, vs every moment.
- Lower more often than any moment: 52-55% after streaks, 55-60% after quick rises (any moment: 50% at 1 h, 53% at 24 h). t large because n is huge.
- Average change the same as any moment (within about 0.1%): the rises that follow are bigger than the falls (e.g. 5m x3, 4 h: +1.93% / -1.79%).
- So a short wins more often and makes nothing on average; fees (~0.1%) make it a loss. Same as the 10-minute test in ~/pump-fade (green_streak).

## Screen search: candles and % moves (2026-12-14, research/screen_search.py -> screen_search.txt)
1,932 rules = move (green/red runs of 3-8 hours; 1h, 4h, 24h moves of 2-30% up or down) x filter (none, volume 3x, above/below 7-day average, BTC 24h up/down,
at 7-day high/low, funding high/negative) x long/short x hold 1/4/24 h. 873 Binance perps, hourly, Dec 2023-Nov 2026, 0.15% per trade + real funding, one trade per coin at a time.
- Train (to Jun 2025): 15 rules with t >= 2.5; chance alone gives about 11. Test (from Jul 2025): 10 with t >= 2.5; chance gives about 11. So: nothing beyond luck.
- Only family positive in both halves: short 24 h after a +3/5/10% hour at a 7-day high (median +2-5%, wins 61-66%). But the averages are about zero uncapped
  (a few shorts lost 100-470%), they turn negative without the best 1% of trades (coins that collapsed), with $50M+ volume, and in 2026 (t 0.6).
  With a 10-20% stop: +0.0 to +0.4% per trade. Same conclusion as backtest_big_candle.py: not a tradable edge.

## Entry x take-profit x stop search (2026-12-14, research/tp_sl_search.py -> tp_sl_search.txt)
1-minute candles (exact order of target and stop), 156 Binance perps, Dec 2024-Nov 2026. 45 entries (random; 3-6 green/red 5m/15m/1h candles in a row; up/down 2-20% in 1h/4h/24h)
x long/short x TP 1-20% x SL 1-50%, out after 24 h, 0.15% per trade, no funding. 5,920 combinations with 300+ trades per half.
- Train (Dec 2024-Nov 2025) t >= 2.5: 2; test (Dec 2025-Nov 2026) t >= 2.5: 22; luck alone ~36 per half. Profitable in BOTH halves (t >= 2): 0.
- Random entry: every TP/SL pair about 0 before costs (shorts +0.1% in train = falling altcoins, -0.05% in test); longs -0.2 to -0.4%. TP/SL alone adds nothing.
- Best train combo: short after 6 green 15m candles, TP 8% / SL 8%: +0.25% train -> -0.10% test.
- Only lead: long after down 20%+ in 24 h, TP 15-20%, SL 30-50%: +1.6% / +2.6% per trade, but 738 / 591 trades and t 1.2 / 1.7-2.0 (weak; crash bounce failed on Hyperliquid before).

## Cross-sectional rules: momentum, reversal, carry, volatility, size (2026-12-14, research/factor_search.py, momentum_check.py)
904 Binance perps incl. delisted, daily from hourly, Dec 2023-Nov 2026, real funding, 0.075% per side on every weight change, universe $5M+ 30-day avg volume, 60+ days old.
Top/bottom fifth long-short (0.5 + 0.5) or long-only top fifth. Train to Jun 2025, test from Jul 2025. 44 versions.
- Carry (low funding long, high funding short): Sharpe 2.5 in train -> -2.8 in test. Reversal, low volatility, big volume: negative or flipped.
- Momentum (past 14-28 days, weekly rebalance, long winners / short losers) was positive in BOTH halves (train +10-13%/yr, test +22-33%/yr, worst drop about -20%).
  Stress test (momentum_check.txt): positive in all 19 variants (lookback 14-56 d, rebalance day, 10-30% legs, $20M/$100M floors, doubled costs): +9% to +70%/yr,
  but t 0.6-2.5 (base 28d weekly: +20.6%/yr, Sharpe 0.9, t 1.5, -20% worst drop; 2024 about 0, 2025 +17%, 2026 +46%). Bigger coins stronger ($20M+: +43%/yr, t 2.5).
  Each leg alone is weak (+10%/yr with -42 to -50% drops): the profit is in the spread. The best lead found in all the crypto research so far; consistent with published crypto momentum.
  Not proven (3 years, most of the gain in 2026): paper-trade before money.
Re-check (research/momentum_verify.py, separate pandas code, held week by week as bought): the same numbers (+21%/yr, 2024 -1%, 2025 +18%, 2026 +48%, 21 of 35 months up),
so the arithmetic is right. But the result is FRAGILE: entering one day late: +10.6%/yr ($20M+: +11.6%, 2025 -30%); each coin-week capped at +-50%: +4.9%/yr ($20M+: +10%);
best and worst 1% of coin-weeks removed: +6.5%/yr ($20M+: +14.6%, t 1.3); without funding: +12.5%/yr. Most of the profit comes from a few extreme weeks and from trading at
the exact close the ranking uses. Downgraded: a weak lead, not a strategy.

## Short only (2026-12-15, research/short_only.py, short_trend_long.py, short_tp3_sl35.py)
- Short baskets 1x (everything, 28-day losers, winners, high funding), Dec 2023-Nov 2026, costs + funding: all -13% to -44% a year. Shorting BTC/ETH only while BTC < 50-day avg looked
  positive for 3 years (+7 to +17%/yr) but back to 2020 (40 coins, Binance daily + funding) every short-trend version lost (BTC 50-day: -1%/yr, -70% worst drop; only 2022 and 2026 paid).
- Owner's plan: short, take +3%, stop -35% (break-even win rate 92.5%), 841 coins hourly, max 30 days, funding included, one trade per coin at a time:
  best entry PER COIN picked on train: +2.00%/trade in train -> -0.11% in test (worse than entering at any hour, +0.29%): per-coin picking is pure overfitting.
  Same entry for all coins: 3-6 green hours in a row +0.10 to +0.17% (train), +0.38 to +0.45% (test); any hour -0.08% / +0.20%. Edge over any hour: +0.18-0.25% (train, t 4) -> +0.03-0.11% (test, t 0.5-1.8): shrinking.
  The test-period profit is mostly falling altcoins (any hour +0.58% per coin). Pump entries (up 10-30% in 1-24 h) were the worst (-0.2 to -0.6%). 6-8% of trades hit the -35% stop.

## Short-only grid: 22 entries x 8 take-profits x 9 stops (2026-12-15, research/short_grid.py, short_grid_years.py)
841 Binance perps, hourly, Dec 2023-Nov 2026, out after 7 days, 0.15% + funding, same-hour target+stop = stop. Compared with random shorts (same TP/SL).
- Random shorts made money in BOTH halves (TP 5-15%: +0.2 to +0.6% per trade): 2024-26 altcoins fell. Most entries did no better than random; pump entries (up 3-30%) were worse (-0.1 to -0.9% vs random).
- "Funding high" was best in train (+1.8%) and ~0 in test. "New 7-day high" had t 2.5-3.9 in both halves but less per trade than random shorts.
- 40 large coins, hourly 2021-2026 (survivors): every short entry follows the market: loses in 2021, 2023, 2024, wins in 2022, 2025, 2026 (e.g. random TP10/SL25: -1.0, +1.2, -0.9, -0.4, +1.2, +0.9% per trade).
  Only 5 of 1,584 combinations were up in all 6 years (3 green hours while below the 7-day average, TP 5% / SL 5-10%, +0.1 to +0.7%), fewer than chance would give,
  and on the 841-coin set the same combination had a NEGATIVE weekly t (-1.1 / -0.9) and no edge over random shorts (+0.01 / +0.10%): most weeks lose, crash weeks pay.
- TP 1-2% lost in every entry (fees). Bigger TP/SL = bigger swings both ways. Conclusion: short-only results are a bet on falling altcoins; no entry or TP/SL changes that.

## Market filters for shorts + account check (2026-12-15, research/short_regime.py, short_candidate.py)
Filters fixed in advance (BTC < 50/200-day avg, 60%+ of coins below their 50-day avg, alt index down 30 d, alts weaker than BTC, high funding, breadth + BTC).
- BTC < 50-day avg roughly doubles random shorts' average (TP10/SL25: +0.03 -> +0.88% on 40 coins) but still loses in some years (2024 -1.6%). BTC < 200-day avg and "alts weaker than BTC" hurt.
- Best setup: short after 3 green hours while the coin is below its 7-day average, take 5%, stop 8%, out after 7 days (0.15% + funding):
  40 large coins 2020-2026: +0.30%/trade, up in 6 of 7 years (2020 down), t(months) 1.7; 841 coins 2024-2026: +0.26%/trade, 3 of 3 years, 22 of 36 months, t 1.5.
  Random shorts on the same coins: +0.14% (40 coins, 2021 -3,720 units) and +0.21%. The alt-index filter adds little (+0.34% / +0.26%).
  Caveats: chosen after looking at 1,584 combinations; t below 2; +0.3% per trade is thin if real slippage is above 0.15%; 11-14 trades a day on 40 coins, 100+ on 840.
  Weak lead, paper-trade only.

## Quant-style factor screen for shorts: IC, decile books, composite, stops (2026-12-18, research/quant_ic.py, quant_stop.py)
904 Binance perps incl. delisted, daily from hourly, Dec 2023-Nov 2026, universe $5M+ 30-day volume and 21+ days listed (median 308 coins/day). 24 signals fixed in advance.
Step 1, rank IC with the next 7 days' return (price + funding), t on non-overlapping weeks, train to Jun 2025 / test after / test entered one day late:
- Real and stable in ranks: idio volatility 28d (IC -0.125 / -0.100 / -0.101, t -6.6 / -6.5 / -6.4), volatility 28d (t -4.9 / -6.7 / -6.6), biggest day in 28d "MAX" (t -5.0 / -5.8 / -5.8),
  skew (t -2.6 / -2.2 / -2.8), size, funding 3d, and coin age (younger coins rank worse, t +4.9 / +2.0 / +2.4). Short-term returns, RSI, distance from averages: about nothing, gone one day late.
Step 2/3, money: shorting the worst-ranked 10% weekly (1x, 0.075%/side + funding) did NOT beat shorting the whole universe in the test half for any of these signals.
  The 7-signal composite (chosen on train): test IC t 4.1, but the book +6%/yr vs the universe -3%/yr; one day late -31%/yr; Deflated Sharpe P(real) = 0.06.
  Why: lottery coins fall more often (the rank effect is real) but a few explode 100-500%, which wipes out the average. Capping each coin-week at +-50% showed +162%/yr, Sharpe 3.3: NOT tradable.
- quant_stop.py, real hourly stops (gap fills at the open, +0.10% slippage): stops of +15/25/35/50% do not rescue it. In the test half every signal book lost to the universe short (-10 to -62%/yr vs it);
  2026 -40 to -69%/yr while the universe short made +19 to +24%. The volatile coins spike through the stop and then fall without you.
- Conclusion: the classic crypto "low volatility / MAX" anomaly shows up in RANKS but not in short P&L; the right tail of shorted alts is the binding constraint. Not a short strategy.
  It may still be useful as a filter of what NOT to short (the high-volatility decile is the worst place for a short with a stop), untested as such.

## Event-driven short methods (2026-12-18, research/quant_events.py -> quant_events.txt)
Same 904 perps, hourly, real hourly stops with gap fills, 0.15% + funding. Each short is compared with 20 random universe coins shorted at the SAME hour (same hold/stop), t over weekly averages,
pass = excess > 0 with t >= 2 in BOTH train (to Jun 2025) and test. 36 versions of 7 methods, all fixed in advance. **None passed.**
- New listings (653 perps listed inside the data; short 1/3/7/14 days after the first candle, hold 7/30 d, stop none/+50%): strong in train (day 1, 30 d: +10.8% vs random, t 2.7;
  day 1, 7 d, stop 50%: +5.3%, t 2.7) and gone in test (-8.5% to +1.1%, t -1.1 to +0.7). 2024 listings dumped; 2025-26 listings didn't any more than other coins.
- BTC lead-lag (BTC hour <= -1.5%, coin hasn't followed): coins catch up no more than random (excess -0.3 to +0.1%). Relative weakness on BTC up days: nothing (t -1.2 to -0.0).
- Around funding settlement with funding >= 0.05%: no price drift (excess 0.00%/+0.01% over 25,000 events). Day of week: Saturday close train t 2.7, test t 0.6; the rest ~0.
- Blow-off exhaustion (up 50%+ in 7 days, first red day): worse than random in test (-1.6 to -2.8%, t -2.1 to -2.7). Breakdown below the 28-day low while BTC < 50-day avg: about random (+0.0/+0.4%).

## Deep screen: 89 features, discovery / validation / holdout, ML, market timing (2026-12-18, research/quant_deep.py -> quant_deep.txt, quant_deep_ic.csv)
904 perps, daily from hourly, P1 = Dec 2023-Dec 2024 (discovery), P2 = 2025 (validation), P3 = 2026 (holdout). 89 features (returns 1-90 d, residual momentum, trend R2, range position, drawdowns,
daily + hourly realized vol, semivariance, realized skew/kurtosis, Parkinson, close location, intraday autocorrelation, variance ratio, volume shocks, signed volume, Amihud, funding level/vol/z/dispersion,
beta, downside beta, coskewness, correlation with BTC, price level, age, weekday seasonality) x 1/3/7-day horizons = 267 tests; t on non-overlapping periods.
- PREDICTION: 77 tests pass (|t| >= 2 same sign in P1, P2 and P2 one day late; chance ~0.2), and almost all hold in the 2026 holdout (t -4 to -11). But they are ONE factor:
  volatility / lottery (hourly upside semivol, Parkinson vol, biggest hour, idio vol, day range, skew, MAX), plus its mirror (high correlation with BTC, deep recent drawdown = fall less).
  Walk-forward gradient-boosted trees on all 89 features (monthly refit, 8-day gap): IC +0.11 in 2025 and +0.12 in 2026 (t 5.9 / 7.6), leaning on the same volatility features.
- MONEY: none of it beats shorting the whole universe. 30 passing features x 3 books (equal weight, inverse-vol weight, vol-neutral signal): 10 had positive excess in P1 and P2 on time AND one day late;
  in the 2026 holdout 3 stayed positive (vol 90d / MIN day 28d, vol-neutral: +19 to +32%/yr excess, t 0.6-1.1) and 7 lost (-4 to -81%/yr). Trees: 2026 book +31 to +35%/yr, excess over the universe short +14 to +33%/yr, t 0.1-0.2;
  2025 excess -21 / -25%/yr. Ridge: negative. The rank signal is about the median coin; the short P&L is set by the few that explode.
- MARKET TIMING (16 market-level variables vs next week's universe short): nothing significant in two periods (best: total volume 7d/30d rho -0.38 in P1, +0.03 / +0.10 after).
- Conclusion: the cross-section is predictable in ranks (a strong, stable volatility factor), but with SHORTS ONLY it doesn't become money, even risk-weighted or vol-neutralised.
  The textbook way to monetise it is long low-vol / short high-vol (market-neutral), which needs a long leg: untested here because the owner trades short only.

## "Guaranteed" profit on Hyperliquid: funding spread vs Binance, HLP vault (2026-12-19, research/hl_arb.py -> hl_arb.txt)
- Cross-exchange funding spread (same coin short on one venue, long on the other: no price risk), 14 coins, hourly Hyperliquid funding vs Binance, Dec 2023-Nov 2026 (2023 = December only).
  Always short Hyperliquid / long Binance: +6.6%/yr of notional on average, ~90% of months up, worst month -1%; but shrinking every year: +16.7% (2024), +6.7% (2025), +3.3% (2026; BTC +2.2, SOL +1.1, TRUMP -3.0).
  Two venues need about 2x the notional as margin, so on capital roughly half: ~1.5-2%/yr in 2026, below a T-bill. Switching sides by the trailing 7-day spread lost (-2.4%/yr in 2026); only when >= 10%/yr: -1.1%.
- HLP vault (public API, ~13-day points): +60% (Jun-Dec 2023), +79% (2024), +19% (2025), +10% (2026 to Dec 19); worst drawdown -5.8% (Nov 2023); current APR field 3.6%.
  Not risk-free: it is the exchange's market maker and liquidation backstop; the 13-day spacing hides shorter dips and one-off incidents. Returns have fallen each year.
- Spot-perp carry, BTC+ETH (2026-12-11 section above): Hyperliquid +3.6/+19.0/+7.5/+4.2% per year on capital.
- Nothing here is guaranteed: each depends on funding staying positive and on the venues staying solvent; 2026 yields are near cash.

## Positioning and order flow: open interest, long/short ratios, taker flow, basis (2026-12-19, research/bn_fetch_flow.py, quant_flow.py -> quant_flow.txt, quant_flow_ic.csv)
New data from data.binance.vision for every universe coin-day (343,992 days of 5-minute metrics, 904 perps, Dec 2023-Nov 2026): open interest, top-trader and all-account long/short ratios,
taker buy/sell ratio, taker buy volume and trade count per hour, perp premium over the index. 32 features x 1/3/7 days; P1 2024 / P2 2025 / P3 2026 holdout, as quant_deep.py.
- Ranks: 28 pass P1+P2 (chance ~0.1). Strongest and still alive in 2026: taker buy/sell ratio (IC +0.04 to +0.06, t +4 to +8 in all three; heavy taker buying keeps outperforming = don't short it),
  OI value / 30d volume (+0.04 to +0.07, t +4 to +7: high open interest per unit of volume does better), OI up AND price up over 3 days (crowded longs: IC -0.03, t -6 / -7 / -6 = they do worse in rank),
  average trade size jump (-0.03, t -5 / -8 / -6). Long/short-ratio and premium signals passed 2024-25 and faded in 2026.
- Money: no short book beat shorting the whole universe in all periods. Crowded longs (OI x price) ranked worse but the short book lost 57-119%/yr vs the universe in 2025-26: the tail again.
- Crowded-long events vs random shorts at the same close (hourly stops): OI +20% and price +10% in 3 days: 4,500 trades, MEDIAN short +1 to +6%, AVERAGE -0.5 to -2% (squeezes); + premium in the top 10%: worse
  (-3 to -8%); OI +30% with price flat: ~0; retail long/short in the top 5% after +10%: +0.4 to +1.5% vs random, t below 0.6; OI -15% in a day after a +20% week: +1.4/+1.9% vs random (3 d) in 2025-26
  but -1.2% in 2024, and negative with stops. None passes.
- Walk-forward trees with these 32 features added: IC barely changes (+0.115 / +0.120 vs +0.111 / +0.117); short book no better.
- Same lesson as volatility: positioning tells you which coins the MEDIAN trade favours, but short P&L is decided by squeezes. Crowded longs win most of the time and lose big.

## Who made $100-300M on Hyperliquid, and how (2026-12-19, research/hl_whales.py -> hl_whales.txt, hl_whales.csv)
Public leaderboard (48,368 listed accounts) + info API for the top 60 winners and 20 biggest losers (portfolio, last ~10,000 fills, open positions). Addresses shortened; styles, not people.
- Leaderboard: 14 accounts above +$100M, 291 at +$10-100M; 67 below -$10M; 42% of listed accounts are profitable (busted small accounts fall off the list, so this flatters the crowd).
- HALF the top-60 "profit" is not trading: $2.55B of $5.29B is perp PnL; 31 of 60 made theirs on spot holdings (mostly HYPE, "@107": the Nov 2024 airdrop and its rise), with ~0 perp volume.
- Perp winners, by style (fixed rules):
  - Few big bets (20 accounts; median 96% of the PnL in their 3 best ~2-week periods): the two largest (+$311M, +$241M, both started 2025-02-26) made it mostly on shorts in a handful of periods;
    press reports tie the biggest short wins to the Oct 10, 2025 crash, with insider suspicions. Same profile as the losers.
  - Market makers / high-frequency (5 accounts, +$46-218M each): 1-7 bp of PnL per $ traded on $70-310B of volume, 70-95% maker fills, up to 86,000 fills a day, steady (best 3 periods 25-72%). Needs infrastructure, rebates, co-location.
  - Large active traders (e.g. +$191M on $24B, 79 bp, 86% maker): directional with limit orders, 5-16x current leverage.
  - HLP vault +$92M perp.
- The 20 biggest losers (-$22M to -$129M) look like the big-bet winners: 19 of 20 lost most of it in 3 periods, median 86% maker fills, 11-hour holds. One lost $129M after a reported ~$200M short win (Oct 2025) by going long ETH.
- Takeaways: the steady money is market making (infrastructure), the biggest directional fortunes came from a few huge leveraged bets around news (survivorship: the same bets made the biggest losers), and
  a large share was the HYPE airdrop. Almost every top account trades with LIMIT orders (median 87% maker), i.e. pays the 0.015% maker fee instead of 0.045% taker, or earns rebates.
- Market makers on the leaderboard (accounts with $20B+ volume and |PnL/volume| < 10 bp): 47 accounts = 53% of all listed volume, $6.7T traded, +$902M combined; 39 of 47 profitable.
  Most earn 0.5-2.5 bp per $ traded (0.005-0.025%), about the size of the 0.015% maker fee a retail account pays; they live on fee tiers/rebates. Largest: +$243M on $345B (7 bp), +$125M on $661B (1.9 bp),
  Auros +$59M on $247B (2.4 bp). Several are inactive now (no volume this month); the worst lost $25M on $211B.

## Stock perps (HIP-3 xyz): do off-hours moves overshoot? (2026-12-19, research/xyz_gap.py -> xyz_gap.txt)
38 US stock/ETF/index perps, hourly, May 19 - Dec 18, 2026 (149 sessions, 4,776 stock-sessions). Off-hours move = perp 16:00 ET -> 9:00 ET next session (median 1.4%).
Costs 0.24% round trip (HIP-3 taker 0.09%/side + slippage). The oracle follows the perp off-hours (premium ~0.05% at all hours), so there is no frozen price to arbitrage.
- No overshoot: the next session does not undo the off-hours move (slope vs same-day average -0.02 to +0.04, t -0.7 to +1.2; if anything it continues).
- Short at 9:00 after an off-hours rise of 1-3%: -0.09% to -1.09% per trade after costs; vs shorting every stock at the same time +0.1 to +0.2% (t ~2 only for the 9->10 exit, too small for 0.24% costs).
- Weekends from Sunday 20:00: rises KEPT going into Monday 10:00 (shorts -0.6% / -1.2% / -2.0% gross after +1/2/3% weekend rises; 15-26 Mondays, small sample).
- Shorting every stock perp 9:00->16:00: -0.15% per trade. Earlier (2026-12-11, xyz_carry.py): funding carry on hedgeable US stocks -0.5%/yr. No short edge found in stock perps.

## Pasted "best automated yield" ideas (2026-12-19, research/paste_strats.py -> paste_strats.txt)
- Hyperliquid spot + 1x short perp (cash-and-carry), hourly funding, maker fees 0.11% round trip + 0.02% basis, capital = 2x notional:
  always on: HYPE +19.6%/yr of notional = +9.8% on capital (2024-26; 2026 alone +9.4% notional = ~4.7% on capital), BTC +3.8%, ETH +3.5%, SOL +1.5% on capital (2025-26).
  The pasted entry rule (enter when funding repays fees within 12 h = >= 0.0092%/h, exit when < 0) did WORSE everywhere: HYPE +5.8%, BTC/ETH/SOL +0.2 to +0.4% on capital
  (in position only 4-34% of hours; high funding doesn't last); exiting at half the entry level lost (-0.1 to -4.3%). Taker fees cost another ~0.8 points on HYPE.
- Spot grid, 5-minute Binance candles 2021-Nov 2026, trade-through fills, maker 0.04%, $250 orders on $10,000, start 50/50:
  fixed grid stops working once price leaves it (ETH sold out in early 2021 and sat in cash: +8% total). Re-centered after 7 days without a fill:
  BTC 2%: +13.8%/yr, worst drop -36% (50/50 hold +7.5%/yr, -54%); ETH 2%: +19.1%/yr, -46% (hold +8.6%, -71%); SOL 2%: +8.8%/yr, -79% (hold +71.9%/yr: the grid sold the 2021 run).
  Grid "profit" from matched trades ($12-50K) is largely given back on inventory bought into falls; 2026: -4 to -21%. Not zero-risk: no liquidation, but -36% to -86% drops.
  Caveats: 4 variants per coin chosen now; Binance prices stand in for Hyperliquid spot (thinner books, wider spreads); 5-minute bars miss some fills inside a bar.
- RSI(2) < 10 above the 200-day average (buy at close, exit close > 5-day avg or RSI(2) > 70; T-bills while out): SPY +7.4 / +8.3%/yr vs hold +10.5% (worst drop -15% vs -55%),
  QQQ +6.2 / +7.4% vs +8.3% (-15% vs -83%), GLD +3.8 / +4.4% vs +10.1%. 69-82% wins, invested 11-15% of days. Lower risk, lower return; in 2010-2026 well behind holding (SPY +5.6-6.2% vs +14.0%).

## What pays TODAY (2026-12-19 snapshot, research/today.py -> today.txt)
Market: BTC $45,724 (Dec 18 close), 25% below its 50-day avg (since Oct 21), -44% in 90 days, 30-day vol ~80%/yr; ETH -14%, SOL -20% below their 50-day; HYPE about flat (30d -0.7%).
- Carry (spot + 1x short perp on Hyperliquid): BTC/ETH/SOL/HYPE/ZEC/PUMP/ENA at Hyperliquid's baseline +0.00125%/h (+10.9%/yr) this hour; last 7 days +6 to +11%/yr.
  History (15 coins 2023-26): trailing 7d at +5-10%/yr -> next 30 days +8.9%/yr on average (negative 8% of the time); +10-20% -> +13.2%. So expected now ~+7-9%/yr of notional
  = ~3.5-4.5% on capital (spot + 1x margin), about the T-bill rate (4.24% on Dec 11). PURR pays more (7d +29%/yr; history for +20-40%: next 30d +23%/yr) but spot trades ~$1M/day.
- Grid: last month's choppiness (efficiency ratio) does NOT predict grid months (corr -0.06 to +0.12 for BTC/ETH/SOL), so no "grid weather" signal.
- BTC trend rule: below the 50-day average -> cash (for longs) since Oct 21.
- Shorts: when BTC was 20%+ below its 50-day avg (22 episodes since 2020), the next 7/30 days averaged +2.8% / +2.6% (down 42-43% of the time): stretched drops bounced slightly more often than they extended.
- HLP APR field 3.6%.
- PURR carry detail (2026-12-19, Hyperliquid API: funding Nov 2025 - Dec 2026, l2Book, daily candles): monthly funding +11 to +38%/yr of notional, 58 weeks averaging +0.45%/week (~23%/yr),
  only 2 weeks negative (worst -0.08%), 2% of hours negative, 85% of hours at the +10.9%/yr baseline (the average comes from spikes). On capital (spot + 1x margin) ~11-12%/yr.
  Capacity is tiny: visible books (top 20 levels) hold ~$10K (spot) and ~$1.4-2K (perp) within 1% of mid; spreads 0.18-0.26%. PURR -50% in 90 days, biggest rise +59% in a day, +124% in a week
  (a 1x short would need margin added in such a week).

## Crypto + stocks correlation (2026-12-20, research/xasset.py -> xasset.txt)
Binance perps hourly (40 large coins, 2020-2026) sampled at the US close, Yahoo daily stocks 2019-2026. Train to 2023, test 2024-26; costs 0.10% coins / 0.15% stocks; pass = >0 after costs with t >= 2 in both halves.
- Correlation with BTC (daily): QQQ +0.21 (2021/2023) to +0.60 (2022), +0.50 in 2026; GLD ~0.1 (0.38 in 2026); VIX -0.2 to -0.5; MSTR +0.73-0.86, COIN +0.5-0.8; ETH/SOL/DOGE vs BTC 0.8-0.93 in 2026 (coins barely diversify each other now).
- Stocks lead crypto: QQQ's day vs BTC/ETH/SOL next 4h/24h: corr +0.12 at 4h in train, ~0 in test. Short-only after QQQ -1.5%/-2.5% days: 0 of 12 pass (test mostly negative).
- BTC overnight -> crypto stocks: COIN/MSTR/MARA gap with BTC (corr 0.6-0.85) and then do nothing predictable. Fading a +3% BTC night by shorting MSTR/COIN at the open LOST (MSTR -0.75%/-1.47% per trade, t -1.7/-2.1): the move continues; that is a long idea, untested as a plan (owner shorts only).
- Crypto stocks ahead of BTC (residual z >= 2), short alone or hedged, 1d/5d, MSTR/COIN/MARA/RIOT/CLSK: 0 of 20 pass; several lose badly in train.
- Pairs trading, 10 most correlated coin pairs re-picked monthly, |z| >= 2: market-neutral +0.05% / -0.23% per trade (nothing). Short-only rich leg: by year it tracks the market (-5% 2020, -3.9% 2021, +2.4% 2022, -2% 2023, +3.1% 2026) = beta, not an edge.
- Regime (BTC-QQQ 60d corr >= 0.4 and QQQ under its 50-day): shorting BTC 5 days ~0 in both halves.
Conclusion: correlations are real and useful for RISK (a QQQ selloff hits crypto the same day; coins don't hedge each other), not for timing trades.

## Lead-lag deep dive: top-50 perps + 23 US stocks (2026-12-20)
Scripts: research/leadlag.py (IC map), leadlag_b.py (stocks <-> crypto, exact timing), leadlag_c.py (cost grid), leadlag_r.py (robustness),
leadlag_ls.py (rank long/short), leadlag_m.py (1-minute BTC -> alts). Universe = top 50 Binance perps by previous-30-day volume, re-picked
monthly (344 coins over time, delisted included). Discovery Dec 2023-2024, validation 2025, holdout 2026.
- RANK effect is real and stable: coins that ran ahead of the market / their 5 most correlated peers over 1-24 h do worse next 1-24 h
  (rank IC +0.02 to +0.04, t 3-11 in all three periods). This is short-term reversal, not "BTC leads, alts follow": btcgap, peergap,
  mktgap and the coin's own return all carry the same information.
- But it does NOT become money: hourly books earn +0.03% gross per trade vs 0.10% costs; rank-weighted long/short over all 50
  (daily/8h/4h rebalance, real turnover costs + funding) = noise in 2025/2026 (t -1.0 to +1.0). Fat tails (squeezes of shorted
  leaders, crashes of bought laggards) decide the P&L, not the rank.
- Short-only "short the 3 top-50 coins up most vs the top-50 average over 24 h, hold 24 h" passed the preset bar in absolute terms
  (2025 +0.81%/trade t 2.1, 2026 +0.89% t 2.4) but vs shorting the whole top 50 only +0.3% (t 1.1) both years = mostly the 2025-26
  alt decline. Risk: worst coin -196% in 24 h, worst day -40%, max drawdown -78%. BTC-hedged t 2.5/1.8/1.6. Not an edge to trade.
- US stocks -> crypto next hour: nothing (|corr| < 0.06, signs flip by period). Crypto hour -> next S&P 500 hour: +0.03 every period
  (BTC/ETH -> SPY/QQQ/MSFT) = real but ~0.01% per hour, far below costs.
- 1-minute BTC -> alts (leadlag_m.py, Binance 1m Jan 2025-Oct 2026, first 39 coins of the download, 212k coin-events after BTC 1-minute moves
  >= 0.25%): alts do catch up in BTC's direction, but by +0.01 to +0.07% gross (laggards ~ the same), under the 0.09% taker round trip.
  Pooled means that look large (+2% at 15 m after 0.5% BTC moves in 2025) come from a handful of crash days; per-day averages are
  negative in every version, short-only included (t -0.3 to -10). Maker execution would be needed AND would be adversely selected.
Conclusion of the deep dive: the lead-lag/reversal structure exists, but nothing in it pays after costs in a form the owner can trade
(short only). Biggest honest finding: crypto now moves as one asset (alts 0.8-0.93 with BTC), so several alt shorts = one big BTC bet.

## Following wallets up $1M+ on Hyperliquid (2026-12-25, research/hl_sharp_fetch.py, hl_sharp_24h.py; current scan hl_sharp_now.py)
170 random leaderboard wallets (all-time $1M+, $50K+ account, $1M-300M traded in 30 days), 144 rebuildable from fills (26 too fast). Aug 30 - Dec 25 2026, BTC ETH HYPE SOL ZEC PUMP XRP,
positions at 00:00 UTC, a wallet counts only from the day its perp profit had passed the threshold. No costs or funding. p = random date shifts.
- More wallets short than long: price fell in 24 h on 52% of 472 coin-days = any day (52%). Nothing.
- More wallets selling than buying in 24 h (3+ moves of $25K+, net selling): $1M+ group 63% fell vs 54% on any day, short +1.17% vs +0.53%, 46 cases, p 0.07. $250K+ group 57% vs 55%, 98 cases.
  HYPE 73% of 15, ETH 46% of 26 ($250K+). Gone by 7 days. Mostly buying: rose 50% vs 46%. Weak lead, several versions tried, falling market: not proven. Live record: bot/winners.py.
- Leaderboard of Dec 19 -> Dec 25: 60% of 3,552 active accounts up; top 50 by month PnL 28% up (-$31M), top 50 all-time 46%. One week only.
- Binance long/short ratios 2023-26: the majority side was right 43-50% of the time after 3 days (all accounts and "top traders"): no signal either way.

## Ten long-holding profitable wallets: their own past shorts (2026-12-25, research/hl_longterm.py)
Picked by looking back (12 of 191 wallets up $1M+ passed: 9+ months, 65%+ of months up, worst drop under half of peak profit, median hold 7+ days in 7 coins; ten largest kept), so win rates are partly built in.
CORRECTED 2026-12-26: userFills leaves out TWAP order slices, so 42 of 175 shorts whose fills don't connect are dropped (the first version counted them). 111 closed shorts of $25K+ in 9 coins: 68% won, +$9.0M after fees (no funding). By coin: SOL 13 of 14 won (+$3.0M), ETH 14 of 24 (+$2.3M), ZEC 10 of 15 (+$0.9M), BTC 16 of 26 (+$0.03M), TRUMP 4 of 7 (+$2.5M, one wallet), STRK and ADA lost money.
Fairer look, 30 days after they opened a short: price lower 62% of 100 (any day: 38-81% by coin). Few independent cases, fills capped at ~10,000 per wallet: no proof that copying them pays.
- Majority test (2026-12-26, 30 most profitable wallets with a median hold of 7+ days, 5+ in a coin, 60%+ on one side, next 30 days, stretches with missing TWAP fills skipped): right 68% of 2,265 coin-days vs 63% for the same side on any day,
  8 of 16 thirty-day periods positive, luck p 0.15; counting wallets only once up $1M: 68% vs 62%, p 0.30. 94% of cases are short majorities in a falling market. No proven edge.
- The TWAP gap also touches the earlier wallet tests built from fills (hl_sharp_*.py). bot/winners.py reads positions, so its live record is not affected.

## Do long-term winners keep winning? Picked with only what was known then (2026-12-26, research/hl_fair_fetch.py, hl_fair_test.py): FAILED
800 accounts, stratified random sample of the 26,313 on the leaderboard with $20M+ all-time volume, emptied accounts included. Rules fixed before the download (~/research-data/hl_fair/PRESET_RULES.txt).
- Cutoff 2025-12-26: 85 were up $1M+. Picked = steady (65%+ of months up, worst drop under half of peak) and slow (below-median turnover): 21. Next 12 months: 38% up (weighted 34%) vs 38% (33%) of the other 64, p 0.47. Median result $0: 10 of 21 stopped trading perps.
  Of those that kept trading, 59% vs 43% were up (11 vs 45 accounts, known only afterwards). Cutoff 2026-06-27, next 6 months: 33% of 27 vs 37% of 97, p 0.72.
- Pass mark was 60%+ up, median above 0 and p <= 0.05: none met. The ten wallets on the site look good because they were picked looking back.

## New positions of 32 profitable long-term holders (2026-12-26, research/hl_openings.py): no edge
Opened from flat to $100K+ within 7 days, priced at that day's close, against the same coin and side on any day. 7 days: right 50% of 519 vs 51%, +0.44% vs +0.38%, luck p 0.48. 30 days: 50% of 483 vs 52%, +3.82% vs +1.91%, p 0.23.
Earlier cut (30 wallets, 484 cases): shorts 54% vs 57% at 7 days, 57% vs 59% at 30; only shorts still open 3 days later looked better at 7 days (60% of 196 vs 57%, p 0.18) and that was gone at 30. Wallets were picked looking back, which should have helped them. No costs or funding.

## After $500K+ trades by profitable accounts (2026-12-26, research/hl_sharp_after.py): nothing to follow
Net $500K+ in a coin in a day by wallets already up $1M+ and up over the prior 30 days (known that day), 7 coins, Aug 28 - Dec 25 2026: 1,268 trades, 137 traders. Average change vs the same coins on any day:
- Bought: 1d -0.48% vs -0.20% (p 0.24), 3d -0.48 vs -0.72, 7d -2.40 vs -1.97, 30d -13.9 vs -12.4 (p 0.23).
- Sold: 1d -0.60% vs -0.20% (p 0.03), 3d -0.69 vs -0.70, 7d -1.96 vs -1.93, 30d -13.2 vs -12.4 (p 0.52). One of eight looks at p 0.03, gone by day 3, and buying was followed by a dip too: about the size expected by luck.

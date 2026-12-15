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

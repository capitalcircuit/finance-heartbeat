# Can we predict a stock's next 30 days? Backtest results (2026-12-11)

Scripts: `fetch_prices.py` (prices), `backtest_signals.py` (price/volume signals), `backtest_insiders.py`
(SEC Form 4 bulk data). Universe: today's 500 S&P 500 members, daily prices 2008-01 to 2026-12 (Yahoo).
Target: return over the next 21 trading days (~30 calendar days) minus the average S&P 500 stock.
Everything was chosen on 2009-2019 and judged on 2019-09 to 2026 (out-of-sample).

## Answer: not with free data, for S&P 500 stocks at 30 days
- **12 classic price signals** (12-1 and 6-1 momentum, 1-month and 1-week reversal, distance from 52-week high,
  60-day volatility, trend vs 200-day average, 20-day z-score, RSI-14, relative volume, biggest 1-day jump, sector-relative
  return): none had a rank IC with |t| >= 2 in-sample (214 monthly dates). ICs were -0.03..+0.05. The composite score
  had nothing to use.
- **10 chart setups** (oversold in an uptrend, 2.5-sd oversold, 52-week-high breakout, -20% crash, golden/death cross,
  3x-volume surges, RSI > 80, near 52-week low): beat the average stock 44-51% of the time over the next 21 days.
  Coin flips.
- **Insider buying** (20,994 open-market purchases, 4,291 events, 2012-2026): any purchase, $1M+, CEO/CFO, clusters,
  +10% stakes, buying after a drop: 45-50% beat the average stock at 21 days; no t >= 2 in either period.
  Best hint: 10%+ holders (funds) adding: +1.2% (2012-19) / +1.9% (2019-26) vs the average stock at 21 days, +7.3% at 63 days
  out-of-sample (t 2.25, n = 76). Too few cases to trust yet.
- **Longer horizons (63 and 126 days):** volatility and "far below the 52-week high" look positive, but that is what
  survivorship bias produces (stocks that crashed and left the index are missing), so they aren't real signals here.

## Why
Large U.S. stocks are heavily traded and priced efficiently; the documented edges (momentum, insider buying, post-earnings
drift) are mostly in small caps and over 6-12 months, and have shrunk since they were published.

## Not tested yet
- Post-earnings drift (needs per-stock earnings-surprise history).
- A survivorship-free universe (needs historical index membership, a paid dataset).

## Oversold S&P 500 stocks, 10 years (2016-12 to 2026-11): `backtest_oversold.py`
One event per sell-off (first day the rule is met, not met in the prior 21 trading days); bought at the NEXT close; held
21 trading days (~30 calendar days). Typical S&P 500 stock over 30 days: +1.50% average, up 57.5% of the time.

| Rule | Events | Avg 30d | Median | % up | Beat SPY | vs avg stock | t | Worst 10% |
|---|---|---|---|---|---|---|---|---|
| 5-10% below 30-day avg | 12,265 | +1.85% | +1.66% | 58.2% | 48.8% | +0.08% | 1.5 | -9.9% |
| 10-15% below 30-day avg | 5,368 | +2.28% | +2.30% | 59.7% | 49.7% | +0.35% | 3.1 | -12.7% |
| 15-20% below 30-day avg | 2,258 | +3.12% | +3.25% | 61.2% | 52.3% | +0.74% | 3.2 | -14.7% |
| 20%+ below 30-day avg | 1,064 | +3.50% | +3.59% | 60.0% | 50.6% | +0.34% | 1.5 | -15.8% |
| RSI(14) < 30 | 7,036 | +1.69% | +1.88% | 59.4% | 48.6% | -0.09% | 0.4 | -10.1% |
| RSI(14) < 20 | 1,006 | +1.62% | +2.52% | 62.1% | 51.2% | +0.12% | 0.6 | -13.9% |
| down 15%+ in 30 days | 4,490 | +2.73% | +2.81% | 60.2% | 52.7% | +0.79% | 3.3 | -12.3% |
| down 25%+ in 30 days | 1,237 | +4.81% | +4.28% | 61.4% | 52.2% | +1.30% | 2.5 | -13.6% |

Reading: deep sell-offs (15%+ in a month, or 10-20% under the 30-day average) bounced a little more than the average
stock, statistically significantly (t >= 2.5), but only beat the S&P 500 about half the time, and 1 in 10 lost another
12-16%. RSI alone had no edge. 2020 (COVID) was the exception: these signals averaged -3.7%. Survivorship bias (today's members
only) flatters exactly this kind of signal, so the true edge is smaller than shown. The site's "Signal check" uses these
numbers (`bot/signal_stats.json`); rerun the script and regenerate that file to refresh them.

## Update 2026-12-11: 1 week, 2 weeks, 30 days, and a triple check of the math
`backtest_oversold.py` now reports 5, 10 and 21 trading days for the SAME events, and writes `bot/signal_stats.json`.

| Rule | Events | Avg 1 week | Avg 2 weeks | Avg 30 days | Median 1w / 2w / 30d | Up 1w / 2w / 30d |
|---|---|---|---|---|---|---|
| Typical S&P 500 stock | | +0.35% | +0.70% | +1.48% | +0.35 / +0.69 / +1.37% | 54 / 56 / 57% |
| 5-10% below 30-day avg | 12,379 | +0.55% | +0.64% | +1.85% | +0.60 / +0.77 / +1.66% | 56 / 56 / 58% |
| 10-15% below 30-day avg | 5,412 | +0.29% | +0.34% | +2.28% | +0.52 / +1.05 / +2.30% | 54 / 56 / 60% |
| 15-20% below 30-day avg | 2,274 | -0.88% | -0.37% | +3.12% | +0.38 / +0.87 / +3.25% | 52 / 53 / 61% |
| 20%+ below 30-day avg | 1,070 | -2.85% | -1.28% | +3.50% | -1.27 / +0.08 / +3.59% | 45 / 50 / 60% |
| RSI(14) < 30 | 7,065 | +0.57% | +0.40% | +1.69% | +0.66 / +0.84 / +1.88% | 57 / 56 / 59% |
| RSI(14) < 20 | 1,007 | -0.61% | -1.20% | +1.62% | +0.43 / +0.60 / +2.52% | 54 / 53 / 62% |
| down 15%+ in 30 days | 4,523 | -0.02% | +0.27% | +2.73% | +0.72 / +1.18 / +2.81% | 55 / 56 / 60% |
| down 25%+ in 30 days | 1,246 | -1.71% | +0.07% | +4.81% | -0.11 / +1.56 / +4.28% | 50 / 55 / 61% |

(Event counts are for the 1-week horizon; 30-day counts are slightly lower because the last month can't be scored yet.)
Reading: the deeper the sell-off, the more it kept falling in the first week, and the bounce came in weeks 3-4.

Verification:
1. Code review: entry at the next close (no look-ahead), exit index checked, same events for all horizons.
2. `verify_oversold.py` recomputes everything with plain Python loops per stock (own 30-day average, own Wilder RSI,
   own cooldown, own forward returns): all 24 rows (8 rules x 3 horizons) match to the shown decimals.
3. Spot checks against raw (unadjusted) Yahoo closes fetched separately: CRM 2021-03-04 -> 04-05 +7.29%,
   APTV 2024-11-19 -> 12-19 +9.40%, INTU 2022-04-27 -> 05-11 -14.84%: exact matches.
4. Outliers: 13 daily moves > 50% since 2016, all real events (2020 oil crash, PG&E, meme spikes...). Trimming the top
   and bottom 1% changes averages by at most ~0.2 points (e.g. 15-20% below, 30 days: +3.12% -> +2.94%).

## Balance sheet x oversold (2016-12 to 2026-11): `backtest_balance.py`
Point-in-time SEC XBRL data (`fetch_balance_history.py`): on each signal day, the latest balance sheet FILED before that day
(latest quarter) and the latest fiscal-year cash flow/profit. Banks, insurers and most REITs (no current assets) are a separate
group. Same events and returns as backtest_oversold.py. Coverage: ~72-80% of stock-days have each item.

"Down 15%+ in 30 days" (4,490 events; typical stock +0.35% / +0.70% / +1.48% over 1w / 2w / 30d):

| Filter | Events | 1 week | 2 weeks | 30 days | Worst 10% (30d) |
|---|---|---|---|---|---|
| All | 4,490 | -0.02% | +0.27% | +2.73% | -12.3% |
| Strong (FCF+, profitable, debt/equity < 1, current ratio 1.2+) | 1,248 | +0.19% | +0.36% | +2.60% | -10.7% |
| Weak (fails 2+ of those 4) | 961 | -0.08% | +0.30% | +3.36% | -13.2% |
| Positive free cash flow | 3,319 | +0.26% | +0.53% | +2.84% | -11.0% |
| Negative free cash flow | 468 | -0.22% | +0.19% | +4.10% | -16.0% |
| Unprofitable last year | 569 | +0.86% | +0.66% | +4.45% | -14.8% |
| Current ratio 1.5+ | 1,847 | +0.48% | +0.67% | +3.27% | -12.2% |
| Liabilities < 50% of assets | 1,175 | +0.69% | +1.02% | +3.42% | -11.0% |
| Banks / insurers / REITs | 560 | -1.30% | -1.02% | +1.34% | -15.3% |

Reading:
- No balance-sheet filter reliably raised the AVERAGE bounce. Strong balance sheets bounced about the same as the rest
  (t < 1 vs the average stock); weak and loss-making companies bounced MORE on average, but with deeper losses in the bad
  cases (worst 10%: -15/-16% vs -11%). That is extra risk, not an edge, and survivorship bias inflates it most: loss-making
  companies that are in today's S&P 500 are, by construction, the ones that made it.
- What a strong balance sheet did do: smaller losses in the bad cases (worst 10% about 1.5-5 points better) and a less
  negative first week.
- Liquidity (current ratio 1.5+, liabilities < 50% of assets) looked better (+3.3/+3.4% vs +2.7%), but the split test kills
  it: 2016-12..2021-06 +4.0% vs +1.8%; 2021-07..2026 +2.8% vs +3.2% (no edge in the recent half).
- Banks/insurers/REITs bounced least, almost all because of 2020 (147 events, -3.5%); outside 2020 and 2023 they averaged +3.4%.

## Trading the rules as portfolios, 10 years: `backtest_portfolio.py`
Every signal bought at the next close, held 21 trading days, open positions equal-weighted, 0.10% per trade, cash when empty.
2016-12-01 .. 2026-12-11. Per-year returns:

| Strategy | Per year | Volatility | Worst drop | 2016-12..2021-06 | 2021-07..2026-12 |
|---|---|---|---|---|---|
| SPY buy and hold | +14.2% | 18% | -34% | +17.9% | +11.1% |
| Equal-weight S&P 500 (same stocks; same survivorship bias) | +17.7% | 19% | -38% | +22.6% | +13.8% |
| 10%+ below 30-day avg | +21.6% | 26% | -48% | +37.1% | +9.9% |
| down 15%+ in 30 days | +29.7% | 27% | -45% | +54.5% | +12.0% |
| down 15%+ + strong balance sheet | +9.7% | 28% | -44% | +14.0% | +6.2% |
| down 25%+ in 30 days | +36.2% | 45% | -75% | +55.5% | +21.9% |
| RSI(14) < 30 | +14.3% | 23% | -42% | | |
(+ positive FCF: 10%+ below +16.5%, down 15%+ +24.5%, down 25%+ +14.9%; + strong balance sheet: all 8-14%.)

Reading: the whole outperformance came from 2016-2021. Since mid-2021 the 10%/15% rules LOST to simply holding the same
stocks equal-weighted, with ~1.5x the volatility. Survivorship bias is largest in the early years (today's members were picked
partly for surviving and rising since then), which is exactly where the edge sits, so the early numbers are not trustworthy.
"down 25%+" still beat in the recent half, but with a -75% worst drop and -45% in 2022: not a usable strategy.
Balance-sheet filters made every portfolio WORSE (quality stocks' dips bounce less). Conclusion: no proven, tradable edge.

## RSI and trend rules as portfolios: `backtest_rsi.py`
Stocks (today's S&P 500 members, 2016-12..2026-12; benchmark = equal-weight hold of the same stocks, +17.7%/yr): every RSI rule
LOST to holding: RSI(2)<10 in an uptrend (the classic "Connors" dip rule) +10.0%/yr, RSI(2)<10 any trend +14.4%,
RSI(14)>70 momentum +10.2%, RSI(14)<30 in an uptrend -0.3%.

SPY itself, 2009-2026 (no survivorship bias; buy and hold +14.4%/yr, worst drop -34%):
| Rule | Per year | Worst drop | Time in market | Avg day in market (all days: +0.060%) |
|---|---|---|---|---|
| Above 200-day avg, else cash | +9.6% | -21% | 83% | |
| RSI(2) < 10 & above 200-day, exit when close > 5-day avg | +3.6% | -15% | 12% | +0.146% (520 days, 56% up) |
| RSI(2) < 10 any trend, same exit | +4.0% | -28% | 16% | +0.129% |
| RSI(14) < 30, exit when RSI(14) > 50 | +2.8% | -29% | 6% | +0.220% (265 days, few episodes) |
| RSI(14) > 50, else cash | +5.1% | -22% | 71% | |
Reading: on the INDEX, short-term dips really did bounce: days held after RSI(2) < 10 earned ~2.4x an average day, in both
halves (2009-17 and 2018-26). It is the one RSI effect here that survives an unbiased test. But it's only in the market 12% of
the time, so as a strategy it earned far less than simply holding. The trend filter cut the worst drop (-21% vs -34%) at the
cost of ~5 points a year. Nothing beat buy and hold on total return.

## Market dip check + trend line on SPY, 1993-2026: `backtest_market_dip.py`
SPY adjusted for dividends, 1993-01 .. 2026-12 (no survivorship bias). Dip = first day RSI(2) closes under 10; bought at the
next close.

| After an S&P 500 dip (RSI(2) < 10) | Cases | 1 day | 1 week | 2 weeks | 1 month (21d) | % up after 1 month |
|---|---|---|---|---|---|---|
| Any day (baseline) | 8,327 days | +0.05% | +0.23% | +0.45% | +0.95% | 65% |
| Dip in an uptrend (above 200-day avg) | 297 | +0.14% | +0.57% | +0.88% | +1.46% | 71% |
| Dip in a downtrend (below 200-day avg) | 166 | -0.00% | +0.38% | +0.78% | +0.95% | 58% |

Uptrend dip, 1 week, by period: 1993-2008 +0.67% (baseline +0.15%), 2009-2017 +0.44% (+0.31%), 2018-2026 +0.53% (+0.28%).
t (monthly clusters): 1 week 3.1, 2 weeks 2.9, 1 month 2.4. Worst 10% after 1 week: -1.98% or worse.
Classic exit (sell at the first close above the 5-day average): 297 trades, avg +0.48%, won 72%, held 2.6 days on average,
worst -9.9%; the same in every period (+0.56% / +0.41% / +0.44%, won 70-73%).
Downtrend dips: inconsistent (1993-2008 +0.16% after a month, 58% up), so no claim.

Trend line, every day 1993-2026:
| S&P 500 is... | Share of days | Average return per year | Swings (yearly volatility) | Next month avg | Worst 10% of months |
|---|---|---|---|---|---|
| Above its 200-day average | 77% | +12.0% | 14% | +1.02% (67% up) | -3.7% |
| Below its 200-day average | 23% | +14.1% | 30% | +0.71% (58% up) | -8.2% |
Reading: below the 200-day line, returns were NOT reliably lower (lower in 1993-2008, higher since 2009, when sharp V-shaped
rebounds happened below the line), but the market swung about twice as much and the bad months were twice as bad. It is a
risk gauge, not a sell signal.

## Perpetual futures ("perps"), 2026-12-12
Data: `fetch_perps.py` (Deribit BTC/ETH hourly funding since 2019-05; Hyperliquid 4-hour candles). Binance, Bybit and BitMEX refuse
US connections and were not used.

### Shorting meme coins after a strong run: `backtest_meme_short.py` (checked by `verify_meme_short.py`: 4 configurations match exactly)
41 Hyperliquid meme listings incl. delisted ones; short after +20% in 24 h ($1M+ volume), out after 7 days at the latest, 0.10% per
side, real hourly funding included (recomputed from the raw rows: exact match; 6 coins lack it for their first days or weeks, counted as 0). Most of the data is mid-2024 onward, a period when most meme coins fell.

| Target | Stop | Trades | Won | Avg per trade | Avg loss | Worst |
|---|---|---|---|---|---|---|
| 3% | none | 794 | 94% | +0.57% | -38% | -294% |
| 5% | none | 681 | 90% | +0.70% | -38% | -294% |
| 10% | none | 535 | 82% | +1.59% | -35% | -294% |
| 5% | 10% | 967 | 65-71% | -0.42% to +0.43% | -10% | -12% |
| 5% | 20% | 872 | 80-82% | -0.08% to +0.30% | -20% | -25% |
| 10% | 20% | 757 | 68-69% | +0.38% to +0.66% | -19% | -25% |
Ranges: stop first vs target first when one candle touches both (4-hour candles can't tell).
Yardstick, shorting the same coins at any time: target 5% no stop +0.73%, target 10% no stop +1.20%. The pump itself adds little.
Funding: shorts RECEIVED +0.02% per trade on average (5% target) and paid in 17% of trades; worst single trade -15.3%. It changes nothing.
Against the short first (5% target, no stop): +10% in 35% of trades, +20% in 20%, +50% in 5.6%, +100% in 1.8%.
Leverage (isolated, 3% target): liquidated 2x 5%, 3x 8-9%, 5x 15-19%, 10x 28-49% of trades; average result about zero at 2x, negative from 3x up.
$1,000 account, 5 slots, no stop: 10% of balance per trade -> $1,072-1,753 with a 53-69% drop on the way; 25%+ per trade -> wiped out.
Waiting for the rollover (4 h close under the previous low) did not help.

### BTC and ETH, 2019-05..2026-12: `backtest_perps.py`
- Funding carry (hold coin, short perp): BTC +7.5%/yr, ETH +5.6%/yr on average, but only +1.7% / +1.2% in the last 12 months;
  negative in 2022 (BTC -2.3%, ETH -6.1%). Ignores exchange risk.
- Extreme funding as a contrarian signal: no. After very HIGH funding prices rose MORE than usual (BTC +6.6% vs +4.0% over 30 days),
  nearly all in the first half.
- Trend (long above the average, else flat; costs + funding included), per year: BTC 50-day +43%, 28-day momentum +47%, 200-day +24%,
  vs holding +28%; ETH 50-day +67%, 28-day +57%, 200-day +42%, vs holding +34%. Worst drops -41..-68% vs -77/-80%. Every long/flat
  version beat holding in the second half; which length is best is luck. Also going SHORT below the average mostly made it worse.
- Cross-coin funding carry (Hyperliquid, 30 first-listed coins incl. delisted, 2023-05..2026-12, weekly: short the 30% with the highest
  7-day funding, long the 30% with the lowest, 0.10% per side): NO edge. Funding +21.4%/yr, price moves -29.0%, costs -8.0%, net
  -15.6%/yr (halves -43.4% / +12.0%, t -0.8), worst losing stretch -124% of one side's size. High-funding coins kept rising.

## Copying Congress trades: `backtest_congress.py` (2026-12-12)
U.S. House disclosures filed 2024-12-19 .. 2026-12-10, S&P 500 stocks, 3,758 events, 79 members, median disclosure lag 26 days. Entry: first close
after the filing date.

| Signal | Held | Cases | Avg | SPY | vs avg stock | Beat SPY | t |
|---|---|---|---|---|---|---|---|
| All buys | 1 month | 1,591 | +2.36% | +2.11% | +0.10% | 47% | 0.6 |
| All buys | 3 months | 1,538 | +6.07% | +6.17% | -0.30% | 43% | -0.5 |
| All buys | 6 months | 1,440 | +12.12% | +12.54% | -1.66% | 40% | -0.7 |
| 2+ members in 30 days | 1 month | 528 | +3.25% | +2.94% | +0.34% | 49% | 0.1 |
| $50K+ buys | 3 months | 74 | +8.67% | +6.06% | +3.53% | 51% | 0.3 |
| All sells | 1 month | 2,059 | +1.76% | +1.71% | -0.12% | 46% | -0.3 |
No reliable edge in buys, sells, clusters or large buys. Limits: two years, House only, a few members make up much of the sample
(top two = 34% of buys), today's S&P 500 members.

## Buying after a big government contract: `fetch_contracts.py`, `backtest_contracts.py` (2026-12-12)
USAspending.gov contract actions of $25M+, 2009-10 .. 2026-12: 45,220 actions, $4.7T; 53% of the dollars matched to 78 stocks listed today. Entry: first close after signing.

| Group | Held | Cases | Avg | SPY | vs SPY | Beat SPY | t | vs ITA (defense names) |
|---|---|---|---|---|---|---|---|---|
| New contracts, $25M+ | 1 month | 4,545 | +1.72% | +1.40% | +0.32% | 50% | 1.9 | +0.19% (t 2.0) |
| New contracts, $25M+ | 3 months | 4,527 | +3.92% | +3.94% | -0.02% | 49% | 0.5 | -0.39% |
| New contracts, $1B+ | 1 month | 119 | +2.68% | +1.83% | +0.85% | 53% | 0.4 | +0.77% (t 0.6) |
| Worth 1%+ of the company | 1 month | 624 | +2.54% | +1.66% | +0.88% | 55% | 3.0 | +0.56% (t 1.3) |
| Worth 5%+ of the company | 1 month | 83 | +1.31% | +1.49% | -0.19% | 55% | -0.1 | -0.06% |

No reliable edge. The "1%+" row is the best of 27 cuts, fades by month three, isn't there for the larger 5%+ awards, and shrinks against a defense ETF.
Owning the top contractors (equal weight, yearly, 2011-2026, no costs): top 10 15.0%/yr, top 20 15.2%, SPY 13.3%, ITA 14.7%, PPA 15.6%: about the same as a defense ETF, and
flattered because bought-out or failed contractors are missing. Civilian awards reach the database days later, so real entries would be slightly later than tested.

## Signals over the last 1, 3 and 5 years: `scorecard_recent.py` (2026-12-12)
Average return in the next month (21 trading days) after a signal, minus the S&P 500 (SPY), in percentage points. S&P 500 stocks, first close after the signal is public,
one case per stock per 21 days. These are the year columns on the Signal Scorecard (`bot/evidence_recent.json`; rerun the script now and then).

| Signal | 1 year | 3 years | 5 years |
|---|---|---|---|
| Down 15%+ in 30 days | +2.13 | +1.26 | +1.26 |
| RSI under 30 | +1.18 | +0.27 | +0.03 |
| Insider buying | +0.09 | +0.16 | +0.17 |
| Cluster buys (2+ officers or directors in 14 days) | -0.71 | +0.19 | +0.41 |
| House members' buys | +0.55 | | |
| Government contracts $25M+ | +1.64 | +0.31 | +0.85 |
| Any of these stocks, any day | +0.76 | +0.20 | +0.20 |

Cluster buys: 361 cases 2021-2026, 49% beat SPY, the same as any stock on any day. No edge. Today's S&P 500 members only, so all rows look a little too good.

### Shorting pumps for a quick 3%: `backtest_pump_fade.py` (2026-12-12)
171 Hyperliquid coins (majors left out), hourly candles 2026-05-17..2026-12-11, $2M+ 24 h volume, entry next hour's open, 0.15% per side, no funding.

| Short after +20% in 24 h, target 3% | Trades | Won | Avg | Avg loss | Worst |
|---|---|---|---|---|---|
| Out after 4 hours at the latest | 1,358 | 72% | -0.06% | -6.8% | -67% |
| Out after 72 hours, no stop | 799 | 94% | +1.03% (t 1.5) | -24% | -178% |
| 72 hours, stop 5% | 1,537 | 61% | -0.40% | -5.3% | -5% |
| 72 hours, stop 10% | 1,264 | 78% | -0.12% | -10.2% | -10% |
| 72 hours, stop 20% | 1,027 | 89.5% | +0.50% (t 2.4) | -18.2% | -20% |

With Hyperliquid's maintenance margin (half of 1/max leverage; most of these coins allow 3x): liquidated 1.3% of trades at 1x, 6.4% at 2x, 12.4% at 3x, 23% at 5x; average per trade
+0.5%, -1.8%, -5.6%, -13% of margin. The 20%-stop row is the best of 56 cuts and the 2024-26 meme test above found about zero for a similar rule, so it is not proof of an edge.

## 2026-12-13: earnings surprises, trend labels, public records in companies of all sizes
- Earnings surprises (`backtest_pead.py`, 25,826 reports 2013-26): top fifth of beats +0.66% vs the average stock over 63 days after costs, t 1.2 (2014-17 +0.1, 2018-21 +0.1, 2022-26 +1.7). Any beat -0.27%. No edge.
- Stock page labels (`backtest_trend_labels.py`, 152 dates 2014-26): 14 labels x 2 horizons, best t 2.0. No edge.
- Public records, ALL company sizes, one year, vs IWM after spread costs (`backtest_public_records.py`): insider buys $100K+ -0.6% a month (t -0.8), small companies -2.3%; CEO/CFO buys -1.1%; 3+ insiders -0.6%; Senate buys +1.6% (t 1.2, and +0.5% without one senator's 566 purchases); House buys -0.6%.
  New 13D stakes -6.4% in a month, but only six months of filings, 140 cases, and acquired companies have no prices in the free data, which hides the winners. Don't publish it or trade on it; retest with a year or more.
  Limits: one year is short, and tickers without prices (about 11%) are left out.

## 2026-12-13: after a big gain candle, `fetch_big_candle.py` + `backtest_big_candle.py`
919 Binance USDT perpetuals incl. delisted, hourly, 2023-12..2026-11, $2M+ traded in 24 h, entry next hour's open, 0.15% per side, real funding. Average per trade, % (t from weekly averages):

| Candle | Trades (24 h) | Short 1h | 4h | 24h | 72h | Long 24h | Long 72h |
|---|---|---|---|---|---|---|---|
| +5% to 10% | 29,541 | -0.33 | -0.49 | -0.59 (t -2.7) | -1.08 | 0.00 | +0.56 (t 1.0) |
| +10% to 20% | 6,679 | -0.24 | -0.40 | -0.51 (t -0.3) | -0.84 | -0.09 | +0.63 (t 0.6) |
| over +20% | 1,589 | -0.66 | -0.65 | -0.15 (t -0.2) | -1.26 | -0.18 | +1.38 (t 0.4) |
| any hour | 378,791 | -0.27 | -0.29 | -0.25 | -0.16 | -0.34 | -0.43 |

10%+, 24 h short: won 62%, avg win 13%, avg loss 23%; 32% ran 20%+ against it first, 10% 50%+, 3.3% doubled; shorts paid 0.79% funding on average; stops of 5-30% did not help (-0.27..-0.40%). Isolated 1x/2x/3x: wiped out 3.5% / 11% / 19%.
The Hyperliquid lead (+3.9%, 212 trades, May-Dec 2026) is confirmed for that period (+3.75% here on the same coins since May 18) but those coins lost -6.4% (2023, few trades), -2.4% (2024) and -1.2% (2025): it was the period, not an edge.
Best cut by volume ($10-50M: +0.69%, t 2.0) is one of about 40 looked at. Separate second implementation: 6,679 of 6,679 trades identical.

## 2026-12-13: well-known methods on indexes and ETFs, `backtest_methods.py`
About 40 rules and events, dividends included, 0.05% per side, T-bill interest when out. None beat simply holding by more than luck (best t of daily difference among rules without hindsight: 1.9, short VIX, see below).

| Method | Since | Per year | Holding | Worst drop | Holding |
|---|---|---|---|---|---|
| S&P 500 only above 10-month average | 1993 | 10.4% | 10.5% | -24% | -55% |
| Stocks / long bonds / gold, a third each | 2005 | 8.4-8.8% | 10.5% | -23% | -55% |
| 60% stocks, 20% Treasuries, 20% gold | 2004 | 9.6% | 10.5% | -32% | -55% |
| Sell S&P 500 puts (Cboe PUT index) | 1996 | 8.2% | 9.8% | -37% | -55% |
| 2x S&P 500 (SSO) only above 200-day average | 2006 | 13.6% | 10.8% | -40% | -55% |
| Dual momentum | 2003 | 8.9% | 10.8% | -36% | -55% |
| Top 3 sectors, 12-month | 1999 | 8.8% | 9.0% (9 sectors) | -45% | -53% |
| November to April only | 1993 | 7.8% | 10.5% | -36% | -55% |
| Last + first 3 days of the month | 1993 | 4.5% | 10.5% | -18% | -55% |
| Overnight only, 0.02% per round trip | 1993 | 4.7% (10.1% without costs) | 10.5% | -39% | -55% |

SSO rule: higher return because of leverage, not skill (Sharpe 0.59 vs 0.54, t 0.8). 90% stocks + 10% Bitcoin: 18.1% vs 12.9% since 2014, but that is hindsight about Bitcoin.
Short VIX (SVXY while VIX < VIX3M): +26% a year since 2011 but depends on the cut-off: since March 2018 +10.3% at 1.00, -0.1% at 0.95, -4.1% at 0.90 (S&P 500 13.4%); it left at the last close before an 88% two-day loss.
Fed decision day: +0.34% in 1994-2010, +0.06% since 2015 (any day +0.05%). VIX above 30 or 40, 10% and 20% drops: next-month and next-year returns positive, not different from an average period (few cases).
VIX-implied one-month range (1 sd): S&P 500 stayed inside 84% of the time (68% expected).
Checked with separate code: SPY trend 10.35% / -24.3%; thirds mix 8.43% / -23.0% (monthly rebalancing in dollars).
Prediction markets were not backtested: the Kalshi and Polymarket terms don't allow collecting their data for this.

## 2026-12-14: signals by kind of market, and insiders + Congress together, `regimes.py`
Bought at the first close after the signal is public, held 21 trading days, minus the average S&P 500 stock on the same days. t by month. Since 2011 (Congress since Dec 2024).

| Signal | All | S&P above 200-day | Below | VIX < 20 | VIX 20+ | T-bills < 2% | 2%+ |
|---|---|---|---|---|---|---|---|
| Oversold (down 15%+) | +0.81 (t 3.9) | +0.99 (3.5) | +0.58 (1.4) | +0.61 (1.7) | +0.93 (2.7) | +0.56 (3.3) | +1.09 (2.2) |
| RSI under 30 | -0.04 (0.6) | -0.16 | +0.23 | -0.13 | +0.05 | 0.00 | -0.10 |
| Chart setups | -0.12 (-1.8) | -0.05 | -1.13 (-2.5) | -0.03 | -0.61 | -0.17 (-2.2) | -0.02 |
| Insider buys | -0.16 (-1.4) | -0.33 (-2.1) | +0.56 (0.8) | -0.28 | +0.09 | -0.20 | -0.10 |
| Cluster buys | -0.02 (0.4) | -0.16 | +0.48 | -0.14 | +0.22 | -0.11 | +0.18 |
| Congress buys | -0.15 (-0.5) | -0.26 | +0.35 | -0.31 | +0.21 | - | -0.15 |

Insiders and Congress both buying within 90 days (1+ net members): 183 cases, -0.39 points after 21 days, 43% beat the average stock, t 0.7; 63 days +0.24, t 0.0. Two or more members: +0.23 (90 cases). Within 30 days: -0.82 (105 cases). No edge, small sample. Past fund moves aren't stored, so they couldn't be tested.
`backtest_congress.py` on the repaired House data: 2,487 buys, 48% beat the S&P 500 after a month (was 47% of 1,591); t 0.6, 0.1 and -0.1 after 1, 3 and 6 months.

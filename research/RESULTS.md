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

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

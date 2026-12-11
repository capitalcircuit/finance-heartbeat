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

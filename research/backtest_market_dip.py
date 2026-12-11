"""Market dip check (S&P 500 RSI(2) < 10) and trend line (above/below 200-day average), on SPY since 1993.

Usage: python research/backtest_market_dip.py [spy.csv] [out.json]
  Without a CSV, downloads SPY daily history from Yahoo (adjusted for splits and dividends) and saves it to spy.csv if given.

Dip events: the first day RSI(2) closes under 10 after being 10 or higher the day before. Bought at the NEXT close (the reading
is only known after the close), returns over 1, 5, 10, 21 trading days. Also the classic exit: sell at the first close above
the 5-day average. Compared with all days. t-stat on monthly averages (events in the same month count once).
Trend: every day, split by whether SPY closed above its 200-day average; what the next 1/21 days looked like.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HS = (1, 5, 10, 21)


def rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def tstat(x):
    x = pd.Series(x).dropna()
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float("nan")


def get_spy(path):
    if path and Path(path).exists():
        s = pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0]
        return s.dropna()
    import yfinance as yf
    h = yf.Ticker("SPY").history(period="max", auto_adjust=True)
    s = h["Close"].copy()
    s.index = s.index.tz_localize(None).normalize()
    if path:
        s.to_frame("Close").to_csv(path)
    return s


def summary(x, base=None, dates=None):
    x = pd.Series(x).dropna()
    out = dict(n=len(x), avg=x.mean(), med=x.median(), up=(x > 0).mean(), p10=x.quantile(0.10), p90=x.quantile(0.90))
    if base is not None and dates is not None:
        ex = pd.Series(x.values - base, index=dates[: len(x)])
        out["t"] = tstat(ex.groupby(ex.index.to_period("M")).mean())
    return out


def main(csv=None, out=None):
    c = get_spy(csv)
    idx = c.index
    r2 = rsi(c, 2)
    ma200, ma5 = c.rolling(200).mean(), c.rolling(5).mean()
    above = c > ma200
    valid = ma200.notna()
    dip = (r2 < 10) & (r2.shift(1) >= 10) & valid
    print(f"SPY {idx[0].date()} .. {idx[-1].date()} ({len(c)} days), adjusted for dividends\n")
    periods = [("All years", idx[0], idx[-1]), ("1993-2008", "1993-01-01", "2008-12-31"),
               ("2009-2017", "2009-01-01", "2017-12-31"), ("2018-2026", "2018-01-01", "2026-12-31")]
    res = {"period": f"{idx[200].date()} to {idx[-1].date()}", "dip": {}, "trend": {}}
    pos = np.arange(len(c))

    def fwd(H):
        return c.shift(-1 - H) / c.shift(-1) - 1            # bought next close, held H days

    print("=== MARKET DIP: RSI(2) under 10 (first day), bought next close ===")
    for label, a, b in periods:
        sl = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)) & valid.values
        print(f"\n-- {label} --")
        print(f"{'':44} {'n':>5} " + "  ".join(f"{f'{H}d avg':>8} {'%up':>4}" for H in HS))
        for name, m in (("All days (baseline)", pd.Series(sl, index=idx)),
                        ("Dip, any trend", dip & sl), ("Dip, above 200-day avg (uptrend)", dip & above & sl),
                        ("Dip, below 200-day avg (downtrend)", dip & ~above & sl)):
            cells = []
            for H in HS:
                f = fwd(H)
                base = f[sl & f.notna().values].mean()
                x = f[m & f.notna()]
                s = summary(x.values, base, x.index)
                cells.append(f"{s['avg']*100:+7.2f}% {s['up']*100:3.0f}%")
                if label == "All years":
                    res["dip"].setdefault(name, {})[str(H)] = {k: (round(float(v) * 100, 2) if k in ("avg", "med", "up", "p10", "p90") else
                                                               (int(v) if k == "n" else round(float(v), 2))) for k, v in s.items()}
            n = int(m.sum()) if name != "All days (baseline)" else int(sl.sum())
            print(f"{name:44} {n:5d} " + "  ".join(cells))
    # details for the uptrend dip over all years
    print("\nUptrend dip, all years, details:")
    sl = valid.values
    for H in HS:
        f = fwd(H); base = f[sl & f.notna().values].mean()
        x = f[dip & above & f.notna()]
        s = summary(x.values, base, x.index)
        print(f"  {H:2d} days: n {s['n']}, avg {s['avg']*100:+.2f}% (all days {base*100:+.2f}%), median {s['med']*100:+.2f}%, "
              f"up {s['up']*100:.0f}%, worst 10% {s['p10']*100:+.2f}%, best 10% {s['p90']*100:+.2f}%, t {s['t']:.1f}")
    # classic exit: first close above the 5-day average
    trades = []
    cv, m5 = c.values, ma5.values
    for i in np.nonzero((dip & above).values)[0]:
        e = i + 1
        if e >= len(c):
            continue
        for j in range(e + 1, len(c)):
            if cv[j] > m5[j]:
                trades.append((idx[i], cv[j] / cv[e] - 1, j - e))
                break
    T = pd.DataFrame(trades, columns=["date", "ret", "days"])
    print(f"\nClassic exit (sell at the first close above the 5-day average), uptrend dips: {len(T)} trades, avg {T.ret.mean()*100:+.2f}%, "
          f"median {T.ret.median()*100:+.2f}%, won {(T.ret>0).mean()*100:.0f}%, avg hold {T.days.mean():.1f} days, worst {T.ret.min()*100:+.1f}%")
    for label, a, b in periods[1:]:
        t = T[(T.date >= a) & (T.date <= b)]
        print(f"  {label}: {len(t)} trades, avg {t.ret.mean()*100:+.2f}%, won {(t.ret>0).mean()*100:.0f}%, avg hold {t.days.mean():.1f} days")
    res["classic_exit"] = dict(n=len(T), avg=round(T.ret.mean() * 100, 2), won=round((T.ret > 0).mean() * 100, 1),
                               days=round(T.days.mean(), 1))

    print("\n=== TREND LINE: S&P 500 above vs below its 200-day average (every day) ===")
    r1 = c.pct_change().shift(-1)                    # tomorrow's return
    f21 = c.shift(-21) / c - 1
    for label, a, b in periods:
        sl = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)) & valid.values
        print(f"\n-- {label} --  {'share of days':>13} {'next day avg':>12} {'per year':>8} {'day-to-day swings/yr':>20} {'next 21d avg':>12} {'%up':>4} {'worst 10%':>9}")
        for name, m in (("Above 200-day avg", above), ("Below 200-day avg", ~above)):
            k = m.values & sl
            d, f = r1[k].dropna(), f21[k].dropna()
            row = dict(share=k.sum() / sl.sum(), day=d.mean(), yr=(1 + d.mean()) ** 252 - 1, vol=d.std() * np.sqrt(252),
                       f21=f.mean(), up21=(f > 0).mean(), p10=f.quantile(0.1))
            if label == "All years":
                res["trend"][name] = {k2: round(float(v) * 100, 2) for k2, v in row.items()}
            print(f"{name:22} {row['share']*100:12.0f}% {row['day']*100:+11.3f}% {row['yr']*100:+7.1f}% {row['vol']*100:19.1f}% "
                  f"{row['f21']*100:+11.2f}% {row['up21']*100:3.0f}% {row['p10']*100:+8.2f}%")
    if out:
        json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])

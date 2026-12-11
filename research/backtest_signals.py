"""Which price/volume signals predict a stock's next ~30 days (21 trading days), and how sharply?

Usage: python research/backtest_signals.py prices.pkl [out.json]
  prices.pkl comes from research/fetch_prices.py (current S&P 500 members, ~7 years of daily bars).

Method
- Target: the stock's 21-trading-day forward return minus the equal-weight average of all stocks that day
  (cross-sectional excess). This asks "which stocks beat the others", which is what a stock signal should answer,
  and it removes most of the market's up/down noise. Hit rates vs SPY are reported too.
- Factors: rank IC (Spearman correlation of the factor with the forward excess return) on non-overlapping
  monthly dates; t = mean IC / sd * sqrt(n). Top-minus-bottom decile spread.
- Events (setups like "oversold in an uptrend"): sampled weekly; average excess per date cohort, t-stat across
  dates (so many stocks firing on the same crash day count once).
- Walk-forward honesty: everything is chosen on the first 60% of dates (in-sample) and judged on the last 40%
  (out-of-sample), which the choice never saw.
Caveats printed with the results: survivorship (today's members only), no trading costs, Yahoo data.
"""
import json
import pickle
import sys

import numpy as np
import pandas as pd

H = int(__import__("os").environ.get("BT_H", "21"))  # forward horizon in trading days (~30 calendar days)
WARM = 260      # bars needed before the first signal (52-week high, 12-month momentum)
IS_FRAC = 0.6


def load(path):
    d = pickle.load(open(path, "rb"))
    P = d["prices"]
    spy = P.pop("SPY")
    idx = spy.index
    C = pd.DataFrame({s: f["Close"] for s, f in P.items()}).reindex(idx)
    V = pd.DataFrame({s: f["Volume"] for s, f in P.items()}).reindex(idx)
    sec = pd.Series({s: d["info"][s]["sector"] for s in C.columns})
    return C, V, spy["Close"], sec


def rsi(C, n=14):
    d = C.diff()
    up, dn = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def features(C, V, sec):
    R = C.pct_change(fill_method=None)
    F = {
        "mom_12_1": C.shift(21) / C.shift(252) - 1,          # 12-month momentum, skipping the last month
        "mom_6_1": C.shift(21) / C.shift(126) - 1,
        "rev_1m": C / C.shift(21) - 1,                         # last month's return (short-term reversal)
        "rev_1w": C / C.shift(5) - 1,
        "hi_52w": C / C.rolling(252).max() - 1,                # distance from 52-week high
        "vol_60d": R.rolling(60).std(),                        # realized volatility (low-vol anomaly)
        "trend_200d": C / C.rolling(200).mean() - 1,
        "z_20d": (C - C.rolling(20).mean()) / C.rolling(20).std(),
        "rsi_14": rsi(C),
        "relvol_5_60": V.rolling(5).mean() / V.rolling(60).mean(),
        "max_1d_1m": R.rolling(21).max(),                      # lottery effect
    }
    # sector-relative last month: return minus the sector's median return
    r1 = F["rev_1m"]
    med = pd.DataFrame({s: r1[sec.index[sec == s]].median(axis=1) for s in sec.unique()})
    F["rev_1m_vs_sector"] = r1 - med[sec.reindex(r1.columns).values].set_axis(r1.columns, axis=1)
    return F, R


def spearman_rows(a, b):
    """Row-wise Spearman correlation between two aligned DataFrames."""
    ra, rb = a.rank(axis=1), b.rank(axis=1)
    m = ra.notna() & rb.notna()
    ra, rb = ra.where(m), rb.where(m)
    ra, rb = ra.sub(ra.mean(axis=1), axis=0), rb.sub(rb.mean(axis=1), axis=0)
    return (ra * rb).sum(axis=1) / np.sqrt((ra ** 2).sum(axis=1) * (rb ** 2).sum(axis=1))


def tstat(x):
    x = pd.Series(x).dropna()
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else float("nan")


def decile_spread(f, y):
    q = f.rank(axis=1, pct=True)
    top, bot = y.where(q > 0.9).mean(axis=1), y.where(q <= 0.1).mean(axis=1)
    return top - bot, top, bot


def main(path, out=None):
    C, V, spy, sec = load(path)
    F, R = features(C, V, sec)
    fwd = C.shift(-H) / C - 1
    xs = fwd.sub(fwd.mean(axis=1), axis=0)                 # excess vs the average stock
    spy_fwd = spy.shift(-H) / spy - 1
    vs_spy = fwd.sub(spy_fwd, axis=0)

    n = len(C)
    monthly = C.index[WARM:n - H:H]                        # non-overlapping 21-day steps
    weekly = C.index[WARM:n - H:5]
    split = monthly[int(len(monthly) * IS_FRAC)]
    print(f"Data {C.index[0].date()} .. {C.index[-1].date()}, {C.shape[1]} stocks, horizon {H} trading days")
    print(f"Monthly dates: {len(monthly)} ({monthly[0].date()} .. {monthly[-1].date()}); out-of-sample from {split.date()}\n")

    # ---------- 1) single factors ----------
    res = {}
    print(f"{'factor':18} {'IC is':>7} {'t is':>6} {'IC oos':>7} {'t oos':>6} {'D10-D1 is':>10} {'D10-D1 oos':>11}")
    for k, f in F.items():
        ic = spearman_rows(f.loc[monthly], xs.loc[monthly])
        sp, _, _ = decile_spread(f.loc[monthly], xs.loc[monthly])
        a, b = ic[ic.index < split], ic[ic.index >= split]
        sa, sb = sp[sp.index < split], sp[sp.index >= split]
        res[k] = dict(ic_is=a.mean(), t_is=tstat(a), ic_oos=b.mean(), t_oos=tstat(b), spr_is=sa.mean(), spr_oos=sb.mean())
        r = res[k]
        print(f"{k:18} {r['ic_is']:+7.3f} {r['t_is']:+6.2f} {r['ic_oos']:+7.3f} {r['t_oos']:+6.2f} {r['spr_is']*100:+9.2f}% {r['spr_oos']*100:+10.2f}%")

    # ---------- 2) composite score, weights chosen in-sample only ----------
    chosen = {k: np.sign(r["ic_is"]) * min(abs(r["t_is"]), 4) for k, r in res.items() if abs(r["t_is"]) >= 2}
    print(f"\nComposite uses (in-sample |t| >= 2): " + ", ".join(f"{k} {w:+.1f}" for k, w in chosen.items()))
    Z = None
    for k, w in chosen.items():
        z = (F[k].rank(axis=1, pct=True) - 0.5) * w
        Z = z if Z is None else Z.add(z, fill_value=0)
    score = Z.rank(axis=1, pct=True) if Z is not None else None

    cal = {}
    if score is not None:
        ic = spearman_rows(score.loc[monthly], xs.loc[monthly])
        a, b = ic[ic.index < split], ic[ic.index >= split]
        print(f"Composite IC: in-sample {a.mean():+.3f} (t {tstat(a):+.2f}), OUT-OF-SAMPLE {b.mean():+.3f} (t {tstat(b):+.2f})")
        # calibration on out-of-sample weekly dates: what each score bucket did next
        wo = [d for d in weekly if d >= split]
        s, y, ys = score.loc[wo], xs.loc[wo], vs_spy.loc[wo]
        buckets = [(0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .6), (.6, .8), (.8, .9), (.9, .95), (.95, 1.0001)]
        print(f"\nOut-of-sample, by composite score bucket (weekly samples, next {H} trading days):")
        print(f"{'bucket':>10} {'n':>7} {'avg vs avg stock':>17} {'beat avg stock':>15} {'avg vs SPY':>11} {'beat SPY':>9} {'t(dates)':>9}")
        for lo, hi in buckets:
            m = (s > lo) & (s <= hi)
            per_date = y.where(m).mean(axis=1)
            yy, zz = y.where(m).stack().dropna(), ys.where(m).stack().dropna()
            row = dict(n=int(m.sum().sum()), ex=float(yy.mean()), hit=float((yy > 0).mean()), ex_spy=float(zz.mean()),
                       hit_spy=float((zz > 0).mean()), t=tstat(per_date))
            cal[f"{lo:.2f}-{min(hi, 1):.2f}"] = row
            print(f"{lo*100:4.0f}-{min(hi,1)*100:3.0f}% {row['n']:7d} {row['ex']*100:+16.2f}% {row['hit']*100:14.1f}% {row['ex_spy']*100:+10.2f}% {row['hit_spy']*100:8.1f}% {row['t']:+9.2f}")

    # ---------- 3) event setups ----------
    sma50, sma200 = C.rolling(50).mean(), C.rolling(200).mean()
    above = sma50 > sma200
    vol1 = V / V.rolling(60).mean()
    r1d = R
    mom_hi = F["mom_12_1"].rank(axis=1, pct=True) > 0.8
    E = {
        "oversold_in_uptrend (RSI<30, above 200d avg)": (F["rsi_14"] < 30) & (F["trend_200d"] > 0),
        "deep_oversold (2.5 sd below 20d avg)": F["z_20d"] < -2.5,
        "breakout (at 52w high + top-20% momentum)": (F["hi_52w"] >= -0.01) & mom_hi,
        "crash (-20% in a month)": F["rev_1m"] < -0.20,
        "golden_cross (50d crossed above 200d, last 5d)": above & ~above.shift(5).fillna(False).astype(bool),
        "death_cross (50d crossed below 200d, last 5d)": ~above & above.shift(5).fillna(False).astype(bool) & sma200.notna(),
        "volume_surge_up (3x volume, +5% day)": (vol1 > 3) & (r1d > 0.05),
        "volume_surge_down (3x volume, -5% day)": (vol1 > 3) & (r1d < -0.05),
        "overbought (RSI>80)": F["rsi_14"] > 80,
        "near_52w_low (within 2%)": C / C.rolling(252).min() - 1 < 0.02,
    }
    ev = {}
    print(f"\nEvent setups (weekly samples; excess vs the average stock over the next {H} trading days):")
    print(f"{'setup':50} {'n is':>6} {'avg is':>7} {'hit is':>7} {'t is':>6} | {'n oos':>6} {'avg oos':>8} {'hit oos':>8} {'t oos':>6} {'vs SPY oos':>10}")
    for k, m in E.items():
        m = m.loc[weekly].fillna(False).astype(bool)
        row = {}
        for part, dates in (("is", [d for d in weekly if d < split]), ("oos", [d for d in weekly if d >= split])):
            mm = m.loc[dates]
            y, ys = xs.loc[dates].where(mm), vs_spy.loc[dates].where(mm)
            yy = y.stack().dropna()
            row[part] = dict(n=int(mm.sum().sum()), ex=float(yy.mean()) if len(yy) else float("nan"),
                             hit=float((yy > 0).mean()) if len(yy) else float("nan"), t=tstat(y.mean(axis=1)),
                             ex_spy=float(ys.stack().dropna().mean()) if len(yy) else float("nan"),
                             hit_spy=float((ys.stack().dropna() > 0).mean()) if len(yy) else float("nan"))
        ev[k] = row
        a, b = row["is"], row["oos"]
        print(f"{k:50} {a['n']:6d} {a['ex']*100:+6.2f}% {a['hit']*100:6.1f}% {a['t']:+6.2f} | {b['n']:6d} {b['ex']*100:+7.2f}% {b['hit']*100:7.1f}% {b['t']:+6.2f} {b['ex_spy']*100:+9.2f}%")

    print("\nCaveats: today's S&P 500 members only (survivorship flatters past winners), no trading costs, "
          "Yahoo prices; 'hit' = share of cases that beat the comparison.")
    if out:
        json.dump({"horizon": H, "split": str(split.date()), "start": str(C.index[0].date()), "end": str(C.index[-1].date()),
                   "factors": res, "weights": chosen, "calibration": cal, "events": ev}, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

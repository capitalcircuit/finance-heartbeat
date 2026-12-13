"""Well-known investing and trading methods on indexes and ETFs (no survivorship problem), after costs, vs simply holding.
Run: python research/backtest_methods.py   Data: Yahoo (dividend-adjusted), Federal Reserve meeting dates. Signals use closes up to day t; the position earns day t+1 on."""
import re, sys, urllib.request, warnings
from pathlib import Path
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
COST = 0.0005   # per side: half spread + slippage for liquid ETFs
H = Path(__file__).with_name("methods_data"); H.mkdir(exist_ok=True)
T = "SPY QQQ IWM EFA EEM TLT IEF SHY AGG GLD DBC VNQ XLB XLE XLF XLI XLK XLP XLU XLV XLY SSO SVXY BTC-USD ^PUT ^SP500TR ^GSPC ^VIX ^VIX3M ^IRX".split()
f = H / "px.pkl"
if not f.exists():
    pd.to_pickle(yf.download(T, period="max", progress=False, auto_adjust=True), f)
D = pd.read_pickle(f); C, O = D["Close"], D["Open"]
days = C["SPY"].dropna().index; C, O = C.reindex(days), O.reindex(days)
R = C.pct_change(fill_method=None); cash = (C["^IRX"].ffill() / 100 / 252).shift(1)


def fomc():
    p = H / "fomc.txt"
    if p.exists():
        return pd.DatetimeIndex(p.read_text().split())
    out = []; get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf8", "ignore")
    B = "https://www.federalreserve.gov/"
    # scheduled meetings = days with a policy statement; unscheduled ones are flagged on the pages and dropped
    mon = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
    short = {m[:3]: i for m, i in mon.items()}
    def add(y, m, d):
        m = re.split(r"[/-]", m); d = re.findall(r"\d+", d); out.append(f"{y}-{short[m[-1].strip()[:3]]:02d}-{int(d[-1]):02d}")
    for y in range(1994, 2021):
        t = get(f"{B}monetarypolicy/fomchistorical{y}.htm")
        for m, d, kind in re.findall(r"<h5[^>]*>\s*([A-Z][a-z]+(?:/[A-Z][a-z]+)?)\s+([\d\-–]+(?:\s*-\s*[A-Z][a-z]+\s+\d+)?)[^<]*?(Meeting|Conference Call|\(unscheduled\)|\(cancelled\))", t):
            if kind == "Meeting": add(y, m, d)
    t = get(f"{B}monetarypolicy/fomccalendars.htm")
    for y, blk in re.findall(r"(\d{4}) FOMC Meetings</a></h4>(.*?)(?=\d{4} FOMC Meetings</a></h4>|$)", t, re.S):
        if int(y) > 2020:
            for m, d in re.findall(r"fomc-meeting__month[^>]*><strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<", blk, re.S):
                if "unscheduled" not in d and "notation" not in d and "cancel" not in d: add(int(y), m, d)
    out = sorted(set(out)); p.write_text("\n".join(out)); return pd.DatetimeIndex(out)


def stats(r, c):
    r = r.dropna(); n = len(r) / 252; e = (1 + r).cumprod(); x = r - c.reindex(r.index).fillna(0)
    return (e.iloc[-1] ** (1 / n) - 1) * 100, r.std() * 252 ** .5 * 100, x.mean() / x.std() * 252 ** .5, (e / e.cummax() - 1).min() * 100


def show(name, w, bench="SPY", start=None, rets=None, cost=COST):
    """w: weights decided at the close of day t (DataFrame or Series named by ticker); the rest sits in T-bills."""
    if rets is None:
        w = w.to_frame() if isinstance(w, pd.Series) else w
        first = max([w.dropna(how="all").index[0]] + [pd.Timestamp(start)] * bool(start)); w = w.fillna(0); rr = R[w.columns]
        held = w.shift(1).fillna(0); r = (held * rr.fillna(0)).sum(axis=1) + (1 - held.sum(axis=1)) * cash.fillna(0) - w.diff().abs().sum(axis=1).shift(1).fillna(0) * cost
        r = r[r.index > first]; turn = w.diff().abs().sum(axis=1)[r.index].sum() / 2 / (len(r) / 252)
    else:
        r, turn = rets.dropna(), np.nan
    b = (R[bench] if isinstance(bench, str) else bench).reindex(r.index).fillna(0); mid = r.index[len(r) // 2]
    a, v, s, dd = stats(r, cash); ba, bv, bs, bd = stats(b, cash); h = [stats(q, cash) for q in (r[:mid], r[mid:])]; hb = [stats(q, cash) for q in (b[:mid], b[mid:])]
    d = (r - b); t = d.mean() / d.std() * len(d) ** .5 if d.std() else 0
    print(f"{name:44s}{str(r.index[0])[:7]} {a:6.1f} {v:5.1f} {s:5.2f} {dd:6.1f} | {ba:5.1f} {bs:5.2f} {bd:6.1f} | {h[0][0]:5.1f}/{hb[0][0]:5.1f} {h[1][0]:5.1f}/{hb[1][0]:5.1f} | {h[0][2]:5.2f}/{hb[0][2]:5.2f} {h[1][2]:5.2f}/{hb[1][2]:5.2f} | {t:5.1f} {turn:5.1f}")
    return r


def event(name, mask, hold_ret, base):
    x, b = hold_ret[mask].dropna() * 100, base.dropna() * 100; mid = b.index[len(b) // 2]
    for lab, q in (("all", slice(None)), ("1st half", slice(None, mid)), ("2nd half", slice(mid, None)), ("since 2015", slice("2015", None))):
        y, z = x[q], b[q]; t = (y.mean() - z.mean()) / (y.std() / len(y) ** .5) if len(y) > 2 else 0
        print(f"  {name:40s}{lab:11s} n={len(y):5d}  avg {y.mean():+.3f}%  up {100 * (y > 0).mean():3.0f}%  any day {z.mean():+.3f}%  t {t:+.1f}  worst {y.min():+.1f}%")


if __name__ == "__main__":
    print(f"{'':44s}since     yearly%  vol sharpe  drop | hold%  sharpe drop | yearly 1st half, 2nd half (method/hold) | sharpe 1st, 2nd half | t of daily difference, turnover/yr")
    me = pd.Series(days, days).groupby(days.to_period("M")).max().values     # month ends
    me = me[:-1] if days[-1].month == pd.Timestamp(me[-1]).month and (days[-1] + pd.offsets.BDay()).month == days[-1].month else me
    monthly = lambda W: W.loc[me].reindex(days).ffill()
    ma = lambda s, n: C[s].rolling(n).mean()
    P = C.ffill()
    # income from options
    show("Sell S&P 500 puts monthly (Cboe PUT index)", None, "^SP500TR", rets=R["^PUT"]["1996-08-05":])
    show("Sell puts, less 0.5%/yr real-fund cost", None, "^SP500TR", rets=R["^PUT"]["1996-08-05":] - .005 / 252)
    show("Short VIX futures always (SVXY)", pd.Series(1.0, C["SVXY"].dropna().index, name="SVXY").reindex(days))
    show("Short VIX only when VIX < 3-month VIX", (C["^VIX"] < C["^VIX3M"]).astype(float).where(C["SVXY"].notna()).rename("SVXY"))
    # trend
    for s in ("SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "GLD", "DBC", "VNQ", "BTC-USD"):
        show(f"{s}: hold only above 10-month average", monthly((P[s] > P[s].rolling(210).mean()).astype(float).where(P[s].rolling(210).mean().notna())).rename(s), s)
    show("SPY 50/200-day golden cross", (ma("SPY", 50) > ma("SPY", 200)).astype(float).where(ma("SPY", 200).notna()).rename("SPY"))
    show("2x S&P (SSO) only above 200-day average", (C["SPY"] > ma("SPY", 200)).astype(float).where(C["SSO"].notna()).rename("SSO"))
    five = ["SPY", "EFA", "IEF", "VNQ", "DBC"]; ok = P[five].rolling(210).mean().notna().all(axis=1)
    show("5 asset classes, each above 10-month avg", monthly(((P[five] > P[five].rolling(210).mean()) * .2).where(ok)))
    seven = ["SPY", "EFA", "EEM", "TLT", "GLD", "DBC", "VNQ"]; m12 = P[seven].pct_change(252, fill_method=None); vol = R[seven].rolling(63).std() * 252 ** .5; ok = m12.notna().all(axis=1)
    show("7 asset trend, sized by volatility", monthly(((m12 > 0) * (.10 / vol)).clip(upper=.35).where(ok).pipe(lambda w: w.div(w.sum(axis=1).clip(lower=1), axis=0))))
    # momentum
    a, b = P["SPY"].pct_change(252, fill_method=None), P["EFA"].pct_change(252, fill_method=None); rf = P["SHY"].pct_change(252, fill_method=None); W = pd.DataFrame(0.0, days, ["SPY", "EFA", "AGG"])
    W["SPY"] = ((a >= b) & (a > rf)) * 1.0; W["EFA"] = ((b > a) & (a > rf)) * 1.0; W["AGG"] = (a <= rf) * 1.0
    show("Dual momentum (U.S./world stocks/bonds)", monthly(W.where(b.notna() & rf.notna() & P["AGG"].notna())))
    sec = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split(); eq = monthly(pd.DataFrame(1 / 9, days, sec).where(P[sec].notna().all(axis=1)))
    eqr = (eq.shift(1) * R[sec]).sum(axis=1)
    for L in (63, 126, 252):
        k = P[sec].pct_change(L, fill_method=None); show(f"Top 3 sectors by {L // 21}-month return", monthly((k.rank(axis=1, ascending=False) <= 3) / 3).where(k.notna().all(axis=1)), eqr)
    k = P[sec].pct_change(21, fill_method=None); show("Bottom 3 sectors by 1-month return", monthly((k.rank(axis=1) <= 3) / 3).where(k.notna().all(axis=1)), eqr)
    # mixes
    mix = lambda L, start: monthly(pd.DataFrame({s: float(x) for s, x in L.items()}, days).where(P[list(L)].notna().all(axis=1)))
    show("60% stocks, 40% Treasuries (IEF)", mix({"SPY": .6, "IEF": .4}, 0)); show("Stocks, long bonds, gold: a third each", mix({"SPY": 1 / 3, "TLT": 1 / 3, "GLD": 1 / 3}, 0)); show("60% stocks, 20% Treasuries, 20% gold", mix({"SPY": .6, "IEF": .2, "GLD": .2}, 0))
    show("90% stocks, 10% Bitcoin", mix({"SPY": .9, "BTC-USD": .1}, 0))
    v = R["SPY"].rolling(21).std() * 252 ** .5; show("SPY sized to steady 12% volatility, max 1x", monthly((.12 / v).clip(upper=1).rename("SPY")))
    # calendar and time of day
    nth = pd.Series(days, days).groupby(days.to_period("M")).cumcount(); last = pd.Series(days, days).groupby(days.to_period("M")).cumcount(ascending=False)
    turn = ((last == 0) | (nth <= 2)); show("SPY only last + first 3 days of the month", turn.shift(-1).fillna(False).astype(float).rename("SPY"))
    show("SPY only November to April", pd.Series(np.isin(days.month, [11, 12, 1, 2, 3, 4]), days).shift(-1).fillna(False).astype(float).rename("SPY"))
    on, intr = O["SPY"] / C["SPY"].shift(1) - 1, C["SPY"] / O["SPY"] - 1
    q = D["Close"]["SPY"].reindex(days)
    show("SPY overnight only, no costs", None, rets=on); show("SPY overnight only, 0.02% round trip", None, rets=on - .0002); show("SPY daytime only, no costs", None, rets=intr)
    print("\nSingle events (S&P 500, SPY with dividends)")
    F = fomc(); F = F[(F >= days[0]) & (F <= days[-1])]; on_f = pd.Series(days.isin(F), days); print("  Fed meetings:", len(F), F[0].date(), F[-1].date(), "not on a trading day:", (~F.isin(days)).sum())
    event("Day before a Fed decision", on_f.shift(-1).fillna(False).astype(bool), R["SPY"], R["SPY"]); event("Fed decision day", on_f, R["SPY"], R["SPY"]); event("Day after", on_f.shift(1).fillna(False).astype(bool), R["SPY"], R["SPY"])
    f21 = C["SPY"].shift(-21) / C["SPY"] - 1
    for lo in (30, 40):
        x = C["^VIX"] > lo; x = x & ~x.shift(1).rolling(21).max().fillna(0).astype(bool); event(f"VIX closes above {lo}: next month", x, f21, f21)
    gap = pd.Series(days, days).diff().shift(-1).dt.days
    dd = C["SPY"] / C["SPY"].cummax() - 1
    for k, lab in ((-.1, "10%"), (-.2, "20%")):
        x = (dd <= k) & (dd.shift(1) > k); x = x & ~x.shift(1).rolling(63).max().fillna(0).astype(bool); y = C["SPY"].shift(-252) / C["SPY"] - 1; event(f"Down {lab} from the high: next year", x, y, y)
    print("\nOptions-implied range vs what happened (S&P 500, VIX, 21 trading days)")
    g = C["^GSPC"].ffill(); m = g.shift(-21) / g - 1; s = C["^VIX"].ffill() / 100 * (30 / 365) ** .5; z = (m / s).dropna()
    for lab, q in (("1993-2009", slice(None, "2009")), ("2010-2026", slice("2010", None)), ("all", slice(None))):
        y = z[q]; print(f"  {lab}: inside the 1-sd range {100 * (y.abs() <= 1).mean():.0f}% (theory 68), above {100 * (y > 1).mean():.0f}%, below {100 * (y < -1).mean():.0f}%, beyond 2 sd down {100 * (y < -2).mean():.1f}%")

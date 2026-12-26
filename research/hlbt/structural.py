"""Structural edges of RULES_STRUCT.md on Hyperliquid's stock / index / commodity perps, plus the house vault.   PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/structural.py"""
import sys, multiprocessing; from engine import *
import time as time_
SD = R / "hl_data_stocks"; META = json.loads((SD / "_meta.json").read_text()); fn = lambda c: c.replace(":", "_")
SPLIT = []
def unsplit(d, name=""):
    """these perps trade round the clock, so an open 40%+ away from the last close is a share split: earlier prices are rescaled (volume in $ unchanged)"""
    for i in range(1, len(d)):
        q = d[i][1] / d[i - 1][4]
        if q < .6 or q > 1.67:
            if name: SPLIT.append((name, time_.strftime("%F", time_.gmtime(d[i][0] / 1000)), round(q, 3)))
            for r in d[:i]: r[1:5] = [x * q for x in r[1:5]]; r[5] /= q
    return d
def loads():
    F = {k: {} for k in "ohlcv"}; FU = {}; PR = {}
    for m in META:
        p = SD / f"{fn(m['name'])}.daily.json"; d = json.loads(p.read_text()) if p.exists() else []
        if len(d) < 25: continue
        d = unsplit(d, m["name"])
        i = pd.to_datetime([r[0] for r in d], unit="ms")
        for j, k in enumerate("ohlc", 1): F[k][m["name"]] = pd.Series([r[j] for r in d], index=i)
        F["v"][m["name"]] = pd.Series([r[5] * r[4] for r in d], index=i); q = SD / f"{fn(m['name'])}.fund.json"
        if q.exists():
            z = json.loads(q.read_text()); t = pd.to_datetime([int(k) * H for k in z], unit="ms"); FU[m["name"]] = pd.Series([v[0] for v in z.values()], index=t).sort_index(); PR[m["name"]] = pd.Series([v[1] for v in z.values()], index=t).sort_index()
    X = {k: pd.DataFrame(v).sort_index() for k, v in F.items()}; ix = pd.date_range(X["c"].index[0], X["c"].index[-1]); X = {k: v.reindex(ix) for k, v in X.items()}; cols = X["c"].columns
    n = pd.DataFrame({c: s.resample("1D").count() for c, s in FU.items()}).reindex(index=ix, columns=cols).fillna(0); base = 6.25e-6                     # their resting rate is 5.5% a year
    X["f"] = pd.DataFrame({c: s.resample("1D").sum() for c, s in FU.items()}).reindex(index=ix, columns=cols).fillna(0) + (24 - n.clip(upper=24)) * base; X["fn"] = n; X["known"] = n.rolling(7).sum() >= 140
    v = X["v"].rolling(30, min_periods=15).mean(); X["u"] = (v >= 1e6) & (X["c"].notna().cumsum() >= 20) & X["c"].notna(); X["v30"] = v; X["FU"] = FU; X["PR"] = PR; return X
X = loads(); O, C, U = X["o"], X["c"], X["u"]; ix = C.index; nU = U.sum(axis=1); S0 = nU[nU >= 10].index[0]; E0 = ix[-1]; MID = S0 + (E0 - S0) / 2; MID = MID.normalize(); PS = {"first half": (S0, MID), "second half": (MID + pd.Timedelta(days=1), E0)}
LEV = {"SOXL": ("SMH", 3), "SOXS": ("SMH", -3), "KORU": ("EWY", 3), "SNXX": ("SNDK", 2), "TQQQ": ("XYZ100", 3), "SQQQ": ("XYZ100", -3)}; days = lambda k=1: [d for d in ix[ix >= S0]][::k]; zero = lambda: pd.Series(0., index=C.columns)
def rank(score, frac=.2, low=False, legs="ls", every=7, need=None):
    W = {}
    for d in days(every):
        s = score.loc[d][U.loc[d] & (need.loc[d] if need is not None else True)].dropna().sort_values(ascending=low); w = zero()
        if len(s) >= 10:
            n = max(1, round(len(s) * frac)); g = .5 if legs == "ls" else 1.
            if "l" in legs: w[s.index[:n]] += g / n
            if "s" in legs: w[s.index[-n:]] -= g / n
        W[d] = w
    return W
def weekend(q=.01, side=-1, only=None):
    W = {}
    for d in days():
        if d.dayofweek == 6:
            m = (C.loc[d] / C.shift(2).loc[d] - 1).where(U.loc[d]).dropna(); s = m[m.abs() > q]; w = zero()
            if len(s): w[s.index] = side * np.sign(s) / max(len(s), 10)
            W[d] = w
        elif d.dayofweek == 0: W[d] = zero()
    return W
def trend(n=28, short=True):
    vol = C.pct_change(fill_method=None).rolling(20, min_periods=10).std(); z = (np.sign(C / C.shift(n) - 1).clip(lower=None if short else 0) * (.4 / (vol * math.sqrt(365))).clip(upper=1.5)).where(U).fillna(0); return {d: z.loc[d] / max(int(U.loc[d].sum()), 10) for d in days(7)}
def yld(thr=.10, k=7):
    """short perp + own the stock; price moves cancel (checked against the premium), so: funding on the position minus costs, on capital 2x"""
    f = X["f"].where(X["fn"] >= 20); a = f.rolling(k).mean() * 365; on = ((a > thr) & U).shift(1).fillna(False).astype(bool); n = on.sum(axis=1).clip(lower=5); w = on.div(n, axis=0) / 2; ch = w.diff().abs().sum(axis=1).fillna(0); pr = pd.DataFrame({c: s.resample("1D").last() for c, s in X["PR"].items()}).reindex(index=ix, columns=C.columns)
    s = pd.DataFrame({"price": -(pr.diff().fillna(0) * w).sum(axis=1), "fund": (f.fillna(0) * w).sum(axis=1), "cost": -ch * (TAKER + .0005), "turn": ch * 2, "gross": w.sum(axis=1)}); s["net"] = s.price + s.fund + s.cost; s = s[s.index >= S0]
    return {"s": s, "t": pd.DataFrame(columns=["coin", "side", "a", "b", "net"]), "coin": None, "day": 1., "ix": s.index}
def twins(thr=.05):
    by = {}
    for c in C.columns: by.setdefault(c.split(":")[1], []).append(c)
    P = [v for v in by.values() if len(v) > 1]; W = {}; cur = {}
    a = X["f"].where(X["fn"] >= 20).rolling(7).mean() * 365; vv = X["v"].rolling(7).mean()
    for d in days():
        new = {}
        for v in P:
            q = a.loc[d, [c for c in v if vv.at[d, c] >= 2.5e5]].dropna().sort_values()
            if len(q) > 1 and abs(C.at[d, q.index[0]] / C.at[d, q.index[-1]] - 1) < .03:
                k = (q.index[0], q.index[-1]); g = q.iloc[-1] - q.iloc[0]
                if g > thr or (k in cur and g > 0): new[k] = 1
        if new != cur or not W:
            w = zero(); m = max(len(new), 5)
            for a_, b_ in new: w[a_] += .5 / m; w[b_] -= .5 / m
            W[d] = w; cur = new
    return W
def lev(mode="hedged"):
    W = {}; have = {c.split(":")[1]: c for c in C.columns if c.startswith("xyz:")}
    for d in days(7):
        w = zero(); on = lambda c: c in have and np.isfinite(C.at[d, have[c]]) and X["v"].rolling(7).mean().at[d, have[c]] >= 2.5e5
        if mode == "pair":
            for a, b in (("SOXL", "SOXS"), ("TQQQ", "SQQQ")):
                if on(a) and on(b): w[have[a]] -= .25; w[have[b]] -= .25
        else:
            for a, (b, k) in LEV.items():
                if on(a) and on(b): w[have[a]] -= .1; w[have[b]] += .1 * k
        W[d] = w
    return W
Q = {}
def fam(n, f, vs={}, **k):
    Q[n, "BASE"] = lambda: daily(X, f(**k), start=S0); Q[n, "stress"] = lambda: daily(X, f(**k), STRESS, start=S0); Q[n, "late"] = lambda: daily(X, f(**k), delay=1, start=S0)
    for a, q in vs.items(): Q[n, a] = lambda q=q: daily(X, f(**{**k, **q}), start=S0)
mom = lambda n: C / C.shift(n) - 1; LS = {"long leg": dict(legs="l"), "short leg": dict(legs="s")}; hi = C / X["h"].rolling(90, min_periods=30).max(); fs = X["f"].rolling(7).sum()
for t in (.05, .10, .20): Q["Funding hedged with the share", "BASE" if t == .10 else f"above {t:.0%}"] = lambda t=t: yld(t)
fam("Funding direction", lambda **k: rank(fs, low=True, need=X["known"], **k), LS); fam("Weekend move, fade", weekend, {"0.5%": dict(q=.005), "2%": dict(q=.02), "3%": dict(q=.03), "follow": dict(side=1)}); fam("Same stock, two exchanges", twins, {"10% gap": dict(thr=.1)})
fam("Short both leveraged funds", lambda: lev("pair")); fam("Short leveraged fund, hedged", lev); fam("Momentum 28 days", lambda n=28, **k: rank(mom(n), **k), {"14": dict(n=14), "56": dict(n=56), **LS}); fam("Reversal 3 days", lambda n=3, **k: rank(mom(n), low=True, **k), {"1": dict(n=1), "7": dict(n=7), **LS}); fam("Near 90-day high", lambda **k: rank(hi, **k), LS); fam("28-day trend, scaled", trend, {"14": dict(n=14), "56": dict(n=56), "long only": dict(short=False)})
fam("Hold everything", lambda: {d: U.loc[d].astype(float) / max(U.loc[d].sum(), 1) for d in days(7)})
def session(a, n):
    B = {}; sig = []
    for m in META:
        p = SD / f"{fn(m['name'])}.1h.json"
        if not p.exists() or m["name"] not in C.columns: continue
        d = json.loads(p.read_text())
        if len(d) < 300: continue
        d = unsplit(d); z0 = d[0][0] // H; z = np.full((d[-1][0] // H - z0 + 1, 5), np.nan)
        for r in d: z[r[0] // H - z0] = r[1:6]
        B[m["name"]] = (z0, z); u = U[m["name"]].to_dict()
        for t in range(z0 + 24, z0 + len(z)):
            day = pd.Timestamp((t // 24) * D, unit="ms")
            if (t + 1) % 24 == a and day.dayofweek < 5 and u.get(day - pd.Timedelta(days=1), False): sig.append((t, m["name"], 1))
    import random; random.Random(7).shuffle(sig); return events(B, X["FU"], sorted(sig, key=lambda x: x[0]), hold=n, slots=70)
Q["Hold only while the US market is closed", "BASE"] = lambda: session(21, 17); Q["Hold only while the US market is open", "BASE"] = lambda: session(14, 7)
def work(k):
    z = Q[k](); a = z["s"].index[0]; hr = z["day"] == 24; m = a + (E0 - a) / 2; P = {"first half": (a, m), "second half": (m + pd.Timedelta(days=1), E0)} if hr else PS
    o = {p: stats(z, *v) for p, v in P.items()}; o["all"] = stats(z); s = z["s"]["net"]; o["boot"] = [float(x) for x in boot(s, 14)]; o["top"] = (z["coin"].sum(axis=1).sort_values(ascending=False).round(2).head(3).to_dict() if z.get("coin") is not None else None); return k, o, s
def vault():
    p = json.loads((DD / "_hlp.json").read_text()); a = [(t, float(v)) for t, v in p["accountValueHistory"]]; q = [float(v) for _, v in p["pnlHistory"]]; r = pd.Series({pd.Timestamp(a[i][0], unit="ms"): (q[i] - q[i - 1]) / a[i - 1][1] for i in range(1, len(a)) if a[i - 1][1] > 1e6}); out = []
    for y, g in r.groupby(r.index.year): b = g.sort_values(ascending=False); out.append(f"  {y}: {(1+g).prod()-1:+.1%}, without its best two steps {(1+b.iloc[2:]).prod()-1:+.1%}, best {b.index[0]:%b %d} {b.iloc[0]:+.1%}, worst {b.iloc[-1]:+.1%}, steps {len(g)}")
    return "House vault (HLP), from its published profit over balance\n" + "\n".join(out)
if __name__ == "__main__":
    print(vault()); f = lambda x: "  n/a" if x is None else f"{x*100:+6.1f}%"; print("splits adjusted:", SPLIT); print(f"stock perps: {C.shape[1]} markets, {S0:%F} to {E0:%F}, split {MID:%F}, liquid a day median {int(nU[S0:].median())}, with funding history {len(X['FU'])}")
    with multiprocessing.get_context("fork").Pool(10) as p: Z = p.map(work, list(Q), 1)
    for k, o, s in Z: print(f"{k[0]:40s} {k[1]:12s} " + " | ".join(f"{p[:6]} {f(o[p] and o[p]['ret'])} S {o[p]['sharpe']:+.2f}" if o[p] else p[:6] + " n/a" for p in ("first half", "second half", "all")) + (f" dd {f(o['all']['mdd'])} price {f(o['all']['price'])} fund {f(o['all']['fund'])} cost {f(o['all']['cost'])} n {o['all']['n']}" if o["all"] else "") + f" boot {f(o['boot'][0])}..{f(o['boot'][1])} {o['top'] or ''}")

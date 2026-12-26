"""The wider search of RULES_WIDE.md.   PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/wide.py daily|hourly   -> wide_<part>.txt / .json"""
import sys; PART = sys.argv.pop(1) if len(sys.argv) > 1 else "daily"
import multiprocessing
from run import *
O, Hi, Lo, V30 = X["o"], X["h"], X["l"], X["v30"]; r = C.pct_change(fill_method=None); rb = r["BTC"]; Q = {}; MAJ = ["BTC", "ETH", "SOL"]
def add(g, n, f): Q[f"{g} | {n}"] = f
def fam(g, f, vs, **base):
    """base + costs/delay checks + one change at a time"""
    add(g, "BASE", lambda: daily(X, f(**base))); add(g, "stress cost", lambda: daily(X, f(**base), STRESS)); add(g, "one day late", lambda: daily(X, f(**base), delay=1))
    for n, k in vs.items(): add(g, n, lambda k=k: daily(X, f(**{**base, **k})))
LEG = {"long leg": dict(legs="l"), "short leg": dict(legs="s"), "top/bottom 10%": dict(frac=.1), "top/bottom 30%": dict(frac=.3)}
def R(score):
    return lambda low=False, legs="ls", frac=.2, every=7, **k: ranked(score(**k), low_long=low, legs=legs, frac=frac, every=every)
def tsw(sig, every=1):
    W = {}; prev = None
    for d in weeks(every):
        s = (sig.loc[d] * U.loc[d]).fillna(0.)
        if prev is None or not s.equals(prev): W[d] = s / max(int(U.loc[d].sum()), 10); prev = s
    return W
def one(sr, coin="BTC", short=False):
    W = {}; prev = None
    for d in weeks(1):
        x = float(sr.get(d, 0) or 0)
        if x != prev: W[d] = pd.Series({coin: x} if isinstance(coin, str) else {c: x / len(coin) for c in coin}); prev = x
    return W
beta = lambda n=60: r.rolling(n, min_periods=40).cov(rb).div(rb.rolling(n, min_periods=40).var(), axis=0)
rk = lambda s: s.where(U).rank(axis=1, pct=True)
def daily_set():
    fam("Reversal", R(lambda k=3: mom(k)), {"1 day": dict(k=1), "7 days": dict(k=7), "daily": dict(every=1), **LEG}, low=True)
    fam("Near 90-day high", R(lambda k=90: C / Hi.rolling(k, min_periods=min(k, 50)).max()), {"30 days": dict(k=30), "180 days": dict(k=180), **LEG})
    fam("Low volatility", R(lambda k=30: r.rolling(k).std()), {"14 days": dict(k=14), "60 days": dict(k=60), **LEG}, low=True)
    fam("Lottery coins (biggest day)", R(lambda k=28: r.rolling(k).max()), {"7 days": dict(k=7), "60 days": dict(k=60), **LEG}, low=True)
    fam("Low beta", R(lambda k=60: beta(k)), {"90 days": dict(k=90), **LEG}, low=True)
    fam("Momentum without BTC", R(lambda k=28: (r - beta().mul(rb, axis=0)).rolling(k).sum()), {"14 days": dict(k=14), "56 days": dict(k=56), **LEG})
    fam("Skew", R(lambda k=28: r.rolling(k).skew()), {"60 days": dict(k=60), **LEG}, low=True)
    fam("Volume surge", R(lambda k=7: X["v"].rolling(k).mean() / V30), {"3 days": dict(k=3), "opposite": dict(low=True), **LEG})
    fam("Small coins", R(lambda: V30), {"opposite": dict(low=False), **LEG}, low=True)
    fam("Acceleration", R(lambda: mom(7) - mom(28) / 4), {"opposite": dict(low=True), **LEG})
    fam("Combined rank", R(lambda k=28: rk(mom(k)) - rk(FS(7)) - rk(r.rolling(30).std())), {"14 days": dict(k=14), "56 days": dict(k=56), **LEG})
    def chan(n=20, m=10, short=True, hold=None):
        up, dn = C > Hi.shift(1).rolling(n).max(), C < Lo.shift(1).rolling(n).min(); xu, xd = C < Lo.shift(1).rolling(m).min(), C > Hi.shift(1).rolling(m).max(); f = lambda a, b: pd.DataFrame(np.where(a, 1., np.where(b, 0., np.nan)), index=ix, columns=C.columns).ffill().fillna(0)
        return tsw(f(up, xu) - (f(dn, xd) if short else 0))
    fam("Channel breakout 20/10", chan, {"55/20": dict(n=55, m=20), "10/5": dict(n=10, m=5), "long only": dict(short=False)})
    fam("Per-coin trend, 50-day", lambda n=50, short=True: tsw(np.sign(C - C.rolling(n).mean()).clip(lower=None if short else 0)), {"20": dict(n=20), "100": dict(n=100), "long only": dict(short=False)})
    fam("Average cross 10/30", lambda a=10, b=30, short=True: tsw(np.sign(C.rolling(a).mean() - C.rolling(b).mean()).clip(lower=None if short else 0)), {"5/20": dict(a=5, b=20), "20/60": dict(a=20, b=60), "long only": dict(short=False)})
    br = lambda n: ((C > C.rolling(n).mean()) & U).sum(axis=1) / U.sum(axis=1).clip(lower=1)
    fam("Breadth switch (basket)", lambda n=50, q=.5, short=False: {d: (1. if br_[n][d] > q else -1. if short else 0.) * U.loc[d].astype(float) / max(U.loc[d].sum(), 1) for d in weeks(7)}, {"20-day": dict(n=20), "over 60%": dict(q=.6), "long/short": dict(short=True)}); br_ = {n: br(n) for n in (20, 50)}
    vt = lambda t: (t / (rb.rolling(30).std() * math.sqrt(365))).clip(upper=1).round(1)
    fam("BTC scaled by volatility", lambda t=.3, tr=False: one(vt(t) * ((C["BTC"] > MA[50]).astype(float) if tr else 1.)), {"20% target": dict(t=.2), "with 50-day trend": dict(tr=True)})
    def rsi(n):
        d = C.diff(); a = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); b = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean(); return 100 * a / (a + b)
    def dip(n=14, lo=30, out=50, side=1):
        z = rsi(n); s = pd.DataFrame(np.where(z < lo, 1., np.where(z > out, 0., np.nan)), index=ix, columns=C.columns).ffill().fillna(0); return tsw(s * side)
    fam("RSI dip buying", dip, {"RSI(2)<10": dict(n=2, lo=10), "RSI<25": dict(lo=25), "exit at 60": dict(out=60)})
    eb = C["ETH"] / C["BTC"]; z = (eb - eb.rolling(20).mean()) / eb.rolling(20).std()
    def pair(s): return {d: pd.Series({"ETH": .5 * s[d], "BTC": -.5 * s[d]}) for i, d in enumerate(weeks(1)) if i == 0 or s[d] != s[d - pd.Timedelta(days=1)]}
    fam("ETH/BTC trend", lambda n=50: pair(np.sign(eb - eb.rolling(n).mean()).fillna(0)), {"20": dict(n=20), "100": dict(n=100)})
    fam("ETH/BTC reversion", lambda k=2.: pair(pd.Series(np.where(z > k, -1., np.where(z < -k, 1., np.where(z.abs() < .5, 0., np.nan))), index=ix).ffill().fillna(0)), {"1.5": dict(k=1.5), "2.5": dict(k=2.5)})
    def alts(only=None, reg=False):
        W = {}
        for d in weeks(7):
            u = U.loc[d].astype(float).copy(); u["BTC"] = 0; w = -.5 * u / max(u.sum(), 1); w["BTC"] = .5
            if reg and C["BTC"][d] > MA[50][d]: w *= 0
            W[d] = w
        return W
    fam("Long BTC, short alts", alts, {"only when BTC<50-day": dict(reg=True)})
    age = C.notna().cumsum(); born = C.apply(lambda s: s.first_valid_index()); newc = born[born > pd.Timestamp("2023-06-01")].index; v7 = X["v"].rolling(5).mean()
    def lst(a=7, b=37, hedge=True, floor=5e6):
        W = {}
        for d in weeks(1):
            s = [c for c in newc if a <= age.at[d, c] < b and v7.at[d, c] >= floor and np.isfinite(C.at[d, c])]; w = pd.Series(0., index=C.columns)
            if s: w[s] = -.5 / max(len(s), 5)
            if hedge: w["BTC"] = -w.sum()
            if not W or set(w[w != 0].index) != prev: W[d] = w
            prev = set(w[w != 0].index)
        return W
    fam("Short new listings, long BTC", lst, {"days 2-30": dict(a=2, b=30), "days 30-90": dict(a=30, b=90), "no BTC hedge": dict(hedge=False), "$1M+ volume": dict(floor=1e6)})
    fam("Fade +20% days", lambda q=.2, h=3, side=-1: tsw(side * (r >= q).astype(float).rolling(h).max()), {"+10%": dict(q=.1), "7 days": dict(h=7), "follow instead": dict(side=1)})
    fam("Buy -20% days", lambda q=.2, h=3, side=1: tsw(side * (r <= -q).astype(float).rolling(h).max()), {"-10%": dict(q=.1), "7 days": dict(h=7), "short instead": dict(side=-1)})
    dw = ix.dayofweek; cal = lambda m: pd.Series(m.astype(float), index=ix)
    fam("BTC on weekends only", lambda days=(4, 5): one(cal(np.isin(dw, days))), {"weekdays only": dict(days=(6, 0, 1, 2, 3)), "Mondays only": dict(days=(6,))})
    dl, dm = ix.days_in_month - ix.day, ix.day; fam("BTC turn of month", lambda a=3, b=3: one(cal((dl <= a) | (dm < b))), {"5 days": dict(a=5, b=5)})
    mf = X["f"].where(U).mean(axis=1).rolling(7).mean() * 365
    fam("BTC by market funding", lambda hi=.2, short=True: one(pd.Series(np.where(mf > hi, -1. if short else 0., 1.), index=ix)), {"above 40%": dict(hi=.4), "cash not short": dict(short=False)})
def hourly_set():
    lo = int(pd.Timestamp(PERH["train"][0]).value // 10**9 // 3600); G = {}; bt0, bz = HB["BTC"]; bc = pd.Series(bz[:, 3], index=range(bt0, bt0 + len(bz)))
    for c, (b0, z) in HB.items():
        if c not in C.columns: continue
        d = pd.DataFrame(z, columns=list("ohlcv"), index=range(b0, b0 + len(z))); u = U[c].reindex(ix).to_dict(); d["ok"] = [t >= lo and bool(u.get(pd.Timestamp((t // 24 - 1) * D, unit="ms"), False)) for t in d.index]
        if d.ok.any(): G[c] = d
    def ev(f, side):
        sg = []
        for c, d in G.items():
            m = (f(d) & d.ok).to_numpy(); s = side if not callable(side) else side(d).to_numpy()
            for i in np.nonzero(m)[0]: sg.append((d.index[i], c, int(s if np.isscalar(s) else s[i])))
        random.Random(7).shuffle(sg); return sorted((x for x in sg if x[2]), key=lambda x: x[0])
    def rnd(sg, seed):
        g = random.Random(seed); ok = {c: list(d.index[d.ok]) for c, d in G.items()}; return sorted(((g.choice(ok[c]), c, s) for _, c, s in sg), key=lambda x: x[0])
    t1 = int(pd.Timestamp(END).value // 10**9 // 3600)
    def famh(g, f, side, vs, hold=24):
        S0 = ev(f, side); go = lambda sg, **k: events(HB, X["FU"], sg, **{"hold": hold, "t0": lo, "t1": t1, **k})
        if len(S0) < 30: print("too few signals:", g, len(S0)); return
        add(g, "BASE", lambda: go(S0)); add(g, "stress cost", lambda: go(S0, cost=STRESS)); add(g, "one hour late", lambda: go(S0, delay=1)); add(g, "opposite side", lambda: go([(t, c, -s) for t, c, s in S0]))
        for i in range(5): add(g, f"random {i}", lambda i=i: go(rnd(S0, i)))
        for h in (4, 72): add(g, f"hold {h} h", lambda h=h: go(S0, hold=h))
        add(g, "target 5% stop 5%", lambda: go(S0, tp=.05, sl=.05))
        for n, f2 in vs.items(): add(g, n, lambda f2=f2: go(ev(f2, side)))
    ch = lambda d, k=1: d.c / d.c.shift(k) - 1
    famh("Buy a -5% hour", lambda d: ch(d) <= -.05, 1, {"-3%": lambda d: ch(d) <= -.03, "-8%": lambda d: ch(d) <= -.08})
    famh("Short a +5% hour", lambda d: ch(d) >= .05, -1, {"+3%": lambda d: ch(d) >= .03, "+8%": lambda d: ch(d) >= .08})
    famh("Short +15% in 24 h", lambda d: (ch(d, 24) >= .15) & (ch(d, 24).shift(1) < .15), -1, {"+10%": lambda d: (ch(d, 24) >= .1) & (ch(d, 24).shift(1) < .1), "+25%": lambda d: (ch(d, 24) >= .25) & (ch(d, 24).shift(1) < .25)})
    famh("Buy -15% in 24 h", lambda d: (ch(d, 24) <= -.15) & (ch(d, 24).shift(1) > -.15), 1, {"-10%": lambda d: (ch(d, 24) <= -.1) & (ch(d, 24).shift(1) > -.1)})
    red = lambda n: lambda d: ((d.c < d.o).rolling(n).sum() == n) & ~(d.c < d.o).shift(n, fill_value=False) & (d.c > d.c.rolling(168, min_periods=150).mean())
    famh("Buy 3 red hours in an uptrend", red(3), 1, {"4 red": red(4), "5 red": red(5)})
    brk = lambda n: (lambda d: (d.c > d.h.shift(1).rolling(n).max()) | (d.c < d.l.shift(1).rolling(n).min())); sb = lambda d: np.sign(d.c - d.c.shift(1)).fillna(0)
    famh("Breakout of 72 h range", brk(72), sb, {"24 h": brk(24), "168 h": brk(168)})
    def rs(d, n=14): x = d.c.diff(); a = x.clip(lower=0).ewm(alpha=1 / n).mean(); b = (-x.clip(upper=0)).ewm(alpha=1 / n).mean(); return 100 * a / (a + b)
    famh("RSI extremes, reversal", lambda d: (rs(d) < 20) | (rs(d) > 80), lambda d: np.sign(50 - rs(d)).fillna(0), {"25/75": lambda d: (rs(d) < 25) | (rs(d) > 75)})
    famh("Volume spike 5x, follow", lambda d: (d.v > 5 * d.v.rolling(168, min_periods=100).mean()) & (ch(d).abs() > .01), sb, {"10x": lambda d: (d.v > 10 * d.v.rolling(168, min_periods=100).mean()) & (ch(d).abs() > .01)})
    bm = bc / bc.shift(1) - 1; lag = lambda q: lambda d: (bm.reindex(d.index).abs() > q) & (ch(d) * np.sign(bm.reindex(d.index)) < .5 * bm.reindex(d.index).abs())
    famh("Coins lagging a BTC move", lag(.01), lambda d: np.sign(bm.reindex(d.index)).fillna(0), {"2% BTC move": lag(.02)}, hold=6)
    bol = lambda k: lambda d: ((d.c - d.c.rolling(48).mean()).abs() > k * d.c.rolling(48).std()); sm = lambda d: np.sign(d.c.rolling(48).mean() - d.c).fillna(0)
    famh("Bollinger reversal", bol(3), sm, {"2.5": bol(2.5), "3.5": bol(3.5)})
    vw = lambda d: (d.c * d.v).rolling(24).sum() / d.v.rolling(24).sum(); famh("5% from 24 h VWAP, reversal", lambda d: (d.c / vw(d) - 1).abs() > .05, lambda d: np.sign(vw(d) - d.c).fillna(0), {"8%": lambda d: (d.c / vw(d) - 1).abs() > .08})
    e = lambda d, n: d.c.ewm(span=n).mean(); x = lambda a, b: lambda d: np.sign(e(d, a) - e(d, b)) != np.sign(e(d, a) - e(d, b)).shift(1); famh("Average cross 20/50 h", x(20, 50), lambda d: np.sign(e(d, 20) - e(d, 50)).fillna(0), {"9/21": x(9, 21), "50/200": x(50, 200)}, hold=72)
    hr = lambda h: lambda d: pd.Series(np.asarray(d.index) % 24 == h, index=d.index)
    famh("Short the US session", hr(13), -1, {"Asia session": hr(0), "Europe session": hr(7)}, hold=7)
    def fh(q): return lambda d, q=q: pd.Series([False] * len(d), index=d.index) if d.attrs.get("f") is None else (d.attrs["f"].reindex(d.index).fillna(0) > q)
    for c, d in G.items():
        if c in X["FU"]: s = X["FU"][c]; d.attrs["f"] = pd.Series(s.to_numpy(), index=(s.index.as_unit("ms").asi8 // H))
    famh("Short funding above 0.005%/h", fh(5e-5), -1, {"0.01%/h": fh(1e-4)})
(daily_set if PART == "daily" else hourly_set)()
def work2(k):
    z = Q[k](); P = PER if PART == "daily" else PERH; o = {p: stats(z, *v) for p, v in P.items()}; o["all"] = stats(z, P["train"][0], END.strftime("%F")); s = z["s"]["net"]; o["boot"] = [float(x) for x in boot(s, 28 if PART == "daily" else 7)]; o["miss"] = float(z.get("miss", 0)); return k, o, s
if __name__ == "__main__":
    t0 = time.time()
    with multiprocessing.get_context("fork").Pool(14) as p: Z = {k: (o, s) for k, o, s in p.imap(work2, list(Q), 1)}
    M = pd.DataFrame({k: s for k, (_, s) in Z.items() if "| random" not in k and "stress" not in k and " late" not in k}).fillna(0); a = M.loc[:, ((M != 0).mean() > .3) & (M.std() > 2e-4)].to_numpy(); a = a - a.mean(0); g = np.random.default_rng(3); L = 28 if PART == "daily" else 7; n = len(a); mx = []
    for _ in range(1000): i = (g.integers(0, n - L, n // L + 1)[:, None] + np.arange(L)).ravel()[:n]; b = a[i]; mx.append(np.nanmax(b.mean(0) / np.where(b.std(0) > 0, b.std(0), np.nan)) * math.sqrt(365))
    bar = float(np.percentile(mx, 95)); out = []; res = {}; pc = lambda x: "  n/a" if x is None else f"{x*100:+6.0f}%"; per = list(PER if PART == "daily" else PERH)
    for f_ in dict.fromkeys(k.split(" |")[0] for k in Z):
        g_ = {k.split("| ")[1]: o for k, (o, _) in Z.items() if k.split(" |")[0] == f_}; b = g_["BASE"]; st = [b[p] for p in per]; sh = b["all"]["sharpe"]; rn = np.mean([o["all"]["ret"] for n_, o in g_.items() if n_.startswith("random")]) if PART != "daily" else None
        ok = all(q and q["ret"] > 0 and q["sharpe"] > .5 for q in st) and g_["stress cost"]["all"]["ret"] > 0 and g_[[n_ for n_ in g_ if n_.endswith("late")][0]]["all"]["ret"] > 0 and (b["boot"][0] > 0 and st[-1]["ann"] > .04 if PART == "daily" else b["all"]["ret"] > max(o["all"]["ret"] for n_, o in g_.items() if n_.startswith("random")))
        vs = [o["all"]["ret"] for n_, o in g_.items() if not n_.startswith("random") and n_ not in ("BASE", "opposite side", "opposite", "follow instead", "short instead")]
        res[f_] = {"verdict": "PASSED" if ok and sh > bar else "lead" if ok else "failed", "sharpe": sh, "random": rn, "var": [sum(x > 0 for x in vs), len(vs)], **{p: q for p, q in zip(per, st)}, "all": b["all"], "boot": b["boot"], "miss": b["miss"]}
        out.append(f"{res[f_]['verdict']:7s} {f_:32s} " + " ".join(f"{p[:5]} {pc(q and q['ret'])} (S {q['sharpe']:+.2f})" if q else f"{p[:5]} n/a" for p, q in zip(per, st)) + f" | all {pc(b['all']['ret'])} S {sh:+.2f} dd {pc(b['all']['mdd'])} stress {pc(g_['stress cost']['all']['ret'])} late {pc(g_[[n_ for n_ in g_ if n_.endswith('late')][0]]['all']['ret'])}" + (f" random {pc(rn)}" if rn is not None else "") + f" trades {b['all']['n']} variants>0 {res[f_]['var'][0]}/{len(vs)} boot {pc(b['boot'][0])}..{pc(b['boot'][1])}")
    head = f"{PART}: {len(res)} ideas, {len(M.columns)} different versions ({len(Z)} runs). Luck bar: best-of-all Sharpe {bar:.2f}. {time.time()-t0:.0f}s"; print(head); print("\n".join(out)); Path(__file__).with_name(f"wide_{PART}.txt").write_text(head + "\n" + "\n".join(out) + "\n"); json.dump({"bar": bar, "versions": len(M.columns), "runs": len(Z), "ideas": res, "every": {k: o for k, (o, _) in Z.items()}}, open(Path(__file__).with_name(f"wide_{PART}.json"), "w"), default=float)

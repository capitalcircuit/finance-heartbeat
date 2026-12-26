"""The wider search of RULES_WIDE.md.   PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/wide.py daily|hourly   -> wide_<part>.txt / .json"""
import sys; PART = sys.argv.pop(1) if len(sys.argv) > 1 else "daily"
import multiprocessing
from run import *
O, Hi, Lo, V30 = X["o"], X["h"], X["l"], X["v30"]; r = C.pct_change(fill_method=None); rb = r["BTC"]; Q = {}; LST = {}; MAJ = ["BTC", "ETH", "SOL"]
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
    LST["f"] = lst
    fam("Short new listings, long BTC", lst, {"days 2-30": dict(a=2, b=30), "days 30-90": dict(a=30, b=90), "no BTC hedge": dict(hedge=False), "$1M+ volume": dict(floor=1e6)})
    fam("Fade +20% days", lambda q=.2, h=3, side=-1: tsw(side * (r >= q).astype(float).rolling(h).max()), {"+10%": dict(q=.1), "7 days": dict(h=7), "follow instead": dict(side=1)})
    fam("Buy -20% days", lambda q=.2, h=3, side=1: tsw(side * (r <= -q).astype(float).rolling(h).max()), {"-10%": dict(q=.1), "7 days": dict(h=7), "short instead": dict(side=-1)})
    dw = ix.dayofweek; cal = lambda m: pd.Series(m.astype(float), index=ix)
    fam("BTC on weekends only", lambda days=(4, 5): one(cal(np.isin(dw, days))), {"weekdays only": dict(days=(6, 0, 1, 2, 3)), "Mondays only": dict(days=(6,))})
    dl, dm = ix.days_in_month - ix.day, ix.day; fam("BTC turn of month", lambda a=3, b=3: one(cal((dl <= a) | (dm < b))), {"5 days": dict(a=5, b=5)})
    mf = X["f"].where(U).mean(axis=1).rolling(7).mean() * 365
    fam("BTC by market funding", lambda hi=.2, short=True: one(pd.Series(np.where(mf > hi, -1. if short else 0., 1.), index=ix)), {"above 40%": dict(hi=.4), "cash not short": dict(short=False)})
def more_daily():
    lr = np.log(C / C.shift(1)); vol = r.rolling(30).std(); res = r - beta().mul(rb, axis=0)
    def ml(lam=20., fwd=7, legs="ls", frac=.2, shuf=None, drop=(), info=None, center=True, flip=False):
        """weekly: ranks of 12 features -> next week's rank of return; fitted only on weeks whose outcome is already known at the decision"""
        Fz = [mom(3), mom(7), mom(14), mom(28), mom(56), vol, r.rolling(28).max(), beta(), C / Hi.rolling(90, min_periods=50).max(), X["v"].rolling(7).mean() / V30, V30, r.rolling(28).skew()]; Fz = [(rk(z) - .5).fillna(0) for z in Fz]; Y = rk(C.shift(-fwd - 1) / O.shift(-1) - 1) - .5
        ds = weeks(7); A = {d: (np.stack([z.loc[d].to_numpy() for z in Fz], 1), Y.loc[d].to_numpy(), U.loc[d].to_numpy()) for d in ds}; W = {}; b = None; gs = np.random.default_rng(shuf)
        if drop:
            for d in ds: A[d][0][:, list(drop)] = 0
        if shuf is not None:
            for d in ds: x_, y_, u_ = A[d]; j = np.nonzero(u_ & np.isfinite(y_))[0]; y_ = y_.copy(); y_[j] = y_[gs.permutation(j)]; A[d] = (x_, y_, u_)
        for i, d in enumerate(ds):
            if i < 40: continue
            if b is None or i % 4 == 0:
                P = [(x[u & np.isfinite(y)], y[u & np.isfinite(y)]) for x, y, u in (A[q] for q in ds[:i - 1])]; P = [(x - x.mean(0), y - y.mean()) if center else (x, y) for x, y in P if len(y)]; x, y = np.concatenate([a for a, _ in P]), np.concatenate([a for _, a in P]); b = np.linalg.solve(x.T @ x + lam * np.eye(x.shape[1]), x.T @ y) * (-1 if flip else 1)
            if info is not None: info[d] = b
            x, _, u = A[d]; sc = pd.Series(np.where(u, x @ b, np.nan), index=C.columns).dropna().sort_values(ascending=False); w = pd.Series(0., index=C.columns); n = max(1, int(round(len(sc) * frac)))
            if len(sc) >= 10:
                g = .5 if legs == "ls" else 1.
                if "l" in legs: w[sc.index[:n]] += g / n
                if "s" in legs: w[sc.index[-n:]] -= g / n
            W[d] = w
        return W
    LST["ml"] = ml
    fam("Learning model (walk-forward)", ml, {"lighter penalty": dict(lam=2.), "heavier penalty": dict(lam=200.), "long leg": dict(legs="l"), "short leg": dict(legs="s"), "top/bottom 10%": dict(frac=.1)})
    fam("Momentum, last week skipped", R(lambda k=28, g=7: C.shift(g) / C.shift(g + k) - 1), {"56 days": dict(k=56), "skip 3": dict(g=3), **LEG})
    fam("28-day trend, volatility-scaled", lambda n=28, t=.4: tsw((np.sign(C / C.shift(n) - 1) * (t / (vol * math.sqrt(365))).clip(upper=1.5)).round(1), 7), {"14": dict(n=14), "56": dict(n=56)})
    def maj(n=50, short=False):
        z = np.sign(C[MAJ] - C[MAJ].rolling(n).mean()).clip(lower=None if short else 0); return {d: z.loc[d].fillna(0) / 3 for i, d in enumerate(weeks(1)) if i == 0 or not z.loc[d].equals(z.loc[d - pd.Timedelta(days=1)])}
    fam("BTC+ETH+SOL 50-day trend", maj, {"20": dict(n=20), "100": dict(n=100), "long/short": dict(short=True)})
    def trail(n=20, k=.15):
        c = C.to_numpy(); up = (C > Hi.shift(1).rolling(n).max()).to_numpy(); s = np.zeros_like(c); on = np.zeros(c.shape[1], bool); pk = np.zeros(c.shape[1])
        for i in range(len(c)): on |= up[i]; pk = np.where(on, np.fmax(pk, np.nan_to_num(c[i])), 0); on &= ~(np.nan_to_num(c[i]) < pk * (1 - k)); s[i] = on
        return tsw(pd.DataFrame(s, index=ix, columns=C.columns))
    fam("Breakout with 15% trailing stop", trail, {"10%": dict(k=.1), "25%": dict(k=.25), "55-day high": dict(n=55)})
    fam("Reversal against BTC", R(lambda k=3: res.rolling(k).sum()), {"1 day": dict(k=1), "7 days": dict(k=7), "daily": dict(every=1), **LEG}, low=True)
    def pairs(z0=2., n=60, top=10):
        W = {}; op = {}
        for d in weeks(1):
            i = ix.get_loc(d); u = list(V30.loc[d].where(U.loc[d]).dropna().nlargest(20).index); L = np.log(C.iloc[max(0, i - n + 1):i + 1]); prev = dict(op)
            if i % 7 == 0 or not W: q = lr[u].iloc[max(0, i - n + 1):i + 1].corr(min_periods=n - 5).to_numpy(copy=True); q[np.tril_indices(len(u))] = np.nan; o_ = np.argsort(-np.nan_to_num(q, nan=-9).ravel())[:top]; cand = [(u[a // len(u)], u[a % len(u)]) for a in o_] if len(u) > 4 else []
            for a, b in set(cand) | set(op):
                x = (L[a] - L[b]).dropna()
                if len(x) < n - 5 or not np.isfinite(x.iloc[-1]) or pd.isna(C.at[d, a]) or pd.isna(C.at[d, b]): op.pop((a, b), None); continue
                z = (x.iloc[-1] - x.mean()) / x.std()
                if (a, b) in op:
                    if op[(a, b)] * z > -.3 or abs(z) > 4: op.pop((a, b))
                elif z0 < abs(z) < 4: op[(a, b)] = -np.sign(z)
            if op != prev or not W:
                w = pd.Series(0., index=C.columns)
                for (a, b), s in op.items(): w[a] += s * .5 / top; w[b] -= s * .5 / top
                W[d] = w
        return W
    fam("Correlated pairs, reversion", pairs, {"1.5 sd": dict(z0=1.5), "30 days": dict(n=30), "90 days": dict(n=90)})
    fam("Illiquid coins", R(lambda k=28: (r.abs() / X["v"]).rolling(k).mean()), {"opposite": dict(low=True), **LEG})
    fam("Price-volume agreement", R(lambda k=28: (np.sign(r) * X["v"]).rolling(k).sum() / X["v"].rolling(k).sum()), {"14 days": dict(k=14), "7 days": dict(k=7), **LEG})
    dnb = lambda: r.where(rb < 0, axis=0).rolling(90, min_periods=25).mean().div(rb.where(rb < 0).rolling(90, min_periods=25).mean(), axis=0)
    fam("Holds up when BTC falls", R(lambda: dnb()), LEG, low=True)
    fam("Buys beating BTC, short BTC", lambda n=28, q=.2: {d: (lambda w: w.where(w.index != "BTC", -.5))(ranked_one(d, mom(n), q) * .5) for d in weeks(7)}, {"14": dict(n=14), "56": dict(n=56), "top 10%": dict(q=.1)})
    def ranked_one(d, sc, q):
        s = sc.loc[d][U.loc[d]].drop("BTC", errors="ignore").dropna().sort_values(ascending=False); w = pd.Series(0., index=C.columns)
        if len(s): n = max(1, int(round(len(s) * q))); w[s.index[:n]] = 1 / n
        return w
    ds_ = mom(28).where(U).std(axis=1); wide_ = ds_ > ds_.rolling(180, min_periods=60).median()
    fam("Momentum when coins differ", lambda inv=False: {d: w * float(bool(wide_[d]) != inv) for d, w in M28().items()}, {"when they don't": dict(inv=True)})
    def sq(n=20, q=.2):
        bw = C.rolling(n).std() / C.rolling(n).mean(); tight = (bw <= bw.rolling(120, min_periods=60).quantile(q)).shift(1).fillna(False).astype(bool); s = pd.DataFrame(np.where(tight & (C > Hi.shift(1).rolling(n).max()), 1., np.where(tight & (C < Lo.shift(1).rolling(n).min()), -1., np.nan)), index=ix, columns=C.columns).ffill(limit=10).fillna(0); return tsw(s)
    fam("Squeeze breakout", sq, {"10 days": dict(n=10), "tighter": dict(q=.1)})
    def weak(n=50, hedge=False, q=.2):
        W = {}
        for d in weeks(7):
            s = mom(28).loc[d][U.loc[d]].dropna().sort_values(); w = pd.Series(0., index=C.columns)
            if len(s) >= 10 and C["BTC"][d] < MA[n][d]: k = max(1, int(round(len(s) * q))); w[s.index[:k]] = -(.5 if hedge else 1.) / k; w["BTC"] += .5 if hedge else 0
            W[d] = w
        return W
    fam("Short weakest while BTC falls", weak, {"with BTC hedge": dict(hedge=True), "100-day": dict(n=100), "weakest 10%": dict(q=.1)})
    fam("Buy after a BTC -8% day", lambda q=.08, h=5: one((rb <= -q).astype(float).rolling(h).max().fillna(0)), {"-5%": dict(q=.05), "10 days": dict(h=10)})
    fam("Strongest three coins", lambda n=28, tr=True: {d: ranked_k(d, n) * float(not tr or C["BTC"][d] > MA[50][d]) for d in weeks(7)}, {"no BTC filter": dict(tr=False), "14 days": dict(n=14)})
    def ranked_k(d, n):
        s = mom(n).loc[d][U.loc[d]].dropna().nlargest(3); w = pd.Series(0., index=C.columns); w[s.index] = 1 / 3; return w
    def hv(q=.2, v=30):
        W = {}
        for d in weeks(7):
            s = r.rolling(v).std().loc[d][U.loc[d]].dropna().sort_values(ascending=False); w = pd.Series(0., index=C.columns)
            if len(s) >= 10: k = max(1, int(round(len(s) * q))); w[s.index[:k]] = -.5 / k; w["BTC"] += .5
            W[d] = w
        return W
    fam("Short wildest coins, long BTC", hv, {"wildest 10%": dict(q=.1), "14-day": dict(v=14), "60-day": dict(v=60)})
    def mix(parts=("a", "b", "c")):
        P = {"a": lambda: ranked(X["v"].rolling(7).mean() / V30), "b": lambda: ranked(C / Hi.rolling(90, min_periods=50).max()), "c": LST["f"]}; Ws = [P[k]() for k in parts]; W = {}; cur = [None] * len(Ws)
        for d in weeks(1):
            ch = False
            for i, w in enumerate(Ws):
                if d in w: cur[i] = w[d]; ch = True
            if ch: W[d] = sum((c.reindex(C.columns).fillna(0) for c in cur if c is not None), pd.Series(0., index=C.columns)) / len(Ws)
        return W
    fam("HINDSIGHT: near misses averaged", mix, {"without listings": dict(parts=("a", "b")), "without surge": dict(parts=("b", "c"))})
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
    cs = {}
    for k in (24, 72): z = pd.DataFrame({c: (ch(d, k)).where(d.ok) for c, d in G.items()}); z = z[z.index % 24 == 0]; q = z.rank(axis=1, pct=True); cs[k] = q
    top = lambda k, p=.1: lambda d, k=k, p=p: (lambda x: (x > 1 - p) | (x <= p))(cs[k][d.attrs["n"]].reindex(d.index)); sg = lambda k: lambda d: np.sign(cs[k][d.attrs["n"]].reindex(d.index) - .5).fillna(0)
    for c, d in G.items(): d.attrs["n"] = c
    famh("Daily rank by 24 h return, follow", top(24), sg(24), {"top/bottom 20%": top(24, .2)}); famh("Daily rank by 72 h return, follow", top(72), sg(72), {"top/bottom 20%": top(72, .2)})
    famh("Failed breakout of 72 h range", lambda d: ((d.h > d.h.shift(1).rolling(72).max()) & (d.c < d.h.shift(1).rolling(72).max()) & (d.c < d.o)) | ((d.l < d.l.shift(1).rolling(72).min()) & (d.c > d.l.shift(1).rolling(72).min()) & (d.c > d.o)), lambda d: np.sign(d.c - d.o), {"168 h": lambda d: ((d.h > d.h.shift(1).rolling(168).max()) & (d.c < d.h.shift(1).rolling(168).max()) & (d.c < d.o)) | ((d.l < d.l.shift(1).rolling(168).min()) & (d.c > d.l.shift(1).rolling(168).min()) & (d.c > d.o))})
    rg = lambda d: d.h.rolling(12).max() / d.l.rolling(12).min() - 1; tight = lambda q: lambda d: (rg(d).shift(1) < rg(d).shift(1).rolling(336, min_periods=150).quantile(q)) & (d.c > d.h.shift(1).rolling(12).max()) | (rg(d).shift(1) < rg(d).shift(1).rolling(336, min_periods=150).quantile(q)) & (d.c < d.l.shift(1).rolling(12).min())
    famh("Tight range, then breakout", tight(.1), sb, {"tightest 5%": tight(.05)})
    wk = lambda m: lambda d: ((d.h - np.maximum(d.o, d.c)) / d.o > m) | ((np.minimum(d.o, d.c) - d.l) / d.o > m); famh("Long wick, trade against it", wk(.02), lambda d: np.sign((np.minimum(d.o, d.c) - d.l) - (d.h - np.maximum(d.o, d.c))), {"3%": wk(.03)})
    n6 = lambda n: lambda d: ((d.c < d.o).rolling(n).sum() == n) & ~(d.c < d.o).shift(n, fill_value=False); famh("Buy after 6 red hours", n6(6), 1, {"8 red": n6(8)}); g6 = lambda n: lambda d: ((d.c > d.o).rolling(n).sum() == n) & ~(d.c > d.o).shift(n, fill_value=False); famh("Short after 6 green hours", g6(6), -1, {"8 green": g6(8)})
    bh = lambda q: lambda d: bm.reindex(d.index) <= -q; famh("Buy coins after a BTC -1.5% hour", bh(.015), 1, {"-1%": bh(.01), "-2%": bh(.02)}, hold=12)
    qv = lambda q: lambda d: (d.v.rolling(24).mean() < q * d.v.rolling(168, min_periods=100).mean()) & (ch(d, 24).abs() > .04) & (np.asarray(d.index) % 24 == 0); famh("Quiet-volume move, fade", qv(.7), lambda d: -np.sign(ch(d, 24)).fillna(0), {"quieter": qv(.5)})
    we = lambda d: pd.Series((((np.asarray(d.index) // 24 + 3) % 7) == 4) & (np.asarray(d.index) % 24 == 20), index=d.index); famh("Short coins over the weekend", we, -1, {}, hold=52)
    for c, d in G.items():
        if c in X["FU"]: s = X["FU"][c]; d.attrs["f"] = pd.Series(s.to_numpy(), index=(s.index.as_unit("ms").asi8 // H))
    famh("Short funding above 0.005%/h", fh(5e-5), -1, {"0.01%/h": fh(1e-4)})
if PART == "daily": daily_set(); more_daily()
else: hourly_set()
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

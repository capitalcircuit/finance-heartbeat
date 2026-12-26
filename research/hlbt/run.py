"""Runs every strategy and variant of RULES.md on Hyperliquid data.   PYTHONPATH=~/research-data/pylib python3 research/hlbt/run.py [wallet folders...]
Writes results.txt (all runs, unsuccessful ones too), scorecard.json. About a minute on 12 cores."""
import collections, json, math, os, random, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from engine import *
WD = [Path(a).expanduser() for a in sys.argv[1:]] or [Path.home() / "research-data/hl_sharp", Path.home() / "research-data/hl_sharp2"]
X = load(); C, U, ix = X["c"], X["u"], X["c"].index; MA = {n: C["BTC"].rolling(n).mean() for n in (30, 50, 100, 200)}; HB = hourly()
weeks = lambda k=7: [d for d in ix[(ix >= START) & (ix < END)][::k]]
def ranked(score, frac=.2, every=7, legs="ls", low_long=False, regime=None, minn=10):
    W = {}
    for d in weeks(every):
        s = score.loc[d][U.loc[d]].dropna(); w = pd.Series(0., index=C.columns)
        if len(s) >= minn:
            s = s.sort_values(ascending=low_long); n = max(1, int(round(len(s) * frac))); L, S = s.index[:n], s.index[-n:]; g = .5 if legs == "ls" else 1.
            up = C["BTC"][d] > MA[50][d]
            if "l" in legs and not (regime and not up): w[L] += g / n
            if "s" in legs and not (regime == "both" and up): w[S] -= g / n
        W[d] = w
    return W
mom = lambda k: C / C.shift(k) - 1
def trend(n, short=False, basket=False):
    W = {}; prev = None
    for d in weeks(1):
        up = C["BTC"][d] > MA[n][d]
        if basket:
            if ix.get_loc(d) % 7 and up == prev: continue
            u = U.loc[d]; w = u.astype(float) / max(u.sum(), 1) if up else pd.Series(0., index=C.columns)
        else:
            if up == prev: continue
            w = pd.Series(0., index=C.columns); w["BTC"] = 1. if up else (-1. if short else 0.)
        W[d] = w; prev = up
    return W
def basket(): return {d: U.loc[d].astype(float) / max(U.loc[d].sum(), 1) for d in weeks(7)}
def carry(coins=("BTC", "ETH", "SOL", "HYPE")):
    """spot long + perp short; return on 2x capital (spot + margin). Basis = the perp's premium to the oracle at each day's last hour."""
    P = []; n = 0
    for c in coins:
        j = json.loads((DD / f"{c}.json").read_text())["funding"]; d = pd.DataFrame(j, columns=["t", "f", "p"]); d.index = pd.to_datetime(d["t"], unit="ms"); f = d["f"].resample("1D").sum(); p = d["p"].resample("1D").last().ffill()
        on = (f.rolling(7).mean() > 0).shift(1).fillna(False).astype(bool); ch = on.astype(int).diff().abs().fillna(0); n += int(ch.sum())
        P.append(pd.DataFrame({"price": -(p.diff().fillna(0)) * on / 2, "fund": f * on / 2, "cost": -ch * (TAKER + .0012) / 2, "turn": ch, "gross": on * .5}))
    S = sum(x.reindex(P[0].index) .fillna(0) for x in P) / len(coins); S = S[S.index >= START]; S["net"] = S.price + S.fund + S.cost
    return {"s": S, "t": pd.DataFrame(columns=["coin", "side", "a", "b", "net"]), "coin": None, "miss": 0, "day": 1., "ix": S.index}
def green(n=3, below=True, regime=False, rand=0):
    sig = []; rng = random.Random(7); pool = []
    for c, (b0, z) in HB.items():
        if c not in C.columns: continue
        o, cl = z[:, 0], z[:, 3]; g = cl > o; avg = pd.Series(cl).rolling(168, min_periods=150).mean().to_numpy(); u = U[c].reindex(ix).to_dict(); t0 = int(pd.Timestamp(PERH["train"][0]).value // 10**9 // 3600)
        for k in range(168, len(z)):
            t = b0 + k; day = pd.Timestamp((t // 24) * 24 * H, unit="ms") - pd.Timedelta(days=1)
            if t < t0 or not u.get(day, False): continue
            if regime and not C["BTC"].get(day, 0) < MA[50].get(day, 0): continue
            pool.append((t, c, -1))
            if g[k - n + 1:k + 1].all() and not g[k - n] and (not below or cl[k] < avg[k]): sig.append((t, c, -1))
    if rand: sig = rng.sample(pool, len(sig))
    rng.shuffle(sig); return sorted(sig, key=lambda x: x[0])
_ev = None
def wallets(agree=1, size=1e5):
    global _ev
    if _ev is None:
        _ev = []
        for f in [f for d in WD for f in d.glob("0x*.json")]:
            w = json.loads(f.read_text())
            if "fast" in w or not w["pnl"]: continue
            T = [t for t, _ in w["pnl"]]; V = [v for _, v in w["pnl"]]; at = lambda t: V[i] if (i := np.searchsorted(T, t, "right") - 1) >= 0 else 0; by = collections.defaultdict(list)
            for c, t, s, q, px in w["fills"]: by[c].append((t, s, q, px))
            for c, z in by.items():
                z.sort(); flat = None
                for t, s, q, px in z:
                    for v in (s, s + q):
                        if abs(v) * px < 1e4: flat = t
                        elif abs(v) * px >= size and flat is not None:
                            if t - flat <= D and at(t) >= 1e6 and at(t) > at(t - 30 * D): _ev.append((t // H, c, 1 if v > 0 else -1, f.stem))
                            flat = None
        _ev = sorted(set(_ev))
    if agree == 1: return [e[:3] for e in _ev if e[1] in HB]
    out = []; last = {}
    for t, c, s, a in _ev:
        q = [x for x in last.get(c, []) if t - x[0] <= 72 and x[2] == s and x[3] != a]; last.setdefault(c, []).append((t, c, s, a))
        if len({x[3] for x in q}) >= agree - 1 and c in HB: out.append((t, c, s))
    return out
def hold1(c): return {ix[ix.get_loc(START)]: pd.Series({c: 1.})}
EV = lambda sig, **k: (lambda c, k: events(HB, X["FU"], sig(), cost=c, **k))(k.pop("cost", TAKER), k)
J = {}
def add(g, n, f): J[f"{g} | {n}"] = f
M28 = lambda **k: ranked(mom(28), **k); FS = lambda k: X["f"].rolling(k).sum().where(X["fn"].rolling(k).sum() >= 20 * k)
add("A", "BASE", lambda: daily(X, M28())); add("A", "stress cost", lambda: daily(X, M28(), STRESS)); add("A", "maker", lambda: daily(X, M28(), MAKER)); add("A", "one day late", lambda: daily(X, M28(), delay=1)); add("A", "no funding", lambda: daily(X, M28(), funding=False)); add("A", "day move cap 25%", lambda: daily(X, M28(), cap=.25))
for k in (14, 56): add("A", f"{k}-day rank", lambda k=k: daily(X, ranked(mom(k))))
for q in (.1, .3): add("A", f"top/bottom {q:.0%}", lambda q=q: daily(X, M28(frac=q)))
add("A", "daily rebalance", lambda: daily(X, M28(every=1))); add("A", "long only", lambda: daily(X, M28(legs="l"))); add("A", "short only", lambda: daily(X, M28(legs="s"))); add("A", "longs only when BTC>50d", lambda: daily(X, M28(regime="long"))); add("A", "long only, BTC>50d else cash", lambda: daily(X, M28(legs="l", regime="long"))); add("A", "short only, BTC<50d else cash", lambda: daily(X, M28(legs="s", regime="both")))
add("B", "BASE", lambda: daily(X, trend(50))); add("B", "stress cost", lambda: daily(X, trend(50), STRESS)); add("B", "maker", lambda: daily(X, trend(50), MAKER)); add("B", "one day late", lambda: daily(X, trend(50), delay=1))
for n in (30, 100, 200): add("B", f"{n}-day", lambda n=n: daily(X, trend(n)))
add("B", "50-day long/short", lambda: daily(X, trend(50, short=True))); add("B", "basket with 50-day switch", lambda: daily(X, trend(50, basket=True)))
add("bench", "hold BTC", lambda: daily(X, hold1("BTC"))); add("bench", "hold basket (weekly)", lambda: daily(X, basket()))
G = dict(tp=.05, sl=.08)
add("C", "BASE", lambda: EV(green, **G)); add("C", "stress cost", lambda: EV(green, cost=STRESS, **G)); add("C", "maker", lambda: EV(green, cost=MAKER, **G)); add("C", "one hour late", lambda: EV(green, delay=1, **G)); add("C", "random entries, same coins", lambda: EV(lambda: green(rand=1), **G)); add("C", "no average condition", lambda: EV(lambda: green(below=False), **G)); add("C", "BTC<50d only", lambda: EV(lambda: green(regime=True), **G)); add("C", "time exit only 24h", lambda: EV(green, hold=24)); add("C", "time exit only 7d", lambda: EV(green))
for n in (2, 4, 5): add("C", f"{n} candles", lambda n=n: EV(lambda: green(n), **G))
for a, b in ((.03, .05), (.03, .08), (.05, .05), (.08, .08), (.1, .1), (.05, .15)): add("C", f"tp {a:.0%} sl {b:.0%}", lambda a=a, b=b: EV(green, tp=a, sl=b))
FR = lambda k=7, **q: ranked(FS(k), low_long=True, **q)
add("D1", "BASE", lambda: daily(X, FR())); add("D1", "stress cost", lambda: daily(X, FR(), STRESS)); add("D1", "maker", lambda: daily(X, FR(), MAKER)); add("D1", "one day late", lambda: daily(X, FR(), delay=1)); add("D1", "no funding (price only)", lambda: daily(X, FR(), funding=False)); add("D1", "day move cap 25%", lambda: daily(X, FR(), cap=.25))
for k in (1, 3, 14): add("D1", f"{k}-day funding", lambda k=k: daily(X, FR(k)))
for q in (.1, .3): add("D1", f"top/bottom {q:.0%}", lambda q=q: daily(X, FR(frac=q)))
add("D1", "long low-funding only", lambda: daily(X, FR(legs="l"))); add("D1", "short high-funding only", lambda: daily(X, FR(legs="s")))
add("D2", "BASE", lambda: carry()); add("D2", "BTC+ETH only", lambda: carry(("BTC", "ETH")))
E1 = dict(hold=168); add("E", "BASE", lambda: EV(wallets, **E1)); add("E", "stress cost", lambda: EV(wallets, cost=STRESS, **E1)); add("E", "maker", lambda: EV(wallets, cost=MAKER, **E1)); add("E", "one hour late", lambda: EV(wallets, delay=1, **E1))
for k in (6, 24): add("E", f"{k} h late", lambda k=k: EV(wallets, delay=k, **E1))
for k in (24, 72): add("E", f"hold {k} h", lambda k=k: EV(wallets, hold=k))
add("E", "2+ wallets in 72 h", lambda: EV(lambda: wallets(2), **E1)); add("E", "3+ wallets in 72 h", lambda: EV(lambda: wallets(3), **E1)); add("E", "shorts only", lambda: EV(lambda: [e for e in wallets() if e[2] < 0], **E1)); add("E", "longs only", lambda: EV(lambda: [e for e in wallets() if e[2] > 0], **E1)); add("E", "opposite side", lambda: EV(lambda: [(t, c, -s) for t, c, s in wallets()], **E1))
def work(k):
    r = J[k](); hr = k[0] in "CE" ; P = PERH if hr else PER; o = {p: stats(r, *v) for p, v in P.items()}; o["all"] = stats(r, P["train"][0], END.strftime("%F")) if not hr else stats(r); s = r["s"]["net"]; o["boot"] = [float(x) for x in boot(s, 7 if hr else 28)]; o["miss"] = float(r["miss"]) if "miss" in r else None
    o["month"] = {str(m)[:7]: float((1 + x).prod() - 1) for m, x in s.groupby(s.index.to_period("M"))}; o["skip"] = r.get("skip"); T = r["t"]
    if len(T): g = T.groupby("coin")["net"].agg(["sum", "count"]).sort_values("sum"); o["best"] = [(i, round(float(a), 2), int(n)) for i, (a, n) in g.tail(3)[::-1].iterrows()]; o["worst"] = [(i, round(float(a), 2), int(n)) for i, (a, n) in g.head(3).iterrows()]
    return k, o, (s if "BASE" in k or "bench" in k else None)
f = lambda x, p=1: "   n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x*100:+.{p}f}%"
if __name__ == "__main__":
    t0 = time.time(); only = os.environ.get("ONLY")
    with Pool(12) as p: Z = {k: (o, s) for k, o, s in p.imap(work, [k for k in J if not only or k.split(" |")[0] in only.split(",")], 1)}
    out = [f"Hyperliquid backtests, rules in RULES.md. {len(Z)} runs, {time.strftime('%F')}. Coins with candles {C.shape[1]}, liquid coins per day median {int(U.loc[START:].sum(1).median())}, data flags {len(X['check'])}: " + "; ".join(f"{a} {b}" for a, b in X["check"][:12])]
    for k, (o, _) in Z.items():
        out.append(f"\n{k}   funding hours assumed: {f(o['miss'])}" + (f"   signals skipped (full): {o['skip']}" if o["skip"] else ""))
        for p in ("train", "validation", "test", "all"):
            q = o.get(p)
            if q: out.append(f"  {p:10s} net {f(q['ret'])} ({f(q['ann'])}/yr) sharpe {q['sharpe']:+.2f} sortino {q['sortino']:+.2f} maxdd {f(q['mdd'])} | price {f(q['price'])} funding {f(q['fund'])} costs {f(q['cost'])} turnover {q['turn_yr']:.0f}x/yr | trades {q['n']} win {f(q['win'],0)} pf {q['pf'] and round(q['pf'],2)} avg {f(q['exp'],2)} (long {f(q['exp_long'],2)}, short {f(q['exp_short'],2)}) hold {q['hold'] and round(q['hold'],1)}d")
        out.append(f"  bootstrap 90% of yearly mean: {f(o['boot'][0],0)} to {f(o['boot'][1],0)}, share <=0 {o['boot'][2]:.0%}; best {o.get('best')} worst {o.get('worst')}")
    S = pd.DataFrame({k: s for k, (_, s) in Z.items() if s is not None})
    if not only and len(S.columns) > 3: out.append("\nDaily-return correlation of the base versions\n" + S.corr().round(2).to_string())
    Path(__file__).with_name("results.txt").write_text("\n".join(out) + "\n"); json.dump({k: o for k, (o, _) in Z.items()}, open(Path(__file__).with_name("runs.json"), "w"), default=float); S.to_pickle("/tmp/hlbt_base.pkl"); print(f"{len(Z)} runs in {time.time()-t0:.0f}s")

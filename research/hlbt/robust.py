"""Trying to break the two leads of the wider search: other rebalance days, scrambled training outcomes (placebo), best coins removed, single features removed, yearly results.
PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/robust.py"""
import wide, run
from wide import *
ML, TR = "Learning model (walk-forward) | BASE", "28-day trend, volatility-scaled | BASE"; FN = ["3d", "7d", "14d", "28d", "56d", "vol", "max day", "beta", "90d high", "vol surge", "size", "skew"]
def off(k): f = lambda e=7: [d for d in ix[(ix >= START) & (ix < END)][(k if e == 7 else 0)::e]]; wide.weeks = f; run.weeks = f
def job(a):
    kind, x = a; off(0); sh = lambda z: (stats(z)["sharpe"], stats(z)["ret"])
    if kind == "off": n, k = x; off(k); z = Q[n](); return a, [stats(z, *PER[p])["ret"] for p in PER] + [sh(z)[0]]
    if kind == "placebo": return a, sh(daily(X, LST["ml"](shuf=x)))
    if kind == "drop": return a, sh(daily(X, LST["ml"](drop=(x,))))
    if kind == "coins":
        n, k = x; z = Q[n](); c = (z["coin"].sum(axis=1)).sort_values(ascending=False); W = LST["ml"]() if n == ML else None; ban = list(c.index[:k])
        s0 = U[ban].copy(); U[ban] = False
        try: z2 = Q[n]()
        finally: U[ban] = s0
        return a, (ban, *sh(z2), [stats(z2, *PER[p])["ret"] for p in PER])
if __name__ == "__main__":
    J_ = [("off", (n, k)) for n in (ML, TR) for k in range(7)] + [("placebo", i) for i in range(150)] + [("drop", i) for i in range(12)] + [("coins", (n, k)) for n in (ML, TR) for k in (3, 6)]
    with multiprocessing.get_context("fork").Pool(14) as p: R_ = p.map(job, J_, 1)
    g = lambda k: [(a[1], v) for a, v in R_ if a[0] == k]; P = lambda x: f"{x*100:+.0f}%"
    for n, m in ((ML, "MODEL"), (TR, "TREND")):
        print(m, "by rebalance day (train, validation, test, Sharpe):"); [print("  ", k[1], *(P(q) for q in v[:3]), round(v[3], 2)) for k, v in g("off") if k[0] == n]
        [print("   without its best", k[1], v[0], "Sharpe", round(v[1], 2), P(v[2]), [P(q) for q in v[3]]) for k, v in g("coins") if k[0] == n]
    off(0); b = stats(Q[ML]())["sharpe"]; pl = np.array([v[0] for _, v in g("placebo")]); print(f"PLACEBO model on scrambled outcomes: real Sharpe {b:.2f}; placebo mean {pl.mean():.2f}, 95th {np.percentile(pl,95):.2f}, share at or above real {(pl>=b).mean():.1%}")
    print("without one feature:", {FN[k]: round(v[0], 2) for k, v in g("drop")}); inf = {}; LST["ml"](info=inf); print("last weights:", dict(zip(FN, np.round(list(inf.values())[-1], 2))))
    for n in (ML, TR): z = Q[n](); s = z["s"]["net"]; print(n[:14], "years", {str(y): P((1 + v).prod() - 1) for y, v in s.groupby(s.index.year)}, "corr BTC", round(s.corr(rb), 2), "long/short legs", z["coin"].sum().round(2).to_dict(), "from", s.index[0].date(), "missing funding", P(z["miss"]))

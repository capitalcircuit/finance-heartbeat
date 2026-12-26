"""Do steady winners keep winning, and what kind of accounts are they? Random account sample (~/research-data/hl_fair), weighted.   PYTHONPATH=~/research-data/pylib python3 research/hlbt/skill.py"""
import glob, json, os
import numpy as np
F = {f.split("/")[-1][:-5]: json.load(open(f)) for f in glob.glob(os.path.expanduser("~/research-data/hl_fair/0x*.json"))}; D = 864e5; now = max(j["h"][-1][0] for j in F.values() if j["h"]); rng = np.random.default_rng(0)
def table(cut, need=120, back=365):
    T = now - cut * D; R = []
    for a, j in F.items():
        h = np.array(j["h"])
        if len(h) < 10 or T - h[0, 0] < need * D: continue
        f = lambda t: np.interp(t, h[:, 0], h[:, 1]); g = np.arange(T - min(back * D, T - h[0, 0]), T + 1, 14 * D); p = np.diff(f(g)); p2 = np.diff(f(np.arange(T, now + 1, 14 * D))); av = np.array(j["av"])
        if (p != 0).sum() < 6 or (p2 != 0).mean() <= .3: continue
        A = max(np.median(av[(av[:, 0] <= T) & (av[:, 0] > T - back * D), 1]) if ((av[:, 0] <= T) & (av[:, 0] > T - back * D)).any() else 0, 1); life = (now - h[0, 0]) / D
        R.append((a, j["w"], p.mean() / (p.std() + 1), f(T) - f(g[0]), f(now) - f(T), j["pvlm"] / life / A, (f(T) - f(g[0])) / (j["pvlm"] / life * (T - g[0]) / D + 1) * 1e4, (p > 0).mean(), A, p2.mean() / (p2.std() + 1)))
    return R
if __name__ == "__main__":
    for cut in (365, 270, 180, 90):
        R = table(cut); w = np.array([r[1] for r in R]); X = np.array([r[2:] for r in R], float); fut = X[:, 2] > 0; print(f"\n{cut} days ago: {len(R)} accounts, all later profitable {np.average(fut, weights=w):.0%}")
        o = np.argsort(-X[:, 0]); cw = np.cumsum(w[o]) / w.sum()
        for q in (.05, .1, .2):                                            # the steadiest share of the whole (weighted) population
            for nm, m0 in (("all", np.ones(len(R), bool)), ("slower (turnover < 3x a day)", X[:, 3] < 3), ("fast (3x+)", X[:, 3] >= 3)):
                m = np.zeros(len(R), bool); m[o[cw <= q]] = True; m &= m0
                if m.sum() < 8: continue
                r = m0 & ~m; d = np.average(fut[m], weights=w[m]) - np.average(fut[r], weights=w[r]); pm = []
                for _ in range(1000): z = np.empty(len(R)); i = np.nonzero(m0)[0]; z[i] = fut[rng.permutation(i)]; pm.append(np.average(z[m], weights=w[m]) - np.average(z[r], weights=w[r]))
                k = X[m]; print(f"  steadiest {q:.0%} {nm:29s} n {m.sum():3d}: later profitable {np.average(fut[m], weights=w[m]):.0%} vs rest {np.average(fut[r], weights=w[r]):.0%} p {np.mean(np.array(pm) >= d):.3f} | median: turnover {np.median(k[:, 3]):.1f}x/day, profit {np.median(k[:, 4]):.1f} bp of volume, account ${np.median(k[:, 6])/1e3:.0f}K, later profit ${np.median(k[:, 2])/1e3:+.0f}K")

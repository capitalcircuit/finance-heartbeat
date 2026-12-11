"""Can a multi-signal model predict perp returns? Walk-forward ridge regression, plain Python (no numpy available).

Data: Binance hourly perps (40 coins incl. LUNA/FTT, 2020-2026) + 8h funding. Every 4 hours, for every coin:
  features (all known at that hour): returns over 1/4/24/72/168h scaled by the coin's volatility, 24h vs 7-day volatility,
  24h vs 7-day volume, latest funding and its 7-day average, position inside the 24h and 7-day high-low range, BTC's
  1/4/24h returns, hour of day (sin/cos), and a constant.
  target: the next H hours' return scaled by the coin's volatility (H = 1, 4, 24).
Walk-forward: train on everything BEFORE month M (expanding window, features standardized on the training rows), predict
month M; nothing from month M or later is used to predict it. First predicted month 2021-07; "out-of-sample" headline =
2023-01 on, like the other tests.
Scored: correlation of prediction with outcome (IC), hit rate of the sign, and two strategies after Hyperliquid costs
(0.045% taker + 0.05% slippage per side): directional (trade a coin only when |prediction| is in its top 10% of the
training set) and market-neutral (each 4h, long the 5 highest and short the 5 lowest predictions, hold 4h).

    python3 research/ml_predict.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
H = 3600_000
STEP = 4                      # sample every 4 hours
COST = 2 * (0.00045 + 0.0005)  # round trip
HORIZONS = (1, 4, 24)
NAMES = ["r1", "r4", "r24", "r72", "r168", "vol_ratio", "volu_ratio", "fund", "fund7", "pos24", "pos168",
         "btc1", "btc4", "btc24", "hsin", "hcos"]


def load():
    coins = {}
    for f in (HERE / "bn_data_1h").glob("*.json"):
        rows = json.loads(f.read_text())
        if len(rows) < 3000:
            continue
        fund = []
        ff = HERE / "bn_data" / f.name
        if ff.exists():
            fund = json.loads(ff.read_text())["funding"]
        coins[f.stem] = {"t": [r[0] // H * H for r in rows], "h": [r[2] for r in rows], "l": [r[3] for r in rows],
                         "c": [r[4] for r in rows], "v": [r[5] for r in rows], "fund": sorted((t // H * H, r) for t, r in fund)}
    return coins


def build(coins):
    """Returns rows: (time, coin, features[list], {H: future return}, {H: scaled target}). Uses only data <= time for features."""
    btc = coins["BTC"]
    bidx = {t: i for i, t in enumerate(btc["t"])}
    bl = [0.0] + [math.log(btc["c"][i] / btc["c"][i - 1]) for i in range(1, len(btc["c"]))]
    bcs, bcq = [0.0], [0.0]
    for x in bl:
        bcs.append(bcs[-1] + x); bcq.append(bcq[-1] + x * x)
    bsd = lambda i, k: math.sqrt(max((bcq[i + 1] - bcq[i + 1 - k]) / k - ((bcs[i + 1] - bcs[i + 1 - k]) / k) ** 2, 1e-12))
    rows = []
    for name, c in coins.items():
        t, cl, hi, lo, vo = c["t"], c["c"], c["h"], c["l"], c["v"]
        n = len(t)
        lr = [0.0] + [math.log(cl[i] / cl[i - 1]) for i in range(1, n)]
        cs, cq = [0.0], [0.0]
        for x in lr:
            cs.append(cs[-1] + x); cq.append(cq[-1] + x * x)
        sd = lambda i, k: math.sqrt(max((cq[i + 1] - cq[i + 1 - k]) / k - ((cs[i + 1] - cs[i + 1 - k]) / k) ** 2, 1e-12))
        vs = [0.0]
        for x in vo:
            vs.append(vs[-1] + x)
        fund, fi, f7 = c["fund"], 0, []
        for i in range(170, n - 25, STEP):
            if t[i] - t[i - 168] != 168 * H or t[i + 24] - t[i] != 24 * H:
                continue
            j = bidx.get(t[i])
            if j is None or j < 25:
                continue
            while fi < len(fund) and fund[fi][0] <= t[i]:
                f7.append(fund[fi]); fi += 1
            f7 = [x for x in f7 if x[0] > t[i] - 7 * 24 * H]
            s168 = sd(i, 168)
            if s168 <= 0:
                continue
            ret = lambda k: math.log(cl[i] / cl[i - k]) / (s168 * math.sqrt(k))
            bs = bsd(j, 168) if j >= 168 else s168
            bret = lambda k: math.log(btc["c"][j] / btc["c"][j - k]) / (bs * math.sqrt(k))
            h24, l24 = max(hi[i - 23:i + 1]), min(lo[i - 23:i + 1])
            h168, l168 = max(hi[i - 167:i + 1]), min(lo[i - 167:i + 1])
            hr = datetime.fromtimestamp(t[i] / 1000, timezone.utc).hour
            v24, v168 = vs[i + 1] - vs[i - 23], (vs[i + 1] - vs[i - 167]) / 7
            x = [ret(1), ret(4), ret(24), ret(72), ret(168), sd(i, 24) / s168, (v24 / v168) if v168 > 0 else 1.0,
                 (f7[-1][1] * 1e4) if f7 else 0.0, (sum(r for _, r in f7) / len(f7) * 1e4) if f7 else 0.0,
                 (cl[i] - l24) / (h24 - l24) if h24 > l24 else 0.5, (cl[i] - l168) / (h168 - l168) if h168 > l168 else 0.5,
                 bret(1), bret(4), bret(24), math.sin(hr / 24 * 2 * math.pi), math.cos(hr / 24 * 2 * math.pi)]
            fut = {k: cl[i + k] / cl[i] - 1 for k in HORIZONS}
            tgt = {k: math.log(cl[i + k] / cl[i]) / (s168 * math.sqrt(k)) for k in HORIZONS}
            # clip extreme targets so a few crashes don't dominate the fit
            tgt = {k: max(-5.0, min(5.0, v)) for k, v in tgt.items()}
            rows.append((t[i], name, x, fut, tgt))
    rows.sort(key=lambda r: r[0])
    return rows


def solve(A, b):
    """Gaussian elimination with partial pivoting for a small dense system."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[c][c]:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] if M[i][i] else 0.0 for i in range(n)]


class Ridge:
    """Accumulates X'X and X'y incrementally so the expanding-window refit each month is cheap."""
    def __init__(self, k):
        self.k = k; self.n = 0
        self.s = [0.0] * k; self.q = [0.0] * k
        self.xx = [[0.0] * (k + 1) for _ in range(k + 1)]
        self.xy = {h: [0.0] * (k + 1) for h in HORIZONS}

    def add(self, x, tgt):
        self.n += 1
        for a in range(self.k):
            self.s[a] += x[a]; self.q[a] += x[a] * x[a]
        z = x + [1.0]
        for a in range(self.k + 1):
            za = z[a]
            row = self.xx[a]
            for b in range(a, self.k + 1):
                row[b] += za * z[b]
            for h in HORIZONS:
                self.xy[h][a] += za * tgt[h]

    def fit(self, lam=0.05):
        """Ridge on standardized features: transform the raw sums instead of the data."""
        k, n = self.k, self.n
        mu = [s / n for s in self.s]
        sd = [math.sqrt(max(q / n - m * m, 1e-12)) for q, m in zip(self.q, mu)]
        XX = [[self.xx[min(a, b)][max(a, b)] for b in range(k + 1)] for a in range(k + 1)]
        # covariance of standardized features + intercept handled by centering
        C = [[(XX[a][b] / n - mu[a] * mu[b]) / (sd[a] * sd[b]) for b in range(k)] for a in range(k)]
        for a in range(k):
            C[a][a] += lam
        coefs = {}
        for h in HORIZONS:
            ym = self.xy[h][k] / n
            cxy = [(self.xy[h][a] / n - mu[a] * ym) / sd[a] for a in range(k)]
            w = solve(C, cxy)
            coefs[h] = (w, mu, sd, ym)
        return coefs


def predict(coef, x):
    w, mu, sd, ym = coef
    return ym + sum(wi * (xi - m) / s for wi, xi, m, s in zip(w, x, mu, sd))


def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    va = sum((x - ma) ** 2 for x in a); vb = sum((y - mb) ** 2 for y in b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb) if va and vb else 0.0


def main():
    coins = load()
    print(f"building features for {len(coins)} coins...", flush=True)
    rows = build(coins)
    print(f"{len(rows):,} coin-times (every {STEP}h), {datetime.fromtimestamp(rows[0][0]/1000, timezone.utc):%Y-%m} to "
          f"{datetime.fromtimestamp(rows[-1][0]/1000, timezone.utc):%Y-%m}\n", flush=True)
    month = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m")
    model = Ridge(len(NAMES))
    preds = []          # (t, coin, {H: pred}, fut, tgt)
    i, N = 0, len(rows)
    cur = month(rows[0][0])
    coefs, pred_cut = None, {}
    while i < N:
        m = month(rows[i][0])
        if m != cur:
            cur = m
            if model.n > 20000:
                coefs = model.fit()
                # threshold for "strong" predictions = 90th percentile of |pred| on the last 20k training rows
                recent = rows[max(0, i - 20000):i]
                pred_cut = {h: sorted(abs(predict(coefs[h], r[2])) for r in recent)[int(0.9 * len(recent))] for h in HORIZONS}
        j = i
        while j < N and month(rows[j][0]) == m:
            j += 1
        if coefs and m >= "2021-07":
            for r in rows[i:j]:
                p = {h: predict(coefs[h], r[2]) for h in HORIZONS}
                preds.append((r[0], r[1], p, r[3], r[4], dict(pred_cut)))
        for r in rows[i:j]:        # month M becomes training data only AFTER it has been predicted
            model.add(r[2], r[4])
        i = j

    final = model.fit()
    print("Model weights in the final fit (standardized; positive = predicts UP). 24h horizon:")
    print("  " + ", ".join(f"{n} {w:+.3f}" for n, w in sorted(zip(NAMES, final[24][0]), key=lambda x: -abs(x[1]))))
    print()
    SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
    for lab, sel in (("2021-07..2022 (walk-forward)", lambda t: t < SPLIT), ("2023..2026 (walk-forward, headline)", lambda t: t >= SPLIT)):
        P = [p for p in preds if sel(p[0])]
        print(f"=== {lab}: {len(P):,} predictions ===")
        for h in HORIZONS:
            pr = [p[2][h] for p in P]; tg = [p[4][h] for p in P]; fu = [p[3][h] for p in P]
            hit = sum((a > 0) == (b > 0) for a, b in zip(pr, fu) if b != 0) / len(P)
            # IC per timestamp (cross-section), averaged
            byt = {}
            for p in P:
                byt.setdefault(p[0], []).append((p[2][h], p[4][h]))
            ics = [corr([a for a, _ in v], [b for _, b in v]) for v in byt.values() if len(v) >= 10]
            ict = st.mean(ics) / (st.pstdev(ics) / math.sqrt(len(ics))) if ics and st.pstdev(ics) else 0
            # directional: strong predictions only, one trade per signal, hold h hours
            strong = [(p[0], (1 if p[2][h] > 0 else -1) * p[3][h] - COST) for p in P if abs(p[2][h]) > p[5].get(h, 9e9)]
            sr = [x for _, x in strong]
            days = {}
            for t, x in strong:
                days.setdefault(t // 86400_000, []).append(x)
            dm = [sum(v) for v in days.values()]
            td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if len(dm) > 2 and st.pstdev(dm) else 0
            print(f"  next {h:2d}h: overall correlation {corr(pr, tg):+.4f} | hit rate {hit*100:.1f}% | cross-section IC "
                  f"{st.mean(ics):+.4f} (t {ict:+.1f})")
            if sr:
                print(f"           strong-signal trades: {len(sr):,} ({len(sr)/max(1,len(days)):.1f}/day), win {sum(x>0 for x in sr)/len(sr)*100:.0f}%, "
                      f"avg {st.mean(sr)*100:+.3f}% after costs, t(days) {td:+.1f}")
        # market-neutral: each timestamp, long top 5 / short bottom 5 by 4h prediction, hold 4h
        byt = {}
        for p in P:
            byt.setdefault(p[0], []).append((p[2][4], p[3][4]))
        ls = []
        for t, v in sorted(byt.items()):
            if len(v) < 20:
                continue
            v.sort()
            ls.append(st.mean(f for _, f in v[-5:]) - st.mean(f for _, f in v[:5]) - COST)  # full turnover assumed
        if ls:
            print(f"  market-neutral top5/bottom5 every 4h: avg {st.mean(ls)*100:+.3f}% per 4h after costs, "
                  f"gross {st.mean(ls)*100 + COST*100:+.3f}%, win {sum(x>0 for x in ls)/len(ls)*100:.0f}%, "
                  f"t {st.mean(ls)/(st.pstdev(ls)/math.sqrt(len(ls))):+.1f}")
        print()


if __name__ == "__main__":
    main()

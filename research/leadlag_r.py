"""(robustness of leadlag_c; features copied from leadlag.py) Lead-lag study for the top 50 crypto perps and major US stocks (hourly). Fixed BEFORE looking at results.
Data: Binance USDT perps hourly incl. delisted (~/pump-fade/data/binance, Dec 2023 - Nov 2026) + Yahoo hourly US stocks/ETFs
(~/research-data/stocks_1h.pkl, Jan 2024 - Dec 2026; research only).
Universe: each calendar month, the 50 perps with the most quote volume over the previous 30 days (point in time; stablecoins out).
Periods: discovery Dec 2023 - Dec 2024 | validation 2025 | holdout 2026. Rules are chosen on discovery only.
Pass = after costs, avg > 0 with t >= 2 in validation AND holdout (t over weekly averages). Costs: 0.10% per round trip per coin
(taker 0.045% x2 + slippage) + real funding.

PART A  cross-sectional: which coins lag and catch up? Features at the close of hour t (only past data):
  own_k      the coin's own return over the last k hours (k = 1, 3, 6, 24)
  btcgap_k   beta x BTC return over k hours minus the coin's return (beta from the previous 30 days). > 0 = the coin lagged BTC's move
  peergap_k  average return of its 5 most correlated coins (previous 30 days; BTC/ETH excluded) minus its own. > 0 = lagged its peers
  mktgap_k   equal-weight top-50 return minus own
  Target: the coin's return over the next h hours (h = 1, 4, 12, 24) minus the universe average (what a long-short or a relative short earns).
  Measured as rank IC (Spearman) per hour, averaged; t over weekly means. Then decile books for the best feature/horizon from discovery.
PART B  (SUPERSEDED by leadlag_b.py: here a Binance close was stamped at its hour START, so the reverse test overlapped by 30 min)
  time series: do US stocks lead crypto within the day? Stock hour [HH:30, HH+1:30) -> crypto next full hour (from HH+2:00),
  and the reverse (crypto hour -> the next stock hour). Pooled across BTC/ETH/SOL and the top-50 basket.
PART C  the strategies picked in A/B on discovery, tested once on validation and holdout, short-only and long-short.
    python research/leadlag.py   -> research/leadlag.txt"""
import pickle, sys
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load, shift

HR = 3_600_000
OUT = []
D0, D1 = pd.Timestamp("2025-01-01", tz="UTC"), pd.Timestamp("2026-01-01", tz="UTC")   # discovery < D0 <= validation < D1 <= holdout
COST = .001


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


names, T, O, H, L, C, V, FU = load(Path.home() / "pump-fade/data/binance")
TT = pd.to_datetime(T, unit="ms", utc=True)
N, n = C.shape
ix = {s: i for i, s in enumerate(names)}
STABLE = {"USDCUSDT", "BTCDOMUSDT", "FDUSDUSDT", "TUSDUSDT", "USDPUSDT", "EURUSDT", "DEFIUSDT"}
lc = np.log(C.astype(np.float64))
r1 = np.diff(lc, axis=1, prepend=np.nan)
r1[~np.isfinite(r1)] = np.nan
r1 = np.clip(r1, -.5, .5)
PER = np.where(TT < D0, 0, np.where(TT < D1, 1, 2))
PNAME = ["discovery", "validation", "holdout"]

# ---------- universe: top 50 by previous-30-day quote volume, re-picked monthly
qv = np.nan_to_num(V.astype(np.float64))
cqv = np.cumsum(qv, axis=1)
U = np.zeros((N, n), bool)
mstarts = [i for i in range(1, n) if TT[i].day == 1 and TT[i].hour == 0] + [n]
if mstarts[0] > 720:
    mstarts = [720] + mstarts
for a, b in zip(mstarts[:-1], mstarts[1:]):
    if a < 720: continue
    vol30 = cqv[:, a - 1] - cqv[:, a - 721]
    alive = np.isfinite(C[:, a - 1]) & np.isfinite(C[:, a - 721])
    vol30[~alive] = -1
    for s in STABLE:
        if s in ix: vol30[ix[s]] = -1
    top = np.argsort(-vol30)[:50]
    U[top, a:b] = True
U &= np.isfinite(C)
say(f"Data: {N} perps, {n} hours {TT[0].date()} -> {TT[-1].date()}; universe = top 50 by volume each month ({len(set(np.where(U.any(axis=1))[0]))} different coins over time)")

# ---------- rolling features (betas and peers refreshed daily from the previous 30 days)
def rsumk(A, k):
    c = np.cumsum(np.nan_to_num(A), axis=1); out = np.full_like(A, np.nan); out[:, k:] = c[:, k:] - c[:, :-k]; return out

R = {k: rsumk(r1, k) for k in (1, 3, 6, 24)}
ib = ix["BTCUSDT"]
mkt1 = np.where(U, r1, np.nan); mkt1 = np.nanmean(mkt1, axis=0)
MK = {k: np.convolve(np.nan_to_num(mkt1), np.ones(k), "full")[:n] for k in (1, 3, 6, 24)}
beta = np.full((N, n), np.nan)
peers = {}   # day start index -> {coin: [peer indices]}
days = list(range(720, n, 24))
for d in days:
    w = slice(d - 720, d)
    uu = np.where(U[:, d] if d < n else U[:, -1])[0]
    if len(uu) < 10: continue
    X = r1[uu, w]; b = r1[ib, w]
    ok = np.isfinite(X) & np.isfinite(b)
    Xz = np.where(ok, X, 0); bz = np.where(ok, b, 0); cnt = ok.sum(1)
    mb = (bz.sum(1) / np.maximum(cnt, 1)); mx = Xz.sum(1) / np.maximum(cnt, 1)
    cov = ((Xz - mx[:, None]) * (bz - mb[:, None]) * ok).sum(1) / np.maximum(cnt - 1, 1)
    var = (((bz - mb[:, None]) ** 2) * ok).sum(1) / np.maximum(cnt - 1, 1)
    bt = np.where(cnt > 300, cov / np.where(var > 0, var, np.nan), np.nan)
    beta[uu, d:d + 24] = bt[:, None]
    df = pd.DataFrame(X.T); cm = df.corr(min_periods=300).values.copy()
    np.fill_diagonal(cm, -9)
    ex = [j for j, u in enumerate(uu) if names[u] in ("BTCUSDT", "ETHUSDT")]
    cm[:, ex] = -9
    peers[d] = {u: uu[np.argsort(-np.nan_to_num(cm[j], nan=-9))[:5]] for j, u in enumerate(uu)}
PG = {k: np.full((N, n), np.nan) for k in (1, 3, 6, 24)}
for d in days:
    if d not in peers: continue
    e = min(d + 24, n)
    for u, pp in peers[d].items():
        for k in PG:
            PG[k][u, d:e] = np.nanmean(R[k][pp, d:e], axis=0) - R[k][u, d:e]
F = {}
for k in (1, 3, 6, 24):
    F[f"own_{k}"] = R[k]
    F[f"btcgap_{k}"] = beta * R[k][ib][None, :] - R[k]
    F[f"peergap_{k}"] = PG[k]
    F[f"mktgap_{k}"] = MK[k][None, :] - R[k]
HZ = (1, 4, 12, 24)
FWD = {}
for h in HZ:
    f = np.full((N, n), np.nan); f[:, :-h] = lc[:, h:] - lc[:, :-h]
    f = np.where(U, f, np.nan)
    FWD[h] = f - np.nanmean(f, axis=0)   # relative to the universe average
del cqv, qv



# ---------- ROBUSTNESS of "short the coins that beat the top-50 average most over the last 24 h, hold 24 h". Checks fixed before results.
say("\nROBUSTNESS: short the N top-50 coins that rose most vs the top-50 average over the last 24 h; hold 24 h; taker 0.10% + real funding")
X = F["mktgap_24"]; BT = lc[ib]
def book(N, frac=None, late=0, offset=0, hedge=False):
    res = []
    for t in range(744 + offset, n - 24 - late, 24):
        m = U[:, t] & np.isfinite(X[:, t])
        te = t + late
        m &= np.isfinite(lc[:, te]) & np.isfinite(lc[:, te + 24])
        if m.sum() < 30: continue
        u = np.where(m)[0]; o = np.argsort(X[u, t]); k = max(1, int(len(u) * frac)) if frac else N
        lo = u[o[:k]]
        ret = lc[lo, te + 24] - lc[lo, te]; fund = FU[lo, te + 24] - FU[lo, te]
        g = -ret + fund - COST
        if hedge:
            g = g + beta[lo, t] * (BT[te + 24] - BT[te]) - COST * np.abs(beta[lo, t])   # long beta x BTC
        avg = np.nanmean(lc[u, te + 24] - lc[u, te])
        res.append((TT[te], np.nanmean(g), np.nanmean(g) + avg, np.nanmin(g), np.nanmax(g)))
    return pd.DataFrame(res, columns=["t", "net", "rel", "worst", "best"]).set_index("t")
def line(lab, B, col="net"):
    p = per_stats(B[col])
    say(f"  {lab:<44} " + " | ".join(f"{m * 100:+.3f}% t={t:+.1f}" for m, t, _ in p))
def per_stats(s):
    out = []
    for a, b in ((None, D0), (D0, D1), (D1, None)):
        x = s[(s.index >= a) if a is not None else np.ones(len(s), bool)]; x = x[x.index < b] if b is not None else x
        w = x.groupby(x.index.tz_localize(None).to_period("W")).mean()
        out.append((w.mean(), w.mean() / (w.std(ddof=1) / sqrt(len(w))) if len(w) > 3 else np.nan, len(x)))
    return out
say("  columns: discovery 2024 | validation 2025 | holdout 2026  (per 24 h trade, average over the shorted coins)")
say(" a) how many coins (entry 00:00 UTC):")
for N, fr in ((1, None), (3, None), (5, None), (None, .1)):
    B = book(N, fr); lab = f"N={N}" if N else "10%"
    line(f"short {lab}", B); line(f"   minus shorting the whole top 50", B, "rel")
say(" b) every entry hour of the day (N=3), averaged over the 24 start hours:")
allb = []
for off in range(24):
    B = book(3, offset=off); allb.append(B)
A = pd.concat(allb).sort_index()
line("short 3, all 24 start hours pooled", A); line("   minus shorting the whole top 50", A, "rel")
hrs = []
for off in range(24):
    p = per_stats(allb[off]["rel"]); hrs.append((off, p[1][0], p[2][0]))
say("   start hours with the relative edge > 0 in BOTH 2025 and 2026: " + f"{sum(1 for _, a, b in hrs if a > 0 and b > 0)} of 24")
say(" c) one hour late (N=3, pooled start hours):")
A2 = pd.concat([book(3, late=1, offset=o) for o in range(0, 24, 3)]).sort_index()
line("short 3, entered 1 h after the signal", A2); line("   minus shorting the whole top 50", A2, "rel")
say(" d) hedged with BTC (short the coins, long beta x BTC; still has a long leg):")
A3 = pd.concat([book(3, offset=o, hedge=True) for o in range(0, 24, 3)]).sort_index()
line("short 3, BTC-hedged", A3)
say(" e) by quarter (N=3, pooled start hours): net | relative")
q = A.groupby(A.index.tz_localize(None).to_period("Q"))
for k, g in q:
    say(f"    {k}: net {g['net'].mean() * 100:+.2f}%  rel {g['rel'].mean() * 100:+.2f}%  worst single coin {g['worst'].min() * 100:+.0f}%  trades {len(g)}")
say(" f) risk of the plain version (N=3, 00:00 UTC, 1/3 of capital per coin, 1x):")
B = book(3)
eq = (1 + B["net"]).cumprod(); dd = (eq / eq.cummax() - 1).min()
say(f"    {len(B)} days, total {(eq.iloc[-1] - 1) * 100:+.0f}%, worst day {B['net'].min() * 100:+.1f}%, worst single coin {B['worst'].min() * 100:+.0f}%, max drawdown {dd * 100:.0f}%, days positive {(B['net'] > 0).mean() * 100:.0f}%")
for y in (2024, 2025, 2026):
    g = B[B.index.year == y]; e = (1 + g["net"]).cumprod()
    say(f"    {y}: {(e.iloc[-1] - 1) * 100:+.0f}%  max drawdown {(e / e.cummax() - 1).min() * 100:.0f}%")
(Path(__file__).parent / "leadlag_r.txt").write_text("\n".join(OUT) + "\n")

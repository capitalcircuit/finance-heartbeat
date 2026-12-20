"""Lead-lag study for the top 50 crypto perps and major US stocks (hourly). Fixed BEFORE looking at results.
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

# ---------- PART A: rank IC
def rank_ic(X, Y, rows):
    """Spearman per hour over the universe; returns per-hour ICs (nan where < 20 coins)."""
    out = np.full(n, np.nan)
    for t in rows:
        m = U[:, t] & np.isfinite(X[:, t]) & np.isfinite(Y[:, t])
        if m.sum() < 20: continue
        a = np.argsort(np.argsort(X[m, t])); b = np.argsort(np.argsort(Y[m, t]))
        out[t] = np.corrcoef(a, b)[0, 1]
    return out

def wk_t(x, mask):
    s = pd.Series(x[mask], index=TT[mask]).dropna()
    w = s.groupby(s.index.to_period("W")).mean()
    return (w.mean(), w.mean() / (w.std(ddof=1) / sqrt(len(w))) if len(w) > 3 else np.nan, len(w))

say("\nPART A. WHICH COINS LAG AND CATCH UP? rank IC of each feature with the next-h-hour relative return (t over weeks)")
say("  + IC = higher feature -> coin does better next. A 'gap' feature with + IC means laggards catch up.")
rows = np.arange(744, n - 24, 2)   # every 2nd hour (speed)
ICS = {}
say(f"  {'feature':<12}" + "".join(f"{'h=' + str(h):>27}" for h in HZ))
for fn, X in F.items():
    line = f"  {fn:<12}"
    for h in HZ:
        ic = rank_ic(X, FWD[h], rows); ICS[(fn, h)] = ic
        parts = []
        for p in range(3):
            m, t, _ = wk_t(ic, PER == p)
            parts.append(f"{m * 100:+.1f}({t:+.0f})")
        line += f"{' '.join(parts):>27}"
    say(line)
say("  each cell: IC x100 (t) for discovery / validation / holdout")

# ---------- PART A2: decile books for the strongest discovery signals, net of costs
say("\nPART A2. BOOKS FROM THE 6 STRONGEST DISCOVERY FEATURES (by |t|), each at its best discovery horizon")
cand = sorted(((abs(wk_t(ICS[k], PER == 0)[1]), k) for k in ICS), reverse=True)
picked, seen = [], set()
for _, (fn, h) in cand:
    if fn in seen: continue
    seen.add(fn); picked.append((fn, h))
    if len(picked) == 6: break
def book(fn, h, sign):
    """Every h hours: rank by feature (sign: +1 = high feature expected to do better). Short = worst-expected 10%, long = best 10%.
    Returns per-rebalance net returns for short-only (vs nothing) , short vs universe, long-short."""
    X = F[fn]; res = []
    fu = FU
    for t in range(744, n - h, h):
        m = U[:, t] & np.isfinite(X[:, t]) & np.isfinite(lc[:, t]) & np.isfinite(lc[:, min(t + h, n - 1)])
        if m.sum() < 30: continue
        u = np.where(m)[0]; x = sign * X[u, t]; o = np.argsort(x); k = max(3, len(u) // 10)
        lo, hi = u[o[:k]], u[o[-k:]]
        ret = lc[:, t + h] - lc[:, t]; fund = fu[:, t + h] - fu[:, t]   # funding paid by longs over the hold
        avg = np.nanmean(ret[u])
        s_only = np.nanmean(-ret[lo] + fund[lo]) - COST
        s_rel = np.nanmean(-ret[lo] + fund[lo]) + avg - COST
        ls = np.nanmean(ret[hi] - fund[hi]) - np.nanmean(ret[lo] - fund[lo]) - 2 * COST
        res.append((TT[t], s_only, s_rel, ls, s_only + COST))
    return pd.DataFrame(res, columns=["t", "short", "short_rel", "ls", "short_gross"]).set_index("t")
BOOKS = {}
for fn, h in picked:
    sign = np.sign(wk_t(ICS[(fn, h)], PER == 0)[0])
    B = book(fn, h, sign); BOOKS[(fn, h)] = (B, sign)
    say(f"  {fn} h={h} ({'high' if sign > 0 else 'low'} = expected to do better):")
    for col, lab in (("short", "short worst 10%, net"), ("short_rel", "short worst 10% minus universe avg"), ("ls", "long best / short worst 10%, net")):
        parts = []
        for p, (a, b) in enumerate(((None, D0), (D0, D1), (D1, None))):
            s = B[col]; s = s[(s.index >= a) if a is not None else s.index == s.index]; s = s[s.index < b] if b is not None else s
            w = s.groupby(s.index.tz_localize(None).to_period("W")).mean()
            parts.append(f"{w.mean() * 100:+.3f}% t={w.mean() / (w.std(ddof=1) / sqrt(len(w))):+.1f}" if len(w) > 3 else "–")
        say(f"     {lab:<38} " + " | ".join(parts))
    say(f"     gross edge per rebalance (before the 0.10% cost): {B['short_gross'].mean() * 100:+.3f}% ; turnover means the cost is paid every {h}h")

# ---------- PART B: stocks <-> crypto within the US session
say("\nPART B. US STOCKS VS CRYPTO, HOUR BY HOUR (Jan 2024 - Nov 2026)")
S = pickle.load(open(Path.home() / "research-data/stocks_1h.pkl", "rb"))
cser = {c: pd.Series(lc[ix[c + "USDT"]], index=TT) for c in ("BTC", "ETH", "SOL")}
bask = pd.Series(np.nancumsum(np.nan_to_num(mkt1)), index=TT)
cser["TOP50"] = bask
say("  corr(stock hour, crypto's NEXT full hour starting 30 min after the stock bar ends) | same for the hour before (overlap check)")
BRES = {}
for st, df in S.items():
    bars = df.index.tz_convert("UTC"); sr = np.log(df["Close"] / df["Open"]).values
    ends = bars + pd.Timedelta(hours=1)
    nxt0 = ends.ceil("h") + pd.Timedelta(minutes=0)
    nxt0 = pd.DatetimeIndex([e.ceil("h") if e.minute else e for e in ends])
    row = []
    for c, ser in cser.items():
        a = ser.reindex(nxt0).values; b = ser.reindex(nxt0 + pd.Timedelta(hours=1)).values
        fwd = b - a
        m = np.isfinite(fwd) & np.isfinite(sr)
        per = np.where(nxt0 < D0, 0, np.where(nxt0 < D1, 1, 2))
        cs = [np.corrcoef(sr[m & (per == p)], fwd[m & (per == p)])[0, 1] if (m & (per == p)).sum() > 50 else np.nan for p in range(3)]
        BRES[(st, c)] = (sr, fwd, per, m)
        row.append(f"{c}:" + "/".join(f"{x:+.3f}" for x in cs))
    say(f"  {st:<5} -> " + "  ".join(row))
say("  (cells: discovery/validation/holdout correlation; |corr| < ~0.04 is noise at these sample sizes)")
say("  Reverse: crypto hour -> the next stock bar (starts at the following :30)")
for st in ("COIN", "MSTR", "MARA", "IBIT", "NVDA", "QQQ", "HOOD", "RIOT"):
    df = S[st]; bars = df.index.tz_convert("UTC"); sr = np.log(df["Close"] / df["Open"]).values
    # crypto hour that ENDS at bar start - 30 min: [start-90m, start-30m) -> hourly bars start on :00, so [start-1h30, start-30)
    st0 = bars - pd.Timedelta(minutes=90)
    row = []
    for c, ser in cser.items():
        a = ser.reindex(st0).values; b = ser.reindex(st0 + pd.Timedelta(hours=1)).values; prev = b - a
        m = np.isfinite(prev) & np.isfinite(sr); per = np.where(bars < D0, 0, np.where(bars < D1, 1, 2))
        cs = [np.corrcoef(prev[m & (per == p)], sr[m & (per == p)])[0, 1] if (m & (per == p)).sum() > 50 else np.nan for p in range(3)]
        row.append(f"{c}:" + "/".join(f"{x:+.3f}" for x in cs))
    say(f"  crypto -> {st:<5} " + "  ".join(row))

pickle.dump({"ICS": {k: v for k, v in ICS.items()}, "picked": picked}, open(Path.home() / "research-data/leadlag_ic.pkl", "wb"))
(Path(__file__).parent / "leadlag.txt").write_text("\n".join(OUT) + "\n")

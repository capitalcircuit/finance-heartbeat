"""Cross-asset study: how crypto and stocks move together, and whether that gives a trading rule. Rules fixed BEFORE looking at results.
Data (research only, nothing goes on the site): Binance perps hourly for 40 large coins (research/bn_data_1h, 2020-2026, LUNA and FTT
included), Yahoo daily stocks/ETFs 2019-2026 and hourly 2024-2026 (~/research-data/xasset.pkl). Crypto is sampled at the US close
(4:00 PM New York, daylight saving handled) so a "day" means the same 24 hours for both.
Costs: 0.10% per round trip for coins, 0.15% for stocks (Hyperliquid stock perps are thinner); a pair pays both legs. Funding ignored
(holds are short; it is small next to these moves). t uses non-overlapping trades or weekly averages.
Train = up to 2023-12-31, test = 2024-01-01 on. A rule counts only if its average AFTER costs is > 0 with t >= 2 in BOTH halves.
Parts
  1 correlation map: 90-day correlation of daily returns, by year (descriptive)
  2 stocks lead crypto: QQQ's day predicts BTC/ETH/SOL over the next 4 / 24 hours?  short-only rule: QQQ day <= -1.5% (and <= -2.5%)
  3 crypto leads stocks: BTC overnight (US close -> next open) vs COIN/MSTR/MARA open -> close (catch-up or reversal)
  4 crypto stocks vs their coin: MSTR/COIN/MARA/RIOT/CLSK return beyond beta x BTC; residual z >= 2 -> short the stock (alone and
    hedged with BTC), hold 1 and 5 days
  5 pairs trading among coins, walk-forward: each month pick the 10 most correlated pairs from the prior 180 days, trade the spread
    at |z| >= 2 (30-day window), out at z = 0 or after 10 days. Market-neutral (has a long leg) and a short-only version
  6 correlation regime: BTC's next 5 days when it's tied to stocks (60d corr >= 0.4) and QQQ is under its 50-day average
    python research/xasset.py   -> research/xasset.txt"""
import json, pickle
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd

R = Path(__file__).parent
SPLIT = pd.Timestamp("2024-01-01"); CC, CS = .001, .0015
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def stat(x):
    x = np.asarray([v for v in x if np.isfinite(v)])
    if len(x) < 5:
        return len(x), np.nan, np.nan
    return len(x), x.mean() * 100, x.mean() / (x.std(ddof=1) / sqrt(len(x))) if x.std(ddof=1) > 0 else np.nan


def halves(name, ser):
    """ser: pd.Series of net trade returns indexed by entry time. Prints train/test; returns True if both pass."""
    ok, parts = True, []
    for lab, s in (("train", ser[ser.index < SPLIT]), ("test", ser[ser.index >= SPLIT])):
        n, m, t = stat(s.values)
        parts.append(f"{lab} n={n:4d} avg={m:+.2f}% t={t:+.1f}" if n >= 5 else f"{lab} n={n:4d}  –")
        ok &= n >= 5 and m > 0 and t >= 2
    say(f"  {name:<58} " + " | ".join(parts) + ("   <== PASSES" if ok else ""))
    return ok


# ---------- data
X = pickle.load(open(Path.home() / "research-data/xasset.pkl", "rb"))
D = {s: v["Close"] for s, v in X["d"].items()}
O = {s: v["Open"] for s, v in X["d"].items()}


def coin(c):
    a = json.load(open(R / f"bn_data_1h/{c}.json"))
    return pd.Series([x[1] for x in a], index=pd.to_datetime([x[0] for x in a], unit="ms", utc=True))   # price at the START of each hour


COINS = sorted(p.stem for p in (R / "bn_data_1h").glob("*.json"))
H = {c: coin(c) for c in COINS}
days = D["SPY"].index
D = {k: v.reindex(days) for k, v in D.items()}; O = {k: v.reindex(days) for k, v in O.items()}
close_utc = pd.DatetimeIndex([pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=16) for d in days]).tz_convert("UTC")
open_utc = pd.DatetimeIndex([pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30) for d in days]).tz_convert("UTC")


def at(c, times, plus=pd.Timedelta(0)):
    """Coin price at given UTC times (+plus), from the hourly opens; 9:30 rounds to 10:00 (next hour start)."""
    s = H[c]; t = (times + plus).ceil("h")
    return pd.Series(s.reindex(t).values, index=days)


CX = {c: at(c, close_utc) for c in COINS}   # coin at each US close
ret = lambda s: np.log(s).diff()

# ---------- 1 correlation map
say("1. CORRELATION OF DAILY RETURNS (US close to US close), by year")
assets = ["QQQ", "SPY", "IWM", "NVDA", "GLD", "TLT", "UUP", "^VIX", "COIN", "MSTR", "MARA", "RIOT"]
rb = ret(CX["BTC"])
say("  vs BTC     " + " ".join(f"{a:>6}" for a in assets) + "    ETH    SOL   DOGE")
for y in range(2019, 2027):
    m = rb.index.year == y
    row = [ret(D[a])[m].corr(rb[m]) for a in assets] + [ret(CX[c])[m].corr(rb[m]) for c in ("ETH", "SOL", "DOGE")]
    say(f"  {y}       " + " ".join(f"{v:+6.2f}" if np.isfinite(v) else "     –" for v in row))
say("  Read: +1 = move together every day, 0 = unrelated, - = opposite.")

# ---------- 2 stocks lead crypto
say("\n2. DOES THE STOCK MARKET'S DAY PREDICT CRYPTO AFTER THE US CLOSE?")
q = ret(D["QQQ"])
for c in ("BTC", "ETH", "SOL"):
    for hrs in (4, 24):
        fwd = np.log(at(c, close_utc, pd.Timedelta(hours=hrs)) / CX[c])
        ok = q.notna() & fwd.notna()
        for lab, m in (("train", ok & (q.index < SPLIT)), ("test", ok & (q.index >= SPLIT))):
            b = np.polyfit(q[m], fwd[m], 1)[0]; r = q[m].corr(fwd[m])
            say(f"  {c} next {hrs:2d}h vs QQQ day, {lab}: corr {r:+.3f}, slope {b:+.3f} (n={m.sum()})")
say("  Short-only rules: short the coin at the US close after a down day in QQQ")
P2 = []
for c in ("BTC", "ETH", "SOL"):
    for thr in (-.015, -.025):
        for hrs in (4, 24):
            fwd = np.log(at(c, close_utc, pd.Timedelta(hours=hrs)) / CX[c])
            sig = (q <= thr) & fwd.notna()
            P2.append(halves(f"short {c} {hrs}h after QQQ <= {thr:.1%}", -fwd[sig] - CC))
            base = -fwd[fwd.notna()] - CC
            halves(f"   (any day, same hold: the benchmark)", base) if thr == -.015 else None

# ---------- 3 crypto leads stocks
say("\n3. DOES BTC'S OVERNIGHT MOVE PREDICT CRYPTO STOCKS' NEXT SESSION?")
btc_on = np.log(at("BTC", open_utc) / CX["BTC"].shift(1))   # previous US close -> this open (weekends included on Mondays)
for s in ("COIN", "MSTR", "MARA"):
    gap = np.log(O[s] / D[s].shift(1)); day = np.log(D[s] / O[s])
    ok = btc_on.notna() & day.notna()
    for lab, m in (("train", ok & (btc_on.index < SPLIT)), ("test", ok & (btc_on.index >= SPLIT))):
        say(f"  {s}: corr(BTC overnight, gap) {btc_on[m].corr(gap[m]):+.2f}; corr(BTC overnight, open->close) {btc_on[m].corr(day[m]):+.3f}  [{lab}, n={m.sum()}]")
    # rule: BTC fell 3%+ overnight -> short at the open (stock hasn't fully gapped?) ; BTC rose 3%+ -> short the gap-up (fade)
    halves(f"short {s} open->close after BTC overnight <= -3%", -day[btc_on <= -.03] - CS)
    halves(f"short {s} open->close after BTC overnight >= +3% (fade)", -day[btc_on >= .03] - CS)

# ---------- 4 crypto stocks vs their coin
say("\n4. CRYPTO STOCKS THAT RAN AHEAD OF BITCOIN: SHORT THE STOCK (alone / hedged with BTC)")
for s in ("MSTR", "COIN", "MARA", "RIOT", "CLSK"):
    rs, rbt = ret(D[s]), rb
    beta = (rs.rolling(60).cov(rbt) / rbt.rolling(60).var()).shift(1)
    res = rs - beta * rbt
    z = (res - res.rolling(60).mean().shift(1)) / res.rolling(60).std().shift(1)
    for hold in (1, 5):
        f_s = np.log(D[s].shift(-hold) / D[s]); f_b = np.log(CX["BTC"].shift(-hold) / CX["BTC"])
        sig = z >= 2
        if hold == 5:   # non-overlapping: skip signals within 5 days of the last one
            keep, last = [], None
            for d in sig[sig].index:
                if last is None or (d - last).days >= 7: keep.append(d); last = d
            sig = pd.Series(sig.index.isin(keep), index=sig.index)
        halves(f"short {s} {hold}d after residual z >= 2", (-f_s - CS)[sig])
        halves(f"   hedged: short {s}, long beta x BTC, {hold}d", (-f_s + beta * f_b - CS - CC * beta.abs())[sig])

# ---------- 5 pairs trading among coins (walk-forward)
say("\n5. PAIRS TRADING AMONG 40 COINS (walk-forward, monthly re-selection of the 10 most correlated pairs)")
px = pd.DataFrame({c: H[c].resample("1D").first() for c in COINS}).dropna(how="all")
lp = np.log(px)
months = pd.date_range(pd.Timestamp("2020-07-01", tz="UTC"), lp.index[-1], freq="MS")
trades = []   # (entry date, pair return net, short-leg-only return net)
for m0 in months:
    hist = lp[(lp.index < m0) & (lp.index >= m0 - pd.Timedelta(days=180))].dropna(axis=1, thresh=170)
    if hist.shape[1] < 5:
        continue
    r_ = hist.diff().dropna(how="all"); C = r_.corr()
    pairs = sorted(((C.iloc[i, j], C.index[i], C.columns[j]) for i in range(len(C)) for j in range(i + 1, len(C))), reverse=True)[:10]
    m1 = m0 + pd.offsets.MonthBegin(1)
    for _, a, b in pairs:
        hh = hist[[a, b]].dropna(); h_ = np.polyfit(hh[b], hh[a], 1)[0]
        full = lp[[a, b]].dropna(); spr = full[a] - h_ * full[b]
        mu, sd = spr.rolling(30).mean().shift(1), spr.rolling(30).std().shift(1); z = (spr - mu) / sd
        days_ = full.index[(full.index >= m0) & (full.index < m1)]
        i = 0
        while i < len(days_):
            d = days_[i]
            if abs(z.get(d, np.nan)) >= 2:
                sgn = -np.sign(z[d])   # z high: A rich -> short A, long B
                j0 = full.index.get_loc(d); exit_ = None
                for k in range(1, 11):
                    if j0 + k >= len(full): break
                    exit_ = full.index[j0 + k]
                    if np.sign(z.iloc[j0 + k]) != np.sign(z[d]): break
                if exit_ is None: break
                ra, rbb = full[a][exit_] - full[a][d], full[b][exit_] - full[b][d]
                pair = sgn * (ra - h_ * rbb) / (1 + abs(h_)) - 2 * CC
                short_leg = -(ra if sgn < 0 else rbb) - CC   # only the rich coin, shorted
                trades.append((d.tz_localize(None), pair, short_leg, f"{a}/{b}"))
                while i < len(days_) and days_[i] <= exit_: i += 1
                continue
            i += 1
T = pd.DataFrame(trades, columns=["d", "pair", "short", "p"]).set_index("d").sort_index()
wk = lambda col: T[col].groupby(T.index.to_period("W")).mean().set_axis(T[col].groupby(T.index.to_period("W")).mean().index.to_timestamp())
halves("pairs, market-neutral (weekly averages)", wk("pair"))
halves("pairs, short the rich coin only (weekly averages)", wk("short"))
for y in sorted(set(T.index.year)):
    n, m, t = stat(T["pair"][T.index.year == y]); n2, m2, t2 = stat(T["short"][T.index.year == y])
    say(f"    {y}: {n:4d} trades, pair {m:+.2f}% (t {t:+.1f}), short-only {m2:+.2f}% (t {t2:+.1f})")

# ---------- 6 correlation regime
say("\n6. REGIME: BTC TIED TO STOCKS AND STOCKS IN A DOWNTREND -> SHORT BTC FOR 5 DAYS")
cor = rb.rolling(60).corr(q)
under = D["QQQ"] < D["QQQ"].rolling(50).mean()
f5 = np.log(CX["BTC"].shift(-5) / CX["BTC"])
for lab, sig in (("corr >= 0.4 and QQQ < 50d avg", (cor >= .4) & under), ("QQQ < 50d avg (any corr)", under), ("corr < 0.2 and QQQ < 50d avg", (cor < .2) & under),
                 ("every day (benchmark)", f5.notna())):
    s = (-f5 - CC)[sig & f5.notna()]
    s = s[::5]   # every 5th signal day: no overlapping holds
    halves(f"short BTC 5d, {lab}", s)

(R / "xasset.txt").write_text("\n".join(OUT) + "\n")

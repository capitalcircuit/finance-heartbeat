"""Which strategy can make money TODAY? Live Hyperliquid snapshot + what history says about conditions like today's.
Inputs: <snap.json> (metaAndAssetCtxs, spotMetaAndAssetCtxs, predictedFundings, HLP vaultDetails, 400 daily candles and recent funding for
BTC/ETH/SOL/HYPE, fetched once), research/hl_data (hourly funding history), research/bn_data_5m (grid backtest).
1. Carry today: current funding on every perp that ALSO has a spot market on Hyperliquid (so spot + short perp is possible on one venue),
   and history: given the trailing 7-day funding, what did the NEXT 30 days pay? (15 coins, 2023-2026)
2. Grid today: does a choppy previous month predict a good grid month? (efficiency ratio = |30-day change| / sum of |daily changes|), then today's reading.
3. Trend: BTC/ETH/SOL/HYPE vs their 50-day averages (the one rule that held up for BTC since 2020), days since the last cross.
4. Cash benchmarks: HLP's own APR, T-bill (^IRX last value in research/methods_data/px.pkl, may be dated).
    python research/today.py <snap.json>   -> research/today.txt"""
import sys, json, pickle
from math import sqrt, log, floor
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent; OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def carry_today(S):
    meta, ctx = S["perp"]; perps = {u["name"]: c for u, c in zip(meta["universe"], ctx)}
    smeta, sctx = S["spot"]; toks = {t["index"]: t["name"] for t in smeta["tokens"]}
    spot = {}
    byc = {c["coin"]: c for c in sctx}
    for u in smeta["universe"]:
        c = byc.get(u["name"], {})
        base, quote = (toks.get(i) for i in u["tokens"])
        if quote not in ("USDC", "USDH", "USDT0", "USDE"): continue
        name = base[1:] if base and base.startswith("U") and base[1:] in perps else base
        if name in perps:
            v = float(c.get("dayNtlVlm") or 0)
            if v > spot.get(name, (0,))[0]: spot[name] = (v, base, float(c.get("markPx") or 0))
    say("1. CARRY TODAY: perps with a Hyperliquid spot market (spot + 1x short perp on one venue). Funding = current hourly rate, annualized; capital = 2x notional.")
    rows = []
    for n, (sv, base, spx) in spot.items():
        c = perps[n]; f = float(c["funding"]); mark = float(c["markPx"])
        rows.append((n, base, sv, float(c["dayNtlVlm"]), float(c["openInterest"]) * mark, f, spx / mark - 1 if spx else np.nan))
    rows.sort(key=lambda r: -r[5])
    say(f"   {'perp':8s} {'spot':8s} {'spot vol/d':>11s} {'perp vol/d':>11s} {'OI $M':>7s} {'funding/h':>10s} {'ann.':>7s} {'on capital':>10s} {'spot vs perp':>12s}")
    for n, b, sv, pv, oi, f, basis in rows[:25]:
        say(f"   {n:8s} {b:8s} {sv/1e6:10.2f}M {pv/1e6:10.1f}M {oi/1e6:7.1f} {f*100:9.4f}% {f*8760*100:+6.1f}% {f*8760*50:+9.1f}% {basis*100:+11.2f}%")
    for c in ("BTC", "ETH", "SOL", "HYPE", "FARTCOIN", "PUMP", "ZEC"):
        fh = pd.Series({pd.to_datetime(x["time"], unit="ms"): float(x["fundingRate"]) for x in S["f_" + c]})
        say(f"   {c:5s} recent funding: last 7 days {fh[fh.index >= fh.index[-1] - pd.Timedelta(days=7)].mean()*8760*100:+.1f}%/yr, full window ({fh.index[0].date()} - {fh.index[-1].date()}) {fh.mean()*8760*100:+.1f}%/yr")
    # persistence
    say("\n   History (15 coins, hourly Hyperliquid funding 2023-2026): trailing 7-day funding vs the NEXT 30 days (annualized, % of notional)")
    xs, ys = [], []
    for f in sorted((HERE / "hl_data").glob("*.json")):
        if ".daily" in f.name or f.name.startswith("_"): continue
        fu = json.load(open(f)).get("funding", [])
        if len(fu) < 2000: continue
        s = pd.Series({pd.to_datetime(t, unit="ms").floor("h"): r for t, r, *_ in fu}); s = s[~s.index.duplicated()].sort_index().resample("h").mean().fillna(0)
        d = s.resample("D").mean()
        tr7 = d.rolling(7).mean(); nx30 = d[::-1].rolling(30).mean()[::-1].shift(-1)
        k = pd.concat([tr7, nx30], axis=1).dropna()
        xs += list(k.iloc[:, 0] * 8760); ys += list(k.iloc[:, 1] * 8760)
    X, Y = np.array(xs), np.array(ys)
    for lo, hi in ((-9, 0), (0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, 9)):
        m = (X >= lo) & (X < hi)
        if m.sum() > 30: say(f"   trailing 7d {lo*100:+5.0f}% to {hi*100:+5.0f}%/yr: next 30d avg {Y[m].mean()*100:+6.1f}%/yr, median {np.median(Y[m])*100:+6.1f}%, next 30d negative {(Y[m]<0).mean()*100:3.0f}% of the time (n {m.sum()} coin-days)")
    b = np.polyfit(X, Y, 1); say(f"   fit: next30 = {b[1]*100:+.1f}% + {b[0]:.2f} x trailing7 (funding halves toward ~{b[1]/(1-b[0])*100:.0f}%/yr)")


def grid_regime():
    say("\n2. GRID: does a choppy month predict a good grid month? Re-centered grid, step 2%, 5-minute Binance candles 2021-2026 (as research/paste_strats.py).")
    for c in ("BTC", "ETH", "SOL"):
        k = np.array(json.load(open(HERE / "bn_data_5m" / f"{c}.json")))
        t = pd.to_datetime(k[:, 0], unit="ms"); o, h, l, cl = k[:, 1], k[:, 2], k[:, 3], k[:, 4]
        g = .02; lg = log(1 + g); P0 = o[0]; cash, coin = 5000.0, 5000.0 / P0; q = 250.0; fee = .0004; a = 0; last = 0; held = []
        lvl = lambda kk: P0 * (1 + g) ** kk; eq = np.empty(len(o))
        for i in range(len(o)):
            if i - last > 7 * 288: a = floor(log(cl[i] / P0) / lg); held = []; last = i
            for side in (("d", "u") if cl[i] >= o[i] else ("u", "d")):
                if side == "d":
                    while l[i] < lvl(a - 1) and cash >= q:
                        p = lvl(a - 1); u = q * (1 - fee) / p; cash -= q; coin += u; a -= 1; held.append((a, u)); last = i
                else:
                    while h[i] > lvl(a + 1):
                        p = lvl(a + 1); u = held[-1][1] if held else q / p
                        if coin < u: break
                        coin -= u; cash += u * p * (1 - fee); a += 1; last = i
                        if held: held.pop()
            eq[i] = cash + coin * cl[i]
        E = pd.Series(eq, index=t).resample("D").last(); Pc = pd.Series(cl, index=t).resample("D").last()
        rg = E.pct_change(); rc = Pc.pct_change()
        expo = pd.Series(coin * 0, index=[0])  # placeholder
        # monthly: grid return minus its average exposure x coin return (alpha), vs previous 30-day efficiency ratio
        er = (Pc - Pc.shift(30)).abs() / Pc.diff().abs().rolling(30).sum()
        mo = pd.DataFrame({"g": rg, "c": rc}).dropna()
        beta = (mo.g.rolling(90).cov(mo.c) / mo.c.rolling(90).var()).shift(1)
        mo["alpha"] = mo.g - beta * mo.c
        M = mo.resample("ME").agg({"g": lambda x: (1 + x).prod() - 1, "c": lambda x: (1 + x).prod() - 1, "alpha": "sum"})
        M["er_prev"] = er.resample("ME").last().shift(1)
        M = M.dropna()
        q3 = M.er_prev.quantile([1 / 3, 2 / 3]).values
        for nm, m in (("choppy (low ER)", M.er_prev <= q3[0]), ("middle", (M.er_prev > q3[0]) & (M.er_prev <= q3[1])), ("trending (high ER)", M.er_prev > q3[1])):
            say(f"   {c} after a {nm:19s} month: grid {M.g[m].mean()*100:+5.1f}%/mo, coin {M.c[m].mean()*100:+5.1f}%/mo, grid alpha {M.alpha[m].mean()*100:+5.2f}%/mo, grid up {(M.g[m]>0).mean()*100:3.0f}% of months (n {m.sum()})")
        say(f"   {c} ER cut-offs {q3[0]:.2f} / {q3[1]:.2f}; corr(ER prev, grid alpha) {np.corrcoef(M.er_prev, M.alpha)[0,1]:+.2f}")


def trend_today(S):
    say("\n3. TREND + REGIME TODAY (Hyperliquid daily closes)")
    for c in ("BTC", "ETH", "SOL", "HYPE"):
        d = pd.Series({pd.to_datetime(x["t"], unit="ms"): float(x["c"]) for x in S["d_" + c]}).sort_index().iloc[:-1]   # drop the running day
        ma50 = d.rolling(50).mean(); ma200 = d.rolling(200).mean(); above = d > ma50
        since = (above != above.iloc[-1])[::-1].idxmax() if (above != above.iloc[-1]).any() else d.index[0]
        er = abs(d.iloc[-1] - d.iloc[-31]) / d.diff().abs().iloc[-30:].sum()
        vol = d.pct_change().iloc[-30:].std() * sqrt(365) * 100
        say(f"   {c:5s} close {d.iloc[-1]:,.2f} ({d.index[-1].date()}): {'ABOVE' if above.iloc[-1] else 'BELOW'} 50-day avg {ma50.iloc[-1]:,.2f} ({(d.iloc[-1]/ma50.iloc[-1]-1)*100:+.1f}%) since {since.date()},"
            f" 200-day {(d.iloc[-1]/ma200.iloc[-1]-1)*100:+.1f}%, 30d {(d.iloc[-1]/d.iloc[-31]-1)*100:+.1f}%, 90d {(d.iloc[-1]/d.iloc[-91]-1)*100:+.1f}%, ER(30d) {er:.2f}, 30d vol {vol:.0f}%/yr")


def cash_today(S):
    say("\n4. CASH-LIKE BENCHMARKS")
    h = S["hlp"]; say(f"   HLP vault APR field: {float(h.get('apr', 0))*100:.1f}% (deposit lock {h.get('leaderCommission', '')} / followers {len(h.get('followers', []))})")
    try:
        px = pickle.load(open(HERE / "methods_data" / "px.pkl", "rb")); irx = px["Close"]["^IRX"].dropna()
        say(f"   13-week T-bill (^IRX) last in local data: {irx.iloc[-1]:.2f}% on {irx.index[-1].date()}")
    except Exception as e: say(f"   T-bill: {e}")


if __name__ == "__main__":
    S = json.load(open(sys.argv[1]))
    carry_today(S); trend_today(S); cash_today(S); grid_regime()
    (HERE / "today.txt").write_text("\n".join(OUT) + "\n")

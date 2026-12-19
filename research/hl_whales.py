"""What do the biggest winners on Hyperliquid actually do? Public data only (leaderboard + info API), no keys.
1. Leaderboard (stats-data.hyperliquid.xyz): distribution of all-time PnL across every listed account.
2. Top 60 accounts by all-time PnL (+ the 20 biggest losers for contrast), for each:
   portfolio  -> all-time PnL and volume, PnL per $ traded (bp), how much of the PnL came in its best few periods
   fills      -> the latest up to ~10,000 fills: maker share, fills per day, coins, long vs short realized PnL, size, holding time of round trips
   positions  -> current open positions, leverage, net long/short
   Then each account is put in a style group by fixed rules (see style()). Total PnL includes spot holdings (e.g. HYPE, '@107');
   perp PnL (portfolio 'perpAllTime') is the trading part.
Requests are paced (1.2 s apart) to stay far under the public rate limit; raw answers cached in <cache dir>.
Addresses are shortened in the output; the report is about styles, not people.
    python research/hl_whales.py <cache dir>   -> research/hl_whales.txt"""
import sys, json, time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

API = "https://api.hyperliquid.xyz/info"; OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def post(body, cache):
    f = cache / (body["type"] + "_" + body.get("user", "")[:12] + "_" + str(body.get("startTime", "")) + ".json")
    if f.exists(): return json.loads(f.read_text())
    for i in range(5):
        try:
            time.sleep(1.2)
            r = urllib.request.urlopen(urllib.request.Request(API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=60).read()
            f.write_bytes(r); return json.loads(r)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(30 * (i + 1)); continue
            raise
        except Exception: time.sleep(5)
    return None


def fills(addr, cache, now):
    out = []; start = now - 365 * 86_400_000
    for _ in range(6):
        b = post({"type": "userFillsByTime", "user": addr, "startTime": start, "aggregateByTime": True}, cache)
        if not b: break
        out += b
        if len(b) < 2000: break
        start = max(x["time"] for x in b) + 1
    return out


def holds(fl):
    """hours from a coin's position leaving 0 to returning to 0 (or flipping)."""
    res = []; open_t = {}
    for x in sorted(fl, key=lambda z: z["time"]):
        c = x["coin"]; st = float(x["startPosition"]); sz = float(x["sz"]) * (1 if x["side"] == "B" else -1); en = st + sz
        if abs(st) < 1e-12 and abs(en) > 1e-12: open_t[c] = x["time"]
        elif abs(st) > 1e-12 and (abs(en) < 1e-9 * max(1, abs(st)) or np.sign(en) != np.sign(st)):
            if c in open_t: res.append((x["time"] - open_t[c]) / 3.6e6)
            open_t[c] = x["time"] if abs(en) > 1e-12 else None
            if open_t[c] is None: open_t.pop(c)
    return res


def style(r):
    if r["is_hlp"]: return "exchange vault (HLP)"
    tot, perp = r["pnl"], r["perp"]
    if not (perp == perp) or abs(perp) < .25 * abs(tot): return "spot / token holdings (little perp PnL)"
    if r["maker"] >= .7 and abs(r["bp"]) < 5 and r["pvlm"] >= 5e10: return "market maker"
    if r["fills_day"] >= 200 and abs(r["bp"]) < 10 and r["pvlm"] >= 5e10: return "high-frequency / arbitrage"
    if r["top3"] >= .6: return "few big bets (most PnL in 3 periods)"
    if r["hold_med"] is not None and r["hold_med"] >= 72: return "directional swing / position trader"
    return "directional active trader"


def main(cache):
    cache = Path(cache); cache.mkdir(parents=True, exist_ok=True)
    lb = json.loads((cache / "lb.json").read_text())["leaderboardRows"]
    pnl = lambda x: float(dict(x["windowPerformances"])["allTime"]["pnl"])
    vlm = lambda x: float(dict(x["windowPerformances"])["allTime"]["vlm"])
    P = np.array([pnl(x) for x in lb])
    say(f"1. Leaderboard: {len(lb):,} accounts listed (Hyperliquid lists accounts above a size floor; the many small accounts are not in it).")
    for lo, hi in ((1e8, 1e12), (1e7, 1e8), (1e6, 1e7), (0, 1e6), (-1e6, 0), (-1e7, -1e6), (-1e12, -1e7)):
        k = (P >= lo) & (P < hi); say(f"   PnL {lo/1e6:+8.0f}M to {hi/1e6:+8.0f}M: {k.sum():6,d} accounts, sum {P[k].sum()/1e9:+.2f}B")
    say(f"   profitable: {(P > 0).mean()*100:.0f}% of listed accounts; top 10 = {np.sort(P)[-10:].sum()/P[P>0].sum()*100:.0f}% of all listed profits; top 100 = {np.sort(P)[-100:].sum()/P[P>0].sum()*100:.0f}%")

    now = int(time.time() * 1000)
    order = sorted(lb, key=pnl, reverse=True)
    groups = [("winner", order[:60]), ("loser", order[-20:])]
    rows = []
    for tag, accts in groups:
        for i, x in enumerate(accts):
            a = x["ethAddress"]; print(tag, i, a[:10], flush=True)
            pf = post({"type": "portfolio", "user": a}, cache) or []
            pfd = dict(pf) if pf else {}
            at = pfd.get("allTime", {}) or {}
            ph = [(t, float(v)) for t, v in at.get("pnlHistory", [])]
            inc = np.diff([v for _, v in ph]) if len(ph) > 2 else np.array([0.0])
            tot = pnl(x)
            top3 = np.sort(inc)[-3:].sum() / tot if tot > 0 else np.nan
            if tot < 0: top3 = np.sort(inc)[:3].sum() / tot
            first = pd.to_datetime(ph[0][0], unit="ms").date() if ph else None
            pa = pfd.get("perpAllTime", {}) or {}; pph = [float(v) for _, v in pa.get("pnlHistory", [])]
            perp = pph[-1] if pph else np.nan; pvlm = float(pa.get("vlm") or 0)
            pinc = np.diff(pph) if len(pph) > 2 else np.array([0.0])
            ptop3 = (np.sort(pinc)[-3:].sum() / perp) if perp and perp > 0 else ((np.sort(pinc)[:3].sum() / perp) if perp and perp < 0 else np.nan)
            fl = fills(a, cache, now)
            mk = np.mean([not f["crossed"] for f in fl]) if fl else np.nan
            span_d = (max(f["time"] for f in fl) - min(f["time"] for f in fl)) / 86_400_000 if len(fl) > 1 else np.nan
            cp = [(f["dir"], float(f["closedPnl"]), f["coin"]) for f in fl]
            long_p = sum(p for d, p, _ in cp if "Long" in d); short_p = sum(p for d, p, _ in cp if "Short" in d)
            coins = pd.Series([c for _, _, c in cp]).value_counts(normalize=True) if cp else pd.Series(dtype=float)
            ntl = [float(f["px"]) * float(f["sz"]) for f in fl]
            hs = holds(fl)
            ch = post({"type": "clearinghouseState", "user": a}, cache) or {}
            pos = [p["position"] for p in ch.get("assetPositions", [])]
            av = float(ch.get("marginSummary", {}).get("accountValue", 0) or 0)
            gross = sum(abs(float(p["positionValue"])) for p in pos); net = sum(float(p["positionValue"]) * (1 if float(p["szi"]) > 0 else -1) for p in pos)
            r = dict(tag=tag, addr=a[:6] + ".." + a[-4:], name=x.get("displayName") or "", pnl=tot, vlm=vlm(x), perp=perp, pvlm=pvlm,
                     bp=perp / pvlm * 1e4 if pvlm else np.nan, first=first, top3=ptop3, maker=mk, fills=len(fl), fills_day=len(fl) / span_d if span_d and span_d > 0 else np.nan, span_d=span_d,
                     long_p=long_p, short_p=short_p, top_coin=coins.index[0] if len(coins) else "", top_coin_sh=coins.iloc[0] if len(coins) else np.nan,
                     n_coins=len(coins), avg_fill=np.median(ntl) if ntl else np.nan, hold_med=float(np.median(hs)) if len(hs) >= 5 else None, n_rt=len(hs),
                     acct=av, lev=gross / av if av > 0 else np.nan, net=net / av if av > 0 else np.nan, n_pos=len(pos),
                     is_hlp=a.lower() == "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303")
            r["style"] = style(r); rows.append(r)
    D = pd.DataFrame(rows); D.to_csv(Path(__file__).with_name("hl_whales.csv"), index=False, float_format="%.4g")
    for tag in ("winner", "loser"):
        G = D[D.tag == tag]
        say(f"\n2. {'Top 60 winners' if tag == 'winner' else '20 biggest losers'} by all-time PnL")
        say(f"   {'acct':12s} {'name':14s} {'PnL $M':>8s} {'perp $M':>8s} {'pvol $B':>7s} {'bp':>6s} {'since':>10s} {'top3':>5s} {'maker':>5s} {'fills/d':>7s} {'hold h':>7s} {'long PnL':>9s} {'short PnL':>9s} {'top coin':>10s} {'lev':>5s} {'net':>5s}  style")
        for _, r in G.iterrows():
            say(f"   {r.addr:12s} {str(r['name'])[:14]:14s} {r.pnl/1e6:8.1f} {r.perp/1e6:8.1f} {r.pvlm/1e9:7.1f} {r.bp:6.1f} {str(r.first):>10s} {r.top3:5.2f} {r.maker:5.2f} {r.fills_day:7.0f} "
                f"{(r.hold_med if r.hold_med is not None and r.hold_med == r.hold_med else float('nan')):7.1f} {r.long_p/1e6:+9.2f} {r.short_p/1e6:+9.2f} {r.top_coin:>6s} {r.top_coin_sh*100 if r.top_coin_sh == r.top_coin_sh else 0:3.0f}% {r.lev:5.1f} {r.net:+5.1f}  {r['style']}")
        say("\n   By style: " + "; ".join(f"{s}: {len(g)} accounts, total ${g.pnl.sum()/1e6:,.0f}M, perp ${g.perp.sum()/1e6:,.0f}M" for s, g in G.groupby("style")))
        say(f"   Perp trading PnL of the group: ${G.perp.sum()/1e6:,.0f}M of ${G.pnl.sum()/1e6:,.0f}M total ({G.perp.sum()/G.pnl.sum()*100:.0f}%)")
        say(f"   median: PnL/volume {G.bp.median():.1f} bp, maker share {G.maker.median():.2f}, top-3-period share {G.top3.median():.2f}, holding {G.hold_med.dropna().median():.1f} h, current leverage {G.lev.median():.1f}x")
    (Path(__file__).with_name("hl_whales.txt")).write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

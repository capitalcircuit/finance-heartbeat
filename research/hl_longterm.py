"""Ten long-holding Hyperliquid wallets (bot/hl_longterm.json "w"): how their own past shorts did, per coin. Public data, read-only.
Picked 2026-12-25 from 495 leaderboard wallets by looking BACK (perp profit $1M+, 9+ months, 65%+ of active 30-day periods up, worst drop under half of
peak profit, median hold 7+ days in 7 coins over ~4 months), so a high win rate is partly built in. The price-after-opening columns are the fairer look.
    python3 research/hl_longterm.py        rewrites "h" in bot/hl_longterm.json (about 1 minute)
A short = from the first sale below zero until the position is back to ~0, $25K+ at its largest. Net = closed PnL minus fees, funding not included.
Fills of TWAP orders are missing from this feed: a short whose fills don't connect (a jump of 5%+ of its peak) is left out, because its PnL can't be known.
Hyperliquid serves only about the latest 10,000 fills per wallet, so busy wallets are covered for weeks or months, not their whole life."""
import collections, json, statistics as st, time, urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
from pathlib import Path
F = Path(__file__).resolve().parent.parent / "bot" / "hl_longterm.json"; J = json.loads(F.read_text()); D = 86400000; now = time.time() * 1000
C = ["BTC", "ETH", "HYPE", "SOL", "ZEC", "XRP", "TRUMP", "STRK", "ADA"]
def post(b):
    for _ in range(7):
        try: return json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=25))
        except Exception as e: err = e; time.sleep(7)
    raise err
def fills(a):
    A = []; t = 0
    for _ in range(6):
        b = post({"type": "userFillsByTime", "user": a, "startTime": t, "aggregateByTime": True}); A += b
        if len(b) < 2000: break
        t = b[-1]["time"] + 1
    return a, A
def days(c): return c, {q["t"] // D: float(q["c"]) for q in post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1d", "startTime": int(now - 760 * D), "endTime": int(now)}})}
with T(3) as ex: K = dict(ex.map(days, C)); R = list(ex.map(fills, [w[0] for w in J["w"]]))
E = []
for a, A in R:
    print(a[:6], len(A), "fills since", time.strftime("%F", time.gmtime(A[0]["time"] / 1000)) if A else None)
    for c in C:
        ep = None; pos = None
        for x in sorted((x for x in A if x["coin"] == c), key=lambda x: x["time"]):
            t, s, px = x["time"], float(x["startPosition"]), float(x["px"]); q = float(x["sz"]) * (1 if x["side"] == "B" else -1); e = s + q; jump = 0 if pos is None else abs(s - pos) * px; pos = e
            if ep: ep["jump"] = max(ep["jump"], jump)
            elif jump >= 25000: jump = -1      # opened (partly) out of sight
            if ep is None:
                if s >= 0 and e >= 0: continue
                ep = dict(a=a, c=c, t=t, known=s * px > -100, pk=0., net=0., jump=1e18 if jump < 0 else 0.)      # known = we saw it being opened
            ep["pk"] = max(ep["pk"], -min(s, e) * px); ep["net"] += (float(x["closedPnl"]) if q > 0 else 0) - float(x["fee"])
            if e >= 0 or -e * px < .02 * ep["pk"]: E.append({**ep, "end": t}); ep = None
        if ep: E.append(ep)
E = [e for e in E if e["pk"] >= 25000]; print("shorts", len(E), "left out", sum(e["jump"] > .05 * e["pk"] for e in E)); E = [e for e in E if e["jump"] <= .05 * e["pk"]]; H = {}
for c in C:
    e = [x for x in E if x["c"] == c]; d = [x for x in e if "end" in x]; k = K[c]
    o = [x["t"] // D for x in e if x["known"]]; r = [k[t + 30] / k[t] - 1 for t in o if t in k and t + 30 in k]; b = [k[t + 30] / k[t] - 1 for t in k if o and t >= min(o) and t + 30 in k]
    H[c] = {"n": len(d), "w": len({x["a"] for x in d}), "won": sum(x["net"] > 0 for x in d), "net": round(sum(x["net"] for x in d)), "worst": round(min((x["net"] for x in d), default=0)),
            "hold": round(st.median((x["end"] - x["t"]) / D for x in d), 1) if d else None, "n30": len(r), "f30": sum(v < 0 for v in r), "any30": round(100 * sum(v < 0 for v in b) / len(b)) if b else None}
    print(c, H[c])
J["h"] = H; J["at"] = time.strftime("%Y-%m-%d"); F.write_text(json.dumps(J, separators=(",", ":")) + "\n")

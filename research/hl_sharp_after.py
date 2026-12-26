"""What the price did after profitable accounts bought or sold $500K+ net of a coin in a day (the "Sharp whales" list, bot/whales.py `sharp`).
Same rule as the page, with only what was known that day: perp profit $1M+ so far and up over the 30 days before. Entry = that day's close (UTC), 7 coins, wallets of research/hl_sharp_fetch.py.
"Any day" = the same coins in the same mix on every day of the span; luck p = all dates shifted together, two-sided. No costs or funding; TWAP orders are missing from fills.
    python3 research/hl_sharp_after.py ~/research-data/hl_sharp ~/research-data/hl_sharp2      writes bot/hl_sharp_test.json"""
import bisect, collections, json, random, sys, time, urllib.request as u
from pathlib import Path
D = 86400000; now = int(time.time() * 1000); CO = "BTC ETH HYPE SOL ZEC PUMP XRP".split(); HS = (1, 3, 7, 30)
def days(c):
    b = {"type": "candleSnapshot", "req": {"coin": c, "interval": "1d", "startTime": now - 200 * D, "endTime": now}}
    return {q["t"] // D: float(q["c"]) for q in json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=25)) if q["t"] // D < now // D}
K = {c: days(c) for c in CO}; E = []; W = 0
for f in [f for d in sys.argv[1:] for f in Path(d).glob("0x*.json")]:
    w = json.loads(f.read_text())
    if "fast" in w or not w["pnl"]: continue
    W += 1; T = [t for t, _ in w["pnl"]]; V = [v for _, v in w["pnl"]]; net = collections.defaultdict(float)
    at = lambda t: V[i] if (i := bisect.bisect_right(T, t) - 1) >= 0 else 0
    for c, t, s, q, px in w["fills"]: net[c, t // D] += q * px
    for (c, d), v in net.items():
        t = (d + 1) * D                                                    # the day's close
        if abs(v) >= 5e5 and c in K and d in K[c] and at(t) >= 1e6 and at(t) > at(t - 30 * D): E.append((c, d, 1 if v > 0 else -1, f.stem))
print(W, "wallets,", len(E), "trades,", len({e[3] for e in E}), "traders,", time.strftime("%F", time.gmtime(min(e[1] for e in E) * 86400)), "to", time.strftime("%F", time.gmtime(max(e[1] for e in E) * 86400)))
av = lambda L: sum(L) / len(L); O = {"n": len(E), "w": len({e[3] for e in E}), "from": min(e[1] for e in E) * 86400, "to": max(e[1] for e in E) * 86400, "r": {}}; random.seed(1)
def test(X, H):
    X = [e for e in X if e[1] + H in K[e[0]]]
    if len(X) < 20: return None
    lo, hi = min(e[1] for e in X), max(e[1] for e in X); g = lambda c, d: K[c][d + H] / K[c][d] - 1; S = hi - lo + 1
    n = collections.Counter((c, d) for c, d, *_ in X); B = {c: [g(c, d) for d in range(lo, hi + 1)] for c in {e[0] for e in X}}; N = len(X)
    r = [g(c, d) for c, d, *_ in X]; b = sum(k * av(B[c]) for (c, d), k in n.items()) / N; bu = sum(k * av([x > 0 for x in B[c]]) for (c, d), k in n.items()) / N
    sh = [sum(k * B[c][(d - lo + o) % S] for (c, d), k in n.items()) / N - b for o in range(S)]; m = av(r); p = av([abs(x) >= abs(m - b) - 1e-12 for x in sh])   # every possible shift
    return {"n": N, "avg": round(m * 100, 2), "any": round(b * 100, 2), "up": round(av([x > 0 for x in r]) * 100), "anyup": round(bu * 100), "p": round(p, 2)}
for s, k in ((1, "b"), (-1, "s")):
    O["r"][k] = {str(H): test([e for e in E if e[2] == s], H) for H in HS}
    for H in HS: print("bought" if s > 0 else "sold  ", f"{H:2d}d", O["r"][k][str(H)])
for c in CO:
    for s in (1, -1): print("  ", c, "bought" if s > 0 else "sold", {H: (x["n"], x["avg"], x["any"], x["p"]) for H in HS if (x := test([e for e in E if e[0] == c and e[2] == s], H))})
(Path(__file__).resolve().parent.parent / "bot" / "hl_sharp_test.json").write_text(json.dumps(O, separators=(",", ":")) + "\n")

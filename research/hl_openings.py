"""New positions of profitable long-term holders on Hyperliquid: (1) what they opened from flat and still hold, (2) did past openings lead the price?
Wallets: bot/hl_longterm.json "w" (ten) + "x" (22 more; perp profit $1M+, median hold 7+ days; picked by looking BACK). Public data, read-only.
    python3 research/hl_openings.py        rewrites "o" in bot/hl_longterm.json, prints the test (a few minutes; Hyperliquid limits requests)
Opened = position under 10% of today's size before, on the same side since. Fills of TWAP orders come from a separate feed (latest slices only); a start hidden in a gap of 24h+ is left out.
The test counts openings of $100K+ within 7 days of being under $10K, priced at that day's close, against the same coin and side on any day of the span; luck p = all dates shifted together."""
import collections, json, random, time, urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
from pathlib import Path
F = Path(__file__).resolve().parent.parent / "bot" / "hl_longterm.json"; J = json.loads(F.read_text()); D = 86400000; now = int(time.time() * 1000)
def post(b):
    for _ in range(12):
        try: return json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=25))
        except Exception as e: err = e; time.sleep(7)
    raise err
row = lambda x: (x["coin"], x["time"], float(x["startPosition"]), float(x["sz"]) * (1 if x["side"] == "B" else -1))
def read(a):
    A = []; t = 0
    for _ in range(6):
        b = post({"type": "userFillsByTime", "user": a, "startTime": t, "aggregateByTime": True}); A += b
        if len(b) < 2000: break
        t = b[-1]["time"] + 1
    by = collections.defaultdict(set)
    for x in A + [y["fill"] for y in post({"type": "userTwapSliceFills", "user": a})]: by[x["coin"]].add(row(x)[1:])
    return a, {c: sorted(z) for c, z in by.items()}, post({"type": "clearinghouseState", "user": a})
with T(4) as ex: R = list(ex.map(read, [w[0] for w in J["w"] + J["x"]]))
O = []
for a, by, cs in R:
    for q in cs["assetPositions"]:
        q = q["position"]; sz = float(q["szi"]); s = 1 if sz > 0 else -1; p = [(t, v) for t, b, d in by.get(q["coin"], []) for v in (b, b + d)] + [(now, sz)]; i = len(p) - 1
        if float(q["positionValue"]) < 1e5: continue
        while i >= 0 and p[i][1] * s > .1 * abs(sz): i -= 1
        if i >= 0 and now - p[i + 1][0] <= 45 * D and p[i + 1][0] - p[i][0] < D: O.append([p[i + 1][0] // 1000, a, q["coin"], s])
J["o"] = sorted(O, reverse=True); print("still held, opened in 45 days:", len(O))
CO = [c for c, n in collections.Counter(c for _, by, _ in R for c in by if not any(k in c for k in ":@/")).items() if n >= 5]
def days(c): return c, {q["t"] // D: float(q["c"]) for q in post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1d", "startTime": now - 800 * D, "endTime": now}}) or []}
with T(4) as ex: K = {c: k for c, k in ex.map(days, CO) if k}
E = []
for a, by, _ in R:
    for c, z in by.items():
        k = K.get(c); flat = op = None
        if not k: continue
        for t, b, d in z:
            px = k.get(t // D) or k.get(t // D - 1)
            if not px: continue
            for v in (b, b + d):
                m = abs(v) * px
                if op and (m < .2 * op[1] or v * op[0] < 0): op = None
                if m < 1e4: flat = t
                elif op is None and flat and m >= 1e5 and t - flat <= 7 * D: op = [1 if v > 0 else -1, m]; E.append((c, t // D, op[0], a)); flat = None
                if op: op[1] = max(op[1], m)
                elif m >= 1e5: flat = None
J["t"] = {"w": len({e[3] for e in E})}; random.seed(1)
for H in (7, 30):
    X = [e for e in E if e[1] in K[e[0]] and e[1] + H in K[e[0]]]; lo, hi = min(e[1] for e in X), max(e[1] for e in X); B = {}; g = lambda c, d, s: s * (K[c][d + H] / K[c][d] - 1)
    for c, _, s, _ in X:
        if (c, s) not in B: v = [g(c, d, s) for d in K[c] if lo <= d <= hi and d + H in K[c]]; B[c, s] = sum(v) / len(v), sum(q > 0 for q in v) / len(v)
    av = lambda L: sum(L) / len(L); r = [g(*e[:3]) for e in X]; ex_ = av([q - B[e[0], e[2]][0] for q, e in zip(r, X)]); w, b = av([q > 0 for q in r]), av([B[e[0], e[2]][1] for e in X]); hit = 0
    for _ in range(1500):
        o = random.randrange(15, hi - lo - 14); hit += av([g(c, x, s) - B[c, s][0] for c, d, s, _ in X for x in [lo + (d - lo + o) % (hi - lo + 1)] if x in K[c] and x + H in K[c]]) >= ex_
    print(f"{H}d: {len(X)} openings, right {w:.0%} vs {b:.0%} any day, average {av(r):+.2%} vs {av(r) - ex_:+.2%}, luck p {hit / 1500:.2f}"); J["t"].update({f"n{H}": len(X), f"r{H}": round(w * 100), f"a{H}": round(b * 100)})
J["t"]["n"] = J["t"]["n7"]; F.write_text(json.dumps(J, separators=(",", ":")) + "\n")

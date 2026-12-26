"""Fair test of long-term winners, step 1: profit histories of a stratified random sample of ALL Hyperliquid leaderboard accounts (losers and emptied accounts included).
    python3 research/hl_fair_fetch.py <leaderboard json> <out folder>      resumable, ~15 minutes (rate limit)"""
import json, random, sys, time, urllib.request as u
from pathlib import Path
L = json.load(open(sys.argv[1]))["leaderboardRows"]; O = Path(sys.argv[2]); g = lambda x, w, k: float(dict(x["windowPerformances"])[w][k])
S = {"A": [], "B1": [], "B2": [], "B3": []}; N = {"A": 380, "B1": 160, "B2": 180, "B3": 80}
for x in L:
    v, p = g(x, "allTime", "vlm"), g(x, "allTime", "pnl")
    if v >= 2e7: S["A" if p >= 1e6 else "B1" if p >= 2e5 else "B2" if v >= 1e8 else "B3"].append((x["ethAddress"].lower(), v, p))
random.seed(26); pick = [(k, len(z) / N[k], *x) for k, z in S.items() for x in random.sample(sorted(z), N[k])]; random.shuffle(pick)
print({k: len(z) for k, z in S.items()}, flush=True)
for i, (k, w, a, v, p) in enumerate(pick):
    f = O / (a + ".json")
    if f.exists(): continue
    t = time.time()
    for _ in range(8):
        try: d = dict(json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info", json.dumps({"type": "portfolio", "user": a}).encode(), {"Content-Type": "application/json"}), timeout=20))); break
        except Exception: time.sleep(10)
    else: print("FAIL", a, flush=True); continue
    f.write_text(json.dumps({"s": k, "w": w, "vlm": v, "pnl": p, "pvlm": float(d["perpAllTime"]["vlm"]), "h": [[t_, float(x)] for t_, x in d["perpAllTime"]["pnlHistory"]], "av": [[t_, float(x)] for t_, x in d["perpAllTime"]["accountValueHistory"]]}))
    if i % 100 == 0: print(i, flush=True)
    time.sleep(max(0, 1.1 - (time.time() - t)))
print("DONE", len(list(O.glob("0x*.json"))))

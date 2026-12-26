"""Builder-exchange (stock, index, commodity) perps of Hyperliquid -> research/hl_data_stocks/: daily candles of all, hourly candles and funding of the liquid ones. Resumable.   python3 research/hlbt/fetch_stocks.py candles|funding"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from fetch import post
O = Path(__file__).resolve().parent.parent / "hl_data_stocks"; O.mkdir(exist_ok=True); D = 86400000; now = int(time.time() * 1000) // D * D; fn = lambda c: c.replace(":", "_")
def candles(c, iv, start): return [[x["t"], *(float(x[k]) for k in "ohlcv")] for x in post({"type": "candleSnapshot", "req": {"coin": c, "interval": iv, "startTime": start, "endTime": now + (0 if iv == "1d" else D)}}, 24 if iv == "1d" else 105)]
mp = O / "_meta.json"
if not mp.exists():
    M = []
    for d in [x["name"] for x in post({"type": "perpDexs"}, 20) if x]:
        M += [{"name": u["name"], "dead": bool(u.get("isDelisted")), "dex": d} for u in post({"type": "meta", "dex": d}, 20)["universe"]]
    mp.write_text(json.dumps(M))
M = json.loads(mp.read_text())
def day(m):
    f = O / f"{fn(m['name'])}.daily.json"
    if not f.exists(): f.write_text(json.dumps([r for r in candles(m["name"], "1d", 1700000000000) if r[0] < now]))
def liquid():
    v = []
    for m in M:
        d = json.loads((O / f"{fn(m['name'])}.daily.json").read_text())
        if len(d) >= 20: v.append((max(sum(r[4] * r[5] for r in d[i:i + 30]) / 30 for i in range(0, max(1, len(d) - 29), 10)), m["name"]))
    return [c for x, c in sorted(v, reverse=True) if x >= 1e6]
def hour(c):
    f = O / f"{fn(c)}.1h.json"
    if not f.exists(): f.write_text(json.dumps(candles(c, "1h", now - 208 * D)))
def fund(c):
    f = O / f"{fn(c)}.fund.json"
    if f.exists(): return
    t = json.loads((O / f"{fn(c)}.daily.json").read_text())[0][0]; A = {}
    while True:
        b = post({"type": "fundingHistory", "coin": c, "startTime": t}, 45)
        for x in b: A[x["time"] // 3600000] = [float(x["fundingRate"]), float(x["premium"])]
        if len(b) < 500: break
        t = b[-1]["time"] + 1
    f.write_text(json.dumps(A)); print(c, len(A), flush=True)
with ThreadPoolExecutor(4) as ex:
    if sys.argv[1] == "candles":
        list(ex.map(day, M)); L = liquid(); print("markets", len(M), "delisted", sum(m["dead"] for m in M), "ever liquid", len(L), L[:80], flush=True); list(ex.map(hour, L[:70]))
    else: list(ex.map(fund, liquid()[:45]))
print("DONE", flush=True)

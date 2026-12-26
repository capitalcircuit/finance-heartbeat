"""Fills since May 30 2026 of the 800 randomly sampled accounts (~/research-data/hl_fair) -> ~/research-data/hl_whale_shorts/<address>.json. Resumable, paced, read-only. Rules: RULES_WHALES.md.
Row: [coin, time ms, position before, signed size, price, closed PnL, fee, 1 if liquidation, 1 if it paid the spread (taker)]"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from fetch import post
I, O = Path.home() / "research-data/hl_fair", Path.home() / "research-data/hl_whale_shorts"; O.mkdir(exist_ok=True); T0 = 1780099200000; DAY = 86400000
def one(f):
    o = O / f.name
    if o.exists(): return
    j = json.loads(f.read_text()); h = [x for x in j["h"] if x[0] >= T0 - 40 * DAY]; meta = {"s": j["s"], "w": j["w"], "pnl": j["pnl"]}
    if len({round(v) for _, v in h}) < 2: o.write_text(json.dumps({**meta, "state": "idle", "f": []})); return      # perp profit did not move: no trades to fetch
    A = []; t = T0; state = "part"
    for k in range(5):
        b = post({"type": "userFillsByTime", "user": f.stem, "startTime": t, "aggregateByTime": True}, 120); A += b
        if len(b) < 2000: state = "full"; break
        if b[-1]["time"] - b[0]["time"] < 3 * DAY: state = "fast"; break
        t = b[-1]["time"] + 1
    o.write_text(json.dumps({**meta, "state": state, "f": [] if state == "fast" else [[x["coin"], x["time"], float(x["startPosition"]), float(x["sz"]) * (1 if x["side"] == "B" else -1), float(x["px"]), float(x["closedPnl"]), float(x["fee"]), int("liquidation" in x), int(x["crossed"])]
        for x in A if not any(c in x["coin"] for c in "@/:")]}, separators=(",", ":")))
F = sorted(I.glob("0x*.json"))
with ThreadPoolExecutor(5) as ex:
    for i, _ in enumerate(ex.map(one, F)):
        if i % 50 == 0: print(i, time.strftime("%H:%M"), flush=True)
print("DONE", len(list(O.glob("0x*.json"))))

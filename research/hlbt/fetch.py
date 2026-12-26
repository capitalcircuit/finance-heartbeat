"""Hyperliquid-only data for the backtests in this folder (public info API, no key). Resumable: rerun to update.
    python3 research/hlbt/fetch.py            daily candles, 1-hour candles, order books, then funding (about an hour the first time)
Output (gitignored, research/hl_data and hl_data_1h; times are UTC ms, volume in $):
  hl_data/<COIN>.daily.json [[t,o,h,l,c,vol]]   every coin ever listed, delisted ones included
  hl_data_1h/<COIN>.json    [[t,o,h,l,c,vol]]   Hyperliquid serves only the last 5,000 hours; older hours already saved are kept
  hl_data/<COIN>.fund.json  {hour: rate}        only the periods in which the coin was liquid ($5M+ a day over 30 days), 10 days either side
  hl_data/_books.json       {coin: [mid, spread in bp, cost in bp of a $1K / $10K / $50K market order]}   one snapshot
Limit: 1,200 request weight a minute per IP; this uses about 850."""
import json, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent; DD, HD = R / "hl_data", R / "hl_data_1h"; D, H = 86400000, 3600000; now = int(time.time() * 1000)
_t, _l = [time.time()], threading.Lock()
def post(b, w):
    for k in range(10):
        with _l: _t[0] = max(_t[0], time.time()) + w / 850 * 60; wait = _t[0] - time.time()
        time.sleep(max(0, wait))
        try:
            with urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=30) as r: return json.load(r)
        except Exception as e: err = e; time.sleep(12 if "429" in str(e) else 2 + k)
    raise err
def merge(f, coin, iv, start):
    old = json.loads(f.read_text()) if f.exists() else []; t0 = old[-2][0] if len(old) > 1 else start
    if old and old[-1][0] < now - 40 * D: return old                               # delisted long ago
    n = (now - t0) / (D if iv == "1d" else H); q = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": iv, "startTime": t0, "endTime": now}}, 20 + min(n, 5000) / 60) or []
    m = {r[0]: r for r in old}; m.update({c["t"]: [c["t"], *(float(c[k]) for k in "ohlc"), float(c["v"]) * float(c["c"])] for c in q if c["T"] < now}); r = [m[t] for t in sorted(m)]
    if r: f.write_text(json.dumps(r, separators=(",", ":")))
    return r
def spans(d):                                                                      # liquid periods, merged
    out = []
    for i in range(29, len(d)):
        if sum(x[5] for x in d[i - 29:i + 1]) / 30 >= 5e6:
            a, b = d[i][0] - 10 * D, d[i][0] + 10 * D
            if out and a <= out[-1][1]: out[-1][1] = b
            else: out.append([a, b])
    return out
def funding(coin, sp):
    f = DD / f"{coin}.fund.json"; m = json.loads(f.read_text()) if f.exists() else {}
    old = DD / f"{coin}.json"
    if not m and old.exists(): m = {str(r[0] // H): r[1] for r in json.loads(old.read_text())["funding"]}
    got = 0
    for a, b in sp:
        t, b = max(a, 1683849600000), min(b, now)
        while t < b:
            while str(t // H) in m and t < b: t += H
            if t >= b: break
            q = post({"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": min(b, t + 500 * H)}, 45); got += 1
            for r in q: m[str(r["time"] // H)] = float(r["fundingRate"])
            t = q[-1]["time"] // H * H + H if q else t + 500 * H
    f.write_text(json.dumps(m, separators=(",", ":"))); return got
def main():
    meta = post({"type": "meta"}, 20)["universe"]; (DD / "_meta.json").write_text(json.dumps(meta)); live = [u["name"] for u in meta if not u.get("isDelisted")]
    with ThreadPoolExecutor(6) as ex:
        dl = dict(zip([u["name"] for u in meta], ex.map(lambda u: merge(DD / f"{u['name']}.daily.json", u["name"], "1d", 1672531200000), meta))); print("daily", len(dl), flush=True)
        n = list(ex.map(lambda c: len(merge(HD / f"{c}.json", c, "1h", now - 5000 * H)), live)); print("1h", len(n), max(n), flush=True)
        def book(c):
            b = post({"type": "l2Book", "coin": c}, 2)["levels"]; bid, ask = ([(float(x["px"]), float(x["sz"])) for x in s] for s in b)
            if not bid or not ask: return c, None
            mid = (bid[0][0] + ask[0][0]) / 2; o = [mid, round((ask[0][0] / bid[0][0] - 1) * 1e4, 2)]
            for usd in (1e3, 1e4, 5e4):
                cost = []
                for s in (bid, ask):
                    left, q = usd, 0
                    for p, z in s:
                        x = min(left, p * z); q += x * abs(p / mid - 1); left -= x
                        if left <= 0: break
                    cost.append(q / usd * 1e4 if left <= 0 else None)
                o.append(None if None in cost else round(sum(cost) / 2, 2))
            return c, o
        (DD / "_books.json").write_text(json.dumps({"at": now, "b": dict(ex.map(book, live))})); print("books", flush=True)
        todo = sorted(((c, spans(d)) for c, d in dl.items()), key=lambda x: -sum(b - a for a, b in x[1])); todo = [x for x in todo if x[1]]; print("funding coins", len(todo), flush=True); k = 0
        for (c, _), g in zip(todo, ex.map(lambda x: funding(*x), todo)): k += 1; print(k, c, g, "calls", flush=True)
    print("DONE", flush=True)
if __name__ == "__main__": main()

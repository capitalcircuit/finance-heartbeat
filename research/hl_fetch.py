"""Download Hyperliquid perp history for every coin, delisted ones included: hourly funding (with premium = perp vs
oracle) and daily candles. Public API, no key. Output: research/hl_data/<COIN>.json  {"funding": [[t, rate, premium]],
"daily": [[t, o, h, l, c, volume_usd]]}. Re-running only fetches what's new.

    python3 research/hl_fetch.py
"""
import json
import time
import urllib.request
from pathlib import Path

API = "https://api.hyperliquid.xyz/info"
OUT = Path(__file__).with_name("hl_data")
START = 1672531200000  # 2023-01-01; Hyperliquid's history starts in 2023
HOUR = 3600_000
TOP = 30


_last = [0.0]


def post(body):
    # Hyperliquid allows 1200 weight/min per IP; fundingHistory (500 rows) and a long candle request cost ~45 each.
    for attempt in range(8):
        time.sleep(max(0, _last[0] + 2.4 - time.time()))
        _last[0] = time.time()
        try:
            req = urllib.request.Request(API, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            wait = 30 if "429" in str(e) else 2 ** attempt
            if attempt == 7:
                raise
            print(f"  retry {body.get('coin')} in {wait}s: {e}", flush=True)
            time.sleep(wait)


def fetch_coin(coin):
    f = OUT / f"{coin.replace('/', '_')}.json"
    old = json.loads(f.read_text()) if f.exists() else {"funding": [], "daily": []}
    fund = old["funding"]
    t = fund[-1][0] + 1 if fund else START
    now = int(time.time() * 1000)
    while t < now - HOUR:
        rows = post({"type": "fundingHistory", "coin": coin, "startTime": t})
        if not rows:
            break
        fund += [[r["time"], float(r["fundingRate"]), float(r["premium"])] for r in rows]
        t = rows[-1]["time"] + 1
        if len(rows) < 500:
            break
    daily = json.loads((OUT / f"{coin.replace('/', '_')}.daily.json").read_text())
    f.write_text(json.dumps({"funding": fund, "daily": daily}, separators=(",", ":")))
    return coin, len(fund), len(daily)


def main():
    OUT.mkdir(exist_ok=True)
    meta = post({"type": "meta"})["universe"]
    coins = [u["name"] for u in meta]
    (OUT / "_meta.json").write_text(json.dumps(meta))
    print(f"{len(coins)} coins ({sum(1 for u in meta if u.get('isDelisted'))} delisted)", flush=True)
    # 1) daily candles for every coin (cheap), 2) funding for the TOP coins by their best 30-day volume ever, so coins that
    # were big and later delisted are included (full funding history for all 235 would take hours at the rate limit)
    peak = {}
    if (OUT / "_top.json").exists():   # resume: the candle step already ran
        coins = []
        top = list(json.loads((OUT / "_top.json").read_text()))
    for i, coin in enumerate(coins):
        now = int(time.time() * 1000)
        d = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": START, "endTime": now}}) or []
        vols = [float(c["v"]) * float(c["c"]) for c in d]
        peak[coin] = max((sum(vols[j:j + 30]) / 30 for j in range(max(1, len(vols) - 29))), default=0)
        f = OUT / f"{coin.replace('/', '_')}.daily.json"
        f.write_text(json.dumps([[c["t"], float(c["o"]), float(c["h"]), float(c["l"]), float(c["c"]), float(c["v"]) * float(c["c"])] for c in d]))
        if i % 20 == 0:
            print(f"candles {i + 1}/{len(coins)}", flush=True)
    if peak:
        top = sorted(coins, key=lambda c: -peak[c])[:TOP]
    if peak:
        (OUT / "_top.json").write_text(json.dumps({c: peak[c] for c in top}))
    print(f"funding for top {TOP}: {', '.join(top)}", flush=True)
    for i, coin in enumerate(top):
        coin, nf, nd = fetch_coin(coin)
        print(f"{i + 1}/{TOP} {coin}: {nf} funding hours, {nd} days", flush=True)


if __name__ == "__main__":
    main()

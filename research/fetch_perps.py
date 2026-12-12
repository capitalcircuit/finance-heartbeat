"""Perpetual-futures history for research: funding rates + daily prices. Public endpoints, no key.

Usage: python research/fetch_perps.py deribit out_dir     (BTC, ETH; hourly funding since 2019, ~2 min)
       python research/fetch_perps.py hl out_dir [N]      (Hyperliquid: first N coins ever listed, delisted ones included)
       python research/fetch_perps.py memes out_dir       (meme coins, delisted included: 4-hour candles, then funding)
Files: <venue>_<coin>_funding.csv (time_ms, rate = fraction of position value paid by longs to shorts in that interval, index price)
       <venue>_<coin>_px.csv (time_ms, daily close of the perp, UTC)
Finished files are skipped, so the script can be restarted.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = {"User-Agent": "FinanceHeartbeat/1.0 research bot", "Content-Type": "application/json"}


def call(url, body=None, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=30).read())
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            if k == tries - 1:
                raise
            time.sleep(10 * (k + 1) if getattr(e, "code", 0) == 429 else 2 * (k + 1))


def save(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def deribit(out):
    base = "https://www.deribit.com/api/v2/public/"
    now, H = int(time.time() * 1000), 3600_000
    for coin, t0 in (("BTC", 1556668800000), ("ETH", 1556668800000)):
        inst, rows, t = f"{coin}-PERPETUAL", {}, t0
        while t < now:
            e = min(t + 700 * H, now)
            for r in call(f"{base}get_funding_rate_history?instrument_name={inst}&start_timestamp={t}&end_timestamp={e}")["result"]:
                rows[r["timestamp"]] = (r["interest_1h"], r["index_price"])
            t = e + 1
            time.sleep(0.15)
        save(out / f"deribit_{coin}_funding.csv", [(k, *v) for k, v in sorted(rows.items())])
        px, t = {}, t0
        while t < now:
            e = min(t + 900 * 24 * H, now)
            r = call(f"{base}get_tradingview_chart_data?instrument_name={inst}&start_timestamp={t}&end_timestamp={e}&resolution=1D")["result"]
            px.update(zip(r["ticks"], r["close"]))
            t = e + 1
        save(out / f"deribit_{coin}_px.csv", sorted(px.items()))
        print(f"deribit {coin}: {len(rows)} hourly funding rows, {len(px)} daily closes", flush=True)


# Every Hyperliquid listing that is a meme coin by theme, dead ones included (no picking by how the price did)
MEMES = """DOGE kPEPE HPOS kSHIB SHIA MEME kBONK WIF PEOPLE MYRO kFLOKI BOME POPCAT TURBO BRETT MEW kDOGS NEIROETH kNEIRO GOAT
MOODENG PURR PNUT CHILLGUY PENGU FARTCOIN SPX TRUMP MELANIA ANIME VINE JELLY TST LAUNCHCOIN YZY CASHCAT PONS USELESS NOT HMSTR
kLUNC""".split()


def memes(out):
    """4-hour candles: time, open, high, low, close, coin volume (Hyperliquid keeps the last 5,000 candles, ~2.3 years)."""
    url = "https://api.hyperliquid.xyz/info"
    for c in MEMES:
        k = call(url, {"type": "candleSnapshot", "req": {"coin": c, "interval": "4h", "startTime": 1683000000000, "endTime": int(time.time() * 1000)}})
        save(out / f"hl4h_{c}.csv", [(x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in k])
        print(c, len(k), end="; ", flush=True)
        time.sleep(6)                # a full 5,000-candle answer is heavy on the rate limit


def hl(out, n):
    url = "https://api.hyperliquid.xyz/info"
    uni = call(url, {"type": "meta"})["universe"]
    uni = [u for u in uni if u["name"] in MEMES] if n == 0 else uni[:n]
    print("coins:", ", ".join(u["name"] + ("*" if u.get("isDelisted") else "") for u in uni), "(* = delisted)", flush=True)
    for u in uni:
        c = u["name"]
        fp, pp = out / f"hl_{c}_funding.csv", out / f"hl_{c}_px.csv"
        if fp.exists() and pp.exists():
            continue
        rows, t = {}, 1683000000000
        while True:
            d = call(url, {"type": "fundingHistory", "coin": c, "startTime": t})
            for r in d:
                rows[r["time"]] = (float(r["fundingRate"]), "")
            time.sleep(2.4)          # stay under the public limit (1200 weight a minute; ~45 per call)
            if len(d) < 400:
                break
            t = d[-1]["time"] + 1
        k = call(url, {"type": "candleSnapshot", "req": {"coin": c, "interval": "1d", "startTime": 1683000000000, "endTime": int(time.time() * 1000)}})
        save(pp, [(x["t"], float(x["c"])) for x in k])
        save(fp, [(a, *b) for a, b in sorted(rows.items())])
        print(f"hl {c}: {len(rows)} funding rows, {len(k)} daily closes", flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "deribit":
        deribit(out)
    elif sys.argv[1] == "memes":
        memes(out); hl(out, 0)
    else:
        hl(out, int(sys.argv[3]) if len(sys.argv) > 3 else 30)

"""Binance USD-M perp history from the public bulk archive (data.binance.vision; the live API is blocked in the U.S.):
funding (8-hourly), perp daily candles and SPOT daily candles, monthly files 2020-01 on. Output: research/bn_data/<COIN>.json
{"funding": [[t, rate]], "perp": [[t, close, quote_volume]], "spot": [[t, close]]}.

The coin list is fixed: 40 coins that were large in 2021, INCLUDING ones that later collapsed or were delisted (LUNA, FTT,
...), so the test isn't limited to today's survivors. Renamed coins (MATIC->POL, FTM->S) simply end.

    python3 research/bn_fetch.py
"""
import csv
import io
import json
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://data.binance.vision/data"
OUT = Path(__file__).with_name("bn_data")
COINS = ("BTC ETH BNB SOL XRP ADA DOGE DOT AVAX MATIC LINK LTC BCH UNI ATOM ETC FIL TRX XLM NEAR AAVE SAND MANA AXS FTM "
         "LUNA FTT EOS ALGO ICP CHZ GALA APE DYDX CRV SUSHI 1INCH EGLD THETA KSM").split()
MONTHS = [f"{y}-{m:02d}" for y in range(2020, 2027) for m in range(1, 13) if f"{y}-{m:02d}" <= "2026-11"]


def rows(url):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            if attempt == 4:
                raise
        except Exception:
            if attempt == 4:
                raise
        time.sleep(2 ** attempt)
    out = []
    for name in z.namelist():
        for row in csv.reader(io.TextIOWrapper(z.open(name))):
            if row and row[0][:1].isdigit():   # skip header lines (newer files have them)
                out.append(row)
    return out


def ms(t):
    t = int(t)
    return t // 1000 if t > 1e14 else t   # spot files switched to microseconds in 2025


def fetch(coin):
    sym = f"{coin}USDT"
    fund, perp, spot = [], [], []
    for m in MONTHS:
        fund += [[ms(r[0]), float(r[-1])] for r in rows(f"{BASE}/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{m}.zip")]
        perp += [[ms(r[0]), float(r[4]), float(r[7])] for r in rows(f"{BASE}/futures/um/monthly/klines/{sym}/1d/{sym}-1d-{m}.zip")]
        spot += [[ms(r[0]), float(r[4])] for r in rows(f"{BASE}/spot/monthly/klines/{sym}/1d/{sym}-1d-{m}.zip")]
    (OUT / f"{coin}.json").write_text(json.dumps({"funding": sorted(fund), "perp": sorted(perp), "spot": sorted(spot)}))
    return coin, len(fund), len(perp), len(spot)


def main():
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        for i, (coin, nf, np_, ns) in enumerate(ex.map(fetch, COINS), 1):
            print(f"{i}/{len(COINS)} {coin}: {nf} funding, {np_} perp days, {ns} spot days", flush=True)


if __name__ == "__main__":
    main()

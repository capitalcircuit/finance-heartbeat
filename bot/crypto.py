"""Crypto market data: CoinGecko public API (no key), Fear & Greed index, crypto news RSS."""
import json
import re
import time

from .util import http

CG = "https://api.coingecko.com/api/v3"
STABLE = {"USDT", "USDC", "DAI", "FDUSD", "USDE", "TUSD", "PYUSD", "USDS", "USD1", "BUSD", "USDD", "FRAX",
          "USDX", "RLUSD", "USDTB", "BUIDL", "USYC", "USDG", "USDF", "SUSDS", "SUSDE", "GHO", "LUSD", "CRVUSD"}
DERIVED = ("wrapped", "staked", "bridged", "liquid staking", "restaked", "wbtc", "steth", "weth", "cbbtc")


def _get(path):
    time.sleep(1.5)  # be gentle with the free API
    return json.loads(http(CG + path, headers={"Accept": "application/json"}, timeout=30))


def _spark(prices, n=42):
    if not prices:
        return []
    step = max(1, len(prices) // n)
    return [round(p, 8) for p in prices[::step]][-n:]


def fetch(cfg):
    coins = []
    for c in _get("/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100&page=1"
                  "&sparkline=true&price_change_percentage=1h,24h,7d,30d"):
        coins.append({
            "rank": c.get("market_cap_rank"), "symbol": (c.get("symbol") or "").upper(), "name": c.get("name"),
            "id": c.get("id"), "image": c.get("image"), "price": c.get("current_price"),
            "mcap": c.get("market_cap"), "volume": c.get("total_volume"),
            "h1": c.get("price_change_percentage_1h_in_currency"),
            "d1": c.get("price_change_percentage_24h_in_currency"),
            "d7": c.get("price_change_percentage_7d_in_currency"),
            "m1": c.get("price_change_percentage_30d_in_currency"),
            "ath_off": c.get("ath_change_percentage"),
            "spark": _spark((c.get("sparkline_in_7d") or {}).get("price")),
        })
    tradable = [c for c in coins if c["symbol"] not in STABLE
                and not any(k in (c["name"] or "").lower() for k in DERIVED)]
    top = lambda k, rev=True: sorted((c for c in tradable if c[k] is not None), key=lambda c: c[k], reverse=rev)[:15]

    out = {"coins": coins, "gainers": top("d1"), "losers": top("d1", False),
           "week": top("d7"), "month": top("m1")}
    try:
        g = _get("/global")["data"]
        out["global"] = {"mcap": g["total_market_cap"]["usd"], "volume": g["total_volume"]["usd"],
                         "btc_dom": g["market_cap_percentage"].get("btc", 0),
                         "eth_dom": g["market_cap_percentage"].get("eth", 0),
                         "mcap_d1": g.get("market_cap_change_percentage_24h_usd")}
    except Exception as e:
        print(f"  crypto global failed: {e}")
    try:
        out["trending"] = [{"symbol": (t["item"].get("symbol") or "").upper(), "name": t["item"].get("name"),
                            "rank": t["item"].get("market_cap_rank"), "image": t["item"].get("small"), "p": (t["item"].get("data") or {}).get("price"),
                            "d1": ((t["item"].get("data") or {}).get("price_change_percentage_24h") or {}).get("usd")}
                           for t in _get("/search/trending")["coins"][:12]]
    except Exception as e:
        print(f"  crypto trending failed: {e}")
    try:
        f = json.loads(http("https://api.alternative.me/fng/?limit=2", timeout=20))["data"]
        out["fng"] = {"value": int(f[0]["value"]), "label": f[0]["value_classification"],
                      "prev": int(f[1]["value"]) if len(f) > 1 else None}
    except Exception as e:
        print(f"  fear&greed failed: {e}")
    return out


def perps(data_dir):
    """Every perpetual future on Hyperliquid: [symbol, name, price, 24h %, 24h volume, hourly funding %, open interest $, max leverage], busiest first.
    Names come from CoinGecko (top 750 by market value, same ticker AND price within 10%), looked up once a day. Keeps the last list when Hyperliquid doesn't answer."""
    import time
    from datetime import date
    p = data_dir / "perps.json"
    try:
        old = json.loads(p.read_text())
    except Exception:
        old = {"day": "", "names": {}, "rows": []}
    try:
        m, ctx = json.loads(http("https://api.hyperliquid.xyz/info", data={"type": "metaAndAssetCtxs"}, timeout=20))
    except Exception as e:
        print(f"  hyperliquid perps: {str(e)[:80]}")
        return old["rows"]
    R = {}
    for u, x in zip(m["universe"], ctx):
        if u.get("isDelisted") or not float(x.get("markPx") or 0):
            continue
        k = 1000 if len(u["name"]) > 1 and u["name"][0] == "k" and u["name"][1].isupper() else 1
        px, prev = float(x["markPx"]), float(x.get("prevDayPx") or 0)
        R[u["name"][1:] if k > 1 else u["name"]] = [float(f"{px / k:.6g}"), round((px / prev - 1) * 100, 2) if prev else None, round(float(x["dayNtlVlm"])),
                                                     round(float(x["funding"]) * 100, 5), round(float(x["openInterest"]) * px), u.get("maxLeverage")]
    names, day = old["names"], old["day"]
    if day != date.today().isoformat() or any(s not in names for s in R):
        for page in (1, 2, 3):
            try:
                for c in _get(f"/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}"):
                    s = (c.get("symbol") or "").upper()
                    if s in R and c.get("current_price") and abs(c["current_price"] / R[s][0] - 1) < .1:
                        names[s] = c["name"] if names.get(s) in (None, s) or page == 1 else names[s]
            except Exception as e:
                print(f"  perp names: {str(e)[:80]}")
                break
            time.sleep(3)
        else:
            day = date.today().isoformat()
        for s in R:
            names.setdefault(s, s)
    rows = sorted(([s, names.get(s, s), *v] for s, v in R.items()), key=lambda r: -r[4])
    kilo = {s: ("k" + s, 1000) for s in R if any(u["name"] == "k" + s for u in m["universe"])}
    big = _big_candles(old.get("big") or {}, rows, kilo)
    mom = _momentum(old.get("mom") or {}, rows, kilo)
    rows = [[*r, big["c"].get(r[0]), mom["c"].get(r[0])] for r in rows]
    p.write_text(json.dumps({"day": day, "names": names, "big": big, "mom": mom, "rows": rows}, separators=(",", ":"), ensure_ascii=False))
    return rows


def _big_candles(old, rows, kilo, floor=250e3):
    """Hourly candles that closed 5%+ above their open in the last 24 hours, for perps with $250K+ daily volume. Once an hour (one request per coin, 60 a minute allowed).
    {"h": last full hour, "c": {symbol: [hour of the last close, that close, [[candle start, gain %, close], ...]]}}"""
    now = int(time.time()); hour = now // 3600 * 3600
    if old.get("h") == hour - 3600:
        return old
    C, bad = {}, 0
    for r in rows:
        if r[4] < floor:
            continue
        coin, k = kilo.get(r[0], (r[0], 1))
        try:
            b = json.loads(http("https://api.hyperliquid.xyz/info", data={"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": (hour - 24 * 3600) * 1000, "endTime": (hour - 1) * 1000}}, timeout=15, retries=2))
        except Exception as e:
            bad += 1
            if bad > 5:
                print(f"  big candles: stopped, {str(e)[:60]}"); return old or {"h": 0, "c": {}}
            continue
        time.sleep(1.05)
        b = [x for x in b if x["T"] < hour * 1000 + 5]
        if b:
            sig = lambda v: float(f"{float(v) / k:.6g}")
            C[r[0]] = [b[-1]["t"] // 1000 + 3600, sig(b[-1]["c"]), [[x["t"] // 1000, round((float(x["c"]) / float(x["o"]) - 1) * 100, 2), sig(x["c"])] for x in b if float(x["c"]) >= 1.05 * float(x["o"])]]
    print(f"  big candles: {len(C)} perps checked, {sum(bool(v[2]) for v in C.values())} with a +5% hour")
    return {"h": hour - 3600, "c": C}


def _momentum(old, rows, kilo, floor=1e6):
    """Once a UTC day: 70 daily candles of each perp with $1M+ volume today -> {"d": day, "c": {symbol: [28-day %, 14-day %, 30-day average daily volume $, days of history, last close]}}.
    Completed days only (the candle of the day now running is left out). Used by the Crypto page's Momentum list (rule tested in research/factor_search.py)."""
    day = int(time.time()) // 86400 * 86400
    if old.get("d") == day:
        return old
    C, bad = {}, 0
    for r in rows:
        if r[4] < floor:
            continue
        coin, k = kilo.get(r[0], (r[0], 1))
        try:
            b = json.loads(http("https://api.hyperliquid.xyz/info", data={"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": (day - 70 * 86400) * 1000, "endTime": (day - 1) * 1000}}, timeout=15, retries=2))
        except Exception as e:
            bad += 1
            if bad > 5:
                print(f"  momentum: stopped, {str(e)[:60]}"); return old or {"d": 0, "c": {}}
            continue
        time.sleep(1.05)
        b = [x for x in b if x["T"] < day * 1000 + 5]
        if len(b) < 29:
            continue
        cl = [float(x["c"]) for x in b]; v30 = sum(float(x["v"]) * float(x["c"]) for x in b[-30:]) / min(30, len(b))
        C[r[0]] = [round((cl[-1] / cl[-29] - 1) * 100, 2), round((cl[-1] / cl[-15] - 1) * 100, 2), round(v30), len(b), float(f"{cl[-1] / k:.6g}")]
    print(f"  momentum: {len(C)} perps ranked")
    return {"d": day, "c": C}


def more(docs):
    """The 1,000 largest coins -> docs/coins.json: [symbol, name, id, image, rank, price, 1h, 24h, 7d, 30d, % from all-time high, market cap, volume].
    One page of 250 per data run, the one that has waited longest (four in a row got refused, HTTP 429), so every coin is at most about 40 minutes old. One ticker = one coin (the largest)."""
    p = docs / "coins.json"
    try:
        J = json.loads(p.read_text()); old, at = J["c"], J.get("at") or {}
    except Exception:
        old, at = [], {}
    pre, r = "https://coin-images.coingecko.com/coins/images/", lambda v, d=2: None if v is None else round(v, d)
    token = re.compile(r"xstock|bstock|tokenized|robinhood token|\(ondo", re.I)   # shares and funds wrapped in a token: not coins, and they share tickers with the real stocks
    page = min(range(1, 5), key=lambda k: (at.get(str(k), 0), k))
    time.sleep(5)
    try:
        G = _get(f"/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}&price_change_percentage=1h,24h,7d,30d")
    except Exception as e:
        return print(f"  coins page {page}: {str(e)[:80]}, keeping the last list")
    new = [[(c.get("symbol") or "").upper(), c.get("name"), c.get("id"), (c.get("image") or "").replace(pre, "").split("?")[0], c.get("market_cap_rank"), c.get("current_price") and float(f"{c['current_price']:.6g}"),
            *(r(c.get(f"price_change_percentage_{k}_in_currency")) for k in ("1h", "24h", "7d", "30d")), r(c.get("ath_change_percentage"), 1), r(c.get("market_cap"), 0), r(c.get("total_volume"), 0)]
           for c in G if not token.search(c.get("name") or "")]
    ids, lo, hi = {x[2] for x in new}, (page - 1) * 250, page * 250
    out, seen = [], set()
    for x in sorted(new + [x for x in old if x[2] not in ids and not lo < (x[4] or 9e9) <= hi and not token.search(x[1] or "")], key=lambda x: x[4] or 9e9):
        if x[0] and x[5] and x[0] not in seen and all(ch.isalnum() or ch in "._-$" for ch in x[0]):
            seen.add(x[0]); out.append(x)
    p.write_text(json.dumps({"ts": int(time.time()), "at": {**at, str(page): int(time.time())}, "c": out}, separators=(",", ":"), ensure_ascii=False))
    print(f"  coins: {len(out)}, page {page} refreshed")


def hl_leaders(data_dir, n=25):
    """Hyperliquid's public leaderboard (stats-data.hyperliquid.xyz, ~40 MB, every listed account), boiled down once an hour to the top n
    accounts by PnL for each window (only accounts that traded at least 3x that PnL: the rest are token vaults and holders, not traders): {"at", "n" (accounts listed), "up" (share profitable all-time, %), "w": {day|week|month|allTime: [[address,
    name, account value $, PnL $, ROI %, volume $], ...]}}. Keeps the last good copy in data/hl_leaders.json when the download fails."""
    p = data_dir / "hl_leaders.json"
    try:
        old = json.loads(p.read_text())
    except Exception:
        old = {}
    if old.get("v") == 3 and old.get("at") and time.time() - old["at"] < 3300 and (data_dir / "hl_whales_list.json").exists() and (data_dir / "hl_winners_list.json").exists():
        return old
    try:
        rows = json.loads(http("https://stats-data.hyperliquid.xyz/Mainnet/leaderboard", timeout=90))["leaderboardRows"]
    except Exception as e:
        print(f"  hyperliquid leaderboard: {str(e)[:80]}")
        return old
    W = {}
    for x in rows:
        try:
            w = {k: v for k, v in x["windowPerformances"]}
            W.setdefault("_", []).append((x, w))
        except Exception:
            continue
    out = {"v": 3, "at": int(time.time()), "n": len(W.get("_", [])), "w": {}}
    if not out["n"]:
        return old
    out["up"] = round(sum(float(w["allTime"]["pnl"]) > 0 for _, w in W["_"]) / out["n"] * 100, 1)
    name = lambda x: re.sub(r"[^\w .\-]", "", (x.get("displayName") or ""))[:24] or None
    for k in ("day", "week", "month", "allTime"):
        top = sorted((r for r in W["_"] if float(r[1][k]["vlm"]) >= 3 * abs(float(r[1][k]["pnl"])) > 0), key=lambda r: -float(r[1][k]["pnl"]))[:n]
        out["w"][k] = [[x["ethAddress"].lower(), name(x), round(float(x["accountValue"])), round(float(w[k]["pnl"])), round(float(w[k]["roi"]) * 100, 2),
                        round(float(w[k]["vlm"]))] for x, w in top]
    p.write_text(json.dumps(out, separators=(",", ":")))
    # "sharp" = up $1M+ all-time and up over 30 days, from trading (volume 3x+ the profit): its [all-time, 30-day] profit, else None
    def sharp(w):
        a, m = float(w["allTime"]["pnl"]), float(w["month"]["pnl"])
        return [round(a), round(m)] if a >= 1e6 and m > 0 and float(w["allTime"]["vlm"]) >= 3 * a else None
    # accounts whose positions bot/whales.py watches: the 500 largest by account value that traded $1M+ in 30 days
    act = sorted((r for r in W["_"] if float(r[1]["month"]["vlm"]) >= 1e6), key=lambda r: -float(r[0]["accountValue"]))[:500]
    (data_dir / "hl_whales_list.json").write_text(json.dumps({"at": out["at"], "w": [[x["ethAddress"].lower(), name(x), round(float(x["accountValue"])), sharp(w)] for x, w in act]}, separators=(",", ":")))
    # candidates for bot/winners.py: up $1M+ all-time, $50K+ in the account, $1M-300M traded in 30 days (more = mostly market-making bots)
    win = sorted((r for r in W["_"] if float(r[1]["allTime"]["pnl"]) >= 1e6 and float(r[0]["accountValue"]) >= 5e4 and 1e6 <= float(r[1]["month"]["vlm"]) <= 3e8),
                 key=lambda r: -float(r[1]["allTime"]["pnl"]))[:600]
    (data_dir / "hl_winners_list.json").write_text(json.dumps({"at": out["at"], "w": [[x["ethAddress"].lower(), name(x)] for x, _ in win]}, separators=(",", ":")))
    return out

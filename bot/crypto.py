"""Crypto market data: CoinGecko public API (no key), Fear & Greed index, crypto news RSS."""
import json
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

"""Scoreboard on top of the home page: quotes for index futures, big stocks, commodities and farm futures, plus U.S. grocery prices.
Grocery prices: Bureau of Labor Statistics, city average, once a month (eggs have no futures market any more). One request a day, no key."""
import json
from datetime import date

from . import quotes
from .util import http

FUT = {"ES=F": "S&P futures", "NQ=F": "Nasdaq futures", "YM=F": "Dow futures", "RTY=F": "Russell futures"}
RAW = {"CL=F": "Crude oil", "BZ=F": "Brent oil", "NG=F": "Natural gas", "RB=F": "Gasoline", "GC=F": "Gold", "SI=F": "Silver", "PL=F": "Platinum", "PA=F": "Palladium", "HG=F": "Copper", "LBR=F": "Lumber", "CT=F": "Cotton"}
FARM = {"ZC=F": "Corn", "ZS=F": "Soybeans", "ZW=F": "Wheat", "DC=F": "Milk", "LE=F": "Cattle", "HE=F": "Hogs", "KC=F": "Coffee", "CC=F": "Cocoa", "SB=F": "Sugar", "OJ=F": "Orange juice", "ZR=F": "Rice", "ZO=F": "Oats"}
SHOP = {"APU0000708111": "Eggs, dozen", "APU0000709112": "Milk, gallon", "APU0000702111": "Bread, lb", "APU0000703112": "Ground beef, lb", "APU0000706111": "Chicken, lb", "APU0000704111": "Bacon, lb",
        "APU0000717311": "Coffee, lb", "APU0000715211": "Sugar, lb", "APU0000711311": "Oranges, lb", "APU0000711211": "Bananas, lb", "APU0000712112": "Potatoes, lb"}


def _shop(old):
    if old.get("day") == date.today().isoformat():
        return old
    try:
        y = date.today().year
        J = json.loads(http("https://api.bls.gov/publicAPI/v1/timeseries/data/", data={"seriesid": list(SHOP), "startyear": str(y - 1), "endyear": str(y)}, timeout=30))
        rows = []
        for x in J["Results"]["series"]:
            v = {(int(d["year"]), int(d["period"][1:])): float(d["value"]) for d in x["data"] if d["period"][1:].isdigit() and d["period"] != "M13" and d["value"] not in ("-", "")}
            if len(v) > 2:
                k = max(v); p = max(a for a in v if a < k); ya = v.get((k[0] - 1, k[1]))
                if (date.today() - date(k[0], k[1], 1)).days < 150:
                    rows.append([SHOP[x["seriesID"]], v[k], round((v[k] / v[p] - 1) * 100, 1), ya and round((v[k] / ya - 1) * 100, 1), f"{k[0]}-{k[1]:02d}"])
        order = list(SHOP.values())
        return {"day": date.today().isoformat(), "rows": sorted(rows, key=lambda r: order.index(r[0]))} if rows else old
    except Exception as e:
        print(f"  grocery prices: {str(e)[:80]}")
        return old


def build(data_dir, fscreen):
    p = data_dir / "board.json"
    try:
        old = json.loads(p.read_text())
    except Exception:
        old = {"q": {}, "shop": {}}
    big = [r["s"] for r in sorted(fscreen or [], key=lambda r: -(r.get("cap") or 0)) if r["s"] != "GOOG"][:24]
    Q = quotes.get([*FUT, *RAW, *FARM, *big])
    q = {**old["q"], **{s: [x["price"], round((x["price"] / x["prev"] - 1) * 100, 2)] for s, x in Q.items() if x.get("prev")}}
    flat = [s for s in (*RAW, *FARM) if s in q and not q[s][1]]   # Yahoo's quote for New York softs often says 0.00%: take the change from the daily closes (third value 1 = don't overwrite it with the live quote)
    if flat:
        try:
            import yfinance as yf
            d = yf.download(flat, period="10d", interval="1d", auto_adjust=False, progress=False)["Close"]
            for s in flat:
                c = d[s].dropna()
                if len(c) > 1:
                    q[s] = [round(float(c.iloc[-1]), 4), round((float(c.iloc[-1]) / float(c.iloc[-2]) - 1) * 100, 2), 1]
        except Exception as e:
            print(f"  futures closes: {str(e)[:80]}")
    g = lambda L: [[s, n, *q[s]] for s, n in L if s in q]
    out = {"fut": g(FUT.items()), "raw": g(RAW.items()), "farm": g(FARM.items()), "big": g([(s, s) for s in big]), "shop": _shop(old.get("shop") or {})}
    p.write_text(json.dumps({"q": {s: v for s, v in q.items() if s in {*FUT, *RAW, *FARM, *big}}, "shop": out["shop"]}, separators=(",", ":")))
    return {**out, "shop": out["shop"].get("rows") or []}

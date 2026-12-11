"""Point-in-time balance-sheet history for today's S&P 500 from SEC XBRL companyfacts (research only).

Usage: python research/fetch_balance_history.py prices.pkl out.json
Keeps, for each company, every reported value of the tags below with its period end, start (flows) and FILED date, so a
backtest can use only what was public on a given day.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pickle

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import fundamentals as F  # noqa: E402

KEYS = ["cash", "cur_assets", "cur_liab", "assets", "liab", "ltdebt", "equity", "ocf", "capex", "netinc", "revenue"]


def extract(facts):
    gaap = facts.get("facts", {}).get("us-gaap", {})
    out = {}
    for key in KEYS:
        rows = []
        for tag in F.CONCEPTS[key]:
            for r in gaap.get(tag, {}).get("units", {}).get("USD", []):
                if r.get("val") is None or not r.get("end") or not r.get("filed"):
                    continue
                rows.append([tag, r["end"], r.get("start"), r["filed"], r["val"], r.get("form", "")])
        out[key] = rows
    return out


def main(prices, out):
    syms = sorted(pickle.load(open(prices, "rb"))["prices"])
    syms = [s for s in syms if s != "SPY"]
    tickers = F._sec("https://www.sec.gov/files/company_tickers.json")
    cik = {v["ticker"].upper().replace(".", "-"): int(v["cik_str"]) for v in tickers.values()}
    cik.update(F.CIK_FALLBACK)
    res, miss = {}, []

    def one(s):
        c = cik.get(s)
        if not c:
            return s, None
        try:
            return s, extract(F._sec(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"))
        except Exception as e:
            print(f"  {s}: {e}")
            return s, None

    with ThreadPoolExecutor(6) as ex:
        for n, (s, d) in enumerate(ex.map(one, syms), 1):
            if d:
                res[s] = d
            else:
                miss.append(s)
            if n % 50 == 0:
                print(f"{n}/{len(syms)}", flush=True)
    json.dump(res, open(out, "w"))
    print(f"saved {len(res)} companies; missing {len(miss)}: {miss[:20]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

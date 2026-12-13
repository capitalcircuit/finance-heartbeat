"""Every U.S. government contract action of $25M+ since fiscal 2010, from USAspending.gov (public domain, no key).
Usage: python research/fetch_contracts.py out.json   (one request per second or so; a few minutes)"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://api.usaspending.gov/api/v2/search/spending_by_transaction/"
FIELDS = ["Award ID", "Mod", "Recipient Name", "Action Date", "Transaction Amount", "Awarding Agency", "Action Type"]


def page(a, b, n):
    body = {"filters": {"time_period": [{"start_date": a, "end_date": b}], "award_type_codes": ["A", "B", "C", "D"], "award_amounts": [{"lower_bound": 25_000_000}]},
            "fields": FIELDS, "limit": 100, "page": n, "sort": "Transaction Amount", "order": "desc"}
    for k in range(5):
        try:
            r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "research-bot/1.0"})
            return json.loads(urllib.request.urlopen(r, timeout=120).read())["results"]
        except Exception as e:
            err = e
            time.sleep(3 * (k + 1))
    raise err


def quarter(q):
    out, n = [], 1
    while True:
        r = page(*q, n)
        out += [[x["Action Date"], x["Recipient Name"], x["Transaction Amount"], x["Mod"], x["Award ID"], x["Awarding Agency"]] for x in r if (x["Transaction Amount"] or 0) >= 25e6]
        if len(r) < 100 or (r[-1]["Transaction Amount"] or 0) < 25e6 or n >= 99:
            print(q, len(out), flush=True)
            return out
        n += 1


if __name__ == "__main__":
    Q = [(f"{y}-{a}", f"{y}-{b}") for y in range(2009, 2027) for a, b in (("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))]
    Q = [q for q in Q if "2009-10-01" <= q[0] <= "2026-12-12"]
    with ThreadPoolExecutor(4) as ex:
        rows = [x for r in ex.map(quarter, Q) for x in r]
    json.dump(sorted(rows), open(sys.argv[1], "w"))
    print(len(rows), "actions")

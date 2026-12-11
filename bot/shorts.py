"""Daily short-sale volume from FINRA's Reg SHO files (free, official, one file per trading day).

Short-sale VOLUME = shares sold short that day on FINRA-reported venues. It is not short INTEREST (open short positions,
reported twice a month), which the stock page gets from /api/info. Writes docs/short.json:
{"updated", "dates": [YYYY-MM-DD, ...oldest first], "s": {SYM: [[short, total], ...] aligned with dates}}.
Only days not already in the file are downloaded, so a normal run costs one request or none.
"""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .util import http

URL = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{:%Y%m%d}.txt"
KEEP = 20


def _day(d):
    try:
        txt = http(URL.format(d), timeout=40, retries=2)
    except Exception:
        return None  # holiday, weekend or not published yet
    txt = txt.decode() if isinstance(txt, bytes) else txt
    out = {}
    for line in txt.splitlines()[1:]:
        p = line.split("|")
        if len(p) >= 5:
            try:
                out[p[1]] = (float(p[2]), float(p[4]))
            except ValueError:
                pass
    return out or None


def run(symbols, path):
    path = Path(path)
    old = json.loads(path.read_text()) if path.exists() else {"dates": [], "s": {}}
    have = {d: {s: v[i] for s, v in old["s"].items() if i < len(v) and v[i]} for i, d in enumerate(old["dates"])}
    want = {s: s.replace("-", ".") for s in symbols}  # FINRA writes BRK.B
    today = date.today()
    new = 0
    for back in range(0, 32):
        d = today - timedelta(days=back)
        if d.weekday() >= 5 or d.isoformat() in have:
            continue
        if len(have) >= KEEP and d.isoformat() < min(have):
            break
        rows = _day(d)
        if rows:
            have[d.isoformat()] = {s: [round(rows[f][0]), round(rows[f][1])] for s, f in want.items() if f in rows}
            new += 1
        if sum(1 for k in have if k >= d.isoformat()) >= KEEP:
            break
    dates = sorted(have)[-KEEP:]
    out = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "dates": dates,
           "s": {s: [have[d].get(s) or None for d in dates] for s in symbols if any(have[d].get(s) for d in dates)}}
    path.write_text(json.dumps(out, separators=(",", ":")))
    print(f"  short volume: {len(dates)} days ({new} new), {len(out['s'])} symbols")
    return out

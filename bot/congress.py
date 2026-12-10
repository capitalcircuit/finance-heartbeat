"""Politician stock trades from OFFICIAL U.S. House disclosures (free, public, no login).

Source: Clerk of the House periodic transaction reports (PTRs) - disclosures-clerk.house.gov
The STOCK Act allows up to 45 days to disclose, so trades are always somewhat delayed.
"""
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta

from .util import http

HOUSE_ZIP = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{y}FD.zip"
HOUSE_PDF = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{y}/{doc}.pdf"
TYPE = {"P": "BUY", "S": "SELL", "S (PARTIAL)": "SELL", "E": "EXCHANGE"}
OWNER = {"SP": "Spouse", "JT": "Joint", "DC": "Child", "": "Self"}

# One transaction line in an electronically filed House PTR, e.g.
# "SP Apple Inc. - Common Stock (AAPL) [ST] P 11/15/2026 11/18/2026 $1,001 - $15,000"
ROW = re.compile(
    r"(?:(SP|JT|DC)\s+)?(?P<asset>[^\n$]{2,160}?)\((?P<ticker>[A-Z][A-Z0-9.\-]{0,6})\)\s*"
    r"\[(?P<atype>[A-Z]{2})\]\s*(?P<type>S \(partial\)|P|S|E)\s+"
    r"(?P<date>\d{2}/\d{2}/\d{4})\s*(?P<notif>\d{2}/\d{2}/\d{4})\s*"
    r"(?P<amt>Over \$[\d,]+|\$[\d,]+\s*-\s*\$[\d,]+|\$[\d,]+)", re.S)


def _amount_low(a):
    nums = [int(n.replace(",", "")) for n in re.findall(r"\$([\d,]+)", a or "")]
    return nums[0] if nums else 0


def filings(days):
    now = datetime.now()
    cutoff = now - timedelta(days=days)
    out = []
    for year in sorted({now.year, cutoff.year}):
        z = zipfile.ZipFile(io.BytesIO(http(HOUSE_ZIP.format(y=year), timeout=60)))
        root = ET.fromstring(z.read(f"{year}FD.xml"))
        for m in root.findall("Member"):
            if m.findtext("FilingType") != "P":
                continue
            filed = datetime.strptime(m.findtext("FilingDate"), "%m/%d/%Y")
            if filed < cutoff:
                continue
            out.append({"id": "H" + m.findtext("DocID"), "doc": m.findtext("DocID"), "year": year,
                        "name": " ".join(filter(None, [m.findtext("First"), m.findtext("Last")])),
                        "district": m.findtext("StateDst") or "", "filed": filed.date().isoformat()})
    out.sort(key=lambda f: f["filed"], reverse=True)
    return out


def trades(f):
    from pypdf import PdfReader  # installed by the GitHub Actions workflow
    url = HOUSE_PDF.format(y=f["year"], doc=f["doc"])
    pdf = PdfReader(io.BytesIO(http(url, timeout=60)))
    text = "\n".join((p.extract_text() or "") for p in pdf.pages).replace("\x00", "")
    out = []
    for m in ROW.finditer(text):
        out.append({
            "chamber": "House", "politician": f["name"], "district": f["district"],
            "owner": OWNER.get(m.group(1) or "", m.group(1)), "ticker": m.group("ticker"),
            "asset": re.sub(r"\s+", " ", m.group("asset")).strip(" -")[:70],
            "type": TYPE.get(m.group("type").upper(), m.group("type")),
            "date": datetime.strptime(m.group("date"), "%m/%d/%Y").date().isoformat(),
            "filed": f["filed"], "amount": re.sub(r"\s+", " ", m.group("amt")),
            "amount_low": _amount_low(m.group("amt")), "url": url,
        })
    return out


def fetch(state, days=30, max_new=40):
    """New politician trades since last run; keeps a 120-day rolling log in state."""
    seen = set(state.get("seen_congress", []))
    new, parsed, scanned = [], 0, 0
    try:
        for f in [f for f in filings(days) if f["id"] not in seen][:max_new]:
            scanned += 1
            try:
                t = trades(f)
                new += t
                parsed += bool(t)
                seen.add(f["id"])
            except Exception as e:
                print(f"  house PTR {f['doc']} skipped: {e}")
    except Exception as e:
        print(f"  house index failed: {e}")
    print(f"  congress: {scanned} new filings, {parsed} with readable trades, {len(new)} trades")

    state["seen_congress"] = list(seen)[-5000:]
    cutoff = (datetime.now() - timedelta(days=120)).date().isoformat()
    state["congress_log"] = [t for t in state.get("congress_log", []) if t["filed"] >= cutoff] + new
    new.sort(key=lambda t: (-t["amount_low"], t["date"]))
    return new, state["congress_log"]

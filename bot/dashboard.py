import json
from datetime import date
from pathlib import Path
from urllib.parse import quote

from . import icons

TEMPLATE = Path(__file__).with_name("dashboard_template.html")


def render(path, payload):
    data = json.dumps(payload, default=str, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text().replace("/*__DATA__*/null", data, 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(html)
    try:
        write_sitemap(Path(path).parent, payload)
    except Exception as e:
        print(f"sitemap skipped: {e}")
    try:
        icons.ensure(Path(path).parent)  # app icons for the installable version
    except Exception as e:  # never let icons break the dashboard
        print(f"icons skipped: {e}")


SITE = "https://capitalcircuit.org"


def write_sitemap(docs, payload):
    """sitemap.xml: the home page plus a /stock/ page for every S&P 500 stock and tracked fund."""
    syms = [s for s, _ in payload.get("names") or []]
    syms += [f.get("symbol") for f in (payload.get("funds") or {}).get("all", [])]
    seen, urls = set(), [f"{SITE}/"]
    for s in syms:
        if s and s not in seen:
            seen.add(s)
            urls.append(f"{SITE}/stock/{quote(s, safe='')}")
    today = date.today().isoformat()
    body = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>{'hourly' if i == 0 else 'daily'}</changefreq></url>"
                   for i, u in enumerate(urls))
    (Path(docs) / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + body + "</urlset>\n")

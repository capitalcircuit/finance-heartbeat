import json
import re
from pathlib import Path

from . import icons, seo

TEMPLATE = Path(__file__).with_name("dashboard_template.html")


def render(path, payload):
    data = json.dumps(payload, default=str, separators=(",", ":")).replace("</", "<\\/")
    # simple crawlers take href="${...}" inside the page's code for a broken link: the escaped spelling means the same to JavaScript
    html = re.sub(r'\b(hre|sr)(f|c)="([^"<>]*\$\{)', lambda m: f'{m[1]}\\u00{ord(m[2]):02x}="{m[3]}', TEMPLATE.read_text())
    try:
        html = html.replace("<!--HOME-->", seo.home(payload), 1)
    except Exception as e:
        print(f"home text skipped: {e}")
    html = html.replace("/*__DATA__*/null", data, 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(html)
    try:
        seo.build(Path(path).parent, payload)  # /crypto, /congress-trades/..., sitemap.xml
    except Exception as e:
        print(f"seo pages skipped: {e}")
    try:
        icons.ensure(Path(path).parent)  # app icons for the installable version
    except Exception as e:  # never let icons break the dashboard
        print(f"icons skipped: {e}")

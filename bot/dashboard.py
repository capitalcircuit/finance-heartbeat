import json
from pathlib import Path

from . import icons

TEMPLATE = Path(__file__).with_name("dashboard_template.html")


def render(path, payload):
    data = json.dumps(payload, default=str, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text().replace("/*__DATA__*/null", data, 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(html)
    try:
        icons.ensure(Path(path).parent)  # app icons for the installable version
    except Exception as e:  # never let icons break the dashboard
        print(f"icons skipped: {e}")

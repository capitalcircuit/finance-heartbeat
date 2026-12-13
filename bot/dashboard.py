import hashlib
import json
import re
from pathlib import Path

from . import icons, seo

TEMPLATE = Path(__file__).with_name("dashboard_template.html")


def split(html, data):
    """One address, one page: the HTML carries only the header, this page's own readable text and the footer. The app's other sections, code,
    styles and data are separate files that browsers keep, so a page doesn't repeat what belongs to the others. ?v= changes with the content."""
    cut = lambda a, b: (html.index(a), html.index(b) + len(b))
    i, j = cut("<style>", "</style>")
    css, html = html[i + 7:j - 8].strip(), html[:i] + "@CSS@" + html[j:]
    shells = {}
    for k in ("VIEWS", "PAGE"):
        i, j = cut(f"<!--{k}-->", f"<!--/{k}-->")
        shells[k], html = html[i + len(k) + 7:j - len(k) - 8].strip(), html[:i] + f'<div id="app-{k.lower()}"></div>' + html[j:]
    i = html.index("<script>\nconst D = ")
    j = html.index("</script>", i)
    js = html[i + 8:j].replace("const D = /*__DATA__*/null;", "", 1)
    js = "".join(f'document.getElementById("app-{k.lower()}").outerHTML = {json.dumps(v, ensure_ascii=False)};\n' for k, v in shells.items()) + js
    files = {"app.css": css, "app.js": js, "data.js": f"const D = {data};"}
    v = {k: hashlib.sha1(t.encode()).hexdigest()[:10] for k, t in files.items()}
    src = lambda f: f'<script src="/{f}?v={v[f]}" onerror="document.documentElement.classList.remove(\'js\')"></script>'
    html = html[:i] + src("data.js") + src("app.js") + html[j + 9:]
    return html.replace("@CSS@", f'<link rel="stylesheet" href="/app.css?v={v["app.css"]}">\n' + "".join(f'<link rel="preload" as="script" href="/{f}?v={v[f]}">' for f in ("data.js", "app.js")), 1), files


def render(path, payload):
    data = json.dumps(payload, default=str, separators=(",", ":")).replace("</", "<\\/")
    # simple crawlers take href="${...}" inside the page's code for a broken link: the escaped spelling means the same to JavaScript
    html = re.sub(r'\b(hre|sr)(f|c)="([^"<>]*\$\{)', lambda m: f'{m[1]}\\u00{ord(m[2]):02x}="{m[3]}', TEMPLATE.read_text())
    try:
        html = html.replace("<!--HOME-->", seo.home(payload), 1)
    except Exception as e:
        print(f"home text skipped: {e}")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    html, files = split(html, data)
    for name, text in files.items():
        (Path(path).parent / name).write_text(text)
    Path(path).write_text(html)
    try:
        seo.build(Path(path).parent, payload)  # /crypto, /congress-trades/..., sitemap.xml
    except Exception as e:
        print(f"seo pages skipped: {e}")
    try:
        icons.ensure(Path(path).parent)  # app icons for the installable version
    except Exception as e:  # never let icons break the dashboard
        print(f"icons skipped: {e}")

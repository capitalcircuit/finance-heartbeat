// The bot's output (dashboard, brief, data files) lives on the repo's `live` branch, not in docs/, so publishing new data
// doesn't use a Cloudflare Pages build (the free plan allows 500 builds a month; the bot publishes ~150 times a day).
// The branch's latest commit is read from GitHub's public git endpoint (no token, ~15 s cache per Cloudflare location);
// files are fetched by commit hash, which never changes, so they can be cached for a day.
// If anything fails, the copy in docs/ is served instead.
const REPO = "capitalcircuit/finance-heartbeat";
const TYPES = { html: "text/html; charset=utf-8", json: "application/json; charset=utf-8", xml: "application/xml; charset=utf-8", js: "text/javascript; charset=utf-8", css: "text/css; charset=utf-8" };
let memo = { sha: null, at: 0 };

export async function liveSha() {
  if (memo.sha && Date.now() - memo.at < 10e3) return memo.sha;
  const cache = caches.default, key = new Request("https://capitalcircuit.org/__livesha"), last = new Request("https://capitalcircuit.org/__livesha_last");
  const hit = await cache.match(key);
  if (hit) { const sha = await hit.text(); memo = { sha, at: Date.now() }; return sha; }
  let sha = null;
  for (let i = 0; !sha && i < 2; i++) {
    try {
      const r = await fetch(`https://github.com/${REPO}.git/info/refs?service=git-upload-pack`, { headers: { "User-Agent": "git/2.43.0" } });
      if (r.ok) sha = ((await r.text()).match(/([0-9a-f]{40}) refs\/heads\/live\b/) || [])[1] || null;
      else console.log("live branch lookup:", r.status);
    } catch (e) { console.log("live branch lookup:", String(e)); }
  }
  // GitHub sometimes refuses this question for some seconds. The version we had a moment ago is right or 10 minutes old; without it every page would fall back to the old copy in docs/.
  const keep = (k, v, age) => cache.put(k, new Response(v, { headers: { "cache-control": `public, max-age=${age}` } }));
  if (sha) { await Promise.all([keep(key, sha, 15), keep(last, sha, 86400)]); }
  else {
    const old = await cache.match(last);
    sha = (old && await old.text()) || memo.sha;
    if (!sha) throw new Error("no live branch");
    await keep(key, sha, 10);
  }
  memo = { sha, at: Date.now() };
  return sha;
}

// Returns a Response for a file on the live branch (path without leading slash), or null if it isn't there.
export async function liveFile(path, maxAge = 0) {
  const sha = await liveSha();
  const file = path.split("/").map(encodeURIComponent).join("/"), url = `https://raw.githubusercontent.com/${REPO}/${sha}/${file}`;
  const get = (u, o) => fetch(u, o).catch(() => ({ ok: false }));
  let r = await get(url, { cf: { cacheTtl: 86400, cacheEverything: true } });
  // Right after a publish GitHub can answer 404 or an error for a file that is there, and that answer may be cached: ask jsDelivr's copy of the same commit, then GitHub again under another address.
  if (!r.ok) r = await get(`https://cdn.jsdelivr.net/gh/${REPO}@${sha}/${file}`);
  if (!r.ok) { await new Promise((ok) => setTimeout(ok, 300)); r = await get(`${url}?again=${Math.floor(Date.now() / 1000)}`); }
  if (!r.ok) return null;
  const ext = path.split(".").pop();
  return new Response(r.body, { headers: {
    "content-type": TYPES[ext] || "application/octet-stream",
    "cache-control": maxAge ? `public, max-age=${maxAge}` : "no-cache",
    "x-live-commit": sha.slice(0, 12),
  } });
}

// Paths the bot publishes, and how long browsers may keep them
export function livePath(pathname) {
  if (/^\/(app\.js|app\.css|data\.js)$/.test(pathname)) return [pathname.slice(1), 86400];   // always asked for with ?v=<content>
  if (pathname === "/" || pathname === "/index.html") return ["index.html", 0];
  const m = pathname.match(/^\/(version\.json|ai\.json|short\.json|congress\.json|gov\.json|insiders\.json|filings\.json|options\.json|flow\.json|together\.json|alerts\.json|people\.json|check\.json|world\.json|coins\.json|scan\.json|sitemap\.xml|(?:fin|inst|seo|scan|smart)\/[A-Za-z0-9._\-^=]+\.json)$/);
  if (!m) return null;
  return [m[1], /^(fin|inst|seo)\//.test(m[1]) || m[1] === "sitemap.xml" ? 300 : 0];
}

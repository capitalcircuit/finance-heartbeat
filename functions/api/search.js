// Cloudflare Pages Function: GET /api/search?q=palantir
// Finds any stock, ETF, fund, index or coin by ticker or company name (Yahoo search, fetched server-side),
// trimmed to a compact list and cached at Cloudflare's edge for a day.
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";
const TYPES = { EQUITY: "Stock", ETF: "ETF", MUTUALFUND: "Fund", INDEX: "Index", CRYPTOCURRENCY: "Crypto" };

const json = (obj, status = 200, ttl = 86400) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` },
  });

export async function onRequestGet({ request, waitUntil }) {
  const q = (new URL(request.url).searchParams.get("q") || "").trim().slice(0, 40);
  if (!q) return json({ results: [] }, 200, 60);

  const cache = caches.default;
  const key = new Request(`https://capitalcircuit.org/__search/${encodeURIComponent(q.toLowerCase())}`);
  const hit = await cache.match(key);
  if (hit) return hit;

  let data = null;
  for (const host of ["query2", "query1"]) {
    try {
      const r = await fetch(
        `https://${host}.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(q)}&quotesCount=12&newsCount=0&listsCount=0&enableFuzzyQuery=true`,
        { headers: { "User-Agent": UA, Accept: "application/json" } },
      );
      if (r.ok) { data = await r.json(); break; }
    } catch (e) {}
  }
  if (!data) return json({ results: [], error: "search unavailable" }, 502, 30);

  const results = (data.quotes || [])
    .filter((x) => x.symbol && TYPES[x.quoteType] && (x.quoteType !== "CRYPTOCURRENCY" || (/^[A-Z0-9]{2,8}-USD$/.test(x.symbol) && !/\d{4,}/.test(x.symbol))))
    .map((x) => ({
      s: x.symbol, n: x.longname || x.shortname || x.symbol, t: TYPES[x.quoteType], x: x.exchDisp || "",
      us: !/\.[A-Z]{1,3}$/.test(x.symbol) || x.quoteType === "CRYPTOCURRENCY", // no foreign suffix like .TO or .DE
    }))
    .sort((a, b) => b.us - a.us)
    .slice(0, 8);
  const res = json({ results });
  waitUntil(cache.put(key, res.clone()));
  return res;
}

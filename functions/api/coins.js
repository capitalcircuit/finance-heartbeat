// GET /api/coins -> live top-100 crypto market board (CoinGecko public API), edge-cached 30 s so every visitor
// shares one upstream call per half minute. Compact rows: s, n, id, img, p, h1, d1, d7, mc, v, hi, lo, ath, r.
const json = (obj, status = 200, ttl = 30) => new Response(JSON.stringify(obj), {
  status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` } });
const n = (v, d = 6) => (v == null || Number.isNaN(+v) ? null : +(+v).toPrecision(d + 2));

export async function onRequestGet({ waitUntil }) {
  const cache = caches.default;
  const key = new Request("https://capitalcircuit.org/__coins1/top100");
  const hit = await cache.match(key);
  if (hit) return hit;
  let rows;
  try {
    const r = await fetch("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100&page=1&price_change_percentage=1h,24h,7d",
      { headers: { Accept: "application/json", "User-Agent": "CapitalCircuit/1.0" } });
    if (!r.ok) return json({ error: "unavailable" }, 503, 10);
    rows = await r.json();
  } catch (e) {
    return json({ error: "unavailable" }, 503, 10);
  }
  const out = {
    time: Math.floor(Date.now() / 1000),
    c: rows.map((c) => ({
      s: String(c.symbol || "").toUpperCase(), n: c.name, id: c.id, img: c.image, r: c.market_cap_rank,
      p: n(c.current_price), h1: n(c.price_change_percentage_1h_in_currency, 3), d1: n(c.price_change_percentage_24h_in_currency, 3),
      d7: n(c.price_change_percentage_7d_in_currency, 3), mc: c.market_cap, v: c.total_volume,
      hi: n(c.high_24h), lo: n(c.low_24h), ath: n(c.ath_change_percentage, 3),
    })),
  };
  const res = json(out);
  waitUntil(cache.put(key, res.clone()));
  return res;
}

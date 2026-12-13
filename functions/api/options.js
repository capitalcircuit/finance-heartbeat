// Cloudflare Pages Function: GET /api/options?s=AAPL[&d=1797379200]
// Without d: the list of expiries, the nearest one's chain, and totals over the first 6 expiries (put/call ratios, expected move, contracts trading more
// than their open interest). With d: that expiry's chain. Yahoo data, about 15 minutes delayed, fetched server-side and edge-cached 5 minutes.
import { session } from "./info.js";
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";
const json = (obj, status = 200, ttl = 300) => new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` } });
const r = (v, k = 4) => v == null ? null : +(+v).toFixed(k);

async function chain(sym, cache, d) {
  for (const fresh of [false, true]) {
    const s = await session(cache, fresh).catch(() => null);
    if (!s) { if (fresh) return null; continue; }
    const x = await fetch(`https://query2.finance.yahoo.com/v7/finance/options/${encodeURIComponent(sym)}?crumb=${encodeURIComponent(s.crumb)}${d ? "&date=" + d : ""}`,
      { headers: { "User-Agent": UA, Cookie: s.cookie, Accept: "application/json" } });
    if (x.status === 401 || x.status === 403) continue;
    if (!x.ok) return null;
    return (await x.json())?.optionChain?.result?.[0] || null;
  }
  return null;
}
// [strike, last, bid, ask, volume, open interest, implied volatility %, last trade time]
const row = (o) => [o.strike, r(o.lastPrice), r(o.bid), r(o.ask), o.volume ?? 0, o.openInterest ?? 0, o.impliedVolatility > 0.001 ? r(o.impliedVolatility * 100, 1) : null, o.lastTradeDate ?? null];
const pack = (o) => ({ d: o.expirationDate, c: (o.calls || []).map(row), p: (o.puts || []).map(row) });
const mid = (x) => x ? (x[2] > 0 && x[3] > 0 ? (x[2] + x[3]) / 2 : x[1]) : null;

function stats(e, px) {
  const sum = (L, i) => L.reduce((s, x) => s + (x[i] || 0), 0), K = e.c.map((x) => x[0]).filter((k) => e.p.some((y) => y[0] === k));
  const k = K.length && px ? K.reduce((a, b) => Math.abs(b - px) < Math.abs(a - px) ? b : a) : null, C = e.c.find((x) => x[0] === k), P = e.p.find((x) => x[0] === k);
  const st = mid(C) != null && mid(P) != null ? mid(C) + mid(P) : null, iv = [C?.[6], P?.[6]].filter((v) => v != null);
  return { d: e.d, cv: sum(e.c, 4), pv: sum(e.p, 4), co: sum(e.c, 5), po: sum(e.p, 5), k, mv: st && px ? r(st / px * 100, 2) : null, iv: iv.length ? r(iv.reduce((a, b) => a + b) / iv.length, 1) : null };
}

export async function onRequestGet({ request, waitUntil }) {
  const q = new URL(request.url).searchParams, sym = (q.get("s") || "").toUpperCase().replace(/[^A-Z0-9.\-^]/g, "").slice(0, 12), d = /^\d{9,11}$/.test(q.get("d") || "") ? +q.get("d") : null;
  if (!sym) return json({ error: "bad request" }, 400, 60);
  const cache = caches.default, key = new Request(`https://capitalcircuit.org/__options1/${sym}/${d || ""}`), hit = await cache.match(key);
  if (hit) return hit;
  const a = await chain(sym, cache, d);
  if (!a) return json({ error: "unavailable" }, 503, 20);
  const px = a.quote?.regularMarketPrice ?? null, E = a.expirationDates || [];
  if (!E.length || !a.options?.length) { const res = json({ s: sym, none: 1 }, 200, 3600); waitUntil(cache.put(key, res.clone())); return res; }
  const out = { s: sym, px, t: a.quote?.regularMarketTime ?? null, at: Math.floor(Date.now() / 1000), e: pack(a.options[0]) };
  if (!d) {
    const more = (await Promise.all(E.slice(1, 6).map((x) => chain(sym, cache, x).catch(() => null)))).filter((x) => x?.options?.length).map((x) => pack(x.options[0])), all = [out.e, ...more];
    out.x = E; out.n = all.length; out.st = all.map((e) => stats(e, px));
    // contracts trading above their open interest, leaving out deep in-the-money ones (mostly exercise and arbitrage trades)
    out.u = all.flatMap((e) => [["C", e.c], ["P", e.p]].flatMap(([t, L]) => L.filter((x) => x[4] >= 500 && x[4] > 1.5 * x[5] && !(px && (t === "C" ? px - x[0] : x[0] - px) > 0.05 * px)).map((x) => [t, e.d, x[0], x[1], x[4], x[5], x[6], Math.round((x[1] || 0) * x[4] * 100)]))).sort((x, y) => y[7] - x[7]).slice(0, 12);
  }
  const res = json(out); waitUntil(cache.put(key, res.clone())); return res;
}

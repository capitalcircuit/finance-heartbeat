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

// For the one-line note on stock pages (?n=1): implied volatility of the monthly expiry nearest 30 days, worked out from bid/ask midpoints (Black 1976, forward price
// from put-call parity): at the money, and for the put and the call with a 25% delta. Null when quotes are missing or wide or the expiry is thin.
const N = (x) => { const t = 1 / (1 + 0.2316419 * Math.abs(x)), d = 0.3989422804 * Math.exp(-x * x / 2), p = d * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return x > 0 ? 1 - p : p; };
const b76 = (F, K, T, v, call) => { const s = v * Math.sqrt(T), a = Math.log(F / K) / s + s / 2, D = Math.exp(-0.04 * T); return call ? D * (F * N(a) - K * N(a - s)) : D * (K * N(s - a) - F * N(-a)); };
export function note(e, px, at) {
  const T = (e.d + 72000 - at) / 31557600, ok = (x) => x && x[2] > 0 && x[3] >= x[2] && (x[3] - x[2] <= 0.3 * (x[2] + x[3]) / 2 || x[3] - x[2] <= 0.1), m = (x) => (x[2] + x[3]) / 2;
  const oi = [...e.c, ...e.p].reduce((s, x) => s + (x[5] || 0), 0); if (!(px > 0) || T < 0.02 || oi < 1000) return null;
  const P = Object.fromEntries(e.p.map((x) => [x[0], x])), both = e.c.filter((c) => ok(c) && ok(P[c[0]])).sort((a, b) => Math.abs(a[0] - px) - Math.abs(b[0] - px)); if (!both.length || Math.abs(both[0][0] / px - 1) > 0.05) return null;
  const K0 = both[0][0], F = K0 + (m(both[0]) - m(P[K0])) * Math.exp(0.04 * T); if (Math.abs(F / px - 1) > 0.05) return null;
  const iv = (x, call) => { let lo = 0.01, hi = 5; const v = m(x); if (v <= b76(F, x[0], T, lo, call) || v >= b76(F, x[0], T, hi, call)) return null; for (let i = 0; i < 50; i++) { const h = (lo + hi) / 2; if (b76(F, x[0], T, h, call) < v) lo = h; else hi = h; } return (lo + hi) / 2; };
  const a = [iv(both[0], true), iv(P[K0], false)]; if (a.some((v) => v == null)) return null; const atm = (a[0] + a[1]) / 2;
  const wing = (L, call) => { const X = L.filter((x) => ok(x) && (call ? x[0] > F : x[0] < F)).map((x) => { const v = iv(x, call); if (!v) return null; const s = v * Math.sqrt(T), d = N(Math.log(F / x[0]) / s + s / 2); return [call ? d : 1 - d, v]; }).filter(Boolean).sort((p, q) => p[0] - q[0]);
    const i = X.findIndex((p) => p[0] >= 0.25); if (i < 1 || X[i][0] - X[i - 1][0] > 0.2) return null; const [p, q] = [X[i - 1], X[i]]; return p[1] + (q[1] - p[1]) * (0.25 - p[0]) / (q[0] - p[0]); };
  const pc = (v) => v == null ? null : r(v * 100, 1);
  return { d: e.d, iv: pc(atm), piv: pc(wing(e.p, false)), civ: pc(wing(e.c, true)), oi };
}

export async function onRequestGet({ request, waitUntil }) {
  const q = new URL(request.url).searchParams, sym = (q.get("s") || "").toUpperCase().replace(/[^A-Z0-9.\-^]/g, "").slice(0, 12), d = /^\d{9,11}$/.test(q.get("d") || "") ? +q.get("d") : null;
  if (!sym) return json({ error: "bad request" }, 400, 60);
  const one = q.get("n") === "1" && !d;
  const cache = caches.default, key = new Request(`https://capitalcircuit.org/__options1/${sym}/${one ? "note" : d || ""}`), hit = await cache.match(key);
  if (hit) return hit;
  const a = await chain(sym, cache, d);
  if (!a) return json({ error: "unavailable" }, 503, 20);
  const px = a.quote?.regularMarketPrice ?? null, E = a.expirationDates || [];
  if (!E.length || !a.options?.length) { const res = json({ s: sym, none: 1 }, 200, 3600); waitUntil(cache.put(key, res.clone())); return res; }
  if (one) {
    const at = a.quote?.regularMarketTime || Math.floor(Date.now() / 1000), off = (x) => Math.abs(x - at - 30 * 86400), near = E.filter((x) => x - at > 14 * 86400 && x - at < 75 * 86400).sort((x, y) => off(x) - off(y));
    const monthly = (x) => { const t = new Date(x * 1000); return t.getUTCDate() >= 15 && t.getUTCDate() <= 21 && t.getUTCDay() === 5; }, best = near.find(monthly) ?? near[0];   // monthly expiries trade much more than weekly ones
    const c = !best ? null : best === a.options[0].expirationDate ? a : await chain(sym, cache, best).catch(() => null);
    const n = c?.options?.length ? note(pack(c.options[0]), px, at) : null, res = json({ s: sym, n }, 200, n ? 1800 : 600); waitUntil(cache.put(key, res.clone())); return res;
  }
  const out = { s: sym, px, t: a.quote?.regularMarketTime ?? null, at: Math.floor(Date.now() / 1000), e: pack(a.options[0]) };
  if (!d) {
    const more = (await Promise.all(E.slice(1, 6).map((x) => chain(sym, cache, x).catch(() => null)))).filter((x) => x?.options?.length).map((x) => pack(x.options[0])), all = [out.e, ...more];
    out.x = E; out.n = all.length; out.st = all.map((e) => stats(e, px));
    // contracts trading above their open interest, leaving out deep in-the-money ones (mostly exercise and arbitrage trades)
    out.u = all.flatMap((e) => [["C", e.c], ["P", e.p]].flatMap(([t, L]) => L.filter((x) => x[4] >= 500 && x[4] > 1.5 * x[5] && !(px && (t === "C" ? px - x[0] : x[0] - px) > 0.05 * px)).map((x) => [t, e.d, x[0], x[1], x[4], x[5], x[6], Math.round((x[1] || 0) * x[4] * 100)]))).sort((x, y) => y[7] - x[7]).slice(0, 12);
  }
  const res = json(out); waitUntil(cache.put(key, res.clone())); return res;
}

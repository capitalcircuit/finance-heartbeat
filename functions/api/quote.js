// Cloudflare Pages Function: GET /api/quote?s=AAPL,MSFT,^GSPC,BTC-USD
// Live quotes for up to 60 symbols in one call: regular price and change, market state, and pre-market /
// after-hours prices. Stocks/ETFs/indices from Yahoo's quote API (needs the cookie+crumb session kept by info.js);
// major coins from CoinGecko so the 24h change matches the Crypto tab. Edge-cached 15 s (5 s for &f=1, one symbol).
import { session } from "./info.js";

const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";
const COINS = { BTC: "bitcoin", ETH: "ethereum", SOL: "solana", XRP: "ripple", BNB: "binancecoin", DOGE: "dogecoin", ADA: "cardano",
  TRX: "tron", AVAX: "avalanche-2", LINK: "chainlink", DOT: "polkadot", LTC: "litecoin", BCH: "bitcoin-cash", XLM: "stellar", SHIB: "shiba-inu" };
const json = (obj, status = 200, ttl = 15) => new Response(JSON.stringify(obj), {
  status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` } });
const n = (v) => (v == null || Number.isNaN(+v) ? null : Math.abs(+v) < 1 ? +(+v).toPrecision(6) : Math.round(+v * 10000) / 10000);   // small coins need more than 4 decimals

async function yahoo(syms, cache) {
  for (const fresh of [false, true]) {
    const s = await session(cache, fresh).catch(() => null);
    if (!s) { if (fresh) return null; continue; }
    const r = await fetch(`https://query2.finance.yahoo.com/v7/finance/quote?symbols=${encodeURIComponent(syms.join(","))}&crumb=${encodeURIComponent(s.crumb)}`,
      { headers: { "User-Agent": UA, Cookie: s.cookie, Accept: "application/json" } });
    if (r.status === 401 || r.status === 403) continue;
    if (!r.ok) return null;
    return (await r.json())?.quoteResponse?.result || [];
  }
  return null;
}

async function gecko(ids) {
  try {
    const r = await fetch(`https://api.coingecko.com/api/v3/simple/price?ids=${ids.join(",")}&vs_currencies=usd&include_24hr_change=true&include_last_updated_at=true`,
      { headers: { Accept: "application/json", "User-Agent": "CapitalCircuit/1.0" } });
    return r.ok ? await r.json() : null;
  } catch (e) { return null; }
}

export async function onRequestGet({ request, waitUntil }) {
  const url = new URL(request.url);
  const syms = [...new Set((url.searchParams.get("s") || "").toUpperCase().split(",")
    .map((s) => s.replace(/[^A-Z0-9.\-^=]/g, "").slice(0, 20)).filter(Boolean))].slice(0, 60);
  if (!syms.length) return json({ error: "bad request" }, 400, 60);
  const ttl = url.searchParams.get("f") === "1" && syms.length === 1 ? 5 : 15;   // f=1: the one stock a visitor has open, refreshed every 5 s

  const cache = caches.default;
  const key = new Request(`https://capitalcircuit.org/__quote4/${[...syms].sort().join(",")}${ttl === 5 ? "~f" : ""}`);
  const hit = await cache.match(key);
  if (hit) return hit;

  const coinSyms = syms.filter((s) => s.endsWith("-USD") && COINS[s.slice(0, -4)]);
  const [rows, cg] = await Promise.all([yahoo(syms, cache), coinSyms.length ? gecko(coinSyms.map((s) => COINS[s.slice(0, -4)])) : null]);
  if (!rows && !cg) return json({ error: "unavailable" }, 503, 10);

  const q = {};
  for (const x of rows || []) {
    // Yahoo clears an index's change overnight (change 0, open 0, previous close = price): that is not a flat day, so send none and the page keeps the bot's figure
    if (x.quoteType === "INDEX" && x.regularMarketChange === 0 && !x.regularMarketOpen) x.regularMarketChange = x.regularMarketChangePercent = x.regularMarketPreviousClose = null;
    const side = (p, c, pc, t) => (p != null ? { price: n(p), chg: n(c), pct: n(pc), time: t ?? null } : null);
    q[x.symbol] = {
      price: n(x.regularMarketPrice), chg: n(x.regularMarketChange), pct: n(x.regularMarketChangePercent), prev: n(x.regularMarketPreviousClose),
      time: x.regularMarketTime ?? null, state: x.marketState || null, type: x.quoteType || null, tz: x.exchangeTimezoneName || null, dly: x.exchangeDataDelayedBy ?? null, src: x.quoteSourceName || null,
      open: n(x.regularMarketOpen), high: n(x.regularMarketDayHigh), low: n(x.regularMarketDayLow), vol: x.regularMarketVolume ?? null, name: x.shortName || x.longName || null,
      pre: side(x.preMarketPrice, x.preMarketChange, x.preMarketChangePercent, x.preMarketTime),
      post: side(x.postMarketPrice, x.postMarketChange, x.postMarketChangePercent, x.postMarketTime),
    };
  }
  for (const s of coinSyms) {  // crypto trades 24/7: CoinGecko's rolling 24h change, like the rest of the site
    const c = cg?.[COINS[s.slice(0, -4)]];
    if (c?.usd != null) q[s] = { ...(q[s] || {}), price: n(c.usd), pct: n(c.usd_24h_change), chg: null, prev: null,
      time: c.last_updated_at ?? null, state: "24H", type: "CRYPTOCURRENCY", pre: null, post: null };
  }
  const res = json({ time: Math.floor(Date.now() / 1000), q }, 200, ttl);
  waitUntil(cache.put(key, res.clone()));
  return res;
}

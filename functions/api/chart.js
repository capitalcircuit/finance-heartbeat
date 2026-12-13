// Cloudflare Pages Function: GET /api/chart?s=AAPL&r=1y
// Fetches price history server-side (browsers can't call the source directly), trims it to a compact
// format and caches it at Cloudflare's edge so repeat views are instant and cheap.
const RANGES = {
  "1d": { range: "1d", interval: "5m", ttl: 30, ext: true },
  "5d": { range: "5d", interval: "5m", ttl: 30, ext: true },   // 5-minute candles incl. pre-market & after hours, refreshed every minute
  "3mo": { range: "3mo", interval: "1d", ttl: 300 },
  "1y": { range: "1y", interval: "1d", ttl: 300 },
  "2y": { range: "2y", interval: "1d", ttl: 300 },
  "5y": { range: "5y", interval: "1wk", ttl: 3600 },
  "all": { range: "all", interval: "1d", ttl: 21600 },   // every daily close since listing, for the rule tester
};
// candle sizes the chart may ask for on each range (?i=), Yahoo's names. Intraday under 1h only exists for the last 60 days.
const ALLOWED = {
  "1d": ["1m", "2m", "5m", "15m", "30m", "60m"], "5d": ["5m", "15m", "30m", "60m"], "3mo": ["60m", "1d"],
  "1y": ["1d", "1wk"], "2y": ["1d", "1wk"], "5y": ["1wk", "1mo"], "all": ["1d"],
};
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";

const json = (obj, status = 200, ttl = 60) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` },
  });

export async function onRequestGet({ request, waitUntil }) {
  const url = new URL(request.url);
  const sym = (url.searchParams.get("s") || "").toUpperCase().replace(/[^A-Z0-9.\-^=]/g, "").slice(0, 20);
  const r = url.searchParams.get("r") || "1y", base = RANGES[r];
  if (!sym || !base) return json({ error: "bad request" }, 400);
  const iv = url.searchParams.get("i");
  if (iv && !ALLOWED[r].includes(iv)) return json({ error: "bad interval" }, 400);
  const cfg = iv ? { ...base, interval: iv, ext: base.ext && iv.endsWith("m"), ttl: iv.endsWith("m") ? 30 : base.ttl } : base;

  const cache = caches.default;
  const key = new Request(`https://capitalcircuit.org/__chart6/${sym}/${cfg.range}/${cfg.interval}`);  // bump the version to drop old cached data (3: 5D = 5-min candles)
  const hit = await cache.match(key);
  if (hit) return hit;

  let data = null;
  for (const host of ["query1", "query2"]) {
    const r = await fetch(
      `https://${host}.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?${cfg.range === "all" ? `period1=0&period2=${Math.floor(Date.now() / 1000)}` : `range=${cfg.range}`}&interval=${cfg.interval}&includePrePost=${cfg.ext ? "true" : "false"}`,
      { headers: { "User-Agent": UA, Accept: "application/json" } },
    );
    if (r.ok) { data = await r.json(); break; }
  }
  const res0 = data?.chart?.result?.[0];
  if (!res0 || !res0.timestamp) return json({ error: "not found", symbol: sym }, 404, 300);

  const q = res0.indicators?.quote?.[0] || {};
  const m = res0.meta || {}, adj = cfg.range === "all" ? res0.indicators?.adjclose?.[0]?.adjclose : null;
  const r2 = (v) => (v == null ? null : Math.abs(v) < 1 ? +v.toPrecision(6) : Math.round(v * 10000) / 10000);
  const out = { s: sym, i: cfg.interval, t: [], o: [], h: [], l: [], c: [], v: [] };
  if (cfg.range === "all") {   // only dates and closes adjusted for splits and dividends
    const lite = { s: sym, i: "1d", t: [], c: [], a: [], name: m.longName || m.shortName || sym };
    res0.timestamp.forEach((t, k) => { if (q.close?.[k] > 0) { lite.t.push(t); lite.c.push(r2(q.close[k])); lite.a.push(r2(adj?.[k] > 0 ? adj[k] : q.close[k])); } });
    const res = json(lite, 200, cfg.ttl); waitUntil(cache.put(key, res.clone())); return res;
  }
  const two = cfg.range === "2y" && cfg.interval === "1d" ? res0.indicators?.adjclose?.[0]?.adjclose : null; if (two) out.a = [];
  res0.timestamp.forEach((t, k) => {
    if (q.close?.[k] == null) return; // skip empty bars
    out.t.push(t);
    out.o.push(r2(q.open[k])); out.h.push(r2(q.high[k])); out.l.push(r2(q.low[k])); out.c.push(r2(q.close[k]));
    out.v.push(q.volume?.[k] ?? 0);
    if (two) out.a.push(r2(two[k] > 0 ? two[k] : q.close[k]));   // close adjusted for dividends, for returns
  });
  // Yesterday's close. Yahoo's chartPreviousClose is the close BEFORE THE WHOLE RANGE (2 years ago on a 2y chart),
  // so it's only right for the 1-day range. For daily bars, use the bar before today's.
  let prevClose = null;
  if (cfg.range === "1d") prevClose = m.chartPreviousClose ?? m.previousClose ?? null;
  else if (cfg.interval === "1d" && out.c.length > 1) {
    const day = (t) => Math.floor((t + (m.gmtoffset || 0)) / 86400);
    const N = out.c.length, lastIsToday = m.regularMarketTime && day(out.t[N - 1]) === day(m.regularMarketTime);
    prevClose = lastIsToday ? out.c[N - 2] : out.c[N - 1];
  }
  out.meta = {
    name: m.longName || m.shortName || sym, currency: m.currency, exchange: m.fullExchangeName || m.exchangeName,
    type: m.instrumentType, price: m.regularMarketPrice, prevClose,
    dayHigh: m.regularMarketDayHigh, dayLow: m.regularMarketDayLow, volume: m.regularMarketVolume,
    high52: m.fiftyTwoWeekHigh, low52: m.fiftyTwoWeekLow, time: m.regularMarketTime,
  };
  // regular-session windows, so the page can shade pre-market / after-hours bars
  if (cfg.ext) {
    const tp = m.tradingPeriods, per = [];
    const add = (x) => { if (x && x.start && x.end) per.push([x.start, x.end]); };
    if (tp && !Array.isArray(tp) && tp.regular) tp.regular.flat().forEach(add);
    else if (Array.isArray(tp)) tp.flat().forEach(add);
    if (!per.length && m.currentTradingPeriod?.regular) add(m.currentTradingPeriod.regular);
    out.reg = per;
  }
  const res = json(out, 200, cfg.ttl);
  waitUntil(cache.put(key, res.clone()));
  return res;
}

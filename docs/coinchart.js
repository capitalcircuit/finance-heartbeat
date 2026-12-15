/* Capital Circuit live crypto: exchange price feed + chart. Loaded only on the Crypto tab and coin pages.
   Default = Hyperliquid perpetuals (public REST/WebSocket), priced and rounded as on Hyperliquid; Coinbase spot is the switch and the fallback.
   Coins on neither: Gate.io spot; coins nowhere live: CoinGecko, asked once a minute. If one source fails the chart moves on to the next.
   window.CCX = { mount(host, sym, opts), unmount(), feed: { watch(rows, onQuotes), stop() },
                  live: { set(rows, onQuotes) }, hist(sym, ref, days) }
   Own canvas drawing, no libraries. Uses nothing from the page except CSS variables. */
(() => {
"use strict";
const CB = "https://api.exchange.coinbase.com", CBWS = "wss://ws-feed.exchange.coinbase.com";
const GT = "https://api.gateio.ws/api/v4/spot", GTWS = "wss://api.gateio.ws/ws/v4/", CG = "https://api.coingecko.com/api/v3", MINVOL = 2e4;   // Gate.io pairs trading under $20K a day are too thin to quote
const HL = "https://api.hyperliquid.xyz/info", HLWS = "wss://api.hyperliquid.xyz/ws";
const store = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const decs = p => { p = Math.abs(p); return p >= 10 || !p ? 2 : p >= 1 ? 3 : Math.min(12, Math.ceil(-Math.log10(p)) + 3); };
const fp = (p, d) => p == null || !isFinite(p) ? "–" : (+p).toLocaleString("en-US", { minimumFractionDigits: d ?? decs(p), maximumFractionDigits: d ?? decs(p) });
const big = v => { if (v == null || !isFinite(v)) return "–"; for (const [d, s] of [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]]) if (Math.abs(v) >= d) return (v / d).toFixed(2) + s; return v >= 1 ? v.toFixed(2) : v.toPrecision(3); };
const pc = (v, d = 2) => v == null || !isFinite(v) ? "–" : (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(d) + "%";
// Hyperliquid's own rounding: 5 significant figures, at most 6 - szDecimals decimals, whole numbers always allowed
const hlDec = (p, h) => Math.max(0, Math.min(6 - h.sz, 4 - Math.floor(Math.log10(p * h.k || 1)))) + (h.k > 1 ? 3 : 0);
const near = (a, b) => !b || !a || Math.abs(a / b - 1) < 0.2;   // same ticker, different coin? the price gives it away

async function getJSON(url, body) {
  const r = await fetch(url, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : undefined);
  if (!r.ok) throw new Error(String(r.status));
  return r.json();
}

/* ---------- sockets: one per exchange, reconnecting, closed while the tab is hidden ---------- */
class Sock {
  constructor(url, subMsg, onMsg, ping) { Object.assign(this, { url, subMsg, onMsg, ping, subs: new Map(), ws: null, wait: 1000, timer: 0, up: false, listeners: new Set() }); }
  set(id, sub) { const old = this.subs.get(id), s = JSON.stringify(sub);
    if (old && JSON.stringify(old) === s) return;
    if (old) this.send(this.subMsg("unsubscribe", old));
    this.subs.set(id, sub); if (this.up) this.send(this.subMsg("subscribe", sub)); else this.open(); }
  del(id) { const old = this.subs.get(id); if (!old) return; this.subs.delete(id); this.send(this.subMsg("unsubscribe", old)); if (!this.subs.size) this.close(); }
  send(m) { if (this.up) try { this.ws.send(JSON.stringify(m)); } catch (e) {} }
  state(up, re) { this.up = up; this.listeners.forEach(f => f(up, re)); }
  open() {
    if (this.ws || !this.subs.size || document.hidden) return;
    clearTimeout(this.timer);
    const ws = this.ws = new WebSocket(this.url);
    ws.onopen = () => { if (this.ws !== ws) return; this.wait = 1000; this.state(true, this.was); this.was = true;
      this.subs.forEach(s => this.send(this.subMsg("subscribe", s))); this.heard = Date.now();
      if (this.ping) this.pt = setInterval(() => { if (Date.now() - this.heard > 45e3) { const w = this.ws; this.drop(); try { w.close(); } catch (e) {} this.open(); } else this.send(typeof this.ping === "function" ? this.ping() : this.ping); }, 20e3); };   // a silent line is a dead line
    ws.onmessage = e => { if (this.ws !== ws) return; this.heard = Date.now(); let m; try { m = JSON.parse(e.data); } catch (x) { return; } this.onMsg(m); };
    ws.onclose = () => { if (this.ws !== ws) return; this.drop(); this.timer = setTimeout(() => this.open(), this.wait); this.wait = Math.min(30e3, this.wait * 2); };
  }
  drop() { clearInterval(this.pt); this.ws = null; if (this.up) this.state(false); }
  close() { clearTimeout(this.timer); const w = this.ws; this.drop(); if (w) w.close(); }
}
const cbOn = new Set(), hlOn = new Set(), gtOn = new Set();
const cb = new Sock(CBWS, (type, s) => ({ type, channels: s }), m => cbOn.forEach(f => f(m)));
const hl = new Sock(HLWS, (method, subscription) => ({ method, subscription }), m => hlOn.forEach(f => f(m)), { method: "ping" });
// Mark price, 24h-ago price, funding and open interest per coin, pushed every second (Hyperliquid's all-prices channel only sends every ~12 s).
// Chart, table and the rest of the site share one subscription per coin.
const gtMsg = (channel, event, payload) => ({ time: Math.floor(Date.now() / 1000), channel, event, ...(payload ? { payload } : {}) });
const gt = new Sock(GTWS, (type, s) => gtMsg(s.c, type, s.p), m => { if (m.event === "update" && m.result) gtOn.forEach(f => f(m.channel, m.result)); }, () => gtMsg("spot.ping", ""));
const gtUse = new Map();   // pair -> who uses its ticker (chart and table can share one)
function useGt(who, pairs) {
  const want = new Set(pairs);
  for (const [c, u] of gtUse) if (u.has(who) && !want.has(c)) { u.delete(who); if (!u.size) { gtUse.delete(c); gt.del("t:" + c); } }
  for (const c of want) { if (!gtUse.has(c)) { gtUse.set(c, new Set()); gt.set("t:" + c, { c: "spot.tickers", p: [c] }); } gtUse.get(c).add(who); }
}
const gtTick = x => { const p = +x.last, c = +x.change_percentage; return { p, d1: isFinite(c) ? c : null, hi: +x.high_24h, lo: +x.low_24h, vol: +x.quote_volume, bid: +x.highest_bid, ask: +x.lowest_ask }; };
const ctxUse = new Map();   // coin -> who uses it
function useCtx(who, coins) {
  const want = new Set(coins);
  for (const [c, u] of ctxUse) if (u.has(who) && !want.has(c)) { u.delete(who); if (!u.size) { ctxUse.delete(c); hl.del("x:" + c); } }
  for (const c of want) { if (!ctxUse.has(c)) { ctxUse.set(c, new Set()); hl.set("x:" + c, { type: "activeAssetCtx", coin: c }); } ctxUse.get(c).add(who); }
}
let hideT = 0;
document.addEventListener("visibilitychange", () => {
  clearTimeout(hideT);
  if (document.hidden) hideT = setTimeout(() => { cb.close(); hl.close(); gt.close(); }, 30e3);
  else { cb.open(); hl.open(); gt.open(); }
});

/* ---------- what trades where ---------- */
let prodP = null, ctxP = null, ctxAt = 0;
function products() {   // Coinbase USD pairs, remembered for a day
  const c = store.get("cc-cb-prod1");
  if (c && Date.now() - c.at < 864e5) return Promise.resolve(new Set(c.l));
  return prodP ||= getJSON(CB + "/products").then(r => {
    const l = r.filter(p => p.quote_currency === "USD" && p.status === "online" && !p.trading_disabled).map(p => p.base_currency);
    store.set("cc-cb-prod1", { at: Date.now(), l }); return new Set(l);
  }).catch(() => { prodP = null; return new Set(c ? c.l : []); });
}
function perps() {   // Hyperliquid perps: price 24h ago, funding, open interest; at most one request per 30 s
  if (ctxP && Date.now() - ctxAt < 30e3) return ctxP;
  ctxAt = Date.now();
  return ctxP = getJSON(HL, { type: "metaAndAssetCtxs" }).then(([m, c]) => {
    const o = {};
    m.universe.forEach((u, i) => { if (u.isDelisted || !c[i]) return; const k = /^k[A-Z]/.test(u.name) ? 1000 : 1, x = c[i];
      o[k > 1 ? u.name.slice(1) : u.name] = { coin: u.name, k, sz: u.szDecimals, px: +(x.midPx ?? x.markPx) / k, prev: +x.prevDayPx / k, fund: +x.funding, oi: +x.openInterest * +x.markPx, vol: +x.dayNtlVlm, lev: u.maxLeverage }; });
    return o;
  }).catch(() => { ctxP = null; return {}; });
}

const hlQ = (v, h) => { const d = hlDec(v, h); return { p: +v.toFixed(d), tx: fp(v, d) }; };
const ctxQ = (x, h) => { const v = +x.markPx / h.k, o = +x.prevDayPx / h.k; return { ...hlQ(v, h), d1: o ? (v / o - 1) * 100 : null }; };
/* ---------- the same prices for the rest of the site (home, watchlist, portfolio) ---------- */
const live = (() => {
  let map = {}, fn = null, key = "", buf = {}, timer = 0;   // map: exchange name -> {s, h}
  hlOn.add(m => { if (m.channel !== "activeAssetCtx" || !fn) return; const e = map[m.data.coin]; if (!e) return; buf[e.s] = ctxQ(m.data.ctx, e.h);
    timer ||= setTimeout(() => { timer = 0; const o = buf; buf = {}; if (fn) fn(o); }, 250); });
  async function set(rows, f) {   // rows: [{s, p}], p = a reference price
    const k = rows.map(r => r.s).sort().join(); fn = f; if (k === key) return; key = k;
    const H = rows.length ? await perps() : {}; if (k !== key) return;
    if (rows.length && !Object.keys(H).length) { key = ""; return; }   // Hyperliquid didn't answer: the next call tries again
    map = {}; for (const r of rows) if (H[r.s] && near(H[r.s].px, r.p)) map[H[r.s].coin] = { s: r.s, h: H[r.s] };
    useCtx("site", Object.keys(map));
  }
  return { set };
})();
// daily history in /api/chart's format, so coin statistics use the same market as the chart
async function hist(sym, ref, days) {
  const h = (await perps())[sym], now = Math.floor(Date.now() / 1000); let b, ex = "Hyperliquid";
  if (h && near(h.px, ref)) b = await hlCandles(h, "1d", now, days);
  else { const q = await gtPair(sym, ref); if (!q) return null; b = await gtCandles(q, "1d", now, days); ex = "Gate.io"; }
  if (b.length < 30) return null;
  const L = b[b.length - 1], y = b.slice(-365), r = v => +v.toPrecision(8);
  return { s: sym + "-USD", i: "1d", t: b.map(x => x.t), o: b.map(x => r(x.o)), h: b.map(x => r(x.h)), l: b.map(x => r(x.l)), c: b.map(x => r(x.c)), v: b.map(x => Math.round(x.v * x.c)),
    meta: { currency: "USD", exchange: ex, type: "CRYPTOCURRENCY", price: r(L.c), prevClose: r(b[b.length - 2].c), dayHigh: r(L.h), dayLow: r(L.l), volume: Math.round(L.v * L.c),
      high52: r(Math.max(...y.map(x => x.h))), low52: r(Math.min(...y.map(x => x.l))), time: now } };
}

/* ---------- board feed: live quotes for many coins, Hyperliquid first, Coinbase for coins it doesn't list ---------- */
const feed = (() => {
  let cbMap = {}, hlMap = {}, gtMap = {}, cb1 = null, gen = 0, timer = 0, downAt = 0, polled = 0, Q = {}, dirty = new Set();
  const flush = () => { if (dirty.size && cb1) { const d = {}; dirty.forEach(s => d[s] = Q[s]); dirty.clear(); cb1(d); } };
  const put = (s, q) => { Q[s] = { ...Q[s], ...q, t: Date.now() }; dirty.add(s); };
  cbOn.add(m => {
    if (m.type !== "ticker" || !cbMap[m.product_id]) return;
    const p = +m.price, o = +m.open_24h, ref = cbMap[m.product_id];
    if (!near(p, ref.p)) return;
    put(ref.s, { p, d1: o ? (p / o - 1) * 100 : null, hi: +m.high_24h, lo: +m.low_24h, src: "Coinbase" });
  });
  hlOn.add(m => { if (m.channel !== "activeAssetCtx" || !cb1) return; const e = hlMap[m.data.coin]; if (!e) return;
    const q = ctxQ(m.data.ctx, e.h); if (q.p !== Q[e.s]?.p) put(e.s, { ...q, src: "Hyperliquid" }); });
  gtOn.add((ch, x) => { const ref = ch === "spot.tickers" && cb1 && gtMap[x.currency_pair]; if (!ref) return; const q = gtTick(x);
    if (q.vol >= MINVOL && near(q.p, ref.p)) put(ref.s, { p: q.p, d1: q.d1, hi: q.hi, lo: q.lo, src: "Gate.io" }); });
  async function poll() {   // networks that block live streams: ask for prices every 30 s instead
    if (hl.up || document.hidden || !Object.keys(hlMap).length) { downAt = 0; return; }
    const n = Date.now(); downAt ||= n; if (n - downAt < 8e3 || n - polled < 30e3) return; polled = n;
    const H = await perps(); for (const { s } of Object.values(hlMap)) if (H[s]) put(s, { ...hlQ(H[s].px, H[s]), d1: H[s].prev ? (H[s].px / H[s].prev - 1) * 100 : null, src: "Hyperliquid" });
  }
  async function watch(rows, fn) {   // rows: [{s, p}] with a reference price
    const g = ++gen; cb1 = fn; clearInterval(timer);
    const [P, H] = await Promise.all([products(), perps()]);
    if (g !== gen) return;
    cbMap = {}; hlMap = {}; gtMap = {}; const seen = new Set();
    for (const r of rows) { if (seen.has(r.s)) continue; seen.add(r.s);
      if (H[r.s] && near(H[r.s].px, r.p)) hlMap[H[r.s].coin] = { s: r.s, h: H[r.s] }; else if (P.has(r.s)) cbMap[r.s + "-USD"] = r; else if (!r.x && r.p && /^[A-Z0-9]+$/.test(r.s)) gtMap[r.s + "_USDT"] = r; }
    const ids = Object.keys(cbMap).sort();
    if (ids.length) cb.set("board", [{ name: "ticker_batch", product_ids: ids }]); else cb.del("board");
    useCtx("board", Object.keys(hlMap)); useGt("board", Object.keys(gtMap));
    timer = setInterval(() => { poll(); flush(); }, 1000);
  }
  function stop() { gen++; cb1 = null; clearInterval(timer); cb.del("board"); useCtx("board", []); useGt("board", []); }
  return { watch, stop, get quotes() { return Q; } };
})();

/* ---------- candles ---------- */
const IV = { "1m": [60, 60, 2], "5m": [300, 300, 2], "15m": [900, 900, 2], "1h": [3600, 3600, 2], "4h": [14400, 3600, 5], "1d": [86400, 86400, 2], "1w": [604800, 86400, 6] };   // bar seconds, Coinbase granularity, pages per load
const LAB = { "1m": "1m", "5m": "5m", "15m": "15m", "1h": "1H", "4h": "4H", "1d": "1D", "1w": "1W" };
const bucket = (t, sec) => sec === 604800 ? Math.floor((t - 345600) / sec) * sec + 345600 : Math.floor(t / sec) * sec;   // weeks start Monday
function agg(raw, sec) {
  const o = [];
  for (const b of raw) { const t = bucket(b.t, sec), l = o[o.length - 1];
    if (l && l.t === t) { l.h = Math.max(l.h, b.h); l.l = Math.min(l.l, b.l); l.c = b.c; l.v += b.v; } else o.push({ ...b, t }); }
  return o;
}
async function cbCandles(prod, gran, end, pages) {
  const jobs = [];
  for (let k = 0; k < pages; k++) { const e = end - k * 300 * gran, s = e - 299 * gran;
    if (e > 1.4e9) jobs.push(getJSON(`${CB}/products/${prod}/candles?granularity=${gran}&start=${s}&end=${e}`)); }
  const m = new Map();
  for (const r of await Promise.all(jobs)) for (const [t, l, h, o, c, v] of r) m.set(t, { t, o, h, l, c, v });
  return [...m.values()].sort((a, b) => a.t - b.t);
}
const hlBar = (b, k) => ({ t: b.t / 1000, o: b.o / k, h: b.h / k, l: b.l / k, c: b.c / k, v: b.v * k });
const hlCandles = async (h, iv, end, n) => (await getJSON(HL, { type: "candleSnapshot", req: { coin: h.coin, interval: iv, startTime: (end - n * IV[iv][0]) * 1000, endTime: end * 1000 } })).map(b => hlBar(b, h.k));
// The last 40 candles of many perps (the "Green in a row" list). Hyperliquid allows each visitor about 50 of these a minute,
// so: 4 at a time, kept 90 s, and a refusal (429) stops the round with what has arrived.
const runC = {};
async function runs(iv, syms, n = 40) {
  const key = iv + ":" + n, H = await perps(), c = runC[key], fresh = c && Date.now() - c.at < 90e3, d = fresh ? c.d : {}, todo = syms.filter(s => H[s] && !d[s]);
  let i = 0, part = false; const end = Math.floor(Date.now() / 1000) + IV[iv][0];
  const work = async () => { while (!part && i < todo.length) { const s = todo[i++]; try { d[s] = await hlCandles(H[s], iv, end, n); } catch (e) { if (e.message === "429") part = true; } } };
  await Promise.all([work(), work(), work(), work()]);
  if (!fresh) runC[key] = { at: Date.now(), d };
  return { d, part, at: runC[key].at };
}

// Gate.io spot (quoted in USDT, worth about a dollar). Weeks are built from days so they start on Monday.
async function gtPair(sym, ref) {
  if (!ref || !/^[A-Z0-9]+$/.test(sym)) return null;
  try { const q = gtTick((await getJSON(`${GT}/tickers?currency_pair=${sym}_USDT`))[0]); return q.vol >= MINVOL && near(q.p, ref) ? sym + "_USDT" : null; } catch (e) { return null; }
}
const gtRaw = iv => iv === "1w" ? "1d" : iv;
async function gtCandles(pair, iv, end, n) {
  const g = gtRaw(iv), sec = IV[g][0], r = await getJSON(`${GT}/candlesticks?currency_pair=${pair}&interval=${g}&from=${end - Math.min(n, 999) * sec}&to=${end}`);
  return r.map(b => ({ t: +b[0], o: +b[5], h: +b[3], l: +b[4], c: +b[2], v: +b[6] })).filter(b => b.t <= end);
}
// CoinGecko: price points (5 minutes for a day, hourly for 90 days, daily for a year) turned into bars; no volume per bar
const cgRaw = sec => sec <= 900 ? 300 : sec <= 86400 ? 3600 : 86400;
const cgMem = {};   // kept 15 minutes: CoinGecko allows only a few requests a minute, and the newest price is asked separately
async function cgCandles(id, sec) {
  const g = cgRaw(sec), key = id + g, m = cgMem[key], o = [];
  if (!m || Date.now() - m.at > 9e5) try { cgMem[key] = { at: Date.now(), P: (await getJSON(`${CG}/coins/${encodeURIComponent(id)}/market_chart?vs_currency=usd&days=${g === 300 ? 1 : g === 3600 ? 90 : 365}`)).prices }; } catch (e) { if (!m) throw e; }
  const P = cgMem[key].P;
  for (const [ms, c] of P) { const t = bucket(ms / 1000, g), l = o[o.length - 1]; if (l && l.t === t) { l.h = Math.max(l.h, c); l.l = Math.min(l.l, c); l.c = c; } else { const q = l ? l.c : c; o.push({ t, o: q, h: Math.max(q, c), l: Math.min(q, c), c, v: 0 }); } }
  return o;
}

/* ---------- indicators ---------- */
const sma = (c, n) => { let s = 0; return c.map((v, i) => { s += v; if (i >= n) s -= c[i - n]; return i >= n - 1 ? s / n : null; }); };
const ema = (c, n) => { const k = 2 / (n + 1); let e = null; return c.map((v, i) => { e = e == null ? v : v * k + e * (1 - k); return i >= n - 1 ? e : null; }); };
const rsi = c => { let g = 0, l = 0; const n = 14; return c.map((v, i) => { if (!i) return null; const d = v - c[i - 1], u = Math.max(d, 0), w = Math.max(-d, 0);
  if (i <= n) { g += u / n; l += w / n; } else { g = (g * (n - 1) + u) / n; l = (l * (n - 1) + w) / n; } return i < n ? null : l ? 100 - 100 / (1 + g / l) : 100; }); };
const vwap = b => { let d = 0, a = 0, v = 0; return b.map(x => { const k = Math.floor(x.t / 86400); if (k !== d) { d = k; a = v = 0; } a += (x.h + x.l + x.c) / 3 * x.v; v += x.v; return v ? a / v : null; }); };
const LINES = { ma20: ["MA 20", "#f5b942", b => sma(b.map(x => x.c), 20)], ma50: ["MA 50", "#60a5fa", b => sma(b.map(x => x.c), 50)], ma200: ["MA 200", "#c084fc", b => sma(b.map(x => x.c), 200)],
  ema9: ["EMA 9", "#22d3ee", b => ema(b.map(x => x.c), 9)], ema21: ["EMA 21", "#fb923c", b => ema(b.map(x => x.c), 21)], vwap: ["VWAP", "#e2c044", vwap] };

const CSS = `
.lc{background:var(--card,#0e181b);border:1px solid var(--line);border-radius:12px;overflow:hidden;color:var(--text);margin-bottom:14px}
.lc *{box-sizing:border-box}
.lc-top{display:flex;align-items:center;gap:8px 18px;flex-wrap:wrap;padding:14px 16px 10px}
.lc-id{display:flex;align-items:center;gap:10px} .lc-id img{width:30px;height:30px;border-radius:50%} .lc-id b{display:block;font-size:16px;line-height:1.15;color:var(--strong)} .lc-id small{font-size:12px;color:var(--muted)}
.lc-px{font-size:30px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--strong);transition:color .5s} .lc-px.u{color:var(--up);transition:none} .lc-px.d{color:var(--down);transition:none}
.lc-ch{font-size:14px;font-weight:600;font-variant-numeric:tabular-nums} .lc-ch small{color:var(--muted);font-weight:400;margin-left:4px;font-size:12px}
.lc-st{margin-left:auto;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--muted)} .lc-st i{width:7px;height:7px;border-radius:50%;background:var(--gold)} .lc-st.on i{background:var(--up)}
.lc-bar{display:flex;align-items:center;gap:6px 14px;flex-wrap:wrap;padding:6px 12px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.lc-g{display:flex;gap:2px} .lc-bar button,.lc-m summary{background:none;border:0;color:var(--muted);font:600 12.5px/1 inherit;font-family:inherit;padding:8px 9px;border-radius:6px;cursor:pointer;list-style:none;white-space:nowrap}
.lc-bar button:hover,.lc-m summary:hover{color:var(--strong);background:var(--hover)} .lc-bar button.on{color:var(--strong);background:var(--hover)} .lc-bar button:disabled{opacity:.35;cursor:default}
.lc-bar button:focus-visible,.lc-m summary:focus-visible,.lc canvas:focus-visible{outline:2px solid var(--teal);outline-offset:-2px}
.lc-m{position:relative} .lc-m summary::-webkit-details-marker{display:none} .lc-m summary::after{content:" ▾";font-size:10px}
.lc-m>div{position:absolute;z-index:8;top:calc(100% + 4px);left:0;background:var(--panel,#0e181b);border:1px solid var(--line2,var(--line));border-radius:8px;padding:6px;min-width:150px;box-shadow:0 8px 24px rgba(0,0,0,.35)}
.lc-m label{display:flex;align-items:center;gap:8px;padding:7px 8px;font-size:13px;cursor:pointer;border-radius:5px} .lc-m label:hover{background:var(--hover)} .lc-m label i{width:12px;height:3px;border-radius:2px;margin-left:auto}
.lc-sp{margin-left:auto}
.lc-body{display:grid;grid-template-columns:minmax(0,1fr) 236px} .lc-plot{position:relative;min-width:0;height:470px} .lc-plot canvas{position:absolute;inset:0;width:100%;height:100%;cursor:crosshair;touch-action:pan-y}
.lc-plot canvas.grab{cursor:grabbing}
.lc-ohlc{position:absolute;left:12px;top:9px;right:90px;font-size:12px;color:var(--muted);pointer-events:none;font-variant-numeric:tabular-nums;line-height:1.6} .lc-ohlc span{margin-right:9px;white-space:nowrap;display:inline-block} .lc-ohlc b{font-weight:600;color:var(--text)} .lc-ohlc .up{color:var(--up)} .lc-ohlc .down{color:var(--down)}
.lc-msg{position:absolute;inset:0;display:grid;place-items:center;color:var(--muted);font-size:13.5px;text-align:center;padding:20px;pointer-events:none}
.lc-latest{position:absolute;right:92px;bottom:38px;background:var(--panel,#0e181b);border:1px solid var(--line);color:var(--text);border-radius:6px;padding:6px 10px;font:600 12px inherit;font-family:inherit;cursor:pointer} .lc-latest[hidden],.lc-msg[hidden]{display:none}
.lc-side{border-left:1px solid var(--line);padding:12px 14px;font-size:12.5px;display:flex;flex-direction:column;gap:12px;height:470px;overflow:hidden}
.lc-kv{display:grid;grid-template-columns:1fr auto;gap:6px 8px;color:var(--muted)} .lc-kv b{color:var(--text);font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.lc-side h4{margin:0 0 6px;font-size:12.5px;font-weight:600;color:var(--strong)}
.lc-tr{font-variant-numeric:tabular-nums;overflow:hidden;flex:1;min-height:0} .lc-tr div{display:grid;grid-template-columns:1fr 1fr auto;gap:6px;line-height:1.65} .lc-tr span:nth-child(2){text-align:right;color:var(--text)} .lc-tr span:last-child{color:var(--muted)}
.lc .up{color:var(--up)} .lc .down{color:var(--down)}
.lc-ft{padding:8px 16px 10px;font-size:11.5px;color:var(--muted);border-top:1px solid var(--line)}
.lc:fullscreen{border-radius:0;border:0;display:flex;flex-direction:column;background:var(--bg)} .lc:fullscreen .lc-body{flex:1;min-height:0} .lc:fullscreen .lc-plot,.lc:fullscreen .lc-side{height:100%}
@media(max-width:900px){.lc-body{grid-template-columns:minmax(0,1fr)} .lc-plot{height:380px} .lc-side{border-left:0;border-top:1px solid var(--line);height:auto} .lc-tr{display:none} .lc-trh{display:none} .lc-px{font-size:26px} .lc-st{margin-left:0} .lc-sp{margin-left:0} .lc-top{padding:12px 12px 8px} .lc-bar{padding:4px 6px} .lc-bar button,.lc-m summary{padding:10px 8px}}
@media(prefers-reduced-motion:reduce){.lc-px{transition:none}}
`;

/* ---------- the chart ---------- */
let cur = null;
class Chart {
  constructor(host, sym, o) {
    Object.assign(this, { host, sym, o, raw: [], bars: [], trades: [], gen: 0, off: 0, bw: 7, hover: null, ptr: new Map(), dead: false, more: true, stat: {} });
    const P = store.get("cc-lc-v1") || {};
    this.P = { iv: IV[P.iv] ? P.iv : "1h", type: P.type === "line" ? "line" : "candle", log: !!P.log, src: P.m === 2 && P.src === "spot" ? "spot" : "perp", m: 2, on: { ma50: true, vol: true, ...(P.on || {}) } };
    if (!document.getElementById("lc-css")) { const s = document.createElement("style"); s.id = "lc-css"; s.textContent = CSS; document.head.appendChild(s); }
    this.ui();
    this.bad = new Set(); this.onGt = (c, x) => this.gtMsg(c, x); gtOn.add(this.onGt); this.onCb = m => this.cbMsg(m); this.onHl = m => this.hlMsg(m);
    cbOn.add(this.onCb); hlOn.add(this.onHl);
    this.onUp = (up, re) => { this.status(); if (up && re) this.refresh(); };
    cb.listeners.add(this.onUp); hl.listeners.add(this.onUp); gt.listeners.add(this.onUp);
    this.ro = new ResizeObserver(() => this.paint()); this.ro.observe(this.q(".lc-plot"));
    this.mo = new MutationObserver(() => { this.col = null; this.paint(); }); this.mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "data-skin"] });
    this.tick = setInterval(() => { if (!document.hidden && this.bars.length) { this.roll(); this.poll(); this.paint(); } }, 1000);
    this.statT = setInterval(() => { if (!document.hidden) this.perpStats(); }, 60e3);
    this.docClick = e => { const d = this.q(".lc-m"); if (d && d.open && !d.contains(e.target)) d.open = false; }; document.addEventListener("click", this.docClick);
    this.start();
  }
  q(s) { return this.host.querySelector(s); }
  save() { store.set("cc-lc-v1", this.P); }
  ui() {
    const b = (g, k, l, on, t = "") => `<button data-g="${g}" data-k="${k}" class="${on ? "on" : ""}" aria-pressed="${!!on}"${t ? ` title="${t}" aria-label="${t}"` : ""}>${l}</button>`, P = this.P;
    this.host.innerHTML = `<div class="lc"><div class="lc-top"><div class="lc-id">${this.o.img ? `<img src="${esc(this.o.img)}" alt="">` : ""}<div><b>${esc(this.o.name || this.sym)}</b><small class="lc-pair">${esc(this.sym)}/USD</small></div></div>
      <div class="lc-px">${this.o.ref ? "$" + fp(this.o.ref) : "–"}</div><div class="lc-ch"></div><div class="lc-st" role="status"><i></i><span>Connecting…</span></div></div>
      <div class="lc-bar"><div class="lc-g" role="group" aria-label="Candle size">${Object.keys(IV).map(k => b("iv", k, LAB[k], P.iv === k)).join("")}</div>
      <div class="lc-g" role="group" aria-label="Chart type">${b("type", "candle", "Candles", P.type === "candle")}${b("type", "line", "Line", P.type === "line")}</div>
      <details class="lc-m"><summary>Indicators</summary><div>${Object.entries(LINES).map(([k, [l, c]]) => `<label><input type="checkbox" data-k="${k}" ${P.on[k] ? "checked" : ""}>${l}<i style="background:${c}"></i></label>`).join("")}
        <label><input type="checkbox" data-k="vol" ${P.on.vol ? "checked" : ""}>Volume</label><label><input type="checkbox" data-k="rsi" ${P.on.rsi ? "checked" : ""}>RSI 14</label></div></details>
      <div class="lc-g">${b("log", "1", "Log", P.log, "Logarithmic price scale")}${b("z", "-", "−", 0, "Zoom out")}${b("z", "+", "+", 0, "Zoom in")}${document.fullscreenEnabled ? b("fs", "1", '<svg width="13" height="13" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 5V1h4M9 1h4v4M13 9v4H9M5 13H1V9"/></svg>', 0, "Full screen") : ""}</div>
      <div class="lc-g lc-sp" role="group" aria-label="Market">${b("src", "perp", "Hyperliquid", 0)}${b("src", "spot", "Coinbase spot", 0)}${b("src", "gate", "Gate.io spot", 0)}${b("src", "cg", "CoinGecko", 0)}</div></div>
      <div class="lc-body"><div class="lc-plot"><canvas tabindex="0" role="img" aria-label="${esc(this.sym)} price chart. Arrow keys move, plus and minus zoom."></canvas><div class="lc-ohlc"></div><div class="lc-msg">Loading chart…</div><button class="lc-latest" hidden>Latest ›</button></div>
      <div class="lc-side"><div class="lc-kv"></div><h4 class="lc-trh" style="margin:0">Latest trades</h4><div class="lc-tr"></div></div></div>
      <div class="lc-ft"></div></div>`;
    this.cv = this.q("canvas");
    this.host.querySelectorAll(".lc-bar button").forEach(x => x.onclick = () => this.click(x.dataset.g, x.dataset.k));
    this.host.querySelectorAll(".lc-m input").forEach(x => x.onchange = () => { this.P.on[x.dataset.k] = x.checked; this.save(); this.paint(); });
    this.q(".lc-latest").onclick = () => { this.off = 0; this.paint(); };
    const c = this.cv, pos = e => { const r = c.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
    c.onpointerdown = e => { this.ptr.set(e.pointerId, pos(e)); try { c.setPointerCapture(e.pointerId); } catch (x) {} this.d0 = { x: pos(e).x, off: this.off, bw: this.bw, gap: this.gap() }; this.hover = pos(e); if (e.pointerType === "mouse") c.classList.add("grab"); this.paint(); };
    c.onpointermove = e => { const p = pos(e);
      if (this.ptr.has(e.pointerId)) { this.ptr.set(e.pointerId, p);
        if (this.ptr.size === 2 && this.d0.gap) this.zoomTo(this.d0.bw * this.gap() / this.d0.gap);
        else if (this.ptr.size === 1) this.pan(this.d0.off + (p.x - this.d0.x) / this.bw); }
      this.hover = p; this.paint(); };
    const up = e => { this.ptr.delete(e.pointerId); c.classList.remove("grab"); const l = [...this.ptr.values()][0]; if (l) this.d0 = { x: l.x, off: this.off, bw: this.bw, gap: 0 }; };
    c.onpointerup = up; c.onpointercancel = e => { up(e); this.hover = null; this.paint(); };
    c.onpointerleave = () => { if (!this.ptr.size) { this.hover = null; this.paint(); } };
    c.addEventListener("wheel", e => {   // plain scrolling still scrolls the page
      if (e.ctrlKey || e.metaKey) { e.preventDefault(); this.zoomTo(this.bw * Math.exp(-e.deltaY * 0.004)); }
      else if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); this.pan(this.off - e.deltaX / this.bw); }
    }, { passive: false });
    c.ondblclick = () => { this.off = 0; this.bw = 7; this.paint(); };
    c.onkeydown = e => { const k = e.key; if (k === "ArrowLeft") this.pan(this.off + 10); else if (k === "ArrowRight") this.pan(this.off - 10); else if (k === "+" || k === "=") this.zoomTo(this.bw * 1.25); else if (k === "-") this.zoomTo(this.bw / 1.25); else return; e.preventDefault(); };
  }
  dp(p) { return this.src === "perp" && this.h && p ? hlDec(p, this.h) : decs(p); }   // decimals shown
  gap() { const a = [...this.ptr.values()]; return a.length === 2 ? Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) : 0; }
  pan(v) { this.off = Math.max(0, Math.min(Math.max(0, this.bars.length - 20), v)); this.paint(); this.maybeMore(); }
  zoomTo(v) { this.bw = Math.max(1.5, Math.min(40, v)); this.pan(this.off); }
  click(g, k) {
    if (g === "z") return this.zoomTo(this.bw * (k === "+" ? 1.3 : 1 / 1.3));
    if (g === "fs") { const el = this.q(".lc"); document.fullscreenElement ? document.exitFullscreen() : el.requestFullscreen().catch(() => {}); return; }
    if (g === "log") this.P.log = !this.P.log; else this.P[g] = k;
    this.save(); this.marks();
    if (g === "iv") { this.off = 0; this.load(); } else if (g === "src") { this.pick(); this.off = 0; this.load(); } else this.paint();
  }
  marks() { this.host.querySelectorAll(".lc-bar button").forEach(x => { const g = x.dataset.g, k = x.dataset.k, on = g === "log" ? this.P.log : g === "src" ? this.src === k : g === "iv" ? this.iv === k : g === "type" ? this.P.type === k : false;
    x.classList.toggle("on", on); x.setAttribute("aria-pressed", on);
    if (g === "iv" && k === "1m") x.disabled = this.src === "cg";   // CoinGecko's finest step is 5 minutes
    if (g === "src") { const has = this.has(k); x.hidden = !has && k !== this.src && (k === "gate" || k === "cg"); x.disabled = !has; x.title = has ? "" : `${this.sym} has no ${k === "spot" ? "USD spot pair on Coinbase" : "perpetual future on Hyperliquid"}`; } }); }
  has(k) { return !!(k === "perp" ? this.h : k === "spot" ? this.prod : k === "gate" ? this.pair : this.o.id && !this.h && !this.prod && !this.pair || k === "cg" && this.src === "cg"); }
  get fine() { return this.src !== "perp"; }   // bars are built from finer candles (and from trades) everywhere but on Hyperliquid
  get iv() { return this.src === "cg" && this.P.iv === "1m" ? "5m" : this.P.iv; }
  get sec() { return IV[this.iv][0]; }
  get gran() { return this.src === "spot" ? IV[this.iv][1] : this.src === "gate" ? IV[gtRaw(this.iv)][0] : this.src === "cg" ? cgRaw(this.sec) : this.sec; }
  sock() { return { perp: hl, spot: cb, gate: gt }[this.src]; }
  candles(end, how) {   // how: "new" chart, "more" history, "last" few
    const pg = IV[this.iv][2];
    if (this.src === "spot") return cbCandles(this.prod, this.gran, end, how === "last" ? 1 : how === "more" ? Math.max(2, pg) : pg);
    if (this.src === "gate") return gtCandles(this.pair, this.iv, end, how === "last" ? 200 : 999);
    if (this.src === "cg") return how === "more" ? Promise.resolve([]) : cgCandles(this.o.id, this.sec);
    return hlCandles(this.h, this.iv, end, how === "last" ? 200 : how === "more" ? 1500 : 800);
  }
  pick() { const want = [this.P.src, "perp", "spot", "gate"].find(k => k !== "cg" && this.has(k) && !this.bad.has(k)); this.use(want || "cg"); }
  use(k) { this.src = k; this.last = null; this.stat = {}; this.trades = []; this.heardAt = 0; this.marks(); this.side(); this.foot(); }
  async next() {   // the source in use doesn't answer: try the next one
    this.bad.add(this.src);
    if (!this.pair && !this.bad.has("gate")) { this.pair = await gtPair(this.sym, this.o.ref); if (this.dead) return false; if (!this.pair) this.bad.add("gate"); }
    const k = ["perp", "spot", "gate"].find(x => this.has(x) && !this.bad.has(x)) || (this.o.id && !this.bad.has("cg") ? "cg" : null);
    if (!k) { this.bad.clear(); return false; } this.use(k); return true;
  }
  foot() {
    this.q(".lc-pair").textContent = { spot: `${this.sym}/USD · spot`, gate: `${this.sym}/USDT · spot`, cg: `${this.sym}/USD · average price` }[this.src] || `${this.sym} · perpetual future`;
    this.q(".lc-ft").textContent = ({ spot: "Prices: Coinbase spot trades, streamed as they happen. Volume is Coinbase only.", gate: "Prices: Gate.io spot trades, streamed as they happen. Quoted in USDT, which is worth about one dollar. Volume is Gate.io only.", cg: "Prices: CoinGecko's average across exchanges, updated about once a minute. This coin has no live feed we can use, so candles are approximate and have no volume." }[this.src] || "Prices and candles: Hyperliquid perpetual futures, streamed from the exchange as they happen. A perp can trade slightly above or below the coin itself.")
      + " Drag to move, Ctrl + scroll or pinch to zoom, double-click to reset. Times are your local time; daily candles close at midnight UTC.";
  }
  async start() {
    let [P, H] = await Promise.all([products(), perps()]);
    if (!Object.keys(H).length) { await new Promise(r => setTimeout(r, 1500)); H = await perps(); }
    if (this.dead) return;
    this.prod = P.has(this.sym) ? this.sym + "-USD" : null;
    this.h = H[this.sym] && near(H[this.sym].px, this.o.ref) ? H[this.sym] : null;
    if (this.prod && this.o.ref) try { const s = await getJSON(`${CB}/products/${this.prod}/stats`); if (this.dead) return; if (!near(+s.last, this.o.ref)) this.prod = null; } catch (e) { if (this.dead) return; if (this.h) this.prod = null; }
    if (!this.prod && !this.h) { this.pair = await gtPair(this.sym, this.o.ref); if (this.dead) return; if (!this.pair && !this.o.id) return this.fail(); }
    this.pick(); this.load();
  }
  fail() { const f = this.o.fallback; unmount(); if (f) f(); }
  async load() {
    const g = ++this.gen, sec = this.sec; this.more = true; this.bars = []; this.raw = [];
    const msg = this.q(".lc-msg"); msg.hidden = false; msg.textContent = "Loading chart…"; this.paint(); this.sub();
    try {
      const raw = await this.candles(Math.floor(Date.now() / 1000), "new");
      if (g !== this.gen || this.dead) return;
      if (raw.length < 2) throw new Error("empty");
      this.raw = raw; this.bars = this.fine ? agg(raw, sec) : raw; msg.hidden = true; this.bad.clear();
      const l = this.bars[this.bars.length - 1]; if (!this.last) this.price(l.c);
      this.paint();
    } catch (e) {
      if (g !== this.gen || this.dead) return;
      if (await this.next()) { if (g === this.gen && !this.dead) this.load(); return; }
      if (g !== this.gen || this.dead) return;
      if (this.o.swap) return this.fail();   // the coin page has another chart to show
      const only = this.src === "cg"; msg.textContent = only ? "CoinGecko is busy and no other source has this coin. Trying again shortly." : "None of the price sources is answering. Trying again every 10 seconds.";
      setTimeout(() => { if (g === this.gen && !this.dead) { this.pick(); this.load(); } }, only ? 25e3 : 10e3);
    }
  }
  async maybeMore() {
    if (this.busy || !this.more || !this.bars.length) return;
    const w = this.cv.clientWidth / this.bw; if (this.bars.length - this.off - w > 60 || this.raw.length > 12000) return;
    this.busy = true; const g = this.gen;
    try {
      const r = (await this.candles(this.raw[0].t - this.gran, "more")).filter(b => b.t < this.raw[0].t);
      if (g === this.gen && !this.dead) { if (!r.length) this.more = false; else { this.raw = r.concat(this.raw); this.bars = this.fine ? agg(this.raw, this.sec) : this.raw; } this.paint(); }
    } catch (e) { this.more = false; setTimeout(() => { this.more = true; }, 15e3); }
    this.busy = false;
  }
  async refresh(quote) {   // re-read the newest candles: after a candle closes, after the connection dropped, or (quote) because there is no live stream
    if (!this.raw.length || this.dead) return;
    const g = this.gen;
    try {
      const r = await this.candles(Math.floor(Date.now() / 1000), "last");
      if (g !== this.gen || this.dead || !r.length) return;
      if (r[0].t > this.raw[this.raw.length - 1].t + this.gran) return this.load();   // away for longer than one page
      const live = this.raw[this.raw.length - 1], keep = this.raw.filter(b => b.t < r[0].t), nl = r[r.length - 1];
      this.raw = keep.concat(r);
      if (!quote) { if (live.t > nl.t) this.raw.push(live); else if (live.t === nl.t && this.last) { nl.c = this.last; nl.h = Math.max(nl.h, nl.c); nl.l = Math.min(nl.l, nl.c); } }
      this.bars = this.fine ? agg(this.raw, this.sec) : this.raw; if (quote) this.price(nl.c); this.paint();
    } catch (e) {}
  }
  // no live stream (CoinGecko, or a network that blocks streams): ask for the price instead, so it never freezes
  async poll() {
    const n = Date.now(), k = this.sock(); if (this.polling || !this.raw.length) return;
    if (k) { if (k.up) { if (this.downAt) { this.downAt = 0; this.status(); } return; } this.downAt ||= n; if (n - this.downAt < 8e3) return; }
    if (n - (this.polled || 0) < (k ? 15e3 : 60e3)) return; this.polled = n; this.polling = true; const g = this.gen;
    try {
      if (k) { await this.refresh(true); if (this.src === "perp") await this.perpStats(); }
      else { const x = (await getJSON(`${CG}/simple/price?ids=${encodeURIComponent(this.o.id)}&vs_currencies=usd&include_24hr_change=true&include_24hr_vol=true`))[this.o.id];
        if (x && g === this.gen && !this.dead) { const c = x.usd_24h_change; this.stat = { o: c == null ? null : x.usd / (1 + c / 100), v: x.usd_24h_vol }; this.trade(x.usd, 0, n / 1000); } }
      if (!this.dead) this.status();
    } catch (e) {}
    this.polling = false;
  }
  roll() { const k = bucket(Date.now() / 1000, this.sec); if (this.k0 && k !== this.k0 && this.src !== "cg") setTimeout(() => this.refresh(), 6000); this.k0 = k; }
  sub() {
    const k = this.src;
    if (k !== "perp") { hl.del("c1"); hl.del("c2"); } if (k !== "spot") cb.del("chart"); if (k !== "gate") gt.del("chart");
    useCtx("chart", k === "perp" ? [this.h.coin] : []); useGt("chart", k === "gate" ? [this.pair] : []);
    if (k === "perp") { hl.set("c1", { type: "candle", coin: this.h.coin, interval: this.iv }); hl.set("c2", { type: "trades", coin: this.h.coin }); }
    else if (k === "spot") cb.set("chart", [{ name: "matches", product_ids: [this.prod] }, { name: "ticker", product_ids: [this.prod] }]);
    else if (k === "gate") gt.set("chart", { c: "spot.trades", p: [this.pair] }); else this.polled = 0;
    this.status(); this.perpStats();
  }
  status() { const k = this.sock(), el = this.q(".lc-st"); if (!el || !this.src) return; const name = { perp: "Hyperliquid", spot: "Coinbase", gate: "Gate.io" }[this.src], slow = k && !k.up && this.downAt && Date.now() - this.downAt > 8e3;
    el.classList.toggle("on", !k || k.up); el.lastElementChild.textContent = !k ? "CoinGecko · every minute" : k.up ? `Live · ${name}` : slow ? `${name} · every 15 s` : "Connecting…"; }
  trade(p, s, t, buy) {
    if (this.raw.length && t >= this.raw[this.raw.length - 1].t && this.fine) {
      const add = (a, sec) => { const k = bucket(t, sec), l = a[a.length - 1]; if (k > l.t) a.push({ t: k, o: p, h: p, l: p, c: p, v: s }); else { l.c = p; l.h = Math.max(l.h, p); l.l = Math.min(l.l, p); l.v += s; } };
      const n = this.bars.length; add(this.raw, this.gran); add(this.bars, this.sec); if (this.bars.length > n && this.off > 0) this.off++;
    }
    if (p * s >= 1) this.trades.unshift({ p, s, t, buy }); if (this.trades.length > 40) this.trades.length = 40;
    this.price(p);
  }
  gtMsg(c, x) {
    if (this.src !== "gate" || x.currency_pair !== this.pair) return;
    if (c === "spot.trades") this.trade(+x.price, +x.amount, +x.create_time_ms / 1000, x.side === "buy");
    else if (c === "spot.tickers") { const q = gtTick(x); this.stat = { o: q.d1 == null ? null : q.p / (1 + q.d1 / 100), hi: q.hi, lo: q.lo, v: q.vol, bid: q.bid, ask: q.ask }; this.price(q.p); }
  }
  cbMsg(m) {
    if (this.src !== "spot" || m.product_id !== this.prod) return;
    if (m.type === "match") this.trade(+m.price, +m.size, Date.parse(m.time) / 1000, m.side === "sell");   // side = the resting order; a resting sell means a buyer took it
    else if (m.type === "ticker") { this.stat = { ...this.stat, o: +m.open_24h, hi: +m.high_24h, lo: +m.low_24h, v: +m.volume_24h * +m.price, bid: +m.best_bid, ask: +m.best_ask }; this.price(+m.price); }
  }
  hlMsg(m) {
    if (this.src !== "perp" || !this.h) return; const k = this.h.k;
    if (m.channel === "candle" && m.data.s === this.h.coin && m.data.i === this.iv && this.raw.length) { const b = hlBar(m.data, k), l = this.raw[this.raw.length - 1];
      if (b.t === l.t) Object.assign(l, b); else if (b.t > l.t) { this.raw.push(b); if (this.off > 0) this.off++; } this.price(b.c); }
    else if (m.channel === "activeAssetCtx" && m.data.coin === this.h.coin) { const x = m.data.ctx;   // mark price, funding, open interest, volume: pushed by the exchange
      Object.assign(this.h, { mark: +x.markPx / k, orc: +x.oraclePx / k, prev: +x.prevDayPx / k, fund: +x.funding, oi: +x.openInterest * +x.markPx, vol: +x.dayNtlVlm }); this.stat = { ...this.stat, o: this.h.prev, v: this.h.vol }; if (this.last) this.price(this.last); }
    else if (m.channel === "trades") { for (const x of m.data) if (x.coin === this.h.coin) this.trade(x.px / k, x.sz * k, x.time / 1000, x.side === "B"); }
  }
  async perpStats() { if (!this.h) return; const H = await perps(); if (this.dead || !H[this.sym]) return; this.h = { ...this.h, ...H[this.sym] }; if (this.src === "perp") this.stat = { ...this.stat, o: this.h.prev, v: this.h.vol }; this.side(); }
  price(p) { this.was = this.last; this.last = p; if (!this.raf) this.raf = setTimeout(() => { this.raf = 0; if (!this.dead) { this.head(); this.side(); this.paint(); } }, 150); }
  head() {
    const p = this.last, el = this.q(".lc-px"), o = this.stat.o, c = o ? (p / o - 1) * 100 : null;
    const t = "$" + fp(p, this.dp(p)); if (el.textContent !== t) { el.className = "lc-px " + (this.shown && p < this.shown ? "d" : "u"); clearTimeout(this.ft); this.ft = setTimeout(() => { el.className = "lc-px"; }, 250); el.textContent = t; this.shown = p; }
    if (c != null) this.q(".lc-ch").innerHTML = `<span class="${c >= 0 ? "up" : "down"}">${c >= 0 ? "+" : "−"}$${fp(Math.abs(p - o), this.dp(p))} (${pc(c)})</span><small>24h</small>`;
    if (this.o.onPrice && c != null) this.o.onPrice({ p, tx: fp(p, this.dp(p)), d1: c, hi: this.stat.hi, lo: this.stat.lo });
  }
  side() {
    const s = this.stat, h = this.h, r = [];
    if (s.hi) r.push(["24h high", "$" + fp(s.hi)], ["24h low", "$" + fp(s.lo)]);
    if (s.v) r.push([`24h volume`, "$" + big(s.v)]);
    if (s.bid && s.ask) r.push(["Spread", pc((s.ask / s.bid - 1) * 100, 3).replace("+", "")]);
    if (h && this.src === "perp" && h.mark) r.push(["Mark price", "$" + fp(h.mark, this.dp(h.mark))], ["Oracle price", "$" + fp(h.orc, this.dp(h.orc))]);
    if (h) { const y = h.fund * 24 * 365 * 100; r.push(["Funding, hourly", `<span title="About ${pc(y, 1)} a year at this rate. Positive: longs pay shorts.">${pc(h.fund * 100, 4)}</span>`], ["Open interest", "$" + big(h.oi)]);
      if (this.src === "spot" && this.last) r.push(["Perp vs spot", pc((h.px / this.last - 1) * 100)]); if (this.src === "perp") r.push(["Max leverage", h.lev + "x"]); }
    const H = r.map(([a, b]) => `<span>${a}</span><b>${b}</b>`).join(""), kv = this.q(".lc-kv"); if (kv.dataset.h !== H) { kv.dataset.h = H; kv.innerHTML = H; }
    this.q(".lc-tr").innerHTML = this.trades.slice(0, 30).map(t => `<div><span class="${t.buy ? "up" : "down"}">${fp(t.p, this.dp(t.p))}</span><span>$${t.p * t.s >= 1000 ? big(t.p * t.s) : (t.p * t.s).toFixed(0)}</span><span>${new Date(t.t * 1000).toLocaleTimeString("en-GB")}</span></div>`).join("") || `<span style="color:var(--muted)">${this.src === "cg" ? "No trade feed for this coin." : "Waiting for trades…"}</span>`;
  }
  paint() { if (this.pf) return; this.pf = requestAnimationFrame(() => { this.pf = 0; if (!this.dead) this.draw(); }); }
  colors() { if (this.col) return this.col; const s = getComputedStyle(this.q(".lc")), v = (n, d) => s.getPropertyValue(n).trim() || d;
    return this.col = { up: v("--up", "#1fb36b"), dn: v("--down", "#e5484d"), line: v("--line", "#223"), mut: v("--muted", "#8a9"), txt: v("--text", "#ddd"), bg: v("--panel", "#0e181b"), font: s.fontFamily }; }
  draw() {
    const cv = this.cv, W = cv.clientWidth, H = cv.clientHeight, r = devicePixelRatio || 1; if (!W || !H) return;
    if (cv.width !== Math.round(W * r) || cv.height !== Math.round(H * r)) { cv.width = Math.round(W * r); cv.height = Math.round(H * r); }
    const x = cv.getContext("2d"), C = this.colors(), B = this.bars, N = B.length, P = this.P; x.setTransform(r, 0, 0, r, 0, 0); x.clearRect(0, 0, W, H); if (N < 2) { this.q(".lc-ohlc").innerHTML = ""; return; }
    const font = (w = 400) => `${w} 11px ${C.font}`; x.font = font(600);
    const tf = this.sec, AX = Math.ceil(x.measureText(fp(B[N - 1].c * 1.1, this.dp(B[N - 1].c))).width) + 18, TH = 24, RH = P.on.rsi ? Math.min(96, H * 0.2) : 0, PW = W - AX, PH = H - TH - RH, bw = this.bw;
    const iEnd = N - 1 - this.off, X = i => PW - 14 - bw / 2 - (iEnd - i) * bw, a = Math.max(0, Math.floor(iEnd - (PW - 14) / bw)), b = Math.min(N - 1, Math.ceil(iEnd + 14 / bw));
    const L = Object.keys(LINES).filter(k => P.on[k] && !(k === "vwap" && tf > 3600)).map(k => [k, LINES[k][2](B)]);
    let lo = Infinity, hi = -Infinity, li = a, hii = a, mv = 0;
    for (let i = a; i <= b; i++) { const y = B[i], yl = P.type === "line" ? y.c : y.l, yh = P.type === "line" ? y.c : y.h; if (yl < lo) { lo = yl; li = i; } if (yh > hi) { hi = yh; hii = i; } mv = Math.max(mv, y.v); }
    const rawLo = lo, rawHi = hi, span = hi - lo || hi * 0.01;
    // a far-away average shouldn't flatten the candles: it may stretch the scale by at most 35%
    for (const [, v] of L) for (let i = a; i <= b; i++) if (v[i] != null) { if (v[i] < lo && v[i] > rawLo - span * 0.35) lo = v[i]; if (v[i] > hi && v[i] < rawHi + span * 0.35) hi = v[i]; }
    const f = P.log && lo > 0 ? Math.log : v => v, inv = P.log && lo > 0 ? Math.exp : v => v, f0 = f(lo), f1 = f(hi), top = Math.max(46, this.q(".lc-ohlc").offsetHeight + 26), bot = P.on.vol ? PH * 0.17 : 18;
    const Y = v => top + (f1 - f(v)) / (f1 - f0 || 1) * (PH - top - bot), Yi = y => inv(f1 - (y - top) / (PH - top - bot) * (f1 - f0 || 1));
    const tagY = Math.max(10, Math.min(PH - 22, Y(B[N - 1].c))) + 6, pxD = this.dp(B[N - 1].c), hline = (y, c, d) => { x.strokeStyle = c; x.setLineDash(d || []); x.beginPath(); x.moveTo(0, Math.round(y) + .5); x.lineTo(PW, Math.round(y) + .5); x.stroke(); x.setLineDash([]); };
    x.lineWidth = 1; x.textBaseline = "middle"; x.font = font();
    // price grid on round numbers
    const vT = Yi(0), vB = Yi(PH), raw = (vT - vB) / Math.max(3, PH / 62), e = 10 ** Math.floor(Math.log10(raw)), st = [1, 2, 2.5, 5, 10].map(m => m * e).find(m => m >= raw), td = Math.min(12, Math.max(0, -Math.floor(Math.log10(st) + 1e-9) + (Math.abs(st / e - 2.5) < .01 ? 1 : 0)));
    for (let v = Math.ceil(vB / st) * st; v < vT; v += st) { const y = Y(v); if (y < 10 || y > PH - 6 || v <= 0) continue; hline(y, C.line); if (Math.abs(y - tagY) < 24) continue; x.fillStyle = C.mut; x.fillText(fp(v, td), PW + 8, y); }
    // time grid on round times
    const day = tf >= 86400, steps = day ? [["d", 1], ["d", 7], ["m", 1], ["m", 3], ["m", 6], ["y", 1], ["y", 2]] : [5, 15, 30, 60, 180, 360, 720, 1440, 2880, 10080, 43200].map(m => ["n", m]);
    const days = s => s[0] === "n" ? s[1] / 1440 : s[0] === "d" ? s[1] : s[0] === "m" ? s[1] * 30.4 : s[1] * 365;
    const sp = steps.find(s => days(s) * 86400 / tf * bw >= 84) || steps[steps.length - 1], oz = t => day ? 0 : -new Date(t * 1000).getTimezoneOffset() * 60;
    const key = t => { if (sp[0] === "n") return Math.floor((t + oz(t)) / (sp[1] * 60)); const d = new Date(t * 1000), m = d.getUTCFullYear() * 12 + d.getUTCMonth(); return sp[0] === "d" ? Math.floor((t - 345600) / 86400 / sp[1]) : Math.floor(m / (sp[0] === "y" ? sp[1] * 12 : sp[1])); };
    const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    x.textAlign = "center"; let lx = -99;
    for (let i = Math.max(1, a); i <= b; i++) if (key(B[i].t) !== key(B[i - 1].t)) { const cx = X(i); if (cx < 30 || cx > PW - 26 || cx - lx < 58) continue; lx = cx;
      const d = new Date((B[i].t + oz(B[i].t)) * 1000), dm = `${MON[d.getUTCMonth()]} ${d.getUTCDate()}`, prev = new Date((B[i - 1].t + oz(B[i - 1].t)) * 1000), newDay = d.getUTCDate() !== prev.getUTCDate();
      const t = day ? (days(sp) >= 365 ? "" + d.getUTCFullYear() : days(sp) >= 28 ? (d.getUTCMonth() < days(sp) / 31 ? "" + d.getUTCFullYear() : MON[d.getUTCMonth()]) : dm) : newDay ? dm : `${d.getUTCHours()}:${String(d.getUTCMinutes()).padStart(2, "0")}`;
      x.strokeStyle = C.line; x.beginPath(); x.moveTo(Math.round(cx) + .5, 0); x.lineTo(Math.round(cx) + .5, H - TH); x.stroke(); x.font = font(newDay && !day ? 600 : 400); x.fillStyle = newDay && !day ? C.txt : C.mut; x.fillText(t, cx, H - TH / 2); }
    x.textAlign = "left"; x.font = font();
    x.save(); x.beginPath(); x.rect(0, 0, PW, H - TH); x.clip();
    const w = Math.max(1, bw >= 4 ? Math.round(bw * 0.72) : bw * 0.8);
    if (P.on.vol && mv) { x.globalAlpha = .28; for (let i = a; i <= b; i++) { const h = B[i].v / mv * PH * 0.15; x.fillStyle = B[i].c >= B[i].o ? C.up : C.dn; x.fillRect(X(i) - w / 2, PH - h, w, h); } x.globalAlpha = 1; }
    if (P.type === "line") {
      const c = B[b].c >= B[a].c ? C.up : C.dn, path = () => { x.beginPath(); for (let i = a; i <= b; i++) i === a ? x.moveTo(X(i), Y(B[i].c)) : x.lineTo(X(i), Y(B[i].c)); };
      path(); x.lineTo(X(b), PH); x.lineTo(X(a), PH); x.closePath(); const g = x.createLinearGradient(0, top, 0, PH); g.addColorStop(0, c); g.addColorStop(1, "transparent"); x.globalAlpha = .2; x.fillStyle = g; x.fill(); x.globalAlpha = 1;
      path(); x.strokeStyle = c; x.lineWidth = 2; x.lineJoin = "round"; x.stroke(); x.lineWidth = 1;
    } else for (let i = a; i <= b; i++) { const y = B[i], c = y.c >= y.o ? C.up : C.dn, cx = X(i), y0 = Y(Math.max(y.o, y.c)), y1 = Y(Math.min(y.o, y.c)); x.fillStyle = c;
      x.fillRect(Math.round(cx - .5), Y(y.h), 1, Math.max(1, Y(y.l) - Y(y.h))); if (bw >= 2.5) x.fillRect(Math.round(cx - w / 2), y0, w, Math.max(1, y1 - y0)); }
    for (const [k, v] of L) { x.strokeStyle = LINES[k][1]; x.lineWidth = 1.5; if (k === "vwap") x.setLineDash([5, 4]); x.beginPath(); let pen = false; x.save(); x.beginPath(); x.rect(0, 0, PW, PH); x.clip(); x.beginPath();
      for (let i = a; i <= b; i++) { if (v[i] == null) { pen = false; continue; } const brk = k === "vwap" && i && Math.floor(B[i].t / 86400) !== Math.floor(B[i - 1].t / 86400); pen && !brk ? x.lineTo(X(i), Y(v[i])) : x.moveTo(X(i), Y(v[i])); pen = true; } x.stroke(); x.restore(); x.setLineDash([]); x.lineWidth = 1; }
    // highest and lowest point on screen
    if (b - a > 15) { x.fillStyle = C.mut; for (const [i, v, dy] of [[hii, rawHi, -8], [li, rawLo, 10]]) { const cx = X(i), right = cx > PW / 2, t = (dy < 0 ? "High " : "Low ") + fp(v, pxD); x.textAlign = right ? "right" : "left"; x.fillText(t, cx + (right ? -6 : 6), Y(v) + dy); } x.textAlign = "left"; }
    let rs = null;
    if (RH) { rs = rsi(B.map(y => y.c)); const t0 = PH + 6, YR = v => t0 + (100 - v) / 100 * (RH - 8); hline(PH, C.line); hline(YR(70), C.line, [3, 3]); hline(YR(30), C.line, [3, 3]);
      x.strokeStyle = "#c084fc"; x.lineWidth = 1.4; x.beginPath(); let pen = false; for (let i = a; i <= b; i++) { if (rs[i] == null) continue; pen ? x.lineTo(X(i), YR(rs[i])) : x.moveTo(X(i), YR(rs[i])); pen = true; } x.stroke(); x.lineWidth = 1; x.restore(); x.fillStyle = C.mut; x.fillText("70", PW + 8, YR(70)); x.fillText("30", PW + 8, YR(30)); }
    else x.restore();
    hline(H - TH, C.line); x.beginPath(); x.moveTo(PW + .5, 0); x.lineTo(PW + .5, H - TH); x.strokeStyle = C.line; x.stroke();
    // live price tag with time left in this candle
    const l = B[N - 1], lc = l.c >= l.o ? C.up : C.dn, ly = Math.max(10, Math.min(PH - 22, Y(l.c))), left = Math.max(0, Math.round(bucket(Date.now() / 1000, tf) + tf - Date.now() / 1000));
    const cd = left >= 86400 ? `${Math.floor(left / 86400)}d ${Math.floor(left % 86400 / 3600)}h` : left >= 3600 ? `${Math.floor(left / 3600)}:${String(Math.floor(left % 3600 / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}` : `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
    if (Y(l.c) > 0 && Y(l.c) < PH) hline(Y(l.c), lc, [2, 3]);
    x.fillStyle = lc; x.fillRect(PW + 1, ly - 10, AX - 1, 33); x.fillStyle = "#06120e"; x.font = font(700); x.fillText(fp(l.c, pxD), PW + 8, ly); x.font = font(); x.fillText(cd, PW + 8, ly + 14);
    // crosshair
    let i = N - 1; const h = this.hover;
    if (h && h.x < PW && h.y < H - TH) { i = Math.max(a, Math.min(b, Math.round(iEnd - (PW - 14 - bw / 2 - h.x) / bw))); const cx = X(i);
      x.strokeStyle = C.mut; x.setLineDash([4, 4]); x.beginPath(); x.moveTo(Math.round(cx) + .5, 0); x.lineTo(Math.round(cx) + .5, H - TH); x.stroke(); x.setLineDash([]);
      const tag = (t, tx, ty, tw) => { x.fillStyle = C.txt; x.fillRect(tx, ty - 10, tw, 20); x.fillStyle = C.bg; x.font = font(600); x.fillText(t, tx + 7, ty); };
      if (h.y < PH) { hline(h.y, C.mut, [4, 4]); tag(fp(Yi(h.y), pxD), PW + 1, h.y, AX - 1); }
      const d = new Date(B[i].t * 1000), t = d.toLocaleString("en-US", day ? { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" } : { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }); x.font = font(600); const tw = x.measureText(t).width + 14; tag(t, Math.max(0, Math.min(PW - tw, cx - tw / 2)), H - TH / 2, tw); }
    const y = B[i], ch = i ? (y.c / B[i - 1].c - 1) * 100 : 0, cl = ch >= 0 ? "up" : "down";
    this.q(".lc-ohlc").innerHTML = `<span>O <b>${fp(y.o, pxD)}</b></span><span>H <b>${fp(y.h, pxD)}</b></span><span>L <b>${fp(y.l, pxD)}</b></span><span>C <b>${fp(y.c, pxD)}</b></span><span class="${cl}">${pc(ch)}</span>${this.src === "cg" ? "" : `<span>Vol <b>${big(y.v)}</b></span>`}<br>`
      + L.map(([k, v]) => `<span style="color:${LINES[k][1]}">${LINES[k][0]} ${fp(v[i], pxD)}</span>`).join("") + (rs ? `<span style="color:#c084fc">RSI ${rs[i] == null ? "–" : rs[i].toFixed(0)}</span>` : "");
    this.q(".lc-latest").hidden = this.off < 5;
  }
  destroy() {
    this.dead = true; this.gen++; cbOn.delete(this.onCb); hlOn.delete(this.onHl); gtOn.delete(this.onGt); gt.listeners.delete(this.onUp); gt.del("chart"); useGt("chart", []); cb.listeners.delete(this.onUp); hl.listeners.delete(this.onUp); cb.del("chart"); hl.del("c1"); hl.del("c2"); useCtx("chart", []);
    clearInterval(this.tick); clearInterval(this.statT); clearTimeout(this.raf); clearTimeout(this.ft); this.ro.disconnect(); this.mo.disconnect(); document.removeEventListener("click", this.docClick); this.host.innerHTML = "";
  }
}
function mount(host, sym, opts = {}) { if (cur && cur.host === host && cur.sym === sym) return cur; unmount(); return cur = new Chart(host, sym, opts); }
function unmount() { if (cur) { const c = cur; cur = null; c.destroy(); } }
window.CCX = { mount, unmount, feed, live, hist, perps, runs, get chart() { return cur; } };
})();

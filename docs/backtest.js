// Perp backtester (#backtest). Runs in the visitor's browser on Hyperliquid's public API (no key, no Cloudflare Functions).
// Daily bars; every decision uses data up to that day's close and is acted on at that close; costs = fee + slippage per side;
// real hourly funding (positive rate = longs pay shorts); liquidation checked against each day's high/low.
// Loaded on demand by the page (btShow in dashboard_template.html), which provides $ and esc.
(() => {
"use strict";
const API = "https://api.hyperliquid.xyz/info", DAY = 864e5, HOUR = 36e5, WIN = 500 * HOUR;
const SPOT_HEDGE = { HYPE: "HYPE", BTC: "UBTC", ETH: "UETH", SOL: "USOL", ZEC: "UZEC" };   // spot markets deep enough to hedge with
const SPOT_FEE = 0.0007;
const ST = { meta: null, bars: {}, runs: 0, last: null, busy: false };

// ---------- data ----------
const sleep = ms => new Promise(r => setTimeout(r, ms));
// Hyperliquid limits requests per connection, and the visitor may be trading from the same one: at most one request
// every 400 ms from this page, and long, growing pauses when Hyperliquid says "slow down" (429).
let nextAt = 0, onWait = null;
async function hl(body) {
  for (let k = 0; ; k++) {
    const wait = nextAt - Date.now(); nextAt = Math.max(Date.now(), nextAt) + 400;
    if (wait > 0) await sleep(wait);
    let r;
    try { r = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }); }
    catch (e) { r = null; }                                  // a 429 can arrive without CORS headers and look like a network error
    if (r && r.ok) return r.json();
    if (k >= 4) throw new Error(r && r.status !== 429 ? `Hyperliquid answered ${r.status}. Try again later.` :
      "Hyperliquid is limiting requests from your connection. Wait a minute, then run again (data already loaded is kept).");
    const pause = 5000 * 2 ** k; nextAt = Date.now() + pause;
    onWait?.(Math.round(pause / 1000));
    await sleep(pause);
  }
}
async function loadMeta() {
  if (ST.meta) return ST.meta;
  const [main, xyz] = await Promise.all([hl({ type: "metaAndAssetCtxs" }), hl({ type: "metaAndAssetCtxs", dex: "xyz" }).catch(() => null)]);
  const out = [];
  for (const [res, dex] of [[main, ""], [xyz, "xyz"]]) {
    if (!res) continue;
    res[0].universe.forEach((u, i) => {
      const c = res[1][i] || {};
      out.push({ name: u.name, label: u.name.replace(/^xyz:/, ""), dex, maxLev: u.maxLeverage || 3, delisted: !!u.isDelisted,
        vol: +c.dayNtlVlm || 0, fund: +c.funding || 0, px: +c.markPx || 0 });
    });
  }
  out.sort((a, b) => b.vol - a.vol);
  return (ST.meta = out);
}
async function loadBars(coin) {
  if (ST.bars[coin]) return ST.bars[coin];
  const now = Date.now();
  const rows = await hl({ type: "candleSnapshot", req: { coin, interval: "1d", startTime: now - 4900 * DAY, endTime: now } });
  const bars = rows.filter(r => r.t + DAY <= now).map(r => ({ t: r.t, o: +r.o, h: +r.h, l: +r.l, c: +r.c }));  // completed days only
  return (ST.bars[coin] = bars);
}
// First funding payment = the day the market started trading on Hyperliquid (candles can start earlier, from reference prices).
async function firstFunding(coin) {
  const key = "cc-bt-ff1:" + coin;
  const c = +localStorage.getItem(key);
  if (c) return c;
  const rows = await hl({ type: "fundingHistory", coin, startTime: 0 });
  const t = rows.length ? rows[0].time : Date.now();
  try { localStorage.setItem(key, t); } catch (e) {}
  return t;
}
// Funding: fetched in fixed 500-hour windows; finished windows are kept in localStorage as daily sums (they never change).
async function loadFunding(coin, from, to, progress) {
  const key = "cc-bt-f1:" + coin;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(key) || "{}"); } catch (e) {}
  const ks = [];
  for (let k = Math.floor(from / WIN); k <= Math.floor(to / WIN); k++) if (!store[k]) ks.push(k);
  let done = 0;
  const one = async k => {
    const rows = await hl({ type: "fundingHistory", coin, startTime: k * WIN, endTime: k * WIN + WIN - 1 });
    const d = {};
    for (const r of rows) { const day = Math.floor((r.time - 1) / DAY) * DAY; d[day] = (d[day] || 0) + +r.fundingRate; }  // a payment at 00:00 belongs to the day before
    if (k * WIN + WIN < Date.now() - HOUR) store[k] = d; else store["cur"] = d;
    progress?.(++done, ks.length);
    return [k, d];
  };
  const fresh = {};
  let cur;
  try {
    for (let i = 0; i < ks.length; i += 2) for (const [k, d] of await Promise.all(ks.slice(i, i + 2).map(one))) fresh[k] = d;
  } finally {                                                // keep finished windows even if a later request fails
    cur = store["cur"]; delete store["cur"];
    try { localStorage.setItem(key, JSON.stringify(store)); } catch (e) {}
  }
  const out = {};
  for (let k = Math.floor(from / WIN); k <= Math.floor(to / WIN); k++) {
    const d = store[k] || fresh[k] || (k === Math.floor(Date.now() / WIN) ? cur : null) || {};
    for (const day in d) out[day] = (out[day] || 0) + d[day];
  }
  return out;
}

// ---------- strategies: sig[i] = position held from close i to close i+1 (1 long, -1 short, 0 cash) ----------
const MODES = { lc: [1, 0], ls: [1, -1], sc: [0, -1] };
const STRATS = {
  hold: { name: "Buy and hold", desc: "Long the whole time. The yardstick every other rule should beat.", params: [] },
  short: { name: "Short and hold", desc: "Short the whole time: a bet that the price keeps falling.", params: [] },
  trend: { name: "Trend (moving averages)", desc: "Long when the fast average is above the slow one, otherwise short or in cash. Fast = 1 means the price itself.",
    params: [["fast", "Fast average (days)", 1, 1, 200], ["slow", "Slow average (days)", 50, 2, 400], ["mode", "Positions", "lc"]] },
  breakout: { name: "Breakout (channel)", desc: "Enter when the close breaks the highest (or lowest) close of the last N days; exit when it crosses the M-day low (or high).",
    params: [["n", "Entry channel (days)", 20, 2, 200], ["m", "Exit channel (days)", 10, 2, 200], ["mode", "Positions", "lc"]] },
  event: { name: "Big move: fade or follow", desc: "After a drop or a rise of X% within K days, trade against it (fade) or with it (follow) and hold for H days.",
    params: [["trig", "Trigger", "drop"], ["x", "Move size (%)", 20, 1, 95], ["k", "Within (days)", 3, 1, 60], ["act", "Then", "fade"], ["hold", "Hold (days)", 3, 1, 120]] },
  dying: { name: "Short fading coins", desc: "Short only while the price is at least X% below its highest close so far AND below its N-day average; otherwise cash.",
    params: [["x", "Below its high by (%)", 60, 5, 99], ["ma", "Average (days)", 50, 2, 300]] },
  carry: { name: "Funding carry (hedged)", desc: "Buy the coin on spot and short the same amount on the perp. Price moves cancel; you collect funding while longs pay shorts.",
    params: [["filt", "Hold when", "always"], ["thr", "7-day funding above (%/yr)", 5, -100, 500]] },
};
const SELECTS = {
  mode: [["lc", "Long or cash"], ["ls", "Long or short"], ["sc", "Short or cash"]],
  trig: [["drop", "Drop"], ["rise", "Rise"]],
  act: [["fade", "Fade it (bet on a reversal)"], ["follow", "Follow it"]],
  filt: [["always", "Always"], ["fund", "7-day funding is above a level"]],
};
function signals(bars, s, p, fund) {
  const n = bars.length, c = bars.map(b => b.c), sig = new Array(n).fill(0);
  const cs = [0]; for (const x of c) cs.push(cs[cs.length - 1] + x);
  const ma = (i, len) => i >= len - 1 ? (cs[i + 1] - cs[i + 1 - len]) / len : null;
  const hiLo = (i, len) => { let h = -Infinity, l = Infinity; for (let j = Math.max(0, i - len); j < i; j++) { h = Math.max(h, c[j]); l = Math.min(l, c[j]); } return [h, l]; };
  if (s === "hold") sig.fill(1);
  else if (s === "short") sig.fill(-1);
  else if (s === "trend") {
    const [up, dn] = MODES[p.mode];
    for (let i = 0; i < n; i++) { const f = ma(i, p.fast), sl = ma(i, p.slow); sig[i] = f == null || sl == null ? 0 : f > sl ? up : dn; }
  } else if (s === "breakout") {
    const [up, dn] = MODES[p.mode]; let pos = 0;
    for (let i = 0; i < n; i++) {
      if (i < p.n) { sig[i] = 0; continue; }
      const [hn, ln] = hiLo(i, p.n), [hm, lm] = hiLo(i, p.m);
      if (pos === 1 && c[i] < lm) pos = 0;
      if (pos === -1 && c[i] > hm) pos = 0;
      if (c[i] > hn && up) pos = 1; else if (c[i] < ln && dn) pos = -1;
      sig[i] = pos;
    }
  } else if (s === "event") {
    let until = -1, side = 0;
    for (let i = p.k; i < n; i++) {
      if (i > until) {
        const mv = c[i] / c[i - p.k] - 1;
        const hit = p.trig === "drop" ? mv <= -p.x / 100 : mv >= p.x / 100;
        if (hit) { const dir = p.trig === "drop" ? -1 : 1; side = p.act === "fade" ? -dir : dir; until = i + p.hold - 1; }
      }
      sig[i] = i <= until ? side : 0;
    }
  } else if (s === "dying") {
    let high = 0;
    for (let i = 0; i < n; i++) { high = Math.max(high, c[i]); const m = ma(i, p.ma); sig[i] = m != null && c[i] <= high * (1 - p.x / 100) && c[i] < m ? -1 : 0; }
  } else if (s === "carry") {
    for (let i = 0; i < n; i++) {
      if (p.filt === "always") { sig[i] = -1; continue; }
      let sum = 0, cnt = 0;
      for (let j = 0; j < 7; j++) { const v = fund[bars[i].t - j * DAY]; if (v != null) { sum += v; cnt++; } }
      sig[i] = cnt >= 5 && (sum / cnt) * 365 * 100 > p.thr ? -1 : 0;
    }
  }
  return sig;
}

// ---------- simulation ----------
// Directional: on entry, position = leverage x equity; the coin amount then stays fixed until the next change.
// Carry: spot N + perp short N with margin N/lev (capital = N + N/lev). Both legs are resized to keep N = equity x lev/(lev+1)
// whenever they drift more than 10% (cost charged on the change), like a bot would. If one day's high is enough to liquidate the
// short, its remaining margin is lost and the hedge is reopened at the close.
// Directional liquidation: equity at the day's worst price <= maintenance margin (half the initial margin at the market's
// max leverage) -> the account is wiped out and the test continues flat at zero.
function simulate(bars, fund, sig, o, i0, i1) {
  const cost = o.fee + o.slip, mmr = 1 / (2 * o.maxLev), carry = o.strat === "carry";
  let eq = o.capital, side = 0, units = 0, entryPx = 0, entryT = 0, entryEq = 0, tFund = 0;
  let fees = 0, funding = 0, liq = null, liqN = 0, inDays = 0, dead = false;
  const curve = [{ t: bars[i0].t, v: eq, pos: 0 }], trades = [];
  const closeTrade = (i, px, why) => {
    const c = units * px * (carry ? cost + o.slip + SPOT_FEE : cost);
    eq -= c; fees += c;
    trades.push({ side, from: entryT, to: bars[i].t, inPx: entryPx, outPx: px, ret: (eq - entryEq) / entryEq, fund: tFund, why });
    side = 0; units = 0;
  };
  for (let i = i0; i < i1; i++) {
    const b = bars[i], nx = bars[i + 1], want = dead ? 0 : sig[i];
    if (dead) { curve.push({ t: nx.t, v: eq, pos: 0 }); continue; }
    if (want !== side) {
      if (side !== 0) closeTrade(i, b.c, "signal");
      if (want !== 0 && eq > 0) {
        const notional = carry ? eq * o.lev / (o.lev + 1) : eq * o.lev;
        units = notional / b.c;
        const c = notional * (carry ? cost + o.slip + SPOT_FEE : cost);
        eq -= c; fees += c; side = want; entryPx = b.c; entryT = b.t; entryEq = eq + c; tFund = 0;
      }
    }
    if (side !== 0) {
      inDays++;
      const f = fund[nx.t] || 0;
      if (carry) {
        const N = units * b.c, up = nx.h / b.c - 1;
        if (up * N >= N / o.lev - N * (1 + up) * mmr) {         // a one-day spike liquidates the short; the spot leg gained the same
          const c = N * (1 + up) * (mmr + cost) + N * cost;     // lost margin remainder + exit + re-entry costs
          eq -= c; fees += N * (1 + up) * cost + N * cost; liqN++; if (!liq) liq = { t: nx.t, px: nx.h, carry: true };
        }
        const pay = N * f; eq += pay; funding += pay; tFund += pay;   // the short receives positive funding
        const target = eq * o.lev / (o.lev + 1), cur = units * nx.c;
        if (Math.abs(cur / target - 1) > 0.1) { const c = Math.abs(target - cur) * (cost + o.slip + SPOT_FEE); eq -= c; fees += c; units = target / nx.c; }
      } else {
        const worst = side > 0 ? nx.l : nx.h, eqWorst = eq + side * units * (worst - b.c);
        if (eqWorst <= units * worst * mmr) {
          liq = { t: nx.t, px: worst }; eq = 0; dead = true;
          trades.push({ side, from: entryT, to: nx.t, inPx: entryPx, outPx: worst, ret: -1, fund: tFund, why: "liquidated" });
          side = 0; units = 0; curve.push({ t: nx.t, v: 0, pos: 0 }); continue;
        }
        const pay = -side * units * b.c * f;
        eq += side * units * (nx.c - b.c) + pay; funding += pay; tFund += pay;
      }
    }
    curve.push({ t: nx.t, v: eq, pos: side });
  }
  if (side !== 0 && !liq) { closeTrade(i1, bars[i1].c, "end"); trades[trades.length - 1].open = true; curve[curve.length - 1].v = eq; }
  return { curve, trades, fees, funding, liq, liqN, inDays, days: i1 - i0 };
}
function stats(r, capital) {
  const v = r.curve.map(x => x.v), n = v.length - 1, end = v[n];
  const rets = []; for (let i = 1; i <= n; i++) rets.push(v[i - 1] > 0 ? v[i] / v[i - 1] - 1 : 0);
  let pk = v[0], dd = 0, ddT = r.curve[0].t; for (let i = 0; i <= n; i++) { pk = Math.max(pk, v[i]); const d = pk > 0 ? v[i] / pk - 1 : 0; if (d < dd) { dd = d; ddT = r.curve[i].t; } }
  let wk = 0; for (let i = 7; i <= n; i++) if (v[i - 7] > 0) wk = Math.min(wk, v[i] / v[i - 7] - 1);
  const mean = rets.reduce((a, b) => a + b, 0) / (rets.length || 1);
  const sd = Math.sqrt(rets.reduce((a, b) => a + (b - mean) ** 2, 0) / (rets.length || 1));
  const closed = r.trades.filter(t => t.why !== "end" || t.open);
  const wins = closed.filter(t => t.ret > 0).length;
  return {
    end, total: end / capital - 1, cagr: end > 0 && n > 0 ? (end / capital) ** (365 / n) - 1 : -1, dd, ddT, worstDay: Math.min(0, ...rets), worstWeek: wk,
    sharpe: sd ? mean / sd * Math.sqrt(365) : 0, trades: closed.length, winRate: closed.length ? wins / closed.length : 0,
    exposure: r.days ? r.inDays / r.days : 0, fees: r.fees, funding: r.funding, liq: r.liq, liqN: r.liqN,
  };
}

// ---------- formatting ----------
const fU = v => { const d = Math.abs(v) >= 100 ? 0 : 2; return (v < 0 ? "−$" : "$") + Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }); };
const fP = (v, d = 1) => v == null || !isFinite(v) ? "–" : (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v * 100).toFixed(d) + "%";
const fD = t => new Date(t).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
const fPx = v => v >= 1000 ? v.toLocaleString("en-US", { maximumFractionDigits: 0 }) : v >= 1 ? v.toFixed(2) : v.toPrecision(4);
const cls = v => v > 0 ? "up" : v < 0 ? "down" : "";

// ---------- page ----------
const PRESETS = [
  ["HYPE funding carry", { c: "HYPE", s: "carry", lev: 2, per: "all" }],
  ["BTC trend, 50-day", { c: "BTC", s: "trend", fast: 1, slow: 50, mode: "lc", per: "all" }],
  ["ETH trend, 40-day", { c: "ETH", s: "trend", fast: 1, slow: 40, mode: "lc", per: "all" }],
  ["Short TRUMP from listing", { c: "TRUMP", s: "short", per: "all" }],
  ["Short fading memes: PNUT", { c: "PNUT", s: "dying", x: 60, ma: 50, per: "all" }],
  ["Buy 20% dips in SOL", { c: "SOL", s: "event", trig: "drop", x: 20, k: 3, act: "fade", hold: 3, per: "all" }],
  ["BTC breakout 20/10", { c: "BTC", s: "breakout", n: 20, m: 10, mode: "ls", per: "all" }],
];
const DEF = { c: "HYPE", s: "trend", lev: 1, per: "1y", cap: 1000, fee: "", slip: "", from: "", to: "" };
let F = {};   // current form state

function parseHash(arg) {
  const q = {}; new URLSearchParams(arg || "").forEach((v, k) => { q[k] = v; });
  return q;
}
function stateFromForm() {
  const q = { c: $("bt-coin").value, s: $("bt-strat").value, lev: $("bt-lev").value, per: F.per, cap: $("bt-cap").value };
  if ($("bt-fee").value) q.fee = $("bt-fee").value;
  if ($("bt-slip").value) q.slip = $("bt-slip").value;
  if (F.per === "custom") { q.from = $("bt-from").value; q.to = $("bt-to").value; }
  for (const [k] of STRATS[q.s].params) { const el = $("bt-p-" + k); if (el) q[k] = el.value; }
  return q;
}
function coinInfo(name) { return (ST.meta || []).find(m => m.name === name); }
function autoSlip(m) { const v = m?.vol || 0; return v >= 2e8 ? 0.01 : v >= 2e7 ? 0.03 : v >= 2e6 ? 0.1 : 0.3; }
function autoFee(m) { return m?.dex ? 0.09 : 0.045; }

function shell() {
  const root = $("bt-root");
  if (root.dataset.ready) return;
  root.dataset.ready = 1;
  root.innerHTML = `
  <div class="bt-presets"><span>Try:</span>${PRESETS.map((p, i) => `<button data-i="${i}">${esc(p[0])}</button>`).join("")}</div>
  <div class="bt-grid">
    <form class="card bt-form" id="bt-form" autocomplete="off">
      <label>Market<select id="bt-coin" class="eq-sel"><option>Loading markets…</option></select></label>
      <div class="bt-mkt" id="bt-mkt"></div>
      <label>Strategy<select id="bt-strat" class="eq-sel">${Object.entries(STRATS).map(([k, s]) => `<option value="${k}">${esc(s.name)}</option>`).join("")}</select></label>
      <p class="bt-desc" id="bt-desc"></p>
      <div id="bt-params" class="bt-params"></div>
      <label>Leverage <b id="bt-lev-v">1x</b><input type="range" id="bt-lev" min="1" max="10" step="0.5" value="1"></label>
      <div class="bt-lab">Period</div>
      <div class="seg bt-per" id="bt-per">${[["3m", "3M"], ["6m", "6M"], ["1y", "1Y"], ["2y", "2Y"], ["all", "All"], ["custom", "Dates"]].map(([k, l]) => `<button type="button" data-p="${k}">${l}</button>`).join("")}</div>
      <div class="bt-dates" id="bt-dates" hidden><input type="date" id="bt-from" class="eq-sel"><input type="date" id="bt-to" class="eq-sel"></div>
      <div class="bt-row3">
        <label>Starting $<input id="bt-cap" class="eq-sel" type="number" min="10" step="10" value="1000"></label>
        <label>Fee %/side<input id="bt-fee" class="eq-sel" type="number" min="0" step="0.005" placeholder="0.045"></label>
        <label>Slippage %<input id="bt-slip" class="eq-sel" type="number" min="0" step="0.01" placeholder="auto"></label>
      </div>
      <button class="bt-run" id="bt-run" type="submit">Run backtest</button>
      <div class="bt-status" id="bt-status" aria-live="polite"></div>
    </form>
    <div class="bt-out" id="bt-out"><div class="card bt-empty">Pick a market and a strategy, then run it. Results include trading fees, slippage and the funding Hyperliquid actually charged.</div></div>
  </div>
  <div class="card bt-about">
    <h2>How this works</h2>
    <ul>
      <li><b>Prices and funding are Hyperliquid's own:</b> daily candles and every hourly funding payment, loaded from Hyperliquid's public data in your browser.</li>
      <li><b>No look-ahead:</b> each decision uses only data up to that day's close, and the trade happens at that close.</li>
      <li><b>Costs:</b> fee and slippage on every entry and exit (slippage is set from the market's daily volume unless you enter one). Funding is paid or received every day you hold a position.</li>
      <li><b>Liquidation:</b> checked against each day's high and low. If the account would hit maintenance margin, the test stops: the money is gone.</li>
      <li><b>Position size:</b> leverage × your account when the trade opens; the coin amount stays fixed until the next signal.</li>
      <li><b>Funding carry</b> assumes a spot purchase of the same coin on Hyperliquid (available for HYPE, BTC, ETH, SOL and ZEC) and tops up the short's margin after every 20% rise.</li>
    </ul>
    <h2>What our own tests found</h2>
    <p class="bt-find">We ran over 500 versions of these rules on 2020-2026 data, judging each on years it wasn't tuned on. Two held up: <b>funding carry on BTC, ETH and HYPE</b> (about 4-7% a year, small drawdowns) and <b>daily trend on BTC and ETH</b> (fewer losses than holding, still deep drawdowns). Short-term rules (5- and 15-minute setups, opening-range breakouts, candle-streak reversals, grids) lost money after costs. Memecoin strategies swung between huge gains in one period and 70-100% losses in the next.</p>
    <p class="note">Past results don't predict future returns. This is a research tool, not investment advice. Perpetual futures use leverage and can lose more quickly than you expect. Hyperliquid isn't available in every country, including the U.S.</p>
  </div>`;
  root.querySelector(".bt-presets").addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    apply({ ...DEF, ...PRESETS[+b.dataset.i][1] }); run();
  });
  $("bt-strat").addEventListener("change", () => { drawParams({}); });
  $("bt-coin").addEventListener("change", () => { coinNote(); clampLev(); });
  $("bt-lev").addEventListener("input", () => { $("bt-lev-v").textContent = $("bt-lev").value + "x"; });
  $("bt-per").addEventListener("click", e => { const b = e.target.closest("button"); if (b) setPer(b.dataset.p); });
  $("bt-form").addEventListener("submit", e => { e.preventDefault(); run(); });
}
function drawParams(q) {
  const s = $("bt-strat").value, st = STRATS[s];
  $("bt-desc").textContent = st.desc;
  $("bt-params").innerHTML = st.params.map(([k, label, def, min, max]) => {
    const v = q[k] ?? def;
    if (SELECTS[k]) return `<label>${esc(label)}<select id="bt-p-${k}" class="eq-sel">${SELECTS[k].map(([val, l]) => `<option value="${val}"${val === v ? " selected" : ""}>${esc(l)}</option>`).join("")}</select></label>`;
    return `<label>${esc(label)}<input id="bt-p-${k}" class="eq-sel" type="number" min="${min}" max="${max}" step="1" value="${esc(v)}"></label>`;
  }).join("");
  const filt = $("bt-p-filt");
  if (filt) { const sync = () => { $("bt-p-thr").closest("label").hidden = filt.value === "always"; }; filt.addEventListener("change", sync); sync(); }
  if (s === "carry" && +$("bt-lev").value > 3) { $("bt-lev").value = 2; $("bt-lev-v").textContent = "2x"; }
}
function setPer(p) {
  F.per = p;
  $("bt-per").querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.p === p));
  $("bt-dates").hidden = p !== "custom";
}
function clampLev() {
  const m = coinInfo($("bt-coin").value), max = Math.min(m?.maxLev || 10, 20);
  $("bt-lev").max = max; if (+$("bt-lev").value > max) $("bt-lev").value = max;
  $("bt-lev-v").textContent = $("bt-lev").value + "x";
}
function coinNote() {
  const m = coinInfo($("bt-coin").value);
  if (!m) { $("bt-mkt").innerHTML = ""; return; }
  $("bt-fee").placeholder = autoFee(m); $("bt-slip").placeholder = "auto";
  $("bt-mkt").innerHTML = m.delisted ? `<span class="down">Delisted: history only.</span>` :
    `<span>${fPx(m.px)}</span><span>Vol ${usd(m.vol)}/day</span><span>Funding ${fP(m.fund * 24 * 365)}/yr</span><span>Max ${m.maxLev}x</span><span>Auto slippage ${autoSlip(m)}%</span>`;
}
function fillCoins() {
  const sel = $("bt-coin"), cur = sel.value;
  const g = (lab, arr) => arr.length ? `<optgroup label="${lab}">${arr.map(m => `<option value="${esc(m.name)}">${esc(m.label)}${m.vol ? " · " + usd(m.vol) : ""}</option>`).join("")}</optgroup>` : "";
  const M = ST.meta;
  sel.innerHTML = g("Crypto", M.filter(m => !m.dex && !m.delisted)) + g("Stocks, indexes, commodities (xyz)", M.filter(m => m.dex && !m.delisted)) +
    g("Delisted crypto (history only)", M.filter(m => !m.dex && m.delisted).sort((a, b) => a.label.localeCompare(b.label)));
  if (cur && coinInfo(cur)) sel.value = cur;
}
function apply(q) {
  if (coinInfo(q.c)) $("bt-coin").value = q.c;
  $("bt-strat").value = STRATS[q.s] ? q.s : "trend";
  $("bt-lev").value = q.lev || 1;
  $("bt-cap").value = q.cap || 1000; $("bt-fee").value = q.fee || ""; $("bt-slip").value = q.slip || "";
  setPer(q.per || "1y");
  if (q.from) $("bt-from").value = q.from; if (q.to) $("bt-to").value = q.to;
  drawParams(q); coinNote(); clampLev();
}

async function run() {
  if (ST.busy) return;
  const q = stateFromForm(), m = coinInfo(q.c), st = STRATS[q.s];
  if (!m) return;
  ST.busy = true; $("bt-run").disabled = true;
  const status = t => { $("bt-status").textContent = t; };
  onWait = sec => status(`Hyperliquid asked us to slow down. Waiting ${sec} s…`);
  try {
    history.replaceState(null, "", "#backtest/" + new URLSearchParams(q).toString());
    status("Loading prices…");
    const bars = await loadBars(q.c);
    if (bars.length < 30) throw new Error("Not enough history for this market yet.");
    const last = bars[bars.length - 1].t;
    const listed = Math.floor(await firstFunding(q.c) / DAY) * DAY + DAY;   // first full day of trading on Hyperliquid
    let from = Math.max(bars[0].t, listed), to = last;
    const back = { "3m": 91, "6m": 182, "1y": 365, "2y": 730 }[q.per];
    if (back) from = Math.max(from, last - back * DAY);
    if (q.per === "custom") { if (q.from) from = Math.max(from, Date.parse(q.from)); if (q.to) to = Math.min(to, Date.parse(q.to)); }
    let i0 = bars.findIndex(b => b.t >= from), i1 = bars.length - 1;
    while (i1 > 0 && bars[i1].t > to) i1--;
    if (i0 < 0 || i1 - i0 < 10) throw new Error("Pick a longer period (at least 10 days of data).");
    const need = q.s === "carry" && q.filt === "fund" ? 8 * DAY : 0;
    const fund = await loadFunding(q.c, bars[i0].t - need, bars[i1].t + DAY, (d, n) => status(`Loading funding history ${d}/${n}…`));
    status("Running…");
    const p = {}; for (const [k, , def] of st.params) p[k] = SELECTS[k] ? (q[k] ?? def) : Math.max(1, +(q[k] ?? def) || def);
    if (q.s === "carry") p.thr = +(q.thr ?? 5);
    if (p.fast && p.slow && p.fast >= p.slow) throw new Error("The fast average must be shorter than the slow one.");
    const o = { capital: Math.max(10, +q.cap || 1000), lev: Math.max(1, +q.lev || 1), maxLev: m.maxLev, strat: q.s,
      fee: (q.fee !== undefined && q.fee !== "" ? +q.fee : autoFee(m)) / 100, slip: (q.slip !== undefined && q.slip !== "" ? +q.slip : autoSlip(m)) / 100 };
    const sig = signals(bars, q.s, p, fund);
    const res = simulate(bars, fund, sig, o, i0, i1);
    const bench = simulate(bars, fund, signals(bars, "hold", {}, fund), { ...o, lev: 1, strat: "hold" }, i0, i1);
    const mid = i0 + Math.floor((i1 - i0) / 2);
    const halves = [[i0, mid], [mid, i1]].map(([a, b]) => b - a >= 10 ? stats(simulate(bars, fund, sig, o, a, b), o.capital) : null);
    ST.runs++;
    ST.last = { q, m, o, res, fund, s: stats(res, o.capital), bench, b: stats(bench, o.capital), halves, from: bars[i0].t, to: bars[i1].t, bars, i0, i1 };
    render(ST.last);
    status("");
  } catch (e) {
    status(e.message || String(e));
  } finally { ST.busy = false; $("bt-run").disabled = false; }
}

function verdict(L) {
  const { s, b, halves, q, res } = L, out = [];
  if (s.liq && s.liq.carry) out.push(["warn", `The short leg would have been liquidated ${s.liqN === 1 ? "once" : s.liqN + " times"} (first on ${fD(s.liq.t)}, when the price spiked to ${fPx(s.liq.px)} within a day). The spot coins covered most of it, but the leftover margin and costs were lost. Lower leverage on the short avoids this.`]);
  else if (s.liq) out.push(["bad", `Liquidated on ${fD(s.liq.t)} at ${fPx(s.liq.px)}. At ${q.lev}x leverage the account was wiped out. Try lower leverage.`]);
  if (q.s === "carry") out.push([s.total > 0 ? "good" : "bad", `Earned ${fP(s.cagr)} a year with no bet on the price; the worst drop was ${fP(s.dd)}. Compare it with a savings rate, not with holding the coin.`]);
  else if (q.s !== "hold") {
    const diff = s.cagr - b.cagr;
    out.push([diff > 0 ? "good" : "bad", `${diff > 0 ? "Beat" : "Trailed"} simply holding the ${L.m.label} perp by ${fP(Math.abs(diff)).replace(/^[+−]/, "")} a year (${fP(s.cagr)} vs ${fP(b.cagr)}).`]);
  }
  if (halves[0] && halves[1]) {
    const [a, c] = halves.map(h => h.total);
    out.push(a > 0 && c > 0 ? ["good", "Made money in both halves of the period."] :
      a <= 0 && c <= 0 ? ["bad", "Lost money in both halves of the period."] :
      ["warn", `Only worked in the ${a > 0 ? "first" : "second"} half (${fP(a)} then ${fP(c)}). Results that depend on one stretch of time often don't repeat.`]);
  }
  if (q.s !== "hold" && q.s !== "short" && q.s !== "carry" && s.trades < 10) out.push(["warn", `Only ${s.trades} trade${s.trades === 1 ? "" : "s"}: too few to tell skill from luck.`]);
  if (s.dd < -0.5) out.push(["warn", `It fell ${fP(s.dd, 0).replace("−", "")} from its peak at the worst point (${fD(s.ddT)}). Few people stick with a strategy through that.`]);
  const gross = s.end - L.o.capital - s.funding + s.fees;
  if (q.s !== "carry" && Math.abs(s.funding) > 0.25 * Math.abs(gross) && Math.abs(s.funding) > 1) out.push([s.funding > 0 ? "good" : "warn", `Funding ${s.funding > 0 ? "added" : "cost"} ${fU(Math.abs(s.funding))}.`]);
  const before = s.end - L.o.capital + s.fees;            // profit before fees and slippage (funding included)
  if (s.fees > 1 && (before <= 0 || s.fees > 0.25 * before)) out.push(["warn", before > 0 ? `Fees and slippage cost ${fU(s.fees)}, ${Math.round(s.fees / before * 100)}% of the profit before costs.` : `Fees and slippage cost ${fU(s.fees)} on top of the losses.`]);
  if (q.s === "hold" && s.funding < 0 && -s.funding > 0.2 * L.o.capital) out.push(["warn", `Holding a perp long isn't the same as owning the coin: funding cost ${fU(-s.funding)} over this period. Owning ${L.m.label} on spot would have avoided it.`]);
  if (q.s === "carry" && !SPOT_HEDGE[L.m.label]) out.push(["warn", `Hyperliquid has no deep spot market for ${L.m.label}, so this assumes you hedge somewhere else.`]);
  if (ST.runs >= 8) out.push(["warn", `You've run ${ST.runs} tests in this session. Try enough settings and one will look good by luck: check the winner on a different period or coin.`]);
  return out;
}
function render(L) {
  const { s, b, res, m, o, halves } = L;
  const tile = (lab, val, sub, c = "") => `<div class="bt-k"><span>${lab}</span><b class="${c}">${val}</b>${sub ? `<small>${sub}</small>` : ""}</div>`;
  const carry = L.q.s === "carry";
  const posTxt = { 1: "long", "-1": carry ? "in the trade (spot bought, perp shorted)" : "short", 0: "cash" };
  const sigNow = L.q.s === "hold" || L.q.s === "short" ? null : posTxt[lastSignal(L)];
  $("bt-out").innerHTML = `
    <div class="card bt-head">
      <div><h2>${esc(m.label)} · ${esc(STRATS[L.q.s].name)}</h2><p>${fD(L.from)} to ${fD(L.to)} · ${o.lev}x · fee ${(o.fee * 100).toFixed(3)}% + slippage ${(o.slip * 100).toFixed(2)}% per side</p></div>
      <button class="bt-copy" id="bt-copy" type="button">Copy link</button>
    </div>
    <div class="bt-kpis">
      ${tile("Final value", fU(s.end), `from ${fU(o.capital)}`, cls(s.total))}
      ${tile("Total return", fP(s.total), `hold perp: ${fP(b.total)}`, cls(s.total))}
      ${tile("Per year", fP(s.cagr), `hold perp: ${fP(b.cagr)}`, cls(s.cagr))}
      ${tile("Worst drawdown", fP(s.dd), `hold perp: ${fP(b.dd)}`, "down")}
      ${tile("Worst week", fP(s.worstWeek), `worst day ${fP(s.worstDay)}`, s.worstWeek < 0 ? "down" : "")}
      ${tile("Trades", s.trades, s.trades ? `${Math.round(s.winRate * 100)}% winners` : "", "")}
      ${tile("Funding", fU(s.funding), s.funding >= 0 ? "received" : "paid", cls(s.funding))}
      ${tile("Fees + slippage", fU(-s.fees), `in market ${Math.round(s.exposure * 100)}% of days`, "down")}
    </div>
    <div class="card bt-verdict">${verdict(L).map(([k, t]) => `<p class="bt-v ${k}"><i></i>${esc(t)}</p>`).join("")}
      ${sigNow ? `<p class="bt-now">Signal at the latest close (${fD(L.bars[L.bars.length - 1].t)}): <b>${sigNow}</b>.</p>` : ""}</div>
    <div class="card"><div class="bt-chart-h"><h2>Account value</h2>
        <div class="bt-legend"><span class="bt-l1">Strategy</span><span class="bt-l2">Hold the ${esc(m.label)} perp (1x, pays funding)</span>
        <div class="seg" id="bt-scale"><button type="button" data-s="lin" class="on">Linear</button><button type="button" data-s="log">Log</button></div></div></div>
      <div class="bt-chart" id="bt-chart"></div>
      <div class="bt-pos" id="bt-pos"></div>
      <div class="bt-ddc" id="bt-dd"></div>
      <p class="note">Shaded strip: <span class="up">long</span>, <span class="down">short</span>, blank = cash. Bottom: drop from the previous peak.</p></div>
    <div class="grid g2 bt-split">
      <div class="card"><h2>Each half of the period</h2><table class="bt-t"><tr><th>Period</th><th>Return</th><th>Per year</th><th>Worst drop</th></tr>
        ${halves.map((h, k) => h ? `<tr><td>${k ? "Second" : "First"} half</td><td class="${cls(h.total)}">${fP(h.total)}</td><td class="${cls(h.cagr)}">${fP(h.cagr)}</td><td class="down">${fP(h.dd)}</td></tr>` : "").join("")}
        <tr class="bt-sum"><td>Whole period</td><td class="${cls(s.total)}">${fP(s.total)}</td><td class="${cls(s.cagr)}">${fP(s.cagr)}</td><td class="down">${fP(s.dd)}</td></tr></table>
        <p class="note">A rule that only works in one half probably caught a lucky stretch.</p></div>
      <div class="card"><h2>Risk</h2><table class="bt-t">
        <tr><td>Sharpe ratio (yearly)</td><td>${s.sharpe.toFixed(2)}</td><td class="sub">hold ${b.sharpe.toFixed(2)}</td></tr>
        <tr><td>Worst drawdown</td><td class="down">${fP(s.dd)}</td><td class="sub">${fD(s.ddT)}</td></tr>
        <tr><td>Worst day / week</td><td class="down">${fP(s.worstDay)} / ${fP(s.worstWeek)}</td><td></td></tr>
        <tr><td>Liquidation</td><td class="${s.liq ? "down" : "up"}">${s.liq ? (s.liq.carry ? `Short leg, ${s.liqN}x` : "Yes, " + fD(s.liq.t)) : "None"}</td><td class="sub">max ${m.maxLev}x on this market</td></tr>
        <tr><td>Days in the market</td><td>${Math.round(s.exposure * 100)}%</td><td></td></tr></table></div>
    </div>
    <div class="card"><h2>Trades <small class="sub">${res.trades.length}</small></h2>
      <div class="scroll" style="max-height:420px"><table class="bt-t bt-tr"><thead><tr><th>Side</th><th>Opened</th><th>Closed</th><th>Entry</th><th>Exit</th><th>Funding</th><th>Return</th></tr></thead><tbody>
      ${res.trades.slice().reverse().map(t => `<tr><td><span class="bt-side ${carry ? "up" : t.side > 0 ? "up" : "down"}">${carry ? "Carry" : t.side > 0 ? "Long" : "Short"}</span></td><td>${fD(t.from)}</td><td>${t.open ? "open" : fD(t.to)}${t.why === "liquidated" ? ' <span class="down">liquidated</span>' : ""}</td><td>${fPx(t.inPx)}</td><td>${fPx(t.outPx)}</td><td class="${cls(t.fund)}">${fU(t.fund)}</td><td class="${cls(t.ret)}">${fP(t.ret)}</td></tr>`).join("") || `<tr><td colspan="7" class="sub">No trades in this period.</td></tr>`}
      </tbody></table></div><p class="note">Return per trade is the change in the account while that trade was open, after its costs and funding. An open trade is valued at the last close, minus the cost to exit.</p></div>`;
  $("bt-copy").onclick = () => { navigator.clipboard?.writeText(location.href); $("bt-copy").textContent = "Copied"; setTimeout(() => { const b = $("bt-copy"); if (b) b.textContent = "Copy link"; }, 1500); };
  let log = false;
  $("bt-scale").addEventListener("click", e => { const x = e.target.closest("button"); if (!x) return; log = x.dataset.s === "log";
    $("bt-scale").querySelectorAll("button").forEach(z => z.classList.toggle("on", z === x)); chart(L, log); });
  chart(L, false);
  $("bt-out").scrollIntoView?.({ behavior: "smooth", block: "nearest" });
}
function lastSignal(L) {
  const p = {}; for (const [k, , def] of STRATS[L.q.s].params) p[k] = SELECTS[k] ? (L.q[k] ?? def) : Math.max(1, +(L.q[k] ?? def) || def);
  if (L.q.s === "carry") p.thr = +(L.q.thr ?? 5);
  const sig = signals(L.bars, L.q.s, p, L.fund);
  return sig[sig.length - 1];
}

// ---------- chart ----------
function chart(L, log) {
  const el = $("bt-chart"); if (!el) return;
  const A = L.res.curve, B = L.bench.curve, W = Math.max(320, el.clientWidth), H = 300, pl = 8, pr = 64, pt = 10, pb = 24;
  const vals = A.concat(B).map(x => x.v).filter(v => v > 0);
  let lo = Math.min(...vals), hi = Math.max(...vals);
  if (lo === hi) { lo *= 0.9; hi *= 1.1; }
  const f = v => log ? Math.log(Math.max(v, lo)) : v;
  const fl = f(lo) - (f(hi) - f(lo)) * 0.04, fh = f(hi) + (f(hi) - f(lo)) * 0.04;
  const t0 = A[0].t, t1 = A[A.length - 1].t;
  const X = t => pl + (t - t0) / Math.max(1, t1 - t0) * (W - pl - pr), Y = v => pt + (1 - (f(Math.max(v, lo)) - fl) / (fh - fl)) * (H - pt - pb);
  const path = c => c.map((p, i) => (i ? "L" : "M") + X(p.t).toFixed(1) + " " + Y(p.v).toFixed(1)).join("");
  const ticks = [];
  for (let k = 0; k <= 4; k++) { const fv = fl + (fh - fl) * k / 4; ticks.push(log ? Math.exp(fv) : fv); }
  const xt = []; for (let k = 0; k <= 4; k++) xt.push(t0 + (t1 - t0) * k / 4);
  const cap = L.o.capital;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Account value over time">
    ${ticks.map(v => `<line x1="${pl}" x2="${W - pr}" y1="${Y(v)}" y2="${Y(v)}" class="bt-grid"/><text x="${W - pr + 6}" y="${Y(v) + 4}" class="bt-ax">${usd(v)}</text>`).join("")}
    ${cap >= lo && cap <= hi ? `<line x1="${pl}" x2="${W - pr}" y1="${Y(cap)}" y2="${Y(cap)}" class="bt-base"/>` : ""}
    ${xt.map((t, k) => `<text x="${X(t)}" y="${H - 6}" class="bt-ax" text-anchor="${k === 0 ? "start" : k === 4 ? "end" : "middle"}">${new Date(t).toLocaleDateString("en-US", { month: "short", year: "2-digit", timeZone: "UTC" })}</text>`).join("")}
    <path d="${path(B)}" class="bt-bench"/><path d="${path(A)}" class="bt-line"/>
    <line id="bt-x" y1="${pt}" y2="${H - pb}" class="bt-cross" visibility="hidden"/><circle id="bt-dot" r="3.5" class="bt-dotc" visibility="hidden"/>
    <rect x="${pl}" y="${pt}" width="${W - pl - pr}" height="${H - pt - pb}" fill="transparent" id="bt-hit"/></svg><div class="bt-tip" id="bt-tip" hidden></div>`;
  // position strip + drawdown
  const seg = []; let st = 0;
  for (let i = 1; i <= A.length; i++) if (i === A.length || A[i].pos !== A[st].pos) { if (A[st].pos) seg.push([A[st].t, A[i - 1].t, A[st].pos]); st = i; }
  $("bt-pos").innerHTML = `<svg viewBox="0 0 ${W} 8" width="100%" height="8" preserveAspectRatio="none">${seg.map(([a, b, p]) => `<rect x="${X(a)}" width="${Math.max(1, X(b) - X(a))}" y="0" height="8" class="${p > 0 ? "bt-pl" : "bt-ps"}"/>`).join("")}</svg>`;
  let pk = 0; const dd = A.map(p => { pk = Math.max(pk, p.v); return { t: p.t, d: pk ? p.v / pk - 1 : 0 }; });
  const dmin = Math.min(-0.01, ...dd.map(x => x.d)), DH = 64, DY = d => 2 + d / dmin * (DH - 4);
  $("bt-dd").innerHTML = `<svg viewBox="0 0 ${W} ${DH}" width="100%" height="${DH}"><path d="M${X(t0)} 2${dd.map(p => "L" + X(p.t).toFixed(1) + " " + DY(p.d).toFixed(1)).join("")}L${X(t1)} 2Z" class="bt-dda"/>
    <text x="${W - pr + 6}" y="${DH - 4}" class="bt-ax">${fP(dmin, 0)}</text><text x="${W - pr + 6}" y="12" class="bt-ax">0%</text></svg>`;
  const hit = $("bt-hit"), tip = $("bt-tip"), xl = $("bt-x"), dot = $("bt-dot");
  const move = e => {
    const r = hit.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * (W - pl - pr) + pl;
    const t = t0 + (x - pl) / (W - pl - pr) * (t1 - t0);
    let i = 0, lo2 = 0, hi2 = A.length - 1; while (lo2 <= hi2) { const mid = (lo2 + hi2) >> 1; if (A[mid].t < t) lo2 = mid + 1; else hi2 = mid - 1; } i = Math.min(A.length - 1, lo2);
    const p = A[i], q = B[Math.min(i, B.length - 1)];
    xl.setAttribute("x1", X(p.t)); xl.setAttribute("x2", X(p.t)); xl.setAttribute("visibility", "visible");
    dot.setAttribute("cx", X(p.t)); dot.setAttribute("cy", Y(p.v)); dot.setAttribute("visibility", "visible");
    tip.hidden = false;
    tip.innerHTML = `<b>${fD(p.t)}</b><span>Strategy <i class="${cls(p.v - cap)}">${fU(p.v)}</i></span><span>Hold perp <i>${fU(q.v)}</i></span><span>Position <i>${{ 1: "long", "-1": "short", 0: "cash" }[p.pos]}</i></span>`;
    const px = X(p.t) / W * el.clientWidth;
    tip.style.left = Math.min(el.clientWidth - 170, Math.max(0, px + 12)) + "px";
  };
  hit.addEventListener("pointermove", move); hit.addEventListener("pointerdown", move);
  hit.addEventListener("pointerleave", () => { tip.hidden = true; xl.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden"); });
}

// ---------- entry ----------
async function show(arg) {
  shell();
  const q = { ...DEF, ...parseHash(arg) };
  if (!ST.meta) {
    try { await loadMeta(); } catch (e) { $("bt-status").textContent = "Couldn't reach Hyperliquid. Try again in a minute."; return; }
    fillCoins();
  }
  apply(q);
  if (arg && !ST.last) run();
}
let rz; window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { if (ST.last && $("bt-chart") && location.hash.startsWith("#backtest")) chart(ST.last, $("bt-scale")?.querySelector(".on")?.dataset.s === "log"); }, 200); });
window.BTX = { show, _test: { signals, simulate, stats, loadFunding, loadBars, firstFunding } };
})();

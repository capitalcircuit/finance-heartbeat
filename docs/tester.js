/* Capital Circuit: test a trading rule on any ticker. Runs in the visitor's browser on daily closes (adjusted for splits and dividends). */
(() => {
"use strict";
const RULES = {
  ma: { n: "Above a moving average", d: "Hold while the close is above its average, otherwise cash.", f: [["n", "Average, days", 50]] },
  cross: { n: "Two averages cross", d: "Hold while the short average is above the long one.", f: [["a", "Short average, days", 50], ["b", "Long average, days", 200]] },
  rsi: { n: "Buy oversold RSI", d: "Buy when RSI drops below the first level, sell when it rises above the second.", f: [["n", "RSI length, days", 14], ["a", "Buy below", 30], ["b", "Sell above", 55]] },
  drop: { n: "Buy after a fall", d: "Buy after a fall of this size, hold a fixed number of trading days.", f: [["a", "Fall of at least, %", 15], ["n", "Within, days", 21], ["b", "Hold, days", 21]] },
  break: { n: "Breakout", d: "Buy a close at a new high, sell at a new low over the shorter window.", f: [["a", "New high over, days", 55], ["b", "Exit at low over, days", 20]] },
  macd: { n: "MACD cross", d: "Hold while MACD (12, 26) is above its 9-day signal line.", f: [] },
};
const sma = (c, n) => { const o = Array(c.length).fill(null); let s = 0; for (let i = 0; i < c.length; i++) { s += c[i]; if (i >= n) s -= c[i - n]; if (i >= n - 1) o[i] = s / n; } return o; };
const ema = (c, n) => { const k = 2 / (n + 1); let e = null; return c.map(v => e = e == null ? v : v * k + e * (1 - k)); };
function rsi(c, n) { const o = Array(c.length).fill(null); let g = 0, l = 0;
  for (let i = 1; i < c.length; i++) { const d = c[i] - c[i - 1], u = Math.max(d, 0), w = Math.max(-d, 0); if (i <= n) { g += u / n; l += w / n; } else { g = (g * (n - 1) + u) / n; l = (l * (n - 1) + w) / n; } if (i >= n) o[i] = l === 0 ? 100 : 100 - 100 / (1 + g / l); } return o; }
const hiLo = (c, n, f) => c.map((_, i) => i < n ? null : f(...c.slice(i - n, i)));   // of the n days before today
// what the rule wants to hold after each close: 1 = the asset, 0 = cash, null = not enough history yet
function want(rule, p, c) {
  const N = c.length, w = Array(N).fill(null);
  if (rule === "ma") { const m = sma(c, p.n); for (let i = 0; i < N; i++) if (m[i] != null) w[i] = +(c[i] > m[i]); }
  else if (rule === "cross") { const a = sma(c, p.a), b = sma(c, p.b); for (let i = 0; i < N; i++) if (a[i] != null && b[i] != null) w[i] = +(a[i] > b[i]); }
  else if (rule === "macd") { const a = ema(c, 12), b = ema(c, 26), m = a.map((v, i) => v - b[i]), s = ema(m, 9); for (let i = 35; i < N; i++) w[i] = +(m[i] > s[i]); }
  else if (rule === "rsi") { const r = rsi(c, p.n); let on = 0; for (let i = 0; i < N; i++) if (r[i] != null) { if (!on && r[i] < p.a) on = 1; else if (on && r[i] > p.b) on = 0; w[i] = on; } }
  else if (rule === "drop") { let left = 0; for (let i = p.n; i < N; i++) { if (left > 0) left--; if (!left && c[i] / c[i - p.n] - 1 <= -p.a / 100) left = p.b; w[i] = +(left > 0); } }
  else if (rule === "break") { const h = hiLo(c, p.a, Math.max), l = hiLo(c, p.b, Math.min); let on = 0; for (let i = 0; i < N; i++) if (h[i] != null && l[i] != null) { if (!on && c[i] > h[i]) on = 1; else if (on && c[i] < l[i]) on = 0; w[i] = on; } }
  return w;
}
// A signal at one close is traded at the NEXT close. cost = % paid on each buy and each sell.
function run(t, c, rule, p, o) {
  let w = want(rule, p, c); if (o.trend) { const m = sma(c, 200); w = w.map((v, i) => v == null || m[i] == null ? null : v && c[i] > m[i] ? 1 : 0); }
  let s = w.findIndex(v => v != null); const from = o.from ? t.findIndex(x => x >= o.from) : 0; if (s < 0 || from < 0) return null; s = Math.max(s, from) + 1; if (c.length - s < 120) return null;
  const k = o.cost / 100, eq = [1], bh = [1 - k], ts = [t[s]], T = []; let pos = 0, v = 1, en = null, inv = 0;
  const go = i => { const x = w[i - 1]; if (x === pos) return; v *= 1 - k; if (x) en = { t: t[i], p: c[i], v: v / (1 - k) }; else { T.push({ a: en.t, b: t[i], r: v / en.v - 1 }); en = null; } pos = x; };
  go(s); eq[0] = v;
  for (let i = s + 1; i < c.length; i++) { if (pos) { v *= c[i] / c[i - 1]; inv++; } go(i); eq.push(v); bh.push(bh[0] * c[i] / c[s]); ts.push(t[i]); }
  if (en) T.push({ a: en.t, b: null, r: v / en.v - 1 });
  const yrs = (ts[ts.length - 1] - ts[0]) / 31557600, dd = e => { let m = 0, pk = 0; for (const x of e) { pk = Math.max(pk, x); m = Math.min(m, x / pk - 1); } return m; };
  const cagr = (e, a, b) => ((e[b] / e[a]) ** (31557600 / (ts[b] - ts[a])) - 1) * 100, n = eq.length - 1, h = n >> 1;
  const Y = {}; ts.forEach((x, i) => { const y = new Date(x * 1000).getUTCFullYear(); (Y[y] = Y[y] || [i ? i - 1 : 0, i])[1] = i; });
  return { ts, eq, bh, T, yrs, inv: inv / n * 100, cagr: cagr(eq, 0, n), bcagr: cagr(bh, 0, n), dd: dd(eq) * 100, bdd: dd(bh) * 100, h: [[cagr(eq, 0, h), cagr(bh, 0, h)], [cagr(eq, h, n), cagr(bh, h, n)]], mid: ts[h], now: pos, next: w[c.length - 1],
    years: Object.entries(Y).map(([y, [a, b]]) => [y, (eq[b] / eq[a] - 1) * 100, (bh[b] / bh[a] - 1) * 100]) };
}
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const pc = (v, d = 1) => `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : "−"}${Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })}%</span>`, day = t => new Date(t * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
function chart(R, sym) {
  const W = Math.max(300, Math.min(1100, (document.getElementById("rt-body")?.clientWidth || 900) - 4)), H = 260, P = 58, n = R.eq.length, A = [...R.eq, ...R.bh], lo = Math.log(Math.min(...A)), hi = Math.log(Math.max(...A)), X = i => i / (n - 1) * (W - P), Y = v => 8 + (hi - Math.log(v)) / (hi - lo || 1) * (H - 34), st = Math.ceil(n / 700);
  const path = e => e.map((v, i) => i % st && i !== n - 1 ? "" : `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(""); let g = "", last = 0;
  for (const m of [.001, .002, .005, .01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]) if (Math.log(m) >= lo && Math.log(m) <= hi) g += `<line x1="0" x2="${W - P}" y1="${Y(m)}" y2="${Y(m)}" style="stroke:var(--line)"/><text class="axl" x="${W - P + 6}" y="${Y(m) + 4}">$${(m * 1000).toLocaleString("en-US")}</text>`;
  R.ts.forEach((t, i) => { const y = new Date(t * 1000).getUTCFullYear(); if (i && y !== new Date(R.ts[i - 1] * 1000).getUTCFullYear() && X(i) - last > 70) { last = X(i); g += `<text class="axl" text-anchor="middle" x="${X(i)}" y="${H - 6}">${y}</text>`; } });
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Growth of $1,000: the rule against holding ${esc(sym)}">${g}<path d="${path(R.bh)}" fill="none" style="stroke:var(--muted)" stroke-width="1.4" stroke-dasharray="4 3"/><path d="${path(R.eq)}" fill="none" style="stroke:var(--accent)" stroke-width="1.8"/></svg>
    <div class="sub"><span style="color:var(--accent)">━</span> The rule &nbsp; <span>╌</span> Holding ${esc(sym)} &nbsp; $1,000 at the start, log scale</div>`;
}
let runs = 0;
function mount(el, arg, hooks) {
  const Q = {}; (arg || "").split("&").forEach(x => { const [k, v] = x.split("="); if (k && v != null) Q[k] = decodeURIComponent(v); });
  let rule = RULES[Q.r] ? Q.r : "ma"; const yr = new Date().getFullYear(), num = (v, d) => v != null && v !== "" && isFinite(v) ? +v : d;
  el.innerHTML = `<div class="card"><div class="flt"><label>Ticker<input class="eq-sel" id="rt-s" value="${esc((Q.s || "SPY").toUpperCase())}" autocomplete="off" spellcheck="false"></label><label>Rule<select class="eq-sel" id="rt-r">${Object.entries(RULES).map(([k, r]) => `<option value="${k}"${k === rule ? " selected" : ""}>${r.n}</option>`).join("")}</select></label><span id="rt-f" style="display:contents"></span>
      <label>Start year<input class="eq-sel" id="rt-y" type="number" min="1980" max="${yr}" placeholder="Earliest" value="${esc(Q.y || "")}"></label><label>Cost per trade, %<input class="eq-sel" id="rt-k" type="number" min="0" max="5" step="0.05" value="${esc(Q.k ?? "0.1")}"></label>
      <label>Extra condition<select class="eq-sel" id="rt-t"><option value="">None</option><option value="1"${Q.t ? " selected" : ""}>Only above its 200-day average</option></select></label></div>
      <div class="flt-n"><span class="sub" id="rt-d"></span><button class="pf-btn" id="rt-go">Test this rule</button></div></div><div id="rt-o"></div>`;
  const $ = i => el.querySelector("#" + i), fields = () => { const R = RULES[rule]; $("rt-d").textContent = R.d; $("rt-f").innerHTML = R.f.map(([k, l, d]) => `<label>${l}<input class="eq-sel" data-k="${k}" type="number" min="1" max="500" step="1" value="${rule === Q.r && Q[k] ? esc(Q[k]) : d}"></label>`).join(""); };
  fields(); $("rt-r").onchange = () => { rule = $("rt-r").value; fields(); };
  const go = async () => {
    const sym = $("rt-s").value.trim().toUpperCase().replace(/[^A-Z0-9.\-^=]/g, ""), o = $("rt-o"), p = {}; if (!sym) return;
    el.querySelectorAll("[data-k]").forEach(x => p[x.dataset.k] = Math.max(1, Math.min(500, Math.round(num(x.value, 1)))));
    if (rule === "cross" && p.a >= p.b) { o.innerHTML = '<div class="card empty">The short average has to be shorter than the long one.</div>'; return; }
    const cost = Math.max(0, Math.min(5, num($("rt-k").value, .1))), y = num($("rt-y").value, 0), trend = !!$("rt-t").value;
    o.innerHTML = '<div class="card"><div class="skel" style="height:260px"></div></div>'; $("rt-go").disabled = true;
    const d = await hooks.prices(sym).catch(() => null); $("rt-go").disabled = false;
    if (!d || !d.c || d.c.length < 300) { o.innerHTML = `<div class="card empty">${d && d.c ? `${esc(sym)} has too little price history to test.` : `No daily prices found for ${esc(sym)}. Check the ticker.`}</div>`; return; }
    const R = run(d.t, d.a || d.c, rule, p, { cost, trend, from: y ? Date.UTC(y, 0, 1) / 1000 : 0 });
    if (!R) { o.innerHTML = '<div class="card empty">Not enough history for this rule and start year. Use an earlier start or shorter windows.</div>'; return; }
    runs++; hooks.state?.(`s=${sym}&r=${rule}` + Object.entries(p).map(([k, v]) => `&${k}=${v}`).join("") + (y ? `&y=${y}` : "") + `&k=${cost}` + (trend ? "&t=1" : ""));
    const done = R.T.filter(x => x.b), win = done.filter(x => x.r > 0), better = R.h.map(([a, b]) => a > b), few = done.length < 20, avg = a => a.length ? a.reduce((s, x) => s + x.r, 0) / a.length * 100 : 0;
    const verdict = !done.length && R.inv < 1 ? "The rule never traded in this period." : R.cagr > R.bcagr ? (better[0] && better[1] ? `It beat holding ${sym} in both halves of the period.` : `It beat holding ${sym} overall, but only in the ${better[0] ? "first" : "second"} half.`) : `It made less than holding ${sym}${R.dd > R.bdd + 5 ? ", with a smaller worst drop" : ""}.`;
    const notes = [few && `Only ${done.length} finished trades. That's too few to tell skill from luck.`, R.yrs < 8 && "Less than 8 years of prices: it may not include a long bear market.", runs > 5 && `You've run ${runs} tests. Try enough settings and one will look good by chance.`, "One ticker that did well is a biased pick: you know today that it survived. Try the same rule on several others."].filter(Boolean);
    const row = (a, x, z) => `<tr><td>${a}</td><td class="r">${x}</td><td class="r">${z}</td></tr>`;
    o.innerHTML = `<div class="card"><h2>${esc(verdict)} <span class="tag">${day(R.ts[0])} – ${day(R.ts[R.ts.length - 1])}</span></h2>${chart(R, sym)}
        <div class="scroll" style="max-height:none;margin-top:12px"><table data-noclip="1"><thead><tr><th></th><th class="r">The rule</th><th class="r">Holding ${esc(sym)}</th></tr></thead><tbody>${row("Return per year", pc(R.cagr), pc(R.bcagr))}${row("$1,000 became", "$" + Math.round(R.eq[R.eq.length - 1] * 1000).toLocaleString("en-US"), "$" + Math.round(R.bh[R.bh.length - 1] * 1000).toLocaleString("en-US"))}
          ${row("Worst drop", pc(R.dd, 0), pc(R.bdd, 0))}${row(`First half, per year (to ${day(R.mid)})`, pc(R.h[0][0]), pc(R.h[0][1]))}${row("Second half, per year", pc(R.h[1][0]), pc(R.h[1][1]))}${row("Time invested", R.inv.toFixed(0) + "%", "100%")}
          ${row("Finished trades", done.length, "–")}${done.length ? row("Trades that won", (win.length / done.length * 100).toFixed(0) + "%", "–") + row("Average trade", pc(avg(done)), "–") + row("Worst trade", pc(Math.min(...done.map(x => x.r)) * 100), "–") : ""}</tbody></table></div>
        <div class="note">After the latest close the rule says: ${R.next ? "hold" : "cash"}.</div><ul class="ev-how">${notes.map(n => `<li>${esc(n)}</li>`).join("")}</ul></div>
      <div class="card"><h2>Year by year</h2><div class="scroll"><table id="rt-years"><thead><tr><th>Year</th><th class="r">The rule</th><th class="r">Holding ${esc(sym)}</th><th class="r">Difference</th></tr></thead><tbody>${[...R.years].reverse().map(([q, a, b]) => `<tr><td>${q}</td><td class="r">${pc(a)}</td><td class="r">${pc(b)}</td><td class="r">${pc(a - b)}</td></tr>`).join("")}</tbody></table></div></div>
      <div class="card"><h2>How the test works</h2><ul class="ev-how"><li>Daily closes, adjusted for splits and dividends. A signal at one close is traded at the next close.</li><li>Each buy and each sell costs ${cost}%. Cash earns nothing, and taxes aren't included.</li><li>Past results don't predict future returns. For general information, not financial advice.</li></ul></div>`;
  };
  $("rt-go").onclick = go; el.querySelector(".flt").addEventListener("keydown", e => { if (e.key === "Enter") go(); }); go();
}
window.RT = { mount, run, RULES };
})();

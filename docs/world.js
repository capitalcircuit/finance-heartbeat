// World markets (docs/world.json, made by bot/world.py): returns over many periods, trend, risk and a comparison chart. Loaded by wmLoad() in the template: bump ?v= there when this changes.
window.WLD = (() => {
  const P = [["d1", "1 day"], ["d5", "5 days"], ["m1", "1 month"], ["m3", "3 months"], ["m6", "6 months"], ["ytd", "This year"], ["y1", "1 year"], ["y3", "3 years"], ["y5", "5 years"]], PN = Object.fromEntries(P);
  const G = { index: "Stock indexes", fx: "Currencies", com: "Commodities" }, KEY = "cc-world-v1", COL = ["var(--accent)", "var(--teal)", "#a58bc4", "#8b9099", "#c98a6b", "#5fa8a0"];
  const DEF = { index: ["^GSPC", "^STOXX", "^N225", "^HSI", "^BSESN"], fx: ["DX-Y.NYB", "EURUSD=X", "JPY=X", "CNY=X"], com: ["GC=F", "SI=F", "HG=F", "CL=F"] };
  let J, el, st = { g: "index", v: "ret", usd: false, per: "ytd", sort: null, dir: -1, cmp: {} };
  try { st = { ...st, ...JSON.parse(localStorage.getItem(KEY)) }; } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };
  const day = (d, y) => new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", ...(y ? { year: "numeric" } : {}), timeZone: "UTC" });
  const r1 = (v, dp = 1) => v == null ? '<span class="sub">–</span>' : (v = +v.toFixed(dp), `<span class="${v > 0 ? "up" : v < 0 ? "down" : ""}">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(dp)}%</span>`);
  const lastTx = (v, g) => v == null ? "–" : v.toLocaleString("en-US", g === "fx" && v < 20 ? { minimumFractionDigits: 4, maximumFractionDigits: 4 } : { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const med = a => { a = a.filter(v => v != null).sort((x, y) => x - y); return a.length ? a.length % 2 ? a[a.length >> 1] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2 : null; };
  const usdOn = () => st.usd && st.g === "index";
  // newest price: the live quote when it is at least as new as the bot's close
  const live = r => { const q = LQ.data[r.s]; return q?.price > 0 && Math.abs(q.price / r.p - 1) < .2 ? q : null; };
  const px = r => { const v = live(r)?.price ?? r.p; return usdOn() && r.up ? v * r.up / r.p : v; };
  function ret(r, k) {
    const q = live(r), u = usdOn() && r.ur;
    if (k === "d1" && !u) return (r.g === "com" ? q?.pct || null : q?.pct) ?? (r.p / r.ref.d1 - 1) * 100;
    const b = (u || r.ref)[k]; return b ? (px(r) / b - 1) * 100 : null;
  }
  const M = { hi: r => ((live(r)?.price ?? r.p) / Math.max(r.hi, live(r)?.price ?? 0) - 1) * 100, pos: r => { const v = live(r)?.price ?? r.p, h = Math.max(r.hi, v), l = Math.min(r.lo, v); return h > l ? (v - l) / (h - l) * 100 : 50; },
    a50: r => ((live(r)?.price ?? r.p) / r.ma50 - 1) * 100, a200: r => r.ma200 ? ((live(r)?.price ?? r.p) / r.ma200 - 1) * 100 : null, z: r => r.sd ? (live(r)?.pct ?? (r.p / r.ref.d1 - 1) * 100) / r.sd : null };
  const val = (r, k) => PN[k] ? ret(r, k) : M[k] ? M[k](r) : k === "n" ? r.n : k === "last" ? px(r) : r[k];
  const n1 = (v, u = "") => v == null ? '<span class="sub">–</span>' : v.toFixed(u === "%" ? 1 : 0) + u;
  const RISK = [["hi", "From 1-year high", r => r1(M.hi(r)), "How far below its highest close of the last year"], ["pos", "1-year range", r => `<span class="rg52"><i style="left:${M.pos(r).toFixed(0)}%"></i></span>${M.pos(r).toFixed(0)}`, "0 = lowest close of the year, 100 = highest"],
    ["a50", "vs. 50-day avg", r => r1(M.a50(r)), "Price against its average of the last 50 sessions"], ["a200", "vs. 200-day avg", r => r1(M.a200(r)), "Price against its average of the last 200 sessions, a common line between a long uptrend and a downtrend"],
    ["rsi", "RSI 14", r => n1(r.rsi), "0 to 100: under 30 is often called oversold, over 70 overbought. In our tests RSI alone did not predict returns"], ["z", "Move size", r => { const z = M.z(r); return z == null ? "–" : `<span${Math.abs(z) >= 2 ? ' class="wz"' : ""}>${(z < 0 ? "−" : "") + Math.abs(z).toFixed(1)}</span>`; }, "The latest day's move in standard deviations of the 60 days before. Beyond 2 is unusual"],
    ["v20", "Volatility, 20D", r => n1(r.v20, "%"), "How much it swings, yearly rate, from the last 20 sessions"], ["v1", "Volatility, 1Y", r => n1(r.v1, "%"), "The same over the last year"], ["dd", "Worst drop, 1Y", r => r1(r.dd), "Largest fall from a high to a later low within the last year"],
    ["cor", "Moves with S&amp;P 500", r => r.cor == null ? '<span class="sub">–</span>' : (r.cor < 0 ? "−" : "") + Math.abs(r.cor).toFixed(2), "Correlation of weekly returns over two years. 1 = always together, 0 = unrelated"]];
  const clock = r => { const q = live(r), t = q?.time ? new Date(q.time * 1000) : null, z = { timeZone: "America/New_York" }, open = q?.state === "REGULAR";
    return open ? '<span class="wo">Open</span>' : `<span class="sub">${t ? t.toLocaleDateString("en-US", { month: "short", day: "numeric", ...z }) : day(r.d)}</span>`; };
  const spark = r => { const h = (usdOn() && J.hist.u[r.s]) || J.hist.c[r.s], i0 = J.hist.d.findIndex(d => d > r.rd.y1), a = h.slice(i0).filter((v, i, x) => v != null && (i % 4 === 0 || i === x.length - 1)), lo = Math.min(...a), hi = Math.max(...a);
    return `<svg class="wsp" viewBox="0 0 88 22" width="88" height="22" aria-hidden="true"><polyline fill="none" stroke="var(--soft)" stroke-width="1.2" points="${a.map((v, i) => (i * 88 / (a.length - 1)).toFixed(1) + "," + (20 - (v - lo) / (hi - lo || 1) * 18).toFixed(1)).join(" ")}"/></svg>`; };
  const rows = () => J.rows.filter(r => r.g === st.g);
  function sum() {
    const R = rows(), k = st.per, L = R.map(r => [r, ret(r, k)]).filter(x => x[1] != null).sort((a, b) => b[1] - a[1]), I = st.g === "index", S = I ? L.filter(x => x[0].r !== "World") : L.filter(x => x[0].s !== "DX-Y.NYB"); if (!S.length) return "";
    const up = S.filter(x => x[1] > 0).length, a = x => `<a href="#s/${encodeURIComponent(x[0].s)}">${esc(x[0].n)}</a> ${r1(x[1])}`, ref = R[0].rd[k], open = R.filter(r => live(r)?.state === "REGULAR").length;
    const word = { d1: "in the latest session", d5: "over 5 sessions", m1: "over one month", m3: "over three months", m6: "over six months", ytd: "this year", y1: "over one year", y3: "over three years", y5: "over five years" }[k];
    return `<b>${up} of ${S.length} ${I ? "indexes" : st.g === "fx" ? "exchange rates" : "commodities"} are up ${word}</b>${I ? usdOn() ? " in U.S. dollars" : " in their own currency" : ""}. Best: ${S.slice(0, 2).map(a).join(", ")}. Worst: ${S.slice(-2).reverse().map(a).join(", ")}.${I ? ` ${open ? `${open} ${open === 1 ? "is" : "are"} trading now.` : "All of these markets are closed right now."}` : ""}`;
  }
  function tbl() {
    const R = rows(), ph = innerWidth < 760, I = st.g === "index", ref = (R.find(r => r.s === "^GSPC") || R[0]).rd;
    const per = ph ? [...new Set(["d1", st.per])].map(k => [k, PN[k]]) : P, cols = st.v === "risk" ? (ph ? RISK.filter(c => ["hi", "a200"].includes(c[0])) : RISK) : null;
    const H = cols ? cols.map(c => [c[0], c[1], c[3]]) : per.map(([k, n]) => [k, n, ref[k] ? `Since the close of ${day(ref[k], 1)}` : "", ref[k] ? (/^y/.test(k) ? day(ref[k], 1).replace(/ \d+,/, "") : day(ref[k])) : ""]);
    const ar = k => st.sort === k ? (st.dir > 0 ? " ▲" : " ▼") : "";
    const head = `<thead><tr><th data-k="n">${I ? "Index" : st.g === "fx" ? "Currency" : "Commodity"}${ar("n")}</th><th class="r" data-k="last">Last${ar("last")}</th>${H.map(([k, n, t, d]) => `<th class="r${k === st.per && !cols ? " on" : ""}" data-k="${k}" title="${t || ""}">${n}${ar(k)}${d ? `<small>since ${d}</small>` : ""}</th>`).join("")}${!cols && !ph ? "<th class='r'>Last 12 months</th>" : ""}${ph ? "" : `<th class="r">${I ? "Status" : "As of"}</th>`}</tr></thead>`;
    const tr = r => `<tr><td title="${esc(r.about || "")}"><a class="sym" href="#s/${encodeURIComponent(r.s)}">${esc(r.n)}</a><span class="wc">${esc(I ? r.cty : r.cc || r.about)}</span></td><td class="r">${lastTx(px(r), st.g)}</td>${cols ? cols.map(c => `<td class="r">${c[2](r)}</td>`).join("") : per.map(([k]) => `<td class="r${k === st.per ? " on" : ""}">${r1(ret(r, k), k === "d1" ? 2 : 1)}</td>`).join("") + (ph ? "" : `<td class="r">${spark(r)}</td>`)}${ph ? "" : `<td class="r">${clock(r)}</td>`}</tr>`;
    let body;
    if (st.sort) { const v = r => val(r, st.sort); body = R.slice().sort((a, b) => { const x = v(a), y = v(b); return x == null ? 1 : y == null ? -1 : (x > y ? 1 : x < y ? -1 : 0) * st.dir; }).map(tr).join(""); }
    else body = [...new Set(R.map(r => r.r))].map(g => { const L = R.filter(r => r.r === g), m = L.length > 2 && g !== "World" && I;
      return `<tr class="wg"><td>${esc(g)}</td><td class="r">${m ? "Median" : ""}</td>${cols ? cols.map(c => `<td class="r">${m && !["pos", "z"].includes(c[0]) ? (["hi", "a50", "a200", "dd"].includes(c[0]) ? r1(med(L.map(r => val(r, c[0])))) : c[0] === "cor" ? med(L.map(r => r.cor))?.toFixed(2) ?? "" : n1(med(L.map(r => r[c[0]])), c[0] === "rsi" ? "" : "%")) : ""}</td>`).join("") : per.map(([k]) => `<td class="r${k === st.per ? " on" : ""}">${m ? r1(med(L.map(r => ret(r, k))), k === "d1" ? 2 : 1) : ""}</td>`).join("") + (ph ? "" : "<td></td>")}${ph ? "" : "<td></td>"}</tr>` + L.map(tr).join(""); }).join("");
    $("wm-t").innerHTML = head + `<tbody>${body}</tbody>`;
    $("wm-t").querySelectorAll("th[data-k]").forEach(h => h.onclick = () => { const k = h.dataset.k; if (st.sort === k) { if (st.dir === (k === "n" ? 1 : -1)) st.dir = -st.dir; else st.sort = null; } else { st.sort = k; st.dir = k === "n" ? 1 : -1; } if (PN[k]) st.per = k; save(); draw(); });
    $("wm-sum").innerHTML = sum();
  }
  // comparison chart: every line starts at 0% on the close the table counts from
  function chart() {
    const box = $("wm-ch"), k = ["d1", "d5"].includes(st.per) ? "m1" : st.per, A = J.rows, ids = (st.cmp[st.g] || DEF[st.g]).filter(s => A.some(r => r.s === s)), D0 = J.hist.d;
    const L = ids.map((s, i) => { const r = A.find(x => x.s === s), u = usdOn() && r.ur, b = (u || r.ref)[k], from = r.rd[k], h = (u && J.hist.u[s]) || J.hist.c[s]; if (!b) return null;
      const pts = [[Date.parse(from), 0]]; D0.forEach((d, j) => { if (d > from && d < r.d && h[j] != null) pts.push([Date.parse(d), (h[j] / b - 1) * 100]); }); pts.push([Date.parse(r.d), (px(r) / b - 1) * 100]); return { r, pts, c: COL[i % COL.length], v: pts[pts.length - 1][1] }; }).filter(Boolean);
    const opt = [...new Set(rows().map(r => r.r))].map(g => `<optgroup label="${esc(g)}">${rows().filter(r => r.r === g && !ids.includes(r.s)).map(r => `<option value="${esc(r.s)}">${esc(r.n)}${r.cty && r.cty !== r.n ? ", " + esc(r.cty) : ""}</option>`).join("")}</optgroup>`).join("");
    $("wm-leg").innerHTML = L.map(x => `<span><i style="background:${x.c}"></i>${esc(x.r.n)} ${r1(x.v)}<button type="button" data-s="${esc(x.r.s)}" aria-label="Remove ${esc(x.r.n)}">×</button></span>`).join("") + (ids.length < 6 ? `<select class="eq-sel" id="wm-add" aria-label="Add to the chart"><option value="">Add…</option>${opt}</select>` : "");
    $("wm-leg").querySelectorAll("button").forEach(b => b.onclick = () => { if (ids.length > 1) { st.cmp[st.g] = ids.filter(s => s !== b.dataset.s); save(); chart(); } });
    if ($("wm-add")) $("wm-add").onchange = e => { if (e.target.value) { st.cmp[st.g] = [...ids, e.target.value]; save(); chart(); } };
    $("wm-ct").textContent = `${PN[k].toLowerCase()}${st.g === "index" ? usdOn() ? ", in U.S. dollars" : ", local currency" : ""}`;
    if (!L.length) { box.innerHTML = ""; return; }
    const W = Math.max(300, box.clientWidth), H = W < 500 ? 230 : 290, pr = 46, pt = 8, pb = 22, all = L.flatMap(x => x.pts), t0 = Math.min(...all.map(p => p[0])), t1 = Math.max(...all.map(p => p[0]));
    let lo = Math.min(...all.map(p => p[1])), hi = Math.max(...all.map(p => p[1])); const stp = [1, 2, 5, 10, 20, 25, 50, 100, 200, 500].find(s => (hi - lo) / s <= 6) || 1000; lo = Math.floor(lo / stp) * stp; hi = Math.ceil(hi / stp) * stp; if (hi === lo) hi += stp;
    const X = t => (t - t0) / (t1 - t0 || 1) * (W - pr), Y = v => pt + (hi - v) / (hi - lo) * (H - pt - pb), g = []; for (let v = lo; v <= hi + 1e-9; v += stp) g.push(`<line x1="0" x2="${W - pr}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(${v === 0 ? "--rule" : "--line"})"/><text x="${W - pr + 6}" y="${Y(v) + 4}">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}%</text>`);
    const nT = W < 500 ? 3 : 6, tx = Array.from({ length: nT }, (_, i) => t0 + (t1 - t0) * i / (nT - 1)), yr = t1 - t0 > 4e10, lab = t => new Date(t).toLocaleDateString("en-US", yr ? { month: "short", year: "numeric", timeZone: "UTC" } : { month: "short", day: "numeric", timeZone: "UTC" });
    box.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Returns compared: ${L.map(x => `${esc(x.r.n)} ${x.v.toFixed(1)}%`).join(", ")}"><g font-size="11" fill="var(--muted)">${g.join("")}${tx.map((t, i) => `<text x="${X(t)}" y="${H - 5}" text-anchor="${i ? i === nT - 1 ? "end" : "middle" : "start"}">${lab(t)}</text>`).join("")}</g>
      ${L.slice().reverse().map(x => `<polyline fill="none" stroke="${x.c}" stroke-width="1.6" stroke-linejoin="round" points="${x.pts.map(p => X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1)).join(" ")}"/>`).join("")}<line class="wx" y1="${pt}" y2="${H - pb}" stroke="var(--muted)" stroke-dasharray="2 3" visibility="hidden"/></svg><div class="wtip" hidden></div>`;
    const tip = box.querySelector(".wtip"), vx = box.querySelector(".wx"), off = () => { tip.hidden = true; vx.setAttribute("visibility", "hidden"); };
    box.onpointermove = e => { const bx = box.getBoundingClientRect(), x = e.clientX - bx.left; if (x > W - pr) return off(); const t = t0 + x / (W - pr) * (t1 - t0); let at = 0;
      const R = L.map(s => { let p = s.pts[0]; for (const q of s.pts) if (q[0] <= t + 4e7) p = q; at = Math.max(at, p[0]); return [s, p[1]]; }).sort((a, b) => b[1] - a[1]);
      vx.setAttribute("x1", X(at)); vx.setAttribute("x2", X(at)); vx.setAttribute("visibility", "visible"); tip.hidden = false;
      tip.innerHTML = `<b>${day(new Date(at).toISOString().slice(0, 10), 1)}</b>` + R.map(([s, v]) => `<div><i style="background:${s.c}"></i>${esc(s.r.n)}<span>${r1(v)}</span></div>`).join(""); tip.style.left = (x > W / 2 ? X(at) - tip.offsetWidth - 10 : X(at) + 10) + "px"; };
    box.onpointerleave = off;
  }
  function draw() {
    const I = st.g === "index", seg = (id, o, cur) => `<div class="seg" id="${id}">${o.map(([k, n]) => `<button type="button" class="${k === cur ? "on" : ""}" aria-pressed="${k === cur}" data-k="${k}">${n}</button>`).join("")}</div>`;
    $("wm-bar").innerHTML = seg("wm-g", Object.entries(G), st.g) + seg("wm-v", [["ret", "Returns"], ["risk", "Trend and risk"]], st.v) + (I && st.v === "ret" ? seg("wm-u", [["l", "Local currency"], ["u", "U.S. dollars"]], st.usd ? "u" : "l") : "")
      + `<label class="wper">Period <select class="eq-sel" id="wm-per">${P.map(([k, n]) => `<option value="${k}"${k === st.per ? " selected" : ""}>${n}</option>`).join("")}</select></label>`;
    const on = (id, f) => $(id)?.querySelectorAll("button").forEach(b => b.onclick = () => { f(b.dataset.k); save(); draw(); });
    on("wm-g", k => { st.g = k; st.sort = null; }); on("wm-v", k => { st.v = k; st.sort = null; }); on("wm-u", k => { st.usd = k === "u"; }); $("wm-per").onchange = e => { st.per = e.target.value; save(); draw(); };
    $("wm-note").innerHTML = (I ? `${usdOn() ? "U.S. dollars: what a U.S. investor would have earned, index and currency together." : "Local currency: the index as its own market quotes it."} Dividends are not included, except in the DAX, Bovespa, OBX and NZX 50, which add them by design, so those look better than the rest. `
      : st.g === "fx" ? "Pairs that start with USD show how much one dollar buys: a rise means the other currency got weaker. " : "Nearest futures contract. Long periods include the jump from one contract to the next, so they differ from what an investor would have earned. ")
      + `Click a column to sort; click again to reverse, and once more to go back to ${I ? "regions" : "groups"}. Prices can be up to 20 minutes late. History to ${day(J.hist.d[J.hist.d.length - 1])}, from Yahoo Finance.`;
    tbl(); chart();
  }
  return { show(node, j) { J = j; el = node;
    if (!$("wm-t")) el.innerHTML = `<div class="card" id="wm-main"><h2>World markets</h2><p class="ev-lead" id="wm-sum"></p><div class="wbarx" id="wm-bar"></div><div class="wscroll"><table id="wm-t" class="wmt"></table></div><div class="note" id="wm-note"></div></div>
      <div class="card"><h2>Compare <span class="tag" id="wm-ct"></span></h2><div class="wleg" id="wm-leg"></div><div id="wm-ch"></div></div>`;
    draw(); let w = innerWidth; addEventListener("resize", () => { if (innerWidth !== w && el.offsetParent) { w = innerWidth; draw(); } });
    LQ.sub("wei", J.rows.map(r => r.s), () => { if (el.offsetParent) tbl(); }); },
    get rows() { return J?.rows.map(r => ({ s: r.s, ...Object.fromEntries(P.map(([k]) => [k, ret(r, k)])) })); } };
})();

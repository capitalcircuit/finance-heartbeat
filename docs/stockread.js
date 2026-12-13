// Stock and fund pages: signal-to-noise by horizon, the trend and how it is changing, strength against the S&P 500, and a short summary.
// Pure functions of daily closes, so they can be checked against other code. Loaded by rdLoad() in the template: bump ?v= there when this changes.
window.SRD = (() => {
  const H = [["1 month", 21], ["3 months", 63], ["6 months", 126], ["1 year", 252]];
  const rets = c => c.slice(1).map((v, i) => v / c[i] - 1);
  const sd = a => { const m = a.reduce((s, v) => s + v, 0) / a.length; return Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / (a.length - 1)); };
  // return over the last n trading days, the usual size of a move over n days (daily swings x square root of n), and one divided by the other
  const sn = c => H.map(([name, n]) => { if (c.length <= n) return { name, n }; const w = c.slice(-n - 1), r = (w[n] / w[0] - 1) * 100, v = sd(rets(w)) * Math.sqrt(n) * 100; return { name, n, r, v, s: v > 0 ? r / v : null }; });
  const W = 63;   // 13 weeks
  const slope = y => { const n = y.length, mx = (n - 1) / 2; let a = 0, b = 0; for (let i = 0; i < n; i++) { a += (i - mx) * y[i]; b += (i - mx) ** 2; } return a / b; };
  // Trend: the slope of a straight line through 13 weeks of (log) prices, compared with the slope that random moves of this size would give.
  // Change: the same slope measured every week for a year; a turn counts once it is bigger than half the noise.
  const trend = c => {
    if (c.length < W + 40) return null;
    const y = c.map(Math.log), N = y.length, se = sd(rets(c.slice(-127))) * Math.sqrt(6 / (5 * W)); if (!(se > 0)) return null;
    const V = []; for (let e = N; e >= W && V.length < 53; e -= 5) V.unshift(slope(y.slice(e - W, e)));
    const z = V[V.length - 1] / se, dir = z >= 1 ? 1 : z <= -1 ? -1 : 0, q = se * Math.SQRT2, th = 0.5 * q;
    let hi = 0, lo = 0, way = 0, piv = 0;
    for (let i = 1; i < V.length; i++) {
      if (V[i] > V[hi]) hi = i; if (V[i] < V[lo]) lo = i;
      if (way >= 0 && V[hi] - V[i] >= th) { way = -1; piv = hi; lo = i; } else if (way <= 0 && V[i] - V[lo] >= th) { way = 1; piv = lo; hi = i; }
    }
    const weeks = V.length - 1 - piv, k = Math.abs(V[V.length - 1] - V[piv]) / q;
    return { z, dir, way, weeks, k, size: k < 1 ? "faint" : k < 2 ? "moderate" : "strong", perWeek: (Math.exp(V[V.length - 1] * 5) - 1) * 100 };
  };
  const DIR = { 1: "Uptrend", 0: "Sideways", "-1": "Downtrend" };
  const turn = t => !t.way ? "steady" : t.way > 0 ? (t.dir < 0 ? "decline easing" : t.z < 0 ? "recovering" : "accelerating up") : t.dir > 0 ? "slowing" : t.z > 0 ? "losing momentum" : "accelerating down";
  // returns minus the benchmark's over the same dates; small differences count as none
  const rs = (T, c, BT, bc) => {
    const day = t => Math.floor(t / 86400), B = new Map(BT.map((t, i) => [day(t), bc[i]])), a = [], b = [];
    T.forEach((t, i) => { const v = B.get(day(t)); if (v) { a.push(c[i]); b.push(v); } });
    const ex = n => a.length > n ? ((a[a.length - 1] / a[a.length - 1 - n]) - (b[b.length - 1] / b[b.length - 1 - n])) * 100 : null, m6 = ex(126), m1 = ex(21); if (m6 == null) return null;
    const l = Math.abs(m6) < 2 ? 0 : Math.sign(m6), s = Math.abs(m1) < 1 ? 0 : Math.sign(m1);
    return { m6, m1, l, s, label: l > 0 ? (s > 0 ? "Leading" : s < 0 ? "Weakening" : "Ahead") : l < 0 ? (s > 0 ? "Improving" : s < 0 ? "Lagging" : "Behind") : s > 0 ? "Improving" : s < 0 ? "Weakening" : "In line" };
  };
  const p1 = v => `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}%`, wk = n => `${n} week${n === 1 ? "" : "s"}`;
  const read = (name, S, t, R) => {
    const out = [];
    if (t) { const w = wk(t.weeks);
      out.push(`${name} ${t.dir > 0 ? "is in an uptrend" : t.dir < 0 ? "is in a downtrend" : "has moved sideways over the past 13 weeks"}` + (!t.way ? ", at a steady pace." : t.dir > 0 ? (t.way > 0 ? `, and it has been speeding up for ${w}.` : `, but it has been slowing for ${w}.`)
        : t.dir < 0 ? (t.way < 0 ? `, and it has been getting steeper for ${w}.` : `, but the decline has been easing for ${w}.`) : `, with momentum ${t.way > 0 ? "improving" : "fading"} for ${w}.`)); }
    const L = S.filter(x => x.s != null), top = L.reduce((a, x) => !a || Math.abs(x.s) > Math.abs(a.s) ? x : a, null);
    if (top) out.push(Math.abs(top.s) < 1 ? `No move over the past month${L.length > 1 ? ` to ${L[L.length - 1].name.replace("1 ", "")}` : ""} stands out from its normal swings.`
      : `The move that stands out most is over ${top.name}: ${p1(top.r)}, ${Math.abs(top.s).toFixed(1)} times its normal swing for that long.`);
    if (R) { const a = `${Math.abs(R.m6).toFixed(0)} points`, b = `${Math.abs(R.m1).toFixed(0)} point${Math.abs(R.m1).toFixed(0) === "1" ? "" : "s"}`, six = R.l > 0 ? `beat the S&P 500 by ${a} over six months` : R.l < 0 ? `trailed the S&P 500 by ${a} over six months` : "roughly matched the S&P 500 over six months";
      out.push(`It ${six}${R.s === 0 ? " and kept pace over the last month" : R.s === R.l ? ` and by ${b} in the last month` : `${R.l ? ", but" : ", and"} ${R.s > 0 ? "beat" : "trailed"} it by ${b} in the last month`}.`); }
    return out;
  };
  // options note: what a 30-day option is priced for, against what the stock did over three months
  const vol63 = c => c.length > 63 ? sd(rets(c.slice(-64))) * Math.sqrt(252) * 100 : null;
  const opt = (n, rv) => { if (!n || !n.iv || !rv) return null; const q = n.iv / rv, sk = n.piv && n.civ ? n.piv - n.civ : null;
    return { q, rv, price: q < 0.9 ? "Cheap vs. realized" : q > 1.25 ? "Expensive vs. realized" : "In line with realized", skew: sk == null ? null : Math.abs(sk) < Math.max(1, 0.05 * n.iv) ? "puts and calls priced alike" : sk > 0 ? "puts richer than calls" : "calls richer than puts" }; };
  const still = c => sd(rets(c.slice(-253))) * Math.sqrt(252) < 0.015;   // cash-like funds: next to no volatility, so every ratio is huge and means nothing
  return { sn, still, trend, rs, read, opt, vol63, DIR, turn, p1, wk };
})();

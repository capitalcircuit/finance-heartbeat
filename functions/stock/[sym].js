// /stock/AAPL: a crawlable page for every ticker. Serves the normal app (docs/index.html) with the
// title, description, canonical URL, social tags and JSON-LD rewritten for that stock, plus a plain-text
// summary card search engines can read. The app then opens the stock page itself (#s/AAPL).
import { onRequestGet as info } from "../api/info.js";
import { liveFile } from "../_live.js";
import { faqHtml, faqLd, section } from "../_faq.js";

// the newest dashboard / statements from the live branch, else the docs/ copy
const asset = async (env, url, path) => { try { const r = await liveFile(path); if (r) return r; } catch (e) {}
  return env.ASSETS.fetch(new URL("/" + (path === "index.html" ? "" : path), url)); };

const SITE = "https://capitalcircuit.org";
const OK = /^[A-Z0-9.\-^=]{1,20}$/;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const usd = v => v == null ? null : v >= 1e12 ? `$${(v / 1e12).toFixed(2)}T` : v >= 1e9 ? `$${(v / 1e9).toFixed(1)}B` : v >= 1e6 ? `$${(v / 1e6).toFixed(0)}M` : `$${v}`;
const day = t => t ? new Date(t * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "America/New_York" }) : null;

class Attr { constructor(a, v) { this.a = a; this.v = v; } element(e) { e.setAttribute(this.a, this.v); } }
class Text { constructor(v) { this.v = v; } element(e) { e.setInnerContent(this.v); } }
class Append { constructor(h) { this.h = h; } element(e) { e.append(this.h, { html: true }); } }
const pct = (v, plus = true) => v == null ? null : `${v < 0 ? "−" : plus ? "+" : ""}${Math.abs(v).toFixed(Math.abs(v) < 10 ? 2 : 1)}%`;
const px = v => v == null ? null : `$${v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: v < 1 ? 4 : 2 })}`;
const isoDay = d => d ? new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }) : null;
const link = s => `<a href="/stock/${encodeURIComponent(s)}">${esc(s)}</a>`;
const row = cells => `<tr>${cells.map((c, i) => `<td${i ? ' class="r"' : ""}>${c ?? "–"}</td>`).join("")}</tr>`;
class Remove { element(e) { e.remove(); } }

export async function onRequestGet(ctx) {
  const { request, params, env } = ctx;
  const raw = decodeURIComponent(String(params.sym || ""));
  const sym = raw.toUpperCase();
  const url = new URL(request.url);
  if (!OK.test(sym)) return asset(env, url, "index.html");
  if (raw !== sym) return Response.redirect(`${SITE}/stock/${encodeURIComponent(sym)}`, 301);

  const cache = caches.default, key = new Request(`${SITE}/__stockpage6/${sym}`);
  const hit = await cache.match(key);
  if (hit) return hit;

  const [page, fin, d, shard, gov] = await Promise.all([
    asset(env, url, "index.html"),
    asset(env, url, `fin/${sym}.json`).then(r => r.ok ? r.json() : null).catch(() => null),
    info({ request: new Request(`${SITE}/api/info?s=${encodeURIComponent(sym)}`), waitUntil: p => ctx.waitUntil(p) })
      .then(r => r.ok ? r.json() : null).catch(() => null),
    /^[A-Z]/.test(sym) ? asset(env, url, `scan/${sym[0]}.json`).then(r => r.ok ? r.json() : null).catch(() => null) : null,
    asset(env, url, "gov.json").then(r => r.ok ? r.json() : null).catch(() => null),
  ]);
  const govI = (gov?.co || []).findIndex(x => x.t === sym), govR = govI >= 0 ? gov.co[govI] : null;   // links the company to the contractors ranking
  const known = d && d.name;
  const name = known ? d.name : sym, canon = `${SITE}/stock/${encodeURIComponent(sym)}`;
  const isCoin = d?.type === "CRYPTOCURRENCY" || /^[A-Z0-9]+-USD$/.test(sym);
  const isFund = isCoin || (d && /ETF|MUTUALFUND/.test(d.type || "")), kind = isCoin ? "coin" : isFund ? "fund" : "stock";   // a coin, like a fund, has no company figures
  const st = shard?.r?.[sym] || {}, asOf = isoDay(st.p != null ? shard.sess : null);   // statistics from the last market scan
  const price = st.p ?? d?.analysts?.price, v = d?.valuation || {}, dv = d?.dividend || {}, er = d?.earnings || {}, pr = d?.profile || {};
  const now = Date.now() / 1000, nextErn = (er.next || []).find(t => t > now - 86400);

  const fitT = (...vs) => vs.find(v => (v + " | Capital Circuit").length <= 60)?.concat(" | Capital Circuit") || vs.find(v => v.length <= 60) || vs[vs.length - 1].slice(0, 60);   // like seo.fit()
  const nm = name.replace(/ USD$/, "").replace(/,? (Inc\.?|Corporation|Corp\.?|Company|Co\.|Ltd\.?|plc|N\.V\.|S\.A\.|Holdings?)$/i, "");
  const title = isCoin ? fitT(`${nm} (${sym.replace(/-USD$/, "")}) Price Today & Live Chart`, `${nm} Price Today`)
    : isFund ? fitT(`${sym}: ${nm} Price, Fees & Holdings`, `${sym}: ${nm} Price & Fees`, `${sym} Price & Fees`)
    : fitT(`${nm} (${sym}) Stock Price, Earnings & Dividends`, `${nm} (${sym}) Stock Price & Earnings`, `${nm} (${sym}) Stock Price`, `${sym} Stock Price & Earnings Date`);
  const bits = [price != null && `${sym} trades near $${price.toFixed(2)}`, v.marketCap && `market cap ${usd(v.marketCap)}`,
    v.pe && `P/E ${v.pe.toFixed(1)}`, dv.yield && `dividend yield ${(dv.yield * 100).toFixed(2)}%`,
    nextErn && `next earnings ${er.estimated ? "around " : ""}${day(nextErn)}`].filter(Boolean);
  const desc0 = `${name} (${sym}) live chart, news${isCoin ? " and market value" : isFund ? ", fees and dividends" : ", dividends and earnings"}${bits.length ? ": " + bits.join(", ") : ""}.`;
  const desc = desc0.length <= 155 ? desc0 : desc0.slice(0, 154).replace(/[ ,;:]+\S*$/, "") + "…";

  const A = fin?.annual, rev = A?.rows?.revenue || [], ni = A?.rows?.netinc || [], k = (A?.labels?.length || 0) - 1;
  const g1 = k > 0 && rev[k] != null && rev[k - 1] > 0 ? (rev[k] / rev[k - 1] - 1) * 100 : null, cap = st.cap ?? v.marketCap, pe = st.pe ?? v.pe, an = d?.analysts || {};
  const rows = [["Price", px(price)], ["Change on the day", pct(st.d1)], ["1 month", pct(st.m1)], ["Year to date", pct(st.ytd)], ["1 year", pct(st.y1)], ["From 52-week high", pct(st.hi)],
    ["Market cap", usd(cap)], ["P/E ratio", pe ? pe.toFixed(1) : null], ["Forward P/E", st.fpe ? st.fpe.toFixed(1) : null], ["Price/sales", st.ps ? st.ps.toFixed(1) : null],
    ["Revenue (trailing 12 months)", usd(fin?.ttm?.revenue)], ["Net income (trailing 12 months)", usd(fin?.ttm?.netinc)], ["Free cash flow (trailing 12 months)", usd(fin?.ttm?.fcf)],
    ["Operating margin", pct(st.om, false)], ["Return on equity", pct(st.roe, false)], ["Beta", st.beta != null ? st.beta.toFixed(2) : null], ["14-day RSI", st.rsi != null ? st.rsi.toFixed(0) : null],
    ["Short interest (% of float)", pct(st.sf, false)], ["Dividend yield", dv.yield ? `${(dv.yield * 100).toFixed(2)}%` : null], ["Annual dividend", dv.rate ? px(dv.rate) : null],
    ["Next ex-dividend", dv.exDate && dv.exDate > now ? day(dv.exDate) : dv.nextEx ? `~${day(dv.nextEx.date)} (estimate)` : null],
    ["Next earnings", nextErn ? `${day(nextErn)}${er.estimated ? " (estimate)" : ""}` : null], [`EPS estimate${er.quarter ? ` (${er.quarter})` : " (next report)"}`, er.eps?.avg != null ? `${er.eps.avg < 0 ? "−" : ""}$${Math.abs(er.eps.avg).toFixed(2)}` : null],
    ["Analysts", an.rating && an.target ? `${an.rating} · ${an.count} analysts · target ${px(an.target)}` : null], ["Sector", [pr.sector, pr.industry].filter(Boolean).join(" · ") || null]].filter(r => r[1]);
  const when = asOf ? ` as of ${asOf}` : "", moved = (x) => `${x < 0 ? "down" : "up"} ${pct(Math.abs(x), false)}`, short = name.replace(/,? (Inc|Corp|Corporation|Co|Ltd|plc|Company)\.?$/i, "");
  const lead = price != null ? `${name} (${sym}) ${kind === "coin" ? "" : kind + " "}was ${px(price)}${when}${st.d1 != null ? `, ${moved(st.d1)} on the day` : ""}${st.y1 != null ? ` and ${moved(st.y1)} over one year` : ""}.${
    cap ? isCoin ? ` All coins in circulation are worth ${usd(cap)}.` : ` The company is worth ${usd(cap)}${pe ? ` and trades at ${pe.toFixed(1)} times its last 12 months of earnings` : ""}.` : ""}` : "";
  const peers = (st.pr || []).slice(0, 6), qa = [];
  if (price != null) qa.push([`What is the ${sym} ${kind} price?`, `${sym} was ${px(price)}${when}${st.d1 != null ? `, ${moved(st.d1)} on the day` : ""}. ${isCoin ? "The chart on this page is live." : "Prices can be delayed by up to 15 minutes."}`]);
  if (st.ytd != null && st.y1 != null) qa.push([`How has ${sym} stock performed this year?`, `${short} stock is ${moved(st.ytd)} year to date and ${moved(st.y1)} over the past 12 months${when}${st.hi != null ? `. It is ${pct(Math.abs(st.hi), false)} below its 52-week high` : ""}.`]);
  if (!isFund && cap) qa.push([`What is ${short}${/s$/i.test(short) ? "'" : "'s"} market cap${pe ? " and P/E ratio" : ""}?`, `${short} has a market value of ${usd(cap)}${pe ? ` and a P/E ratio of ${pe.toFixed(1)}${st.fpe ? ` (${st.fpe.toFixed(1)} on expected earnings)` : ""}` : ""}${when}.`]);
  if (nextErn) qa.push([`When does ${short} report earnings next?`, `${er.estimated ? `The expected date is ${day(nextErn)}. It is an estimate, not confirmed by the company` : `${short} is scheduled to report on ${day(nextErn)}`}.${er.eps?.avg != null ? ` Analysts expect earnings of ${er.eps.avg < 0 ? "−" : ""}$${Math.abs(er.eps.avg).toFixed(2)} per share.` : ""}`]);
  if (dv.rate || dv.yield) qa.push([`Does ${sym} pay a dividend?`, `Yes.${dv.rate ? ` It pays about ${px(dv.rate)} per share a year` : " It pays a dividend"}${dv.yield ? `, a yield of ${(dv.yield * 100).toFixed(2)}%` : ""}.${dv.exDate ? ` The ${dv.exDate > now ? "next" : "latest"} ex-dividend date ${dv.exDate > now ? "is" : "was"} ${day(dv.exDate)}.` : ""}`]);
  else if (d?.detailed && !isFund && !sym.startsWith("^") && !(dv.history || []).length) qa.push([`Does ${sym} pay a dividend?`, `No. ${short} does not currently pay a dividend.`]);
  if (k >= 0 && rev[k] != null) qa.push([`How much revenue does ${short} make?`, `${short} reported revenue of ${usd(rev[k])} in fiscal ${A.labels[k].slice(2)} (year ended ${isoDay(A.ends[k])})${g1 != null ? `, ${moved(g1)} from the year before` : ""}${ni[k] != null ? `, and ${ni[k] < 0 ? `a net loss of ${usd(-ni[k])}` : `net income of ${usd(ni[k])}`}` : ""}. Source: its SEC filings.`]);
  if (an.target && an.count >= 3 && price != null) qa.push([`What is the analyst price target for ${sym}?`, `The average target of ${an.count} analysts is ${px(an.target)}, ${pct(Math.abs(an.target / price - 1) * 100, false)} ${an.target >= price ? "above" : "below"} ${px(price)}. Targets are opinions and are often wrong.`]);
  if (peers.length > 2) qa.push([`Which companies are similar to ${short}?`, `The closest listed companies by size in the same industry or sector are ${peers.map(x => `${x[1]} (${x[0]})`).join(", ")}.`]);
  const news = (d?.news || []).slice(0, 5), n1 = x => x == null ? "–" : x.toFixed(1);
  const card = known ? `<h2>${esc(name)} (${esc(sym)}) ${kind}: key facts</h2>
    ${lead ? `<p>${esc(lead)}</p>` : ""}
    <table class="mini">${rows.map(([a, x]) => `<tr><td>${esc(a)}</td><td class="r">${esc(x)}</td></tr>`).join("")}</table>
    ${faqHtml(qa)}
    ${k >= 1 ? `<h3>${esc(sym)} revenue and profit by fiscal year</h3><div class="scroll"><table class="mini"><thead><tr><th>Fiscal year</th><th>Revenue</th><th>Net income</th><th>Free cash flow</th></tr></thead><tbody>${A.labels.map((l, i) => row([esc(l), ...[rev[i], ni[i], A.rows.fcf?.[i]].map(x => x == null ? null : x < 0 ? "−" + usd(-x) : usd(x))])).reverse().join("")}</tbody></table></div>` : ""}
    ${peers.length ? `<h3>Companies similar to ${esc(short)}</h3><div class="scroll"><table class="mini"><thead><tr><th>Stock</th><th>Company</th><th>Market cap</th><th>P/E</th><th>1 year</th></tr></thead><tbody>${peers.map(x => row([link(x[0]), esc(x[1]), usd(x[2]), n1(x[3]), pct(x[7])])).join("")}</tbody></table></div>` : ""}
    ${govR ? `<h3>${esc(short)} and U.S. government contracts</h3><p>${esc(short)} ranks #${govI + 1} among <a href="/government-contractors">the largest listed U.S. government contractors</a>, with ${usd(govR.c)} in contract dollars in the 12 months to ${esc(isoDay(gov.to))}${govR.sh != null ? `, about ${Math.round(govR.sh)}% of its yearly sales` : ""}. Source: USAspending.gov.</p>` : ""}
    ${pr.about ? `<h3>What does ${esc(short)} do?</h3><p>${esc(pr.about.slice(0, 600))}${pr.about.length > 600 ? "…" : ""}</p>` : ""}
    ${news.length ? `<h3>Latest ${esc(sym)} news</h3><ul class="news">${news.map(n => `<li>${esc(n.title)} <span class="sub">· ${esc(n.source || "")}${n.time ? `, ${day(n.time)}` : ""}</span></li>`).join("")}</ul>` : ""}
    <p class="note">Sources: SEC filings and Yahoo Finance. Data may be delayed. Not financial advice. <a href="/signal-scorecard">Verified signals</a> · <a href="/stock-screener">Stock screener</a></p>` : "";

  const ld = { "@context": "https://schema.org", "@graph": [
    { "@type": "WebPage", "@id": canon, url: canon, name: title, description: desc, isPartOf: { "@id": `${SITE}/#website` },
      breadcrumb: { "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: "Capital Circuit", item: `${SITE}/` },
        { "@type": "ListItem", position: 2, name: `${name} (${sym})`, item: canon }] } },
    ...(known && !isFund && !sym.startsWith("^") ? [{ "@type": "Corporation", name, tickerSymbol: sym, ...(pr.about ? { description: pr.about.slice(0, 300) } : {}) }] : []),
    ...(known && qa.length ? [faqLd(qa, canon)] : []),
  ] };

  let rw = new HTMLRewriter()
    .on("title", new Text(title))
    .on('meta[name="description"]', new Attr("content", desc))
    .on('meta[property="og:title"]', new Attr("content", title))
    .on('meta[property="og:description"]', new Attr("content", desc))
    .on('meta[property="og:url"]', new Attr("content", canon))
    .on('meta[name="twitter:title"]', new Attr("content", title))
    .on('meta[name="twitter:description"]', new Attr("content", desc))
    .on('link[rel="canonical"]', new Attr("href", canon))
    .on("h1#vh-t", new Text(`${name} (${sym})`))
    .on('script#ld-site', new Remove())
    .on("head", new Append(`<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, "\\u003c")}</script>`))
    .on("section#seo", section(card));
  if (!known) rw = rw.on('meta[name="robots"]', new Attr("content", "noindex"));
  const out = rw.transform(page);
  const res = new Response(out.body, { status: known ? 200 : 404, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });
  if (known && d.detailed) ctx.waitUntil(cache.put(key, new Response(res.clone().body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=600" } })));
  return res;
}
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD

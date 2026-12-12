// /stock/AAPL: a crawlable page for every ticker. Serves the normal app (docs/index.html) with the
// title, description, canonical URL, social tags and JSON-LD rewritten for that stock, plus a plain-text
// summary card search engines can read. The app then opens the stock page itself (#s/AAPL).
import { onRequestGet as info } from "../api/info.js";
import { liveFile } from "../_live.js";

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
class Before { constructor(h) { this.h = h; } element(e) { e.before(this.h, { html: true }); } }
class Remove { element(e) { e.remove(); } }

export async function onRequestGet(ctx) {
  const { request, params, env } = ctx;
  const raw = decodeURIComponent(String(params.sym || ""));
  const sym = raw.toUpperCase();
  const url = new URL(request.url);
  if (!OK.test(sym)) return asset(env, url, "index.html");
  if (raw !== sym) return Response.redirect(`${SITE}/stock/${encodeURIComponent(sym)}`, 301);

  const cache = caches.default, key = new Request(`${SITE}/__stockpage3/${sym}`);
  const hit = await cache.match(key);
  if (hit) return hit;

  const [page, fin, d] = await Promise.all([
    asset(env, url, "index.html"),
    asset(env, url, `fin/${sym}.json`).then(r => r.ok ? r.json() : null).catch(() => null),
    info({ request: new Request(`${SITE}/api/info?s=${encodeURIComponent(sym)}`), waitUntil: p => ctx.waitUntil(p) })
      .then(r => r.ok ? r.json() : null).catch(() => null),
  ]);
  const known = d && d.name;
  const name = known ? d.name : sym, canon = `${SITE}/stock/${encodeURIComponent(sym)}`;
  const isFund = d && /ETF|MUTUALFUND/.test(d.type || ""), kind = isFund ? "fund" : "stock";
  const price = d?.analysts?.price, v = d?.valuation || {}, dv = d?.dividend || {}, er = d?.earnings || {}, pr = d?.profile || {};
  const now = Date.now() / 1000, nextErn = (er.next || []).find(t => t > now - 86400);

  const title = `${name} (${sym}) ${isFund ? "Price, Fees & Holdings" : "Stock Price, Dividends & Earnings Date"} | Capital Circuit`;
  const bits = [price != null && `${sym} trades near $${price.toFixed(2)}`, v.marketCap && `market cap ${usd(v.marketCap)}`,
    v.pe && `P/E ${v.pe.toFixed(1)}`, dv.yield && `dividend yield ${(dv.yield * 100).toFixed(2)}%`,
    nextErn && `next earnings ${er.estimated ? "around " : ""}${day(nextErn)}`].filter(Boolean);
  const desc = `${name} (${sym}) live chart, news${isFund ? ", fees and dividends" : ", dividends and earnings"}${bits.length ? ": " + bits.join(", ") : ""}. Free, no sign-up.`.slice(0, 300);

  const rows = [["Price", price != null ? `$${price.toFixed(2)}` : null], ["Market cap", usd(v.marketCap)], ["P/E ratio", v.pe ? v.pe.toFixed(1) : null],
    ["Dividend yield", dv.yield ? `${(dv.yield * 100).toFixed(2)}%` : null], ["Annual dividend", dv.rate ? `$${dv.rate.toFixed(2)}` : null],
    ["Next ex-dividend", dv.exDate && dv.exDate > now ? day(dv.exDate) : dv.nextEx ? `~${day(dv.nextEx.date)} (estimate)` : null],
    ["Next earnings", nextErn ? `${day(nextErn)}${er.estimated ? " (estimate)" : ""}` : null],
    ["Revenue (trailing 12 months)", usd(fin?.ttm?.revenue)], ["Net income (trailing 12 months)", usd(fin?.ttm?.netinc)],
    ["Free cash flow (trailing 12 months)", usd(fin?.ttm?.fcf)],
    ["EPS estimate", er.eps?.avg != null ? `$${er.eps.avg.toFixed(2)}` : null],
    ["Analysts", d?.analysts?.rating ? `${d.analysts.rating} · ${d.analysts.count} analysts · target $${(d.analysts.target || 0).toFixed(2)}` : null],
    ["Sector", [pr.sector, pr.industry].filter(Boolean).join(" · ") || null]].filter(r => r[1]);
  const news = (d?.news || []).slice(0, 5);
  const card = known ? `<section class="card seo-card" id="seo" style="margin-top:16px"><h2>${esc(name)} (${esc(sym)}) ${kind} overview</h2>
    ${pr.about ? `<p class="sub" style="line-height:1.55">${esc(pr.about.slice(0, 600))}${pr.about.length > 600 ? "…" : ""}</p>` : ""}
    <table class="mini">${rows.map(([k, x]) => `<tr><td>${esc(k)}</td><td class="r">${esc(x)}</td></tr>`).join("")}</table>
    ${news.length ? `<h3 style="font-size:14px;margin:14px 0 6px">Latest ${esc(sym)} news</h3><ul class="news">${news.map(n => `<li>${esc(n.title)} <span class="sub">· ${esc(n.source || "")}</span></li>`).join("")}</ul>` : ""}
    <p class="note"><a class="sym" href="/#s/${encodeURIComponent(sym)}">Open the live ${esc(sym)} chart →</a> Data may be delayed. Not financial advice.</p></section>` : "";

  const ld = { "@context": "https://schema.org", "@graph": [
    { "@type": "WebPage", "@id": canon, url: canon, name: title, description: desc, isPartOf: { "@id": `${SITE}/#website` },
      breadcrumb: { "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: "Capital Circuit", item: `${SITE}/` },
        { "@type": "ListItem", position: 2, name: `${name} (${sym})`, item: canon }] } },
    ...(known && !isFund && !sym.startsWith("^") ? [{ "@type": "Corporation", name, tickerSymbol: sym, ...(pr.about ? { description: pr.about.slice(0, 300) } : {}) }] : []),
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
    .on("footer.foot", new Before(card));
  if (!known) rw = rw.on('meta[name="robots"]', new Attr("content", "noindex"));
  const out = rw.transform(page);
  const res = new Response(out.body, { status: known ? 200 : 404, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });
  if (known && d.detailed) ctx.waitUntil(cache.put(key, new Response(res.clone().body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=600" } })));
  return res;
}

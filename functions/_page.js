// Real addresses for the app's sections, House members and institutions (/crypto, /congress-trades/nancy-pelosi, ...).
// Serves the normal app page with that page's own title, description, canonical URL, heading and readable text, prepared by
// bot/seo.py (docs/seo/<key>.json on the live branch). <meta name="cc-route"> tells the app which view to open.
import { liveFile, liveSha } from "./_live.js";
import { faqHtml, faqLd, section } from "./_faq.js";

const SITE = "https://capitalcircuit.org";
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const asset = async (env, url, path) => { try { const r = await liveFile(path); if (r) return r; } catch (e) {}
  return env.ASSETS.fetch(new URL("/" + (path === "index.html" ? "" : path), url)); };
const attr = (a, v) => ({ element(e) { e.setAttribute(a, v); } });
const text = (v) => ({ element(e) { e.setInnerContent(v); } });

// known: an address that always exists. When its text can't be read for a moment, the normal app page is sent instead of "not found".
export async function servePage(ctx, key, known = false) {
  const url = new URL(ctx.request.url);
  if (!/^[a-z0-9-]{1,120}$/.test(key)) return ctx.next();
  if (url.pathname !== "/" && url.pathname.endsWith("/")) return Response.redirect(SITE + url.pathname.replace(/\/+$/, ""), 301);
  const sha = await liveSha().catch(() => "docs"), cache = caches.default, ck = new Request(`${SITE}/__page3/${sha}/${key}`);
  const hit = await cache.match(ck);
  if (hit) return hit;
  const [page, meta] = await Promise.all([asset(ctx.env, url, "index.html"), asset(ctx.env, url, `seo/${key}.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null)]);
  if (!meta && known && page.ok) return new Response(page.body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
  if (!meta) { const r = await ctx.env.ASSETS.fetch(new URL("/404", url)); return new Response(r.body, { status: 404, headers: { "content-type": "text/html; charset=utf-8" } }); }
  const canon = SITE + meta.path, parts = meta.path.split("/").filter(Boolean);
  const crumbs = [["Capital Circuit", SITE + "/"], ...(parts.length > 1 ? [[{ institutions: "Institutional holdings", "stock-screener": "Stock screener" }[parts[0]] || "Congress stock trades", `${SITE}/${parts[0]}`]] : []), [meta.h1, canon]];
  const org = { "@id": `${SITE}/#org` }, faq = meta.faq || [];
  const web = { "@type": "WebPage", "@id": canon, url: canon, name: meta.title, description: meta.desc, dateModified: meta.mod,
    ...(meta.org ? { about: { "@type": "Organization", name: meta.org, description: `Investment manager that files SEC Form 13F${meta.val ? `; reported ${meta.cnt} U.S. stock positions as of ${meta.per}` : ""}.` } } : {}),
    isPartOf: { "@id": `${SITE}/#website` }, breadcrumb: { "@type": "BreadcrumbList", itemListElement: crumbs.map(([name, item], i) => ({ "@type": "ListItem", position: i + 1, name, item })) } };
  const ld = { "@context": "https://schema.org", "@graph": [web,
    ...(meta.article ? [{ "@type": "Article", headline: meta.title.replace(/ \| Capital Circuit$/, ""), description: meta.desc, dateModified: meta.article, author: org, publisher: org, image: `${SITE}/og.png`, mainEntityOfPage: { "@id": canon } }] : []),
    ...(faq.length ? [faqLd(faq, canon)] : [])] };
  const out = new HTMLRewriter()
    .on("title", text(meta.title))
    .on('meta[name="description"]', attr("content", meta.desc))
    .on('meta[property="og:title"]', attr("content", meta.title)).on('meta[property="og:description"]', attr("content", meta.desc)).on('meta[property="og:url"]', attr("content", canon))
    .on('meta[name="twitter:title"]', attr("content", meta.title)).on('meta[name="twitter:description"]', attr("content", meta.desc))
    .on('link[rel="canonical"]', attr("href", canon))
    .on('meta[name="robots"]', attr("content", meta.noindex ? "noindex, follow" : "index, follow, max-image-preview:large"))   // thin pages stay reachable but out of search
    .on("h1#vh-t", text(meta.h1))
    .on("head", { element(e) { e.append(`<meta name="cc-route" content="${esc(meta.route)}"><script type="application/ld+json">${JSON.stringify(ld).replace(/</g, "\\u003c")}</script>`, { html: true }); } })
    .on("section#seo", section(meta.html || faq.length ? `<h2>${esc(meta.h1)}</h2>${meta.html}${faqHtml(faq)}` : ""))
    .transform(page);
  const res = new Response(out.body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=60" } });
  ctx.waitUntil(cache.put(ck, new Response(res.clone().body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=600" } })));
  return res;
}

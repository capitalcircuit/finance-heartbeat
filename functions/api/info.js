// Cloudflare Pages Function: GET /api/info?s=KO
// Everything for a stock page that the chart doesn't cover: latest news, dividends (yield, ex-date, pay date,
// history, frequency), upcoming earnings (date, estimates, recent beats/misses), valuation, analyst targets and
// a short company profile. Yahoo data fetched server-side, compacted, and cached at Cloudflare's edge.
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";
const TTL = 900; // 15 min: news and estimates don't change faster than that
const MODULES = "price,summaryDetail,calendarEvents,defaultKeyStatistics,financialData,earnings,assetProfile,fundProfile,institutionOwnership,fundOwnership,majorHoldersBreakdown";

const json = (obj, status = 200, ttl = TTL) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${ttl}` },
  });
const raw = (v) => (v && typeof v === "object" ? (v.raw ?? null) : v ?? null);

// Yahoo's detailed data needs a session cookie + "crumb". Get one and keep it at the edge for an hour.
export async function session(cache, fresh) {
  const key = new Request("https://capitalcircuit.org/__yahoo_session_v1");
  if (!fresh) {
    const hit = await cache.match(key);
    if (hit) return hit.json();
  }
  const r1 = await fetch("https://fc.yahoo.com/", { headers: { "User-Agent": UA }, redirect: "manual" });
  const cookie = (r1.headers.get("set-cookie") || "").split(/,(?=\s*\w+=)/).map((c) => c.split(";")[0].trim())
    .filter((c) => /^(A1|A3|A1S)=/.test(c)).join("; ");
  if (!cookie) return null;
  const r2 = await fetch("https://query2.finance.yahoo.com/v1/test/getcrumb", { headers: { "User-Agent": UA, Cookie: cookie } });
  const crumb = r2.ok ? (await r2.text()).trim() : "";
  if (!crumb || crumb.length > 40 || crumb.includes("<")) return null;
  const s = { cookie, crumb };
  await cache.put(key, new Response(JSON.stringify(s), { headers: { "cache-control": "public, max-age=3600" } }));
  return s;
}

async function summary(sym, cache) {
  for (const fresh of [false, true]) {
    const s = await session(cache, fresh).catch(() => null);
    if (!s) { if (fresh) return null; continue; }  // saved session unreadable: make a fresh one
    const r = await fetch(
      `https://query2.finance.yahoo.com/v10/finance/quoteSummary/${encodeURIComponent(sym)}?modules=${MODULES}&crumb=${encodeURIComponent(s.crumb)}`,
      { headers: { "User-Agent": UA, Cookie: s.cookie, Accept: "application/json" } },
    );
    if (r.status === 401 || r.status === 403) continue; // stale session: get a new one once
    if (r.status === 429 && !fresh) { await new Promise((ok) => setTimeout(ok, 700)); continue; } // busy: one short retry
    if (!r.ok) return null;
    return (await r.json())?.quoteSummary?.result?.[0] || null;
  }
  return null;
}

async function dividendHistory(sym) {
  const r = await fetch(
    `https://query2.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?range=5y&interval=1mo&events=div`,
    { headers: { "User-Agent": UA, Accept: "application/json" } },
  );
  if (!r.ok) return [];
  const ev = (await r.json())?.chart?.result?.[0]?.events?.dividends || {};
  return Object.values(ev).map((d) => ({ date: d.date, amount: d.amount })).sort((a, b) => b.date - a.date);
}

async function news(sym, query) {
  const r = await fetch(
    `https://query2.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(query || sym)}&quotesCount=0&newsCount=12`,
    { headers: { "User-Agent": UA, Accept: "application/json" } },
  );
  if (!r.ok) return [];
  const items = (await r.json())?.news || [];
  const mine = items.filter((n) => (n.relatedTickers || []).includes(sym));
  return (mine.length >= 3 ? mine : items).slice(0, 8).map((n) => ({
    title: n.title, source: n.publisher, time: n.providerPublishTime, tickers: (n.relatedTickers || []).slice(0, 5),
  }));
}

function frequency(hist) {
  if (hist.length < 3) return null;
  const gaps = hist.slice(0, 6).map((d, i, a) => (i ? (a[i - 1].date - d.date) / 86400 : null)).filter(Boolean).sort((a, b) => a - b);
  const g = gaps[Math.floor(gaps.length / 2)];
  return g < 45 ? { label: "Monthly", days: 30 } : g < 120 ? { label: "Quarterly", days: 91 }
    : g < 240 ? { label: "Twice a year", days: 182 } : { label: "Yearly", days: 365 };
}

export async function onRequestGet({ request, waitUntil }) {
  const params = new URL(request.url).searchParams;
  const hintName = (params.get("n") || "").replace(/[^\w .&'-]/g, "").slice(0, 60);  // page-supplied name, for news
  const sym = (params.get("s") || "").toUpperCase().replace(/[^A-Z0-9.\-^=]/g, "").slice(0, 20);
  if (!sym) return json({ error: "bad request" }, 400, 60);
  const cache = caches.default;
  const key = new Request(`https://capitalcircuit.org/__info4/${sym}`);
  const hit = await cache.match(key);
  if (hit) return hit;

  let [q, hist, nws] = await Promise.all([
    summary(sym, cache).catch(() => null), dividendHistory(sym).catch(() => []), news(sym).catch(() => []),
  ]);
  // Mutual funds and coins rarely match by ticker: search their name instead (e.g. "Bitcoin", "Fidelity 500 Index")
  const nm = q?.price?.longName || q?.price?.shortName || hintName;
  if (nws.length < 2 && nm) nws = await news(sym, nm.replace(/\b(USD|Inc\.?|Corp\.?|Fund|Index|Admiral)\b/gi, "").trim()).catch(() => nws);
  const sd = q?.summaryDetail || {}, ce = q?.calendarEvents || {}, ks = q?.defaultKeyStatistics || {};
  const fd = q?.financialData || {}, pr = q?.price || {}, ap = q?.assetProfile || {}, fp = q?.fundProfile || {};
  const E = ce.earnings || {};
  const now = Date.now() / 1000;
  const freq = frequency(hist);
  const lastEx = hist[0]?.date ?? raw(sd.exDividendDate);
  const exDate = raw(ce.exDividendDate) ?? raw(sd.exDividendDate);
  const payDate = raw(ce.dividendDate);
  // Next ex-date: the announced one if it's still ahead, else an estimate from the usual spacing
  const nextEx = exDate && exDate > now ? { date: exDate, estimated: false }
    : lastEx && freq ? { date: lastEx + freq.days * 86400, estimated: true } : null;

  const out = {
    s: sym, name: pr.longName || pr.shortName || null, type: pr.quoteType || null,
    news: nws,
    dividend: {
      yield: raw(sd.dividendYield) ?? raw(sd.yield) ?? raw(sd.trailingAnnualDividendYield),
      rate: raw(sd.dividendRate) ?? raw(sd.trailingAnnualDividendRate),
      payout: raw(sd.payoutRatio), avg5y: raw(sd.fiveYearAvgDividendYield),
      exDate, payDate, lastAmount: hist[0]?.amount ?? raw(ks.lastDividendValue), lastEx,
      nextEx, frequency: freq?.label || null,
      history: hist.slice(0, 12),
    },
    earnings: {
      next: (E.earningsDate || []).map(raw).filter(Boolean),
      estimated: !!E.isEarningsDateEstimate,
      quarter: ((c) => c?.currentQuarterEstimateDate && c.currentQuarterEstimateYear ? `${c.currentQuarterEstimateDate} ${c.currentQuarterEstimateYear}` : null)(q?.earnings?.earningsChart),   // the calendar quarter the estimates are for
      eps: { avg: raw(E.earningsAverage), low: raw(E.earningsLow), high: raw(E.earningsHigh) },
      revenue: { avg: raw(E.revenueAverage), low: raw(E.revenueLow), high: raw(E.revenueHigh) },
      history: (q?.earnings?.earningsChart?.quarterly || []).slice(-4).map((x) => ({
        q: x.date, actual: raw(x.actual), estimate: raw(x.estimate), reported: raw(x.reportedDate),
        surprise: x.surprisePct != null ? +x.surprisePct : null,
      })),
    },
    valuation: {
      marketCap: raw(sd.marketCap) ?? raw(pr.marketCap), pe: raw(sd.trailingPE), forwardPe: raw(sd.forwardPE),
      eps: raw(ks.trailingEps), forwardEps: raw(ks.forwardEps), beta: raw(sd.beta) ?? raw(ks.beta3Year),
      priceToBook: raw(ks.priceToBook), profitMargin: raw(fd.profitMargins), revenueGrowth: raw(fd.revenueGrowth),
      debtToEquity: raw(fd.debtToEquity), freeCashflow: raw(fd.freeCashflow),
      expense: raw(fp?.feesExpensesInvestment?.annualReportExpenseRatio), totalAssets: raw(sd.totalAssets),
    },
    analysts: {
      rating: fd.recommendationKey && fd.recommendationKey !== "none" ? fd.recommendationKey : null,
      count: raw(fd.numberOfAnalystOpinions), target: raw(fd.targetMeanPrice),
      targetLow: raw(fd.targetLowPrice), targetHigh: raw(fd.targetHighPrice), price: raw(fd.currentPrice) ?? raw(pr.regularMarketPrice),
    },
    profile: {
      sector: ap.sector || null, industry: ap.industry || null, employees: ap.fullTimeEmployees || null,
      city: [ap.city, ap.state || ap.country].filter(Boolean).join(", ") || null,
      about: (ap.longBusinessSummary || fp.categoryName || "").slice(0, 700) || null,
      family: fp.family || null,
    },
    ownership: (() => {
      const mh = q?.majorHoldersBreakdown || {};
      const holders = (list) => (list || []).slice(0, 10).map((h) => ({
        name: h.organization, pct: raw(h.pctHeld), shares: raw(h.position), value: raw(h.value), change: raw(h.pctChange), date: raw(h.reportDate),
      })).filter((h) => h.name);
      return {
        insiders: raw(mh.insidersPercentHeld), institutions: raw(mh.institutionsPercentHeld),
        floatInstitutions: raw(mh.institutionsFloatPercentHeld), count: raw(mh.institutionsCount),
        top: holders(q?.institutionOwnership?.ownershipList), funds: holders(q?.fundOwnership?.ownershipList),
      };
    })(),
    short: {  // short INTEREST (open short positions), FINRA via Yahoo, reported twice a month
      shares: raw(ks.sharesShort), prior: raw(ks.sharesShortPriorMonth), pctFloat: raw(ks.shortPercentOfFloat),
      pctOut: raw(ks.sharesPercentSharesOut), days: raw(ks.shortRatio), date: raw(ks.dateShortInterest),
      priorDate: raw(ks.sharesShortPreviousMonthDate), float: raw(ks.floatShares),
    },
    detailed: !!q, // false = Yahoo's detailed data was unavailable; news + dividend history still shown
  };
  const res = json(out, 200, q ? TTL : 120);
  if (q) waitUntil(cache.put(key, res.clone()));  // don't keep a partial answer at the edge
  return res;
}

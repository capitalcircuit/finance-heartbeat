// GET /api/partner: the Hyperliquid referral link, only for visitors in places where it may be shown.
// Hyperliquid restricts the US and Ontario (all of Canada is left out here); the UK limits crypto promotions; the rest are sanctioned places.
// Unknown country, Tor and anything unclear = no link. Never cache this answer at the edge: it depends on the visitor.
const NO = new Set(["US", "PR", "VI", "GU", "AS", "MP", "UM", "CA", "GB", "CU", "IR", "KP", "SY", "RU", "BY", "UA", "MM", "VE", "AF", "SD", "SS", "T1", "XX"]);
export const onRequestGet = ({ request }) => {
  const c = String(request.cf?.country || "").toUpperCase(), ok = /^[A-Z]{2}$/.test(c) && !NO.has(c);
  return new Response(JSON.stringify(ok ? { hl: "https://app.hyperliquid.xyz/join/CAPITALCIRCUIT" } : {}),
    { headers: { "content-type": "application/json; charset=utf-8", "cache-control": "private, no-store" } });
};

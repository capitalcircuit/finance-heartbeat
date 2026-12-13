// Questions and answers: shown on the page as plain text and described to search engines as a schema.org FAQPage (same words in both).
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
export const faqHtml = (qa) => qa.map(([q, a]) => `<h3>${esc(q)}</h3><p>${esc(a)}</p>`).join("");
export const faqLd = (qa, url) => ({ "@type": "FAQPage", "@id": `${url}#faq`, mainEntity: qa.map(([q, a]) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })) });
// The readable section sits at the top of the HTML; the app moves it to the bottom of the page once it has started.
export const section = (html) => ({ element(e) { if (!html) return e.remove(); e.removeAttribute("data-home"); e.setInnerContent(html, { html: true }); } });

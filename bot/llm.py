"""AI brief, written in two passes: (1) write from pre-computed FACTS, (2) fact-check and tighten.

Default: free, local abliterated model via Ollama (runs inside GitHub Actions).
Optional: Venice AI when VENICE_API_KEY is set.
"""
import json
import os
import re
import time

from .util import http

SYSTEM = (
    "You are a senior markets strategist writing a short, high-signal brief for experienced traders. "
    "You are given FACTS (pre-computed analysis you should trust and build on) and DATA (raw numbers for support). "
    "Rules: every sentence must contain a specific number, ticker or name from FACTS/DATA. Never invent anything. "
    "No generic filler ('investors are cautious', 'markets were mixed', 'time will tell'). "
    "Explain WHY things matter and connect dots (e.g. a sector move plus a headline, an insider buying after a drop). "
    "If a cause is unknown, say it is unknown rather than guessing. "
    "Size words must match the dollars: quote the amount; 'large/heavy' only for at least $1M insider or $250K Congress. "
    "Small or routine trades are noise; skip them unless the FACTS flag them. Signal scores are on a 0-12 scale and ONLY "
    "insider buys have them: never give a score to anything else. Copy numbers exactly as FACTS/DATA write them, next to the "
    "ticker they belong to; never compute or guess a price, a dollar amount or a percentage. Congress disclosures give dollar "
    "RANGES, not prices. A sector that fell less than others did NOT rise.\n"
    "STYLE - write like a sharp desk note from a top trading desk, in plain, confident English:\n"
    "- Lead with the so-what, then the evidence. Example: 'Rate fears, not earnings, sank tech: the 10Y jumped to 4.41% and "
    "NVDA (-3.2%) and AMD (-2.8%) led the Nasdaq's 1.1% drop.' NOT 'Technology stocks experienced declines today.'\n"
    "- Active verbs (bought, sank, ripped, lagged, rotated); short sentences mixed with longer ones.\n"
    "- Exact figures ($4.2M, +3.1%, 4.41%), never vague ones ('significant', 'notable amount').\n"
    "- Big words (soar, plunge, crash, surge) only for moves of 5% or more on a stock, 2% or more on an index.\n"
    "- No hedging stacks ('may potentially'), no openers like 'Notably', 'Overall', 'In conclusion', no emojis.\n"
    "- Connect cause and effect across sections when the FACTS support it (rates -> growth stocks, dollar -> gold, risk mood -> crypto).\n"
    "- Plain words a reader can check. Breadth is a share of stocks ('263 of 503 stocks rose'), never a 'breadth gain'. "
    "Never write 'fear-to-risk shift', 'risk-on/off shift', 'momentum was driven by', 'reinforcing', 'tailwind', 'headwind'.\n"
    "- Skip anything that moved 0.00% or that the FACTS don't call notable; don't list every category.\n"
    "- Members of Congress are NOT insiders: insiders are a company's own officers, directors and large owners.\n"
    "- Fear & Greed runs from 0 (extreme fear) to 100 (extreme greed): under 45 is fear and is never 'bullish'.\n"
    "- Don't recite fund categories or lists of trending coins.\n"
    "- Congress: 'three House members disclosed MSFT purchases', never 'Congress added members to MSFT'.\n"
    "- VIX is a fear gauge, not a price level for stocks: never call it support or resistance."
)

LIVE_SESSION = (
    "TIMING: this brief is written DURING the regular U.S. session (it is {now} ET; the market closes at 4:00 PM). "
    "Nothing has closed yet: NEVER write closed, settled, ended, finished or 'on the day' for U.S. stocks, indexes, "
    "the VIX or yields. Write 'is up 0.4%', 'was trading at 7,085', 'so far today'.\n"
)

CLOSED_SESSION = (
    "TIMING: it is {now}. U.S. stock markets are CLOSED. All stock, index, VIX, yield and commodity moves are from {last}'s "
    "session: write them in the past tense and name the day ('On {last}, the S&P 500 rose 0.3%'), never 'today'. "
    "Crypto trades all weekend, so crypto moves are current.\n"
)

FORMAT = (
    "Write Markdown, at most 320 words, with exactly these bold headers on their own lines:\n"
    "**Bottom line** - the single most important takeaway in 1-2 sentences (include what changed since the previous brief, if one is given).\n"
    "**Market** - regime, what drove it, sectors, rates/dollar/commodities, notable ETF/fund moves.\n"
    "**Smart money** - the best insider signals (with score and why) plus anything notable from Congress.\n"
    "**Crypto** - BTC/ETH, sentiment, crypto ETFs (IBIT/ETHA), standout movers or trending coins.\n"
    "**Watch next** - 3 specific, checkable things, each a full sentence saying what to watch and why "
    "(e.g. 'Whether UAL holds above $110 after its 8.9% jump on cheaper fuel.'). Never 'Ticker X for a possible breakout'."
)

OVERNIGHT_FORMAT = (
    "This is the OVERNIGHT brief: U.S. stock markets are closed. Sum up what happened overseas overnight, using the OVERNIGHT "
    "facts first (Asia, Europe, futures, currencies, overseas headlines); yesterday's U.S. session is only background (call it "
    "'yesterday'). Explain how it may matter for the U.S. open, only where the facts support it.\n"
    "Write Markdown, at most 340 words, with exactly these bold headers on their own lines:\n"
    "**Bottom line** - the overnight story in 1-2 sentences.\n"
    "**Asia** - Japan (Nikkei, yen) and China (Shanghai, Shenzhen, Hang Seng, yuan) first, then Korea, Taiwan, Australia, India; "
    "the headlines behind the moves.\n"
    "**Europe** - the major indexes and the main headlines.\n"
    "**U.S. futures & macro** - S&P/Nasdaq/Dow futures, 10Y yield, dollar, oil, gold.\n"
    "**Crypto** - BTC/ETH overnight, standout movers.\n"
    "**Watch next** - 3 specific, checkable things for the U.S. session (a level, a ticker, a release time)."
)

PREMARKET_FORMAT = (
    "This is a PRE-MARKET brief: the regular session has NOT opened yet. Write about what is happening BEFORE the open, "
    "using the PRE-MARKET facts first; yesterday's session is only background (call it 'yesterday').\n"
    "Write Markdown, at most 320 words, with exactly these bold headers on their own lines:\n"
    "**Bottom line** - how the open is setting up in 1-2 sentences (futures direction and the main reason, if FACTS give one).\n"
    "**Futures & overnight** - S&P/Nasdaq/Dow/Russell futures, Asia and Europe, 10Y yield, dollar, oil, gold.\n"
    "**Pre-market movers** - the biggest S&P 500 gainers and losers before the open and the headline behind each (if any).\n"
    "**Today's calendar** - economic releases with their ET times, and notable earnings before the open / after the close.\n"
    "**Crypto** - BTC/ETH overnight, sentiment, standout movers.\n"
    "**Watch next** - 3 specific, checkable things for the session (a level, a ticker, a release time)."
)

REVIEW = (
    "You are the editor. Check the DRAFT against FACTS and DATA. Fix wrong numbers, remove any claim not "
    "supported by them, remove exaggeration and filler, keep the same bold headers as the draft and the 320-word limit. "
    "Then sharpen the language: make **Bottom line** one punchy, specific sentence; replace vague words with exact figures; "
    "use active verbs; cut any sentence that says nothing a trader could act on. "
    "Output ONLY the corrected brief, nothing else."
)


def _clean(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    return text.strip().removeprefix("```markdown").removeprefix("```").removesuffix("```").strip()


def _think_level(model, kind):
    # CPU-only runner (~6 tokens/s): "medium" reasoning burned 12,000 tokens in 33 min and wrote nothing (2026-12-10),
    # while "low" wrote a full brief in 3 min. The smarts come from the pre-computed FACTS and the prompt, not long thinking.
    if "gpt-oss" in model:
        return "low"
    if "qwen3" in model:
        return False
    return None


DEBUG = []  # written to data/llm_debug.json so runs can be diagnosed without Actions logs


def _ollama_chat(model, messages, kind, host):
    think = _think_level(model, kind)
    for attempt in range(2):
        body = {"model": model, "stream": False, "messages": messages,
                "options": {"temperature": 0.3, "num_ctx": 16384, "num_predict": 3000}}
        if think is not None:
            body["think"] = think
        t0 = time.time()
        r = json.loads(http(f"{host}/api/chat", data=body, timeout=1200, retries=1))
        msg = r.get("message") or {}
        out = _clean(msg.get("content"))
        DEBUG.append({"model": model, "kind": kind, "think": think, "secs": round(time.time() - t0),
                      "prompt_tokens": r.get("prompt_eval_count"), "out_tokens": r.get("eval_count"),
                      "done_reason": r.get("done_reason"), "content_chars": len(out),
                      "thinking_chars": len(msg.get("thinking") or "")})
        if len(out.split()) >= 40:
            return out
        # empty answer = it spent everything thinking; retry with less reasoning
        think = "low" if "gpt-oss" in model else False
    raise RuntimeError(f"{model} returned an empty answer")


def _ollama(system, user, cfg, kind):
    host = os.environ.get("OLLAMA_HOST_URL") or cfg["ollama_host"]
    models = [os.environ.get("OLLAMA_MODEL") or cfg["ollama_model"]]
    if fb := (os.environ.get("OLLAMA_FALLBACK") or cfg.get("ollama_fallback")):
        models.append(fb)
    last = None
    for i, model in enumerate(models):
        try:
            if i > 0:  # fallback model is only downloaded when needed
                print(f"  pulling fallback model {model}")
                http(f"{host}/api/pull", data={"model": model, "stream": False}, timeout=1800, retries=1)
            msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            return _ollama_chat(model, msgs, kind, host), model
        except Exception as e:
            last = e
            DEBUG.append({"model": model, "error": str(e)[:300]})
            print(f"  model {model} failed: {e}")
    raise last


def _venice(system, user, cfg, kind):
    model = os.environ.get("VENICE_MODEL") or cfg["venice_model"]
    body = {"model": model, "temperature": 0.25,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "venice_parameters": {"include_venice_system_prompt": False}}
    r = json.loads(http(f"{cfg['venice_base_url']}/chat/completions", data=body, timeout=600, retries=2,
                        headers={"Authorization": f"Bearer {os.environ['VENICE_API_KEY']}"}))
    return _clean(r["choices"][0]["message"]["content"]), f"venice/{model}"


def brief(facts, data_text, cfg, kind="hourly", previous=None, meta=None):
    """Returns (markdown, model_name) or (None, reason). The model name is for logs only, never shown on the site."""
    llm = cfg["llm"]
    provider = os.environ.get("LLM_PROVIDER") or llm["provider"]
    order = ["venice", "ollama"] if provider == "venice" else ["ollama", "venice"]
    context = "FACTS:\n" + "\n".join(f"- {f}" for f in facts) + f"\n\nDATA:\n{data_text}"
    evidence = context  # the fact-check uses only real data, never the previous brief (it may hold the model's own mistakes)
    if previous and previous.get("text"):
        context += (f"\n\nPREVIOUS BRIEF ({previous.get('time', 'earlier')}), for context only - say what CHANGED since it "
                    f"(new signals, moves that extended or reversed); do not repeat it, and NEVER quote its numbers or "
                    f"compare against them (they can't be checked; use only numbers from FACTS and DATA):\n{previous['text'][:1800]}")
    weekend = weekend_label() if kind in ("hourly", "daily") else None
    live = None if kind in ("premarket", "overnight", "daily") else session_open()
    errors = []
    for p in order:
        if p == "venice" and not os.environ.get("VENICE_API_KEY"):
            continue
        call = _venice if p == "venice" else _ollama
        try:
            fmt = {"premarket": PREMARKET_FORMAT, "overnight": OVERNIGHT_FORMAT}.get(kind, FORMAT)
            if live:
                fmt = LIVE_SESSION.format(now=live) + fmt
            elif weekend:
                fmt = CLOSED_SESSION.format(now=weekend, last="Friday") + fmt
            draft, model = call(SYSTEM, f"{fmt}\n\n{context}", llm, kind)
            print(f"  draft written by {model} ({len(draft.split())} words); reviewing...")
            try:
                final, _ = call(REVIEW, f"{context}\n\nDRAFT:\n{draft}", llm, "review")
                if "**Bottom line**" in final and len(final.split()) > 60:
                    draft = final
            except Exception as e:
                print(f"  review pass failed, keeping draft: {e}")
            if live:
                draft = live_wording(draft)
            elif weekend:
                draft = past_tense(draft)
            draft = crypto_wording(draft)
            clean, dropped = verify(draft, evidence, meta)
            DEBUG.append({"fact_check_dropped": dropped})
            if dropped:
                print(f"  fact-check removed {len(dropped)} sentence(s) with numbers not in the data")
            if "**Bottom line**" not in clean and len(clean.split()) >= 40:
                # the opening failed the check but the rest held up: open with a bottom line built from the facts
                clean = f"**Bottom line**\n{facts_bottom_line(facts)}\n\n{clean}"
                DEBUG.append({"bottom_line": "from facts"})
            if "**Bottom line**" not in clean or len(clean.split()) < 60:
                # too much was made up: publish nothing, so the page keeps the last checked brief
                raise RuntimeError(f"fact-check rejected the brief ({len(dropped)} sentences with numbers not in the data)")
            return with_watch(clean, meta, kind), model
        except Exception as e:
            errors.append(f"{p}: {e}")
    return None, "; ".join(errors) or "no LLM available"


def session_open(now=None):
    """'2:55 PM' while the regular U.S. session is open (weekdays 9:30-4:00 ET), else None. Holidays aren't known here."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = now or datetime.now(ZoneInfo("America/New_York"))
    if now.weekday() >= 5 or not (9 * 60 + 30 <= now.hour * 60 + now.minute < 16 * 60):
        return None
    return now.strftime("%-I:%M %p")


def weekend_label(now=None):
    """'Saturday, 3:55 PM ET' on a weekend, else None."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = now or datetime.now(ZoneInfo("America/New_York"))
    return now.strftime("%A, %-I:%M %p ET") if now.weekday() >= 5 else None


_PAST = {"rises": "rose", "gains": "gained", "climbs": "climbed", "jumps": "jumped", "drops": "dropped", "falls": "fell", "slips": "slipped",
         "slides": "slid", "adds": "added", "loses": "lost", "sinks": "sank", "declines": "declined", "advances": "advanced"}


def past_tense(md):
    """Weekend briefs describe Friday: 'rises 0.28%' -> 'rose 0.28%' (only right before a number, so nouns are left alone)."""
    return re.sub(r"\b(" + "|".join(_PAST) + r")(?=\s+(?:by\s+)?[+\-−$]?\d)", lambda m: _PAST[m.group(1)], md)


def crypto_wording(md):
    """Coins trade around the clock, so they never 'close': 'BTC closed at 47,810' -> 'BTC is at 47,810'."""
    return re.sub(r"\b(BTC|ETH|SOL|Bitcoin|Ether|Ethereum|Solana) (?:closed|settled|ended|finished)(?: the day)? at\b", r"\1 is at", md)


_BIG_ECON = re.compile(r"\b(CPI|PPI|PCE|Nonfarm Payrolls|Unemployment Rate|Fed Interest Rate Decision|FOMC (?:Statement|Press Conference|Economic Projections|"
                       r"Meeting Minutes)|Retail Sales|GDP|Initial Jobless Claims|ISM \w+ PMI|ISM Manufacturing PMI)\b")


def watch_items(meta, now=None):
    """Up to 3 real upcoming events from the calendars: the biggest earnings report and the next major U.S. releases."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = now or datetime.now(ZoneInfo("America/New_York"))
    cal, key, out = (meta or {}).get("cal") or {}, now.strftime("%Y-%m-%d %H:%M"), []
    day = lambda d: "Today" if d == key[:10] else datetime.strptime(d, "%Y-%m-%d").strftime("%A")
    clock = lambda t: datetime.strptime(t, "%H:%M").strftime("%-I:%M %p ET")
    cut = {"Before open": "09:30", "After close": "16:00"}
    ern = [e for e in cal.get("earnings", []) if (e.get("cap") or 0) >= 2e10 and f"{e['date']} {cut.get(e.get('time'), '16:00')}" > key]
    ern = sorted(ern, key=lambda e: (e["date"], -e["cap"]))
    eco = [e for e in cal.get("economy", []) if re.match(r"\d{1,2}:\d{2}$", e.get("et") or "") and _BIG_ECON.search(e.get("event") or "")
           and f"{e['date']} {e['et']:0>5}" > key]
    seen, slots = set(), {}
    for e in sorted(eco, key=lambda e: (e["date"], f"{e['et']:0>5}")):   # one line per release time: CPI and Core CPI come out together
        slots.setdefault((e["date"], e["et"]), []).append(e)
    def eco_line(k):
        names = list(dict.fromkeys(x["event"].strip() for x in slots[k]))[:2]
        exp = next((x for x in slots[k] if x.get("consensus")), None)
        tail = f"; economists expect {exp['event'].strip()} of {exp['consensus']} (previous {exp['previous']})" if exp and exp.get("previous") else ""
        return (k[0], f"{day(k[0])}, {clock(k[1])}: {' and '.join(names)}{tail}.")
    for e in ern[:3]:
        if e["symbol"] in seen:
            continue
        seen.add(e["symbol"])
        when = {"Before open": "before the open", "After close": "after the close"}.get(e.get("time"), "")
        est = e.get("eps_est")
        tail = f"; analysts expect EPS of {'-' if est < 0 else ''}${abs(est):.2f}" if est is not None else ""
        out.append((e["date"], f"{day(e['date'])}{' ' + when if when else ''}: {e['name']} ({e['symbol']}) reports earnings{tail}."))
    lines = sorted([eco_line(k) for k in list(slots)[:2]] + out[:max(1, 3 - min(2, len(slots)))], key=lambda x: x[0])
    return [x[1] for x in lines[:3]]


def with_watch(md, meta, kind):
    """'Watch next' comes from the calendars (real events with dates), not from the model's guesses."""
    if kind == "premarket":
        return md
    items = watch_items(meta)
    body = re.split(r"(?m)^\s*\*\*Watch next\*\*", md)[0].rstrip() if items else md
    return body + ("\n\n**Watch next**\n" + "\n".join(f"- {x}" for x in items) if items else "")


_CLOSE_WORDS = [  # end-of-day wording -> intraday wording (the session is still open)
    (r"\b(closed|settled|ended|finished) (the (?:day|session) )?(up|down|higher|lower|flat)\b", r"is \3"),
    (r"\b(closed|settled|ended|finished) at\b", "was at"),
    (r"\b(closed|settled|ended|finished) (?=[+\-−]?\d)", "is "),
    (r"\bat the close\b", "so far today"),
    (r"\bon the day\b", "so far today"),
]
_CLOSE_LEFT = re.compile(r"\b(closed|closing|settled|ended the (?:day|session)|finished the (?:day|session))\b", re.I)


def live_wording(md):
    """While the market is open: rewrite 'closed at X' style wording; drop sentences that still claim a close."""
    out = []
    for para in md.split("\n"):
        for a, b in _CLOSE_WORDS:
            para = re.sub(a, b, para, flags=re.I)
        if _CLOSE_LEFT.search(para) and not re.match(r"^\s*\*\*[^*]+\*\*\s*$", para):
            sents = re.split(r"(?<=[.!?])\s+(?=[A-Z*\d(\"])", para)
            kept = [x for x in sents if not _CLOSE_LEFT.search(x)]
            DEBUG.append({"dropped_close_wording": [x for x in sents if _CLOSE_LEFT.search(x)]})
            para = " ".join(kept)
        out.append(para)
    return "\n".join(out)


# ---------- code-written brief: used when the AI draft fails the fact-check, so the page never shows a stale brief ----------
def _short(f):
    """A fact line without the long news blurb in parentheses at its end."""
    return re.sub(r'"\s*\((?:[^()]|\([^()]*\))*\)\s*$', '"', f).strip()


def facts_bottom_line(facts):
    reg = next((f for f in facts if f.startswith("Regime:")), None)
    sec = next((f for f in facts if f.startswith("Best sector")), None)
    out = []
    if reg:
        m = re.match(r"Regime:\s*([A-Z\-]+)\s*-\s*(.*)", reg)
        out.append(f"Market regime {m.group(1).lower()}: {m.group(2).rstrip('.')}." if m else reg.rstrip(".") + ".")
    if sec:
        out.append(sec.rstrip(".") + ".")
    return " ".join(out) or (_short(facts[0]) if facts else "")


def facts_brief(facts):
    """A short brief made only from the computed facts (every number is real data). None if there are no facts."""
    if not facts:
        return None
    groups = {"What's moving": [], "Insiders & Congress": [], "Crypto": []}
    for f in facts:
        if f.startswith(("Regime:", "Best sector")) or f.startswith(("Fund", "Best funds", "IBIT", "ETHA")):
            continue
        if f.startswith(("Insider", "Cluster", "Congress")):
            k = "Insiders & Congress"
        elif re.search(r"crypto|bitcoin|\b(BTC|ETH|SOL)\b|coins?\b|Fear & Greed", f, re.I):
            k = "Crypto"
        else:
            k = "What's moving"
        groups[k].append(_short(f))
    md = ["**Bottom line**", facts_bottom_line(facts)]
    for k, n in (("What's moving", 8), ("Insiders & Congress", 5), ("Crypto", 6)):
        if groups[k]:
            md += ["", f"**{k}**"] + [f"- {x}" for x in groups[k][:n]]
    return "\n".join(md)


# ---------- code fact-check: every number must come from the data, next to the same ticker/name ----------
_NUM = re.compile(r"(?<![\w.])[-+−]?\$?(\d[\d,]*(?:\.\d+)?)")
_ENT = re.compile(r"\b[A-Z][A-Z0-9.]{1,5}\b")
_SKIP_ENT = {"AI", "ET", "US", "USD", "CEO", "CFO", "ETF", "ETFS", "IPO", "YTD", "EPS", "AND", "THE", "M", "B", "K", "BP"}
_SECTORS = ("Consumer Staples", "Consumer Discretionary", "Information Technology", "Health Care", "Financials", "Energy",
            "Utilities", "Industrials", "Materials", "Real Estate", "Communication Services")
# words in a sentence -> the word(s) that label the same thing in FACTS/DATA (matched without case)
_ALIASES = {"s&p": ["s&p 500"], "nasdaq": ["nasdaq"], "dow": ["dow"], "russell": ["russell"], "vix": ["vix"],
            "10y": ["10y"], "10-year": ["10y"], "10‑year": ["10y"], "treasury": ["10y"], "yield": ["10y", "yield"],
            "dollar": ["dollar"], "dxy": ["dollar"], "gold": ["gold"], "oil": ["oil"], "wti": ["oil"],
            "bitcoin": ["bitcoin", "btc"], "btc": ["bitcoin", "btc"], "ethereum": ["ethereum", "eth"], "eth": ["ethereum", "eth"],
            "fear": ["fear"], "greed": ["fear"], "breadth": ["breadth"], "dominance": ["dominance"], "market cap": ["market cap"]}


def _nums(text):
    out = []
    for m in _NUM.finditer(text):
        try:
            out.append((float(m.group(1).replace(",", "")), m.group(1)))
        except ValueError:
            pass
    return out


def _matches(v, raw, pool):
    dec = len(raw.split(".")[1]) if "." in raw else 0
    tol = 0.5 * 10 ** -dec + 1e-9  # allow the model to round: 4.381 -> 4.38, 7046.57 -> 7,047
    return any(abs(v - c) <= tol for c, _ in pool)


def _entity_lines(sentence, lines):
    """Context lines about the things this sentence names (tickers, sectors, indices, assets)."""
    low = sentence.lower()
    tick = {e for e in _ENT.findall(sentence) if e not in _SKIP_ENT}
    words = {s.lower() for s in _SECTORS if s.lower() in low}
    words |= {t for k, ts in _ALIASES.items() if k in low for t in ts}
    if not tick and not words:
        return []
    return [l for l in lines if any(re.search(rf"\b{re.escape(t)}\b", l) for t in tick) or any(w in l.lower() for w in words)]


# ---------- meaning checks: sector labels and up/down direction must match the data ----------
_LABELS = {  # a stock called this must be in one of these sectors
    r"defensive": {"Consumer Staples", "Utilities", "Health Care"},
    r"cyclical": {"Consumer Discretionary", "Industrials", "Materials", "Energy", "Financials"},
    r"chip|semiconductor|semis\b": {"Information Technology"},
    r"\btech\b|technology|software": {"Information Technology", "Communication Services"},
    r"\bbanks?\b|financials?\b|lenders?": {"Financials"},
    r"energy|oil (?:stocks|names|producers|majors)": {"Energy"},
    r"utilit": {"Utilities"}, r"staples": {"Consumer Staples"}, r"health ?care|pharma|biotech": {"Health Care"},
    r"retail|consumer discretionary": {"Consumer Discretionary"},
}
_UP = re.compile(r"\b(rose|rise|rising|gain(?:s|ed|ing)?|rall(?:y|ied|ies)|climb(?:s|ed)?|jump(?:s|ed)?|advanc(?:e|ed|es)|surg(?:e|ed|es)|soar(?:s|ed)?|"
                 r"higher|outperform(?:s|ed)?|benefit(?:s|ed)?|strength|popped|up\b)", re.I)
_DOWN = re.compile(r"\b(f[ae]ll|falls|falling|drop(?:s|ped)?|slid|slip(?:s|ped)?|declin(?:e|ed|es)|sank|sink(?:s)?|tumbl(?:e|ed|es)|plung(?:e|ed|es)|"
                   r"los(?:s|ses|t)|lower|weak(?:ness|er)?|underperform(?:s|ed)?|lagg?(?:ed|s)?|down\b|slump(?:s|ed)?|retreat(?:s|ed)?)", re.I)
_CLAUSE = re.compile(r"\s*(?:[,;:]|\bwhile\b|\bbut\b|\bwhereas\b|\bthough\b|\balthough\b)\s*")


def meaning_errors(sent, meta):
    """Reasons a sentence misstates the data (wrong sector label, wrong direction). Empty list = fine."""
    if not meta:
        return []
    sec, d1 = meta.get("sector", {}), meta.get("d1", {})
    errs = []
    m = re.search(r"Fear\s*(?:&|and)\s*Greed\D{0,30}?(\d{1,3})", sent, re.I)
    if m and int(m.group(1)) < 45 and re.search(r"\b(bullish|optimis\w+|upbeat|greedy|euphori\w+)\b", sent, re.I):
        errs.append(f"Fear & Greed {m.group(1)} called bullish")
    if m and int(m.group(1)) > 55 and re.search(r"\b(bearish|pessimis\w+|panic|fearful)\b", sent, re.I):
        errs.append(f"Fear & Greed {m.group(1)} called bearish")
    # members of Congress are not company insiders, and only insider buys are scored
    if re.search(r"\binsiders?\b|\bscored?\b", sent, re.I) and any(x in sent.lower() for x in meta.get("members", [])):
        errs.append("a member of Congress described as an insider")
    for clause in _CLAUSE.split(sent):
        if not clause or len(clause) < 4:
            continue
        # tickers (not the P in "S&P"), and sector names, with their positions
        ents = [(m.start(), m.group(0)) for m in re.finditer(r"(?<![&\w])[A-Z][A-Z.\-]{0,5}\b", clause) if m.group(0) in sec]
        ents += [(clause.lower().index(x.lower()), x) for x in _SECTORS if x.lower() in clause.lower()]
        for pat, ok in _LABELS.items():
            if re.search(pat, clause, re.I):
                errs += [f"{t} is {sec[t]}, not '{pat}'" for _, t in ents if t in sec and sec[t] not in ok]
        words = [(m.start(), True) for m in _UP.finditer(clause)] + [(m.start(), False) for m in _DOWN.finditer(clause)]
        if not words:
            continue
        for pos, name in ents:
            v = d1.get(name)
            if v is None or abs(v) < 0.05:
                continue
            up = min(words, key=lambda w: abs(w[0] - pos))[1]  # the direction word closest to this name
            if (v > 0) != up:
                errs.append(f"{name} {'up' if up else 'down'} claimed, data {v:+.2f}%")
    return errs


def tidy(md, context):
    """Plain spaces and hyphens (the model writes 'Elvira\\u202fSalazar', '0.28\\u202f%', which hid names from the checks), and
    breadth as 'N of M stocks rose' (it once read the data's '241/502 up' as '241 up / 502 down')."""
    md = re.sub(r"[\u00a0\u2007\u2009\u202f]", " ", md).replace("\u2011", "-")
    md = re.sub(r"(\d) %", r"\1%", md)
    for n, m in set(re.findall(r"\b(\d+)/(\d+) up\b", context)):
        said = f"{n} of {m} stocks rose"
        md = re.sub(rf"\b(?:(?:market )?breadth (?:was |at |of )?)?{n}(?: up)? ?(?:/|,|and|to|vs\.?) ?{m} (?:down|up)\b", said, md, flags=re.I)
    return md


def verify(md, context, meta=None):
    """Drops sentences whose numbers aren't in the data, or that mislabel a stock's sector or get a move's direction
    wrong (meta = {"sector": {ticker: sector}, "d1": {ticker or sector: % today}}). Returns (clean_md, dropped)."""
    md = tidy(md, context)
    lines = context.splitlines()
    all_nums = _nums(context)
    dropped, out = [], []
    for para in md.split("\n"):
        if re.match(r"^\s*\*\*[^*]+\*\*\s*$", para) or not para.strip():
            out.append(para)
            continue
        keep = []
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z*\d(\"])", para):
            ent_lines = _entity_lines(sent, lines)
            pool = _nums("\n".join(ent_lines)) if ent_lines else all_nums
            bad = [raw for v, raw in _nums(sent)
                   if not (v <= 12 and raw.isdigit())          # list numbers, "3 members", "10-year"
                   and not _matches(v, raw, pool) and not (ent_lines and _matches(v, raw, all_nums) and v in (500, 2000, 100))]
            if bad or meaning_errors(sent, meta):
                dropped.append(sent)
            else:
                keep.append(sent)
        if keep:
            out.append(" ".join(keep))
    # drop headers whose section is now empty
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    parts = re.split(r"(?m)^(\s*\*\*[^*\n]+\*\*\s*)$", text)
    keep = [parts[0]] if parts[0].strip() else []
    for i in range(1, len(parts), 2):
        if parts[i + 1].strip():
            keep += [parts[i].strip(), parts[i + 1].strip()]
    return "\n\n".join(keep).replace("**\n\n", "**\n"), dropped


def split_crypto(md):
    """Pulls the **Crypto** section out of the brief for the crypto tab."""
    if not md:
        return None
    m = re.search(r"\*\*Crypto\*\*\s*[:\-–]?\s*(.*?)(?=\n\s*\*\*[A-Z][^*]+\*\*|\Z)", md, re.S)
    return m.group(1).strip() if m else None

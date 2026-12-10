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
    "Small or routine trades are noise; skip them unless the FACTS flag them. Signal scores are on a 0-12 scale.\n"
    "STYLE - write like a sharp desk note from a top trading desk, in plain, confident English:\n"
    "- Lead with the so-what, then the evidence. Example: 'Rate fears, not earnings, sank tech: the 10Y jumped to 4.41% and "
    "NVDA (-3.2%) and AMD (-2.8%) led the Nasdaq's 1.1% drop.' NOT 'Technology stocks experienced declines today.'\n"
    "- Active verbs (bought, sank, ripped, lagged, rotated); short sentences mixed with longer ones.\n"
    "- Exact figures ($4.2M, +3.1%, 4.41%), never vague ones ('significant', 'notable amount').\n"
    "- Big words (soar, plunge, crash, surge) only for moves of 5% or more on a stock, 2% or more on an index.\n"
    "- No hedging stacks ('may potentially'), no openers like 'Notably', 'Overall', 'In conclusion', no emojis.\n"
    "- Connect cause and effect across sections when the FACTS support it (rates -> growth stocks, dollar -> gold, risk mood -> crypto)."
)

FORMAT = (
    "Write Markdown, at most 320 words, with exactly these bold headers on their own lines:\n"
    "**Bottom line** - the single most important takeaway in 1-2 sentences (include what changed since the previous brief, if one is given).\n"
    "**Market** - regime, what drove it, sectors, rates/dollar/commodities, notable ETF/fund moves.\n"
    "**Smart money** - the best insider signals (with score and why) plus anything notable from Congress.\n"
    "**Crypto** - BTC/ETH, sentiment, crypto ETFs (IBIT/ETHA), standout movers or trending coins.\n"
    "**Watch next** - 3 specific, checkable things (a level, a ticker, an event)."
)

REVIEW = (
    "You are the editor. Check the DRAFT against FACTS and DATA. Fix wrong numbers, remove any claim not "
    "supported by them, remove exaggeration and filler, keep the same five bold headers and the 320-word limit. "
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


def brief(facts, data_text, cfg, kind="hourly", previous=None):
    """Returns (markdown, model_name) or (None, reason). The model name is for logs only, never shown on the site."""
    llm = cfg["llm"]
    provider = os.environ.get("LLM_PROVIDER") or llm["provider"]
    order = ["venice", "ollama"] if provider == "venice" else ["ollama", "venice"]
    context = "FACTS:\n" + "\n".join(f"- {f}" for f in facts) + f"\n\nDATA:\n{data_text}"
    if previous and previous.get("text"):
        context += (f"\n\nPREVIOUS BRIEF ({previous.get('time', 'earlier')}), for context only - say what CHANGED since it "
                    f"(new signals, moves that extended or reversed); do not repeat it:\n{previous['text'][:1800]}")
    errors = []
    for p in order:
        if p == "venice" and not os.environ.get("VENICE_API_KEY"):
            continue
        call = _venice if p == "venice" else _ollama
        try:
            draft, model = call(SYSTEM, f"{FORMAT}\n\n{context}", llm, kind)
            print(f"  draft written by {model} ({len(draft.split())} words); reviewing...")
            try:
                final, _ = call(REVIEW, f"{context}\n\nDRAFT:\n{draft}", llm, "review")
                if "**Bottom line**" in final and len(final.split()) > 60:
                    draft = final
            except Exception as e:
                print(f"  review pass failed, keeping draft: {e}")
            return draft, model
        except Exception as e:
            errors.append(f"{p}: {e}")
    return None, "; ".join(errors) or "no LLM available"


def split_crypto(md):
    """Pulls the **Crypto** section out of the brief for the crypto tab."""
    if not md:
        return None
    m = re.search(r"\*\*Crypto\*\*\s*[:\-–]?\s*(.*?)(?=\n\s*\*\*[A-Z][^*]+\*\*|\Z)", md, re.S)
    return m.group(1).strip() if m else None

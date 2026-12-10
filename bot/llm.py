"""AI brief. Default: free local abliterated model via Ollama. Optional: Venice AI (VENICE_API_KEY)."""
import json
import os
import re

from .util import http

SYSTEM = (
    "You are a sharp, skeptical markets analyst writing a heartbeat brief for an experienced trader. "
    "Use ONLY the data provided; never invent numbers, tickers or events. Be specific and dense, no filler. "
    "Insider buying signal strength: open-market buys by CEO/CFO/Chair or several insiders (clusters) "
    "matter most; larger buys relative to existing stake matter more; 10b5-1 planned trades and "
    "10% owner/fund trades matter less. Sells are weak signals unless huge or clustered. "
    "Size language must match the dollars: always quote the actual amount; never call anything 'heavy', 'large', "
    "'massive' or 'aggressive' unless it is at least $1M (insiders) or at least $250K (Congress, using the low end of the range). "
    "Congress trades under $50K are routine noise - mention them only if several members bought the same stock. "
    "If nothing is significant, say so plainly instead of inflating it."
)

INSTRUCTIONS = (
    "Write the brief in Markdown, under 300 words, with these sections:\n"
    "**Bottom line** - one or two sentences.\n"
    "**Market** - what moved and what it implies (risk-on/off, rates, dollar, commodities, crypto).\n"
    "**Insider signals** - the 3-5 most meaningful insider trades and why they stand out; skip noise.\n"
    "**Watch next** - 2-4 concrete things to monitor.\n"
)


def _clean(text):
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


def _ollama(prompt, cfg):
    host = os.environ.get("OLLAMA_HOST_URL") or cfg["ollama_host"]
    model = os.environ.get("OLLAMA_MODEL") or cfg["ollama_model"]
    body = {
        "model": model, "stream": False, "think": False,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt + "\n\n/no_think"}],
        "options": {"temperature": 0.3, "num_ctx": 8192, "num_predict": 900},
    }
    r = json.loads(http(f"{host}/api/chat", data=body, timeout=1800, retries=1))
    return _clean(r["message"]["content"]), model


def _venice(prompt, cfg):
    key = os.environ["VENICE_API_KEY"]
    model = os.environ.get("VENICE_MODEL") or cfg["venice_model"]
    body = {
        "model": model, "temperature": 0.3,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "venice_parameters": {"include_venice_system_prompt": False},
    }
    r = json.loads(http(f"{cfg['venice_base_url']}/chat/completions", data=body, timeout=300,
                        retries=2, headers={"Authorization": f"Bearer {key}"}))
    return _clean(r["choices"][0]["message"]["content"]), f"venice/{model}"


def brief(data_text, cfg):
    """Returns (markdown, model_name) or (None, reason)."""
    llm = cfg["llm"]
    provider = os.environ.get("LLM_PROVIDER") or llm["provider"]
    order = ["venice", "ollama"] if provider == "venice" else ["ollama", "venice"]
    prompt = f"{INSTRUCTIONS}\nDATA:\n{data_text}"
    errors = []
    for p in order:
        if p == "venice" and not os.environ.get("VENICE_API_KEY"):
            continue
        try:
            return (_venice if p == "venice" else _ollama)(prompt, llm)
        except Exception as e:
            errors.append(f"{p}: {e}")
            print(f"  LLM {p} failed: {e}")
    return None, "; ".join(errors) or "no LLM available"

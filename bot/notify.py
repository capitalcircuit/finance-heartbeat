"""Optional alerts: Discord, Telegram, and a GitHub issue comment (emails you via GitHub)."""
import os

from .util import fmt_usd, http

ISSUE_TITLE = "📈 Finance Heartbeat alerts"


def alert_text(link, ai, buys, clusters, reasons):
    L = ["**📈 Finance Heartbeat** — " + ", ".join(reasons)]
    if clusters:
        L.append("🔥 Clusters: " + ", ".join(f"{c['ticker']} ({c['insiders']} insiders, {fmt_usd(c['total'])})"
                                            for c in clusters[:5]))
    if buys:
        L.append("🟢 Top buys: " + "; ".join(f"{e['ticker']} {e['owner']} {fmt_usd(e['value'])}" for e in buys[:5]))
    if ai:
        L.append("\n" + ai)
    if link:
        L.append(f"\nFull report: {link}")
    return "\n".join(L)


def send(text):
    if url := os.environ.get("DISCORD_WEBHOOK_URL"):
        try:
            http(url, data={"content": text[:1990]}, timeout=20)
        except Exception as e:
            print(f"  discord failed: {e}")
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        try:
            http(f"https://api.telegram.org/bot{tok}/sendMessage",
                 data={"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True}, timeout=20)
        except Exception as e:
            print(f"  telegram failed: {e}")
    gh, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if gh and repo and os.environ.get("ALERT_ISSUE", "true") == "true":
        try:
            _issue_comment(gh, repo, text)
        except Exception as e:
            print(f"  github issue failed: {e}")


def _issue_comment(token, repo, text):
    import json
    h = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    api = f"https://api.github.com/repos/{repo}"
    issues = json.loads(http(f"{api}/issues?state=open&per_page=100", headers=h))
    num = next((i["number"] for i in issues if i["title"] == ISSUE_TITLE), None)
    if num is None:
        num = json.loads(http(f"{api}/issues", headers=h, data={
            "title": ISSUE_TITLE,
            "body": "The bot comments here when something notable happens. "
                    "Subscribe to this issue (or watch the repo) to get emails / GitHub app notifications."}))["number"]
    http(f"{api}/issues/{num}/comments", headers=h, data={"body": text[:60000]})

"""G5: send the short brief to Telegram (token and chat id from .env)."""
import json
import urllib.request

from .config import env


def send(text):
    token, chat = env("TELEGRAM_BOT_TOKEN"), env("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return "skipped: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set in .env"
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps({"chat_id": chat, "text": text}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return "sent" if json.load(r).get("ok") else "failed"

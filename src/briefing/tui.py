"""Main screen (docs/specs/cli-main-screen.md). Status data is pure and tested; drawing is below."""
from datetime import datetime
from zoneinfo import ZoneInfo

from . import config, llm


def status(cfg, now=None):
    """Facts for the status panel. models is None when Ollama is unreachable; the token is never included."""
    now = now or datetime.now(ZoneInfo("America/New_York"))
    raw = sorted((cfg["_root"] / cfg["paths"]["raw"]).glob("*.json"))
    try:
        have = llm.installed(cfg)
        models = {n: n in have for n in (cfg["model"]["main"], cfg["model"]["compare"])}
    except OSError:  # URLError, timeouts and refused connections are all OSError
        models = None
    return {
        "et_now": now.strftime("%Y-%m-%d %H:%M ET"),
        "last_collect": raw[-1].stem if raw else None,
        "models": models,
        "telegram": bool(config.env("TELEGRAM_BOT_TOKEN") and config.env("TELEGRAM_CHAT_ID")),
        "watchlist": [s["ticker"] for s in cfg["watchlist"]],
    }

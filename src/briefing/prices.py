"""G1: prices and move metrics."""
import json
from pathlib import Path

from .models import Move


def fetch(cfg, date):
    """Raw daily bars per ticker. stub: fixture data, replaced by yfinance in G1."""
    if cfg["data_source"] != "fixture":
        raise NotImplementedError("live prices come with G1")
    return json.loads((cfg["_root"] / cfg["fixture"]).read_text())["prices"]


def pct(a, b):
    return round((a / b - 1) * 100, 2)


def measure(bars):
    """Bars -> Move per ticker. Trend label and ext-hours come with G1."""
    return {
        t: Move(t, pct(b["close"], b["prev_close"]), pct(b["open"], b["prev_close"]),
                round(b["volume"] / b["avg_volume_20"], 2))
        for t, b in bars.items()
    }

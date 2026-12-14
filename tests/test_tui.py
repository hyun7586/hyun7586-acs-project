from datetime import datetime
from zoneinfo import ZoneInfo

from briefing import config, llm, tui
from test_pipeline import setup

NOW = datetime(2026, 12, 14, 10, 30, tzinfo=ZoneInfo("America/New_York"))


def _cfg(tmp_path):
    return config.load(setup(tmp_path))


def test_last_collect_is_newest_raw_file(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(llm, "installed", lambda c: {})
    assert tui.status(cfg, NOW)["last_collect"] is None
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    for d in ("2026-12-10", "2026-12-11"):
        (raw / f"{d}.json").write_text("{}")
    s = tui.status(cfg, NOW)
    assert s["last_collect"] == "2026-12-11" and s["et_now"] == "2026-12-14 10:30 ET"
    assert s["watchlist"] == ["NVDA", "AAPL", "KO", "JPM", "XOM"]


def test_models_installed_missing_and_unreachable(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(llm, "installed", lambda c: {"qwen3.5:9b": "abc"})
    assert tui.status(cfg, NOW)["models"] == {"qwen3.5:9b": True, "gemma4:e4b": False}

    def down(c):
        raise OSError("refused")
    monkeypatch.setattr(llm, "installed", down)
    assert tui.status(cfg, NOW)["models"] is None


def test_telegram_flag_never_leaks_token(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(llm, "installed", lambda c: {})
    monkeypatch.setattr(config, "env", lambda name: "")
    assert tui.status(cfg, NOW)["telegram"] is False
    monkeypatch.setattr(config, "env", lambda name: "SECRET-123")
    s = tui.status(cfg, NOW)
    assert s["telegram"] is True and "SECRET-123" not in str(s)

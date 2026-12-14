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


def test_run_board_follows_events_and_records_failure():
    board = tui.RunBoard(["measure", "classify:NVDA"])
    assert board.rows["measure"][0] == "pending" and board.failed is None
    board.on("measure", "start")
    assert board.rows["measure"][0] == "running"
    board.on("measure", "done", "ok")
    assert board.rows["measure"] == ("done", "ok")
    board.on("classify:NVDA", "fail", "model down")
    assert board.rows["classify:NVDA"][0] == "fail" and "model down" in board.failed


def test_no_args_without_tty_prints_help(tmp_path, monkeypatch, capsys):
    from briefing import cli
    monkeypatch.setattr("sys.stdout.isatty", lambda: False)
    cli.main(["--config", setup(tmp_path)])
    assert "collect" in capsys.readouterr().out


def _console():
    import io
    from rich.console import Console
    return Console(file=io.StringIO(), width=100)


def test_run_before_collect_is_a_friendly_message(tmp_path):
    cfg = _cfg(tmp_path)
    msg = tui.run_menu_action(cfg, "run", _console())
    assert "Collect data now" in msg


def test_collect_then_run_then_view(tmp_path):
    cfg = _cfg(tmp_path)
    c = _console()
    assert "6 new issues" in tui.run_menu_action(cfg, "collect", c)
    assert "brief" in tui.run_menu_action(cfg, "run", c).lower()
    tui.run_menu_action(cfg, "view", c)
    assert "Stock Briefing" in c.file.getvalue()


def test_view_with_no_brief_and_failed_stage(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    assert "No brief" in tui.run_menu_action(cfg, "view", _console())
    cfg["data_source"] = "live"  # prices.fetch raises NotImplementedError
    assert "failed" in tui.run_menu_action(cfg, "collect", _console()).lower()

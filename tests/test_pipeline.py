"""S0 check: collect -> run end to end on fixture data, no network."""
import shutil
from pathlib import Path

from briefing import cli
from briefing.issues import issue_id

ROOT = Path(__file__).parents[1]


def setup(tmp_path):
    shutil.copy(ROOT / "config.yaml", tmp_path)
    (tmp_path / "tests/fixtures").mkdir(parents=True)
    shutil.copy(ROOT / "tests/fixtures/sample.json", tmp_path / "tests/fixtures")
    return str(tmp_path / "config.yaml")


def test_collect_then_run(tmp_path, capsys):
    cfg = setup(tmp_path)
    cli.main(["--config", cfg, "collect", "--date", "2026-12-11"])
    cli.main(["--config", cfg, "collect", "--date", "2026-12-11"])  # rerun merges, adds nothing
    assert "0 new issues" in capsys.readouterr().out
    cli.main(["--config", cfg, "run", "--date", "2026-12-11"])
    brief = (tmp_path / "briefs/2026-12-11.md").read_text()
    assert brief.startswith("# Stock Briefing — 2026-12-11 (Fri)")
    assert "SAMPLE DATA" in brief and "## Market overview" in brief
    for t in ("NVDA", "AAPL", "KO", "JPM", "XOM"):
        assert f"## {t} —" in brief
    assert brief.index("## NVDA") < brief.index("## KO")  # largest move first
    assert "Not financial advice" in brief


def test_issue_id_ignores_tracking_and_slash():
    assert issue_id("https://Example.com/a/?utm_source=x") == issue_id("https://example.com/a")
    assert issue_id("https://example.com/a") != issue_id("https://example.com/b")


def _record():
    log = []
    return log, lambda stage, status, detail="": log.append((stage, status, detail))


def test_do_collect_events(tmp_path):
    from briefing import config, pipeline
    cfg = config.load(setup(tmp_path))
    log, on = _record()
    pipeline.do_collect(cfg, "2026-12-11", on)
    assert [(s, st) for s, st, _ in log] == [("collect", "start"), ("collect", "done")]
    assert "6 new issues" in log[-1][2]


def test_do_run_events(tmp_path):
    from briefing import config, pipeline
    cfg = config.load(setup(tmp_path))
    pipeline.do_collect(cfg, "2026-12-11")
    log, on = _record()
    path, sent = pipeline.do_run(cfg, "2026-12-11", on)
    stages = list(dict.fromkeys(s for s, _, _ in log))
    assert stages == ["measure", "split", *[f"classify:{t}" for t in ("NVDA", "AAPL", "KO", "JPM", "XOM")], "render"]
    for stage in stages:  # start comes before done
        assert [st for s, st, _ in log if s == stage] == ["start", "done"]
    assert path.exists() and sent is None


def test_do_run_missing_raw_raises(tmp_path):
    import pytest
    from briefing import config, pipeline
    cfg = config.load(setup(tmp_path))
    with pytest.raises(SystemExit):
        pipeline.do_run(cfg, "2026-12-11")

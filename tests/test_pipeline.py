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

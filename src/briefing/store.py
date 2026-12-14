"""Raw snapshots (data/raw) and brief files (ADR 005, 007)."""
import json
from pathlib import Path


def _p(cfg, key, name):
    p = cfg["_root"] / cfg["paths"][key] / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def save_raw(cfg, date, prices, issues):
    """Prices are replaced; issues merge by (ticker, id), first version kept."""
    p = _p(cfg, "raw", f"{date}.json")
    old = json.loads(p.read_text())["issues"] if p.exists() else []
    seen = {(i["ticker"], i["id"]) for i in old}
    merged = old + [i for i in issues if (i["ticker"], i["id"]) not in seen]
    p.write_text(json.dumps({"date": date, "prices": prices, "issues": merged}, indent=1))
    return p, len(merged) - len(old)


def load_raw(cfg, date):
    p = _p(cfg, "raw", f"{date}.json")
    if not p.exists():
        raise SystemExit(f"No raw data for {date}. Run: briefing collect --date {date}")
    return json.loads(p.read_text())


def save_brief(cfg, date, text):
    p = _p(cfg, "briefs", f"{date}.md")
    p.write_text(text)  # overwrite on re-run (ADR 007)
    return p

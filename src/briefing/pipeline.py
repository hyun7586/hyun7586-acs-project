"""collect / run as functions, shared by the CLI and the main screen.

`on(stage, status, detail)` reports progress: stage is collect | measure | split |
classify:<TICKER> | render, status is start | done | fail. Default: no-op.
"""
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

from . import classify, deliver, issues, market, prices, render, store

Event = Callable[[str, str, str], None]


def today_et():
    return datetime.now(ZoneInfo("America/New_York")).date().isoformat()


def noop(stage, status, detail=""):
    pass


@contextmanager
def stage(on, name):
    """start -> done (detail set via box[0]), or fail with the error, then re-raise."""
    box = [""]
    on(name, "start", "")
    try:
        yield box
    except BaseException as e:
        on(name, "fail", str(e) or type(e).__name__)
        raise
    on(name, "done", box[0])


def do_collect(cfg: dict, date: str, on: Event = noop) -> tuple[Path, int]:
    with stage(on, "collect") as d:
        bars = prices.fetch(cfg, date)
        path, new = store.save_raw(cfg, date, bars, issues.fetch(cfg, date))
        d[0] = f"{len(bars)} tickers, {new} new issues"
    return path, new


def do_run(cfg: dict, date: str, on: Event = noop, send: bool = False) -> tuple[Path, str | None]:
    raw = store.load_raw(cfg, date)  # SystemExit with a hint if collect never ran
    with stage(on, "measure"):
        moves = prices.measure(raw["prices"])
    with stage(on, "split"):
        splits = market.split(cfg, moves)
    all_issues, tagged = issues.from_raw(raw["issues"]), []
    for s in cfg["watchlist"]:
        t = s["ticker"]
        with stage(on, f"classify:{t}") as d:
            mine = [i for i in all_issues if i.ticker == t]
            tagged += classify.classify(cfg, mine)
            d[0] = f"{len(mine)} items"
    with stage(on, "render") as d:
        path = store.save_brief(cfg, date, render.brief(cfg, date, moves, splits, tagged))
        d[0] = path.name
    sent = deliver.send(render.short(cfg, date, moves, splits)) if send else None
    return path, sent

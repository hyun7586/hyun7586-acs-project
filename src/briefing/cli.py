"""`briefing collect | run | check` (ADR 004, 005)."""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

from . import classify, config, deliver, issues, llm, market, prices, render, store


def today_et():
    return datetime.now(ZoneInfo("America/New_York")).date().isoformat()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="briefing")
    ap.add_argument("--config", default="config.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("collect", "run"):
        p = sub.add_parser(name)
        p.add_argument("--date", default=today_et(), help="trading day, YYYY-MM-DD (ET)")
    sub.choices["run"].add_argument("--send", action="store_true", help="send the short brief to Telegram")
    sub.add_parser("check", help="local models installed? digest + one tiny call")
    a = ap.parse_args(argv)
    cfg = config.load(a.config)

    if a.cmd == "collect":
        bars = prices.fetch(cfg, a.date)
        path, new = store.save_raw(cfg, a.date, bars, issues.fetch(cfg, a.date))
        print(f"collected {len(bars)} tickers, {new} new issues -> {path}")
    elif a.cmd == "run":
        raw = store.load_raw(cfg, a.date)
        moves = prices.measure(raw["prices"])
        splits = market.split(cfg, moves)
        tagged = classify.classify(cfg, issues.from_raw(raw["issues"]))
        print(f"brief -> {store.save_brief(cfg, a.date, render.brief(cfg, a.date, moves, splits, tagged))}")
        if a.send:
            print("telegram:", deliver.send(render.short(cfg, a.date, moves, splits)))
    else:
        for name, digest, secs, reply in llm.check(cfg):
            print(f"{name:12} {digest:12} {secs:>6}  {reply}")


if __name__ == "__main__":
    main()

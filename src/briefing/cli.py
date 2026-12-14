"""`briefing collect | run | check` (ADR 004, 005)."""
import argparse
import sys

from . import config, llm, pipeline, store


def main(argv=None):
    ap = argparse.ArgumentParser(prog="briefing")
    ap.add_argument("--config", default="config.yaml")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("collect", "run"):
        p = sub.add_parser(name)
        p.add_argument("--date", default=pipeline.today_et(), help="trading day, YYYY-MM-DD (ET)")
    sub.choices["run"].add_argument("--send", action="store_true", help="send the short brief to Telegram")
    sub.add_parser("check", help="local models installed? digest + one tiny call")
    a = ap.parse_args(argv)
    if a.cmd is None:  # no arguments: the main screen in a terminal, the help otherwise (pipes, schedulers)
        if sys.stdout.isatty() and sys.stdin.isatty():
            from . import tui
            tui.main_screen(config.load(a.config))
        else:
            ap.print_help()
        return
    cfg = config.load(a.config)

    if a.cmd == "collect":
        path, new = pipeline.do_collect(cfg, a.date)
        print(f"collected {len(store.load_raw(cfg, a.date)['prices'])} tickers, {new} new issues -> {path}")
    elif a.cmd == "run":
        path, sent = pipeline.do_run(cfg, a.date, send=a.send)
        print(f"brief -> {path}")
        if a.send:
            print("telegram:", sent)
    else:
        for name, digest, secs, reply in llm.check(cfg):
            print(f"{name:12} {digest:12} {secs:>6}  {reply}")


if __name__ == "__main__":
    main()

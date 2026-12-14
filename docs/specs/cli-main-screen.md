# CLI main screen (small version)

**Status: Approved 2026-12-14, implemented.** Issue [#23](https://github.com/hyun7586/hyun7586-acs-project/issues/23). Builds on [S0](s0-skeleton.md) and [ADR 004](../decisions/004-run-mode.md).

## Why

The demo (Demo Day, 10 min) is graded, and a terminal that shows a banner, the state of the system and live progress reads much better than a command typed blind. A model call takes tens of seconds per stock, so a live progress display is also useful, not only decoration. The screen is modelled on the TradingAgents CLI (banner, step-by-step choices, live progress) but is much smaller.

## Goals

- `briefing` with no arguments, in a terminal, opens the **main screen**: banner, status panel, arrow-key menu.
- A root launcher `./briefing` (shell script) runs the CLI with this project's `.venv` from any folder, ignoring any other active venv. `python -m briefing` works too (`__main__.py`).
- Menu: **Run today's brief** · **Collect data now** · **View latest brief** · **Check models** · **Quit**.
- While running, a progress panel shows each stage and each stock; when it ends, the brief is shown as rendered Markdown.
- The existing commands (`collect`, `run`, `check`) stay unchanged and silent, because the scheduler (launchd) calls them.

## Non-goals

- A full-screen app that stays open (Textual), mouse support, tabs.
- Editing the watchlist or config from the screen; a market open/closed line (needs the trading calendar from ADR 005, later).
- Snapshot tests of the screen's look.

## Anti-goals

- The screen contains logic the commands do not have: both call the same functions.
- The screen opens when output is piped or run by a scheduler (no TTY).
- A root file named `briefing.py` (it would shadow the `briefing` package).
- A secret (bot token) is shown or logged; the panel only says "set" or "not set".

## Approaches considered

| | Picked: B. Rich + arrow menu | A. Rich only | C. Textual |
|---|---|---|---|
| Dependencies | rich, questionary | rich | textual |
| Look | like TradingAgents | same, numbered menu | persistent app |

You picked B on 2026-12-14, small version first.

## Design

```
src/briefing/
  pipeline.py   do_collect(cfg, date, on) / do_run(cfg, date, on): the code now inside cli.py,
                `on(stage, status, detail)` is called as stages and stocks finish (default: no-op)
  tui.py        status(cfg) -> dict (pure, tested); main_screen(cfg): Rich panels + questionary menu
  __main__.py   `python -m briefing` -> cli.main()
  cli.py        no arguments + TTY -> tui.main_screen; subcommands call pipeline.* as before
```

Status panel: ET date and time; last collect date (newest file in `data/raw`); models installed or missing (`/api/tags` only, no model call); Telegram "set"/"not set"; watchlist tickers.

Run screen (Rich `Live`): rows `collect · measure · split · classify (one cell per stock) · render`, each pending / spinner / done / failed with a short detail (e.g. "31 items, 6 new"). A failed stage shows its error and stops; the menu returns.

Check (done when):
1. `./briefing` from any folder works without activating a venv; `briefing` in a terminal shows the main screen; `briefing | cat` prints the help text instead.
2. "Run today's brief" shows progress for every stage and stock, then the brief.
3. `pytest` covers `status()` and that `do_run` calls `on` once per stage and stock (no screen in tests); existing tests still pass.
4. CLAUDE.md Commands, architecture.md and the stack doc mention the screen and the two new dependencies.

## My calls (change any)

- Launcher `./briefing`: resolves its own folder, runs `.venv/bin/python -m briefing "$@"`, prints "run: uv venv ... install" if `.venv` is missing. Chosen on 2026-12-14 over `.venv/bin/briefing`, activation and `uv run` (they break when another project's venv is active). Mac/Linux only.
- `pipeline.py` is new so the commands and the screen share one code path.
- Dependencies `rich` and `questionary` go in `pyproject.toml`; S0's "PyYAML only" was for the skeleton.
- Banner is plain text (no image). Menu keys: arrows or a shortcut letter (r c v m q), then Enter; Ctrl-C quits.
- No market open/closed line until the trading calendar exists.
- Branch `feat/cli-main-screen`, one PR, issue created first (label `setup`, Sprint 2).

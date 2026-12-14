# CLI main screen Implementation Plan

> Run natively, one task at a time (project rule, [CLAUDE.md](../../CLAUDE.md)): tests first, `.venv/bin/pytest -q` green before every commit. Issue [#23](https://github.com/hyun7586/hyun7586-acs-project/issues/23), branch `feat/cli-main-screen`.

**Goal:** `./briefing` opens a terminal main screen (banner, status panel, arrow-key menu, live progress); the existing commands stay silent and unchanged.

**Architecture:** Move the collect/run code out of `cli.py` into `pipeline.py`, which reports progress through a callback. `tui.py` draws the screen from that callback; `cli.py` picks the screen only when there are no arguments and a TTY.

**Tech Stack:** Python ≥3.12, PyYAML (existing), `rich`, `questionary`.

**Spec:** [docs/specs/cli-main-screen.md](../specs/cli-main-screen.md)

## Global Constraints

- Existing `collect`, `run`, `check` print the same lines as now and take the same flags; scheduler-safe (no prompts, no colours needed).
- No screen when stdout is not a TTY: `briefing | cat` prints the help.
- Never print or log `TELEGRAM_BOT_TOKEN`; the panel shows "set" / "not set" only.
- Launcher is `./briefing` (no extension), never a root `briefing.py`.
- Tests never use the network or a real TTY; existing 2 tests keep passing.

## Review Focus

- stdout piped / no TTY and no arguments → help text, exit code 0, no prompt.
- `.venv` missing → launcher prints the install command and exits non-zero.
- "Run today's brief" chosen before any `collect` → friendly message and back to the menu, no traceback (`store.load_raw` raises `SystemExit`).
- Ollama not running when the status panel loads → models show "unreachable", screen still opens.
- A stage fails mid-run → board shows the error, menu returns; Ctrl-C quits cleanly.

---

### Task 1: `pipeline.py` with a progress callback

**Files:**
- Create: `src/briefing/pipeline.py`
- Modify: `src/briefing/cli.py` (collect/run branches call pipeline)
- Test: `tests/test_pipeline.py` (add), existing tests unchanged

**Interfaces:**
- Produces:
  - `Event = Callable[[str, str, str], None]`, called as `on(stage, status, detail)`. `stage` ∈ `"collect" | "measure" | "split" | "classify:<TICKER>" | "render"`; `status` ∈ `"start" | "done" | "fail"`; `detail` short text (e.g. `"6 new issues"`).
  - `do_collect(cfg: dict, date: str, on: Event = noop) -> tuple[Path, int]` (raw path, new issue count)
  - `do_run(cfg: dict, date: str, on: Event = noop, send: bool = False) -> tuple[Path, str | None]` (brief path, Telegram status or `None`)

- [ ] **Step 1: Write failing tests** in `tests/test_pipeline.py`: `test_do_run_events` collects with `setup(tmp_path)`, runs `do_run` with a recording callback, asserts the stages arrive in order `measure, split, classify:NVDA … classify:XOM, render`, each `start` before `done`; `test_do_collect_events` asserts `collect` start then done with `"6 new issues"` in the detail; `test_do_run_missing_raw_raises` asserts `SystemExit`.
- [ ] **Step 2:** Run `.venv/bin/pytest tests/test_pipeline.py -q` → new tests FAIL (no module).
- [ ] **Step 3:** Implement `pipeline.py` by moving the bodies now in `cli.py`; classify per watchlist ticker (`classify.classify(cfg, issues_of_that_ticker)`), one event pair per ticker. `cli.py` keeps its exact `print` lines using the return values.
- [ ] **Step 4:** Run `.venv/bin/pytest -q` → all pass; run `./`-less `.venv/bin/briefing collect --date 2026-12-11 && .venv/bin/briefing run --date 2026-12-11` → same output lines as before.
- [ ] **Step 5:** Commit `refactor: move collect/run into pipeline with a progress callback` (Refs #23).

### Task 2: launcher and `python -m briefing`

**Files:**
- Create: `briefing` (executable shell script, repo root), `src/briefing/__main__.py`
- Test: `tests/test_launcher.py`

**Interfaces:** Produces `python -m briefing [args]` ≡ `cli.main(args)`.

- [ ] **Step 1: Write failing tests:** `test_python_m_briefing_help` runs `[sys.executable, "-m", "briefing", "--help"]` and expects exit 0 and `"collect"` in stdout; `test_launcher_from_other_folder` (skipped when `.venv/bin/python` is missing, e.g. CI) runs `<repo>/briefing --help` with `cwd=tmp_path` and a fake `VIRTUAL_ENV` in env, expects exit 0.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** `__main__.py` calls `cli.main()`. Launcher: resolve its own folder (`cd "$(dirname "$0")"` via `BASH_SOURCE`-safe form), `unset VIRTUAL_ENV`, `exec .venv/bin/python -m briefing "$@"`; if `.venv/bin/python` is missing print `run: uv venv -p 3.12 && uv pip install --python .venv/bin/python -e ".[dev]"` to stderr and `exit 1`. `chmod +x briefing`.
- [ ] **Step 4:** Run `.venv/bin/pytest -q` → pass; manually `cd / && /path/to/repo/briefing --help`; rename `.venv` temporarily to see the install message, then restore.
- [ ] **Step 5:** Commit `feat: add ./briefing launcher and python -m briefing`.

### Task 3: status data

**Files:**
- Create: `src/briefing/tui.py` (status part only)
- Modify: `src/briefing/llm.py` (extract `installed(cfg) -> dict[str, str]` name→digest, used by `check`)
- Test: `tests/test_tui.py`

**Interfaces:**
- Consumes: `config.load`, `config.env`, `llm.installed`.
- Produces: `status(cfg: dict, now: datetime | None = None) -> dict` with keys `et_now: str`, `last_collect: str | None`, `models: dict[str, bool] | None` (`None` = Ollama unreachable), `telegram: bool`, `watchlist: list[str]`.

- [ ] **Step 1: Write failing tests:** `last_collect` is the newest `data/raw/*.json` date (tmp dir with two files) and `None` when empty; `models` maps both configured names to `True/False` using a monkeypatched `llm.installed`; when it raises `OSError`, `models is None`; `telegram` is `False` with no env and `True` with both vars set (monkeypatch env), and no value of the token appears in `str(status(...))`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run full suite → pass.
- [ ] **Step 5:** Commit `feat: status data for the main screen`.

### Task 4: main screen, run board, routing

**Files:**
- Modify: `src/briefing/tui.py` (screen), `src/briefing/cli.py` (routing), `pyproject.toml` (`rich`, `questionary`)
- Test: `tests/test_tui.py` (add), `tests/test_pipeline.py` (routing)

**Interfaces:**
- Consumes: `pipeline.do_collect`, `pipeline.do_run`, `tui.status`, `llm.check`.
- Produces:
  - `class RunBoard`: `RunBoard(stages: list[str])`, `.on(stage, status, detail="")` (an `Event`), `.rows -> dict[str, tuple[str, str]]` (stage → status, detail), `.failed -> str | None`.
  - `main_screen(cfg: dict) -> None`: banner + status panel, menu `Run today's brief · Collect data now · View latest brief · Check models · Quit` (arrows+Enter, `q` quits), run uses `rich.live.Live` fed by `RunBoard`, then prints the brief with `rich.markdown.Markdown`.
  - `cli.main([])` with a TTY → `tui.main_screen(cfg)`; without a TTY → `ap.print_help()` and return.

- [ ] **Step 1: Write failing tests:** `RunBoard` rows follow a scripted event list and `failed` is set on a `fail` event; `cli.main([])` with `sys.stdout.isatty` patched to `False` prints a help text containing `"collect"` and returns; a `main_screen` helper `run_menu_action(cfg, "run")` with no raw data returns the message `"No raw data … Run: Collect data now"` instead of raising (the function catches `SystemExit`).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement; install deps with `uv pip install --python .venv/bin/python -e ".[dev]"`. Ctrl-C (`KeyboardInterrupt`/questionary `None`) exits the loop cleanly.
- [ ] **Step 4:** Run full suite → pass. **Manual check in a real terminal:** `./briefing` → pick Collect, then Run, see progress and the brief; Check models; Quit. Also `./briefing | cat` prints help.
- [ ] **Step 5:** Commit `feat: terminal main screen with live progress`.

### Task 5: docs

**Files:** `CLAUDE.md` (Commands + change log), `docs/architecture.md` (`pipeline.py`, `tui.py`, `__main__.py`, launcher), `docs/agentic-stack.md` (deps note in change log), `docs/specs/cli-main-screen.md` (status → Approved, implemented), `docs/README.md` (index row).

- [ ] **Step 1:** Update the five docs as listed; Commands gets `./briefing` first.
- [ ] **Step 2:** Run `.venv/bin/pytest -q` → pass. **Step 3:** Commit `docs: document the main screen and launcher`; push; open the PR (`Closes #23`), AI-use section, session log "none".

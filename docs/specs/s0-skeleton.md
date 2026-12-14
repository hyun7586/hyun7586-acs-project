# S0: Walking skeleton

**Status: Approved 2026-12-14, implemented.** Open: Telegram test message (needs the bot token). Issue [#6](https://github.com/hyun7586/hyun7586-acs-project/issues/6). Decisions it builds on: [ADR 005](../decisions/005-run-schedule-and-time-window.md), [006](../decisions/006-runtime-model-local-ollama.md), [007](../decisions/007-issue-id-and-data-handling.md).

## Why

G1–G6 are built one at a time, each replacing one stub. For that to work, the whole pipeline must already run end to end with fake data, so every later PR is a small diff and one `pytest` shows nothing else broke. Process is graded, so the first commits should show the structure, the check and the decisions.

## Goals

- `briefing collect` and `briefing run` run end to end on fixture data and produce a brief in the golden-sample layout ([brief-format.md](brief-format.md)).
- One test runs `collect` → `run` without network and checks the brief structure.
- Config file with the 5-stock watchlist; secrets only in `.env`.
- `briefing check` confirms the two Ollama models are installed and prints their tags and digests.
- CI runs the tests; CLAUDE.md has real install/run/test commands.

## Non-goals

- Real data (G1/G3), real classification (G4), scoring or trend labels, evaluation (G6).
- Daily scheduling with launchd (issue #10).
- Telegram formatting beyond one plain test message.
- Typer, pydantic or any dependency not listed below.

## Anti-goals (a failure even if it runs)

- Stubs that look real: every fake value is marked in code (`# stub: replaced in G1`) and the sample brief says "sample data" in its header line.
- Numbers typed by the model, hard-coded tickers or thresholds in code, any secret in the repo.

## Approaches considered

| | Picked: A. Flat modules + stubs | B. Typer + pydantic | C. Setup only |
|---|---|---|---|
| Idea | stdlib `argparse` + `dataclass`, PyYAML only | nicer CLI and automatic validation | pyproject, config, "hello" CLI |
| Why / why not | Smallest; every stage exists from day one; matches "top-down skeleton" | More dependencies than a 3-command tool needs | Leaves the end-to-end wiring for later |

You picked A on 2026-12-14.

## Design

### Layout

```
pyproject.toml            requires-python >=3.12; dependency: pyyaml; dev: pytest; script: briefing
config.yaml               watchlist, market ETFs, model settings, data_source (committed, no secrets)
src/briefing/
  cli.py                  argparse: collect, run, check
  config.py               load config.yaml + .env
  models.py               dataclasses Move, Split, Issue, Tagged (new vs. architecture.md)
  prices.py market.py issues.py   stubs return fixture data
  classify.py             stub: every item "unclassified"
  render.py               brief .md in golden-sample layout
  deliver.py              plain Telegram text via urllib, only with --send
  store.py                data/raw/YYYY-MM-DD.json (UTC timestamps), brief file
  llm.py                  ping Ollama: installed? digest? (grows into the G4 client)
tests/fixtures/           fake sample data, 5 stocks, 1 day
tests/test_pipeline.py    collect → run → check brief structure, no network
```

### Config (`config.yaml`)

```yaml
data_source: fixture        # "live" is added in G1/G3
market_etfs: [SPY, QQQ]
watchlist:
  - {ticker: NVDA, sector_etf: SMH, aliases: [Nvidia]}
  - {ticker: AAPL, sector_etf: XLK, aliases: [Apple]}
  - {ticker: KO,   sector_etf: XLP, aliases: [Coca-Cola]}
  - {ticker: JPM,  sector_etf: XLF, aliases: [JPMorgan]}
  - {ticker: XOM,  sector_etf: XLE, aliases: [Exxon]}
trend: {ma_days: 20, flat_sd: 1.0}   # placeholder, final values decided in G1
model:
  base_url: http://localhost:11434/v1
  main: qwen3.5:9b            # exact tag + digest pinned when pulled
  compare: gemma4:e4b
  num_ctx: 8192
  temperature: 0
  retries: 3
```

### Commands

- `briefing collect [--date YYYY-MM-DD]`: stage functions return fixture data; writes `data/raw/<date>.json`. Rerun for the same day merges by issue ID ([ADR 007](../decisions/007-issue-id-and-data-handling.md)).
- `briefing run [--date …] [--send]`: reads the raw file (error with a clear message if missing), classify stub, writes `briefs/<date>.md` (overwrites). `--send` posts a short plain text to Telegram.
- `briefing check`: Ollama reachable, both models installed, prints tag + digest + time for one tiny call. Telegram is checked only by `run --send`.

### Check (done when)

1. `uv run briefing collect && uv run briefing run` writes a brief with a header, market table, and a block per stock (Direct/Sector/Macro/Uncertain lists, all items "unclassified" for now).
2. `uv run pytest` passes with no network; CI runs it.
3. `uv run briefing check` lists both models with digests (needs `ollama pull` by the user's Mac).
4. A real Telegram test message arrives (needs the bot token from you).
5. CLAUDE.md "Commands" is filled; the stack tables carry exact tags and digests; `docs/architecture.md` lists `models.py`, `llm.py` and `check`.

## My calls (change any of them)

- `uv` for install/run; `requires-python >=3.12` because CI uses 3.12 (local is 3.14).
- Stub switch is a config value (`data_source`), not a CLI flag: values come from config.
- `briefing check` is added, although it is not one of the first two commands, because "model call succeeds" is a done-criterion of #6.
- `llm.py` and `models.py` are new files; `architecture.md` is updated in the same PR.
- Trend thresholds stay placeholders; they are set in G1 with real price data.
- Branch `chore/s0-setup`, one PR for #6; #6's body is updated first (dingo and time-window items are outdated).

## Needs you (not the agent)

`ollama pull qwen3.5:9b gemma4:e4b` on the Mac, and a Telegram bot token from BotFather in `.env`.

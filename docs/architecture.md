# Architecture

**Status: Draft.** Skeleton exists since S0 (#6); every stage is a stub until its goal replaces it. Change this doc in the same PR when the code changes.

## Flow

Two commands: `briefing collect` (no LLM, after the US close) and `briefing run` (builds the brief). One run of `briefing run` ([ADR 004](decisions/004-run-mode.md)): a one-shot pipeline, no server.

```mermaid
flowchart LR
    CFG[config + .env] --> P
    subgraph code["Code (no LLM)"]
        P[prices<br/>G1 measure] --> M[market<br/>G2 split]
        I[issues<br/>G3 gather + dedupe]
    end
    subgraph agent["Runtime agent (local Ollama model)"]
        C[classify<br/>G4 tag + quote]
    end
    I --> C
    M --> R[render<br/>G5 Markdown]
    C --> K[checks<br/>quote, name, numbers]
    K --> R
    R --> F[(brief .md)]
    R --> T[deliver<br/>Telegram]
    P -.raw snapshot.-> S[(data/raw)]
    I -.raw snapshot.-> S
```

- Numbers flow only through code (G1 → G2 → render). The agent's output never carries numbers ([ADR 001](decisions/001-no-cause-claims.md)).
- The agent sees one stock and ≤10 pre-filtered items per call ([ADR 006](decisions/006-runtime-model-local-ollama.md)).
- Until G4 exists, `render` uses the unclassified issue list (interim report, #11).

## `src/` layout (planned)

```
src/briefing/
  cli.py        `briefing collect | run | check`; no arguments + terminal -> main screen
  pipeline.py   do_collect / do_run with a progress callback (shared by cli and tui)
  tui.py        main screen: status panel, menu, live progress board (rich, questionary)
  __main__.py   `python -m briefing`
  config.py     load config file + .env
  prices.py     G1: fetch prices, metrics, trend labels
  market.py     G2: market / sector / stock-specific split
  issues.py     G3: news, RSS, SEC, ratings, earnings; time window; dedupe
  classify.py   G4: prompt, LLM call, checks, "uncertain"
  render.py     G5: Markdown brief + short Telegram text
  deliver.py    G5: send to Telegram
  store.py      raw snapshots (data/raw), brief files
  models.py     dataclasses passed between stages
  llm.py        local model access (S0: health check; G4: client)
briefing           launcher at the repo root: runs .venv/bin/python -m briefing from any folder
tests/
  fixtures/     small committed sample data (no network in tests)
```

Start flat: one module per stage. Split a module into a package only when it gets too big to read.

## Data between stages

Plain dataclasses, one per arrow:

| From → to | Type | Main fields |
|---|---|---|
| prices → market, render | `Move` | ticker, change_pct, gap_pct, ext_hours_pct, volume_ratio, trend_label, weak, streak_days |
| market → render | `Split` | ticker, market_pct, sector_pct, own_pct |
| issues → classify | `Issue` | ticker, source, kind (news / filing / rating / earnings), title, summary, url, published_at, name_match |
| classify → checks → render | `Tagged` | issue, category, quote, confidence, uncertain |

Field names are a starting point for the specs (`docs/specs/g1-…` etc.), not a contract yet.

## Open decisions (to discuss in S0)

- Time window: decided in [ADR 005](decisions/005-run-schedule-and-time-window.md)
- Config format and watchlist
- Trend-label thresholds

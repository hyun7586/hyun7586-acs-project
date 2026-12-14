# Agentic stack

Every tool and model is declared with its version. The stack may change; every change is logged here with a date.

| Role | Tool | Pinned version / tag | What it does |
| --- | --- | --- | --- |
| Build agent | Claude Code | 2.1.311, models `claude-opus-5-5`, `claude-sonnet-5-5` | Writes and tests the code under my direction |
| Runtime agent | `qwen3.5:9b` via Ollama (MacBook M5, 16 GB) | `qwen3.5:9b` · ID `d63f830f28d5` · nvfp4 · Ollama 0.40.6 | Classifies and summarizes issues (G4, G5) |
| Comparison model | `gemma4:e4b` via Ollama | `gemma4:e4b` · ID `eb2177adf764` · nvfp4 | Small-model baseline for G6 |
| Data | yfinance, Yahoo/Nasdaq/Google News RSS, SEC EDGAR | TBD | Prices, news, ratings, earnings, filings (no API keys) |
| Delivery | Telegram Bot API | — | Sends the morning brief |
| Language | Python | ≥3.12 (CI 3.12), uv | — |

### How I work with the agents

*   Claude Code builds the tools. The local model calls them at runtime.
*   One goal per fresh session. Plans and progress live in files (`docs/`), not in the chat.
*   Each goal ends with a check script that must pass before the commit.
*   Commits made with AI help carry a `Co-Authored-By` line, so the commit history is the AI-use log.

### Skills used (superpowers)

Policy and the list of allowed skills: [CLAUDE.md](../CLAUDE.md). Add a row each time a skill is used for real work.

| Date | Skill | Used for | Result |
| --- | --- | --- | --- |
| — | — | No skill used yet (installed 2026-12-14) | — |

## Change log

| Date | Change | Reason |
| --- | --- | --- |
| 2026-11-16 | Initial stack (pitch) | — |
| 2026-12-14 | Runtime model: dingo Qwen 3.6 35B → local `qwen3.5:9b` + `gemma4:e4b` | Own choice, no shared GPU slots; 64k was a dingo setting ([ADR 006](decisions/006-runtime-model-local-ollama.md)) |
| 2026-12-14 | Added skills usage table | Superpowers skills installed; usage is recorded for the AI-use declaration |
| 2026-12-14 | Added `rich` and `questionary` (main screen, [spec](specs/cli-main-screen.md)); superpowers skills used: brainstorming, writing-plans, TDD (native, no subagents) | #23 |
| 2026-12-14 | Pinned model IDs; Ollama `format` (JSON schema) returns 501 for these models, so replies are parsed and checked in code | Found by `briefing check` (S0) |

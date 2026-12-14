# Handoff for a new agent session

Read this first. Everything you need is in this repo: https://github.com/hyun7586/hyun7586-acs-project
No local files are needed. Last updated: 2026-12-14.

## 1. Course and deadlines

- Course: *Agentic Computer Science* (UL FRI, 2026/27). Individual project = 70% of the grade; exam = 30% (lectures only, not the project). Weekly lab exercises are ungraded.
- Graded on **how the agents were directed** (process) and the results. Commit history and the AI-use declaration are graded.
- Project parts: pitch (done) · checkpoint · ERK report · code + demo + repo. Late work: −10% per day, max −50%.

| Date | Deliverable |
|---|---|
| **Mon 14 Dec** | **Checkpoint: one slide with the project status + short talk** (same style as the pitch) |
| Mon 21 Dec | Sprint review, then winter break |
| Mon 11 Jan | Demo Day (10 min) + ERK report (English, two-column) + all code |

## 2. Project

- **Stock Briefing Agent** — a CLI agent that watches the US stock market and tells you how it moved and what issues came with it.
- Code measures the moves (numbers). The runtime agent (local Ollama model: `qwen3.5:9b`, comparison `gemma4:e4b`; [ADR 006](decisions/006-runtime-model-local-ollama.md)) only classifies and summarizes related issues.
- **Never:** cause claims ("X caused the move"), buy/sell advice, numbers written by the model. See [ADR 001](decisions/001-no-cause-claims.md).
- Run mode: one-shot CLI `briefing run`, scheduled daily ([ADR 004](decisions/004-run-mode.md)). Data: free keyless sources only ([ADR 003](decisions/003-free-data-sources.md)).
- Goals G1–G6: [goals.md](goals.md). The old name "Overnight …" was dropped: in Europe the US market is open in the afternoon.

## 3. Read in this order

1. [CLAUDE.md](../CLAUDE.md) — rules, common mistakes, change log
2. [docs/README.md](README.md) — doc index, repo layout, data policy
3. [goals.md](goals.md), [agentic-stack.md](agentic-stack.md)
4. [decisions/](decisions/) — ADR 001–007
5. [architecture.md](architecture.md) (draft) and [specs/brief-format.md](specs/brief-format.md) (golden sample)
6. [plans/TODO.en.md](plans/TODO.en.md) and the [issues](https://github.com/hyun7586/hyun7586-acs-project/issues)
7. [CONTRIBUTING.md](CONTRIBUTING.md) — branches, commits, PRs, session logs

## 4. Current state (2026-12-13)

- **No code yet.** Docs, settings, CI and issues only. S0 (#6) not started.
- Merged PRs: #1–#5, #18. No open PRs.
- Open issues: Sprint 1 — #6 S0 · #7 G1 · #8 G2 · #9 G3 · #10 daily data collection · #11 interim report (no LLM) · #12 checkpoint. Sprint 2 — #13 G4 · #14 G5 · #15 G6 · #16 Demo Day · #17 ERK report.
- **Not decided yet — decide with the user first (S0):** time window for "related issues" Time window, schedule, issue ID and model are decided ([ADR 005–007](decisions/)). Still open: config format + watchlist, trend-label thresholds, exact model tags, Python version.
- **Checkpoint is tomorrow and there is no working output.** Agree with the user what the slide shows (honest status: design, docs, issues done; implementation starting) before doing anything else.

## 5. What a remote (cloud) session can and cannot do

- **Can:** read and edit the repo, write code and tests with fixtures, open PRs, manage issues.
- **Cannot:** run Ollama models, use the user's `.env`, run the daily scheduled collection, send real Telegram messages. These need the user's own machine; leave a clear note in the PR instead.

## 6. Working rules (set by the user)

**Git**
- Ask before commit / push / PR. **The user merges PRs.** Never commit to `main`.
- One issue = one branch = one PR. Conventional Commits, bullet-point body, last line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (email required — AI work is never hidden; add every model that wrote part of the change).
- PR: use the template, `Closes #N`, "AI use" section in English (my requests, what the agent did). Merge commit, never squash. End with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

**Session logs**
- **Session logs started 2026-12-14.** One file per session in its own PR (`log/YYYY-MM-DD-<topic>`, title `docs(session): <topic> (YYYY-MM-DD)`), with the "Prompt I would write differently" section. See [CONTRIBUTING](CONTRIBUTING.md).
- After that: `docs/sessions/YYYY-MM-DD-<topic>.md`, user requests translated into English, agent misses recorded honestly.

**Repo content**
- All repo files in English, except `*.ko.md`.
- Never commit or print secrets (dingo key, `models.json`, Telegram token, `.env`). Raw data (`data/raw/`) is not committed; hand-labelled eval data (`data/eval/`) and small test fixtures (`tests/fixtures/`) are.

**Talking with the user**
- Reply in Korean, plain and short, step by step. Be critical, not agreeable; review your own earlier answers just as hard.
- Ask clarifying questions as selectable options.
- If the user only asks a question, answer in chat and do not edit files.
- State the plan and scope before researching; do not widen it unasked.
- No unrequested remarks about academic integrity or AI use.

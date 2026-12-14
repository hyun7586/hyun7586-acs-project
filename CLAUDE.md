# Stock Briefing Agent

A CLI agent that watches the US stock market and tells you how it moved and what issues came with it.
Code measures the moves; the runtime agent (local Ollama model) classifies and summarizes related issues.
Goals G1–G6: [docs/goals.md](docs/goals.md). Stack: [docs/agentic-stack.md](docs/agentic-stack.md). Plan: [docs/plans/](docs/plans/).

## Rules (always)

| Area | Rule | Why |
|---|---|---|
| Numbers | Every number in a brief is computed and inserted by code. The model never writes numbers | [ADR 001](docs/decisions/001-no-cause-claims.md) |
| Claims | The agent reports issues in the same time window and how they relate. It never says "X caused the move" | [ADR 001](docs/decisions/001-no-cause-claims.md) |
| Advice | No buy/sell advice, no trading, no price targets | Scope |
| Runtime model | Local Ollama: `qwen3.5:9b` (main), `gemma4:e4b` (G6 comparison). `num_ctx` 8192 set explicitly. One stock per call, ≤10 news items per call | [ADR 006](docs/decisions/006-runtime-model-local-ollama.md) |
| Schedule | `collect` right after the US close (ET 16:00); window = previous close → this close, shown in ET, stored in UTC | [ADR 005](docs/decisions/005-run-schedule-and-time-window.md) |
| Issue ID | Hash of the normalized URL; first received version kept; one record per (ticker, ID). Never change the rule | [ADR 007](docs/decisions/007-issue-id-and-data-handling.md) |
| Data | Keyless free sources only (yfinance, RSS, SEC EDGAR). Title + summary only, no article-body crawling | [ADR 003](docs/decisions/003-free-data-sources.md) |
| Secrets | Never commit `models.json`, `.env`, any dingo key or the Telegram token. Never print them | Course rule |
| Data in git | Raw collected data (`data/raw/`) is never committed. Hand-labelled eval data (`data/eval/`) is | Repo policy |
| Tests | Tests never call the network. They use small committed fixtures in `tests/fixtures/` (a few days, trimmed, no secrets) — the only exception to the raw-data rule | yfinance is unofficial and flaky |
| Config | Secrets come from `.env` (see `.env.example`). Tickers, aliases, sector ETFs and thresholds come from the config file | No secrets or values in code |
| Workflow | One goal per session, on its own branch. A check (tests/script) must pass before a commit. Follow [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) | Graded process |
| Language | Everything in the repo is English, except `*.ko.md` files | Graded report |

## Common mistakes (do not)

- ❌ Let the model output a % change, price or volume, or copy one from its text into the brief
- ❌ Write "because", "due to", "driven by", "caused" about a move in agent output or prompts
- ❌ Hard-code tickers, aliases, sector ETFs or thresholds in code — they live in the config file
- ❌ Hide items that fail the checks — mark them "uncertain" and show them with their link
- ❌ Send more than one stock, or a whole news feed, in one model call
- ❌ Add a paid or key-based data source without a new ADR
- ❌ Commit without the `Co-Authored-By` trailer when an agent wrote the change
- ❌ Skip the session log: logging started 2026-12-14; write one per session in its own `log/` PR ([CONTRIBUTING](docs/CONTRIBUTING.md))

## Skills (superpowers)

Project rules in this file and the user's instructions come before any skill. If a skill says otherwise, follow this file.

| Use | Skill | Where |
|---|---|---|
| Settle open design questions, one at a time | `brainstorming` | Save the result in `docs/specs/`, not `docs/superpowers/` |
| Break an issue into small steps with a check each | `writing-plans` | Save in `docs/plans/` |
| G1 and G2 (pure calculations) | `test-driven-development` | Failing test is committed first |
| Before every commit and PR | `verification-before-completion` | Run the check, show the output |
| yfinance or any source returns wrong or empty data | `systematic-debugging` | Find the cause before fixing |
| Before opening a PR (optional) | `requesting-code-review` | |

Do not use: `finishing-a-development-branch` (the user merges, never the agent), `using-git-worktrees`, `dispatching-parallel-agents`, `subagent-driven-development` (one issue, one branch, in order). Do not use TDD for G6 (labelling and accuracy are not unit tests).

The user approves every design and plan a skill produces; ask before commit, push and PR as usual. Record each skill used in the stack doc ([docs/agentic-stack.md](docs/agentic-stack.md)).

## Commands

```bash
uv venv -p 3.12 && uv pip install --python .venv/bin/python -e ".[dev]"   # install (unset VIRTUAL_ENV first)
./briefing                                            # main screen (terminal only); works from any folder, ignores other venvs
.venv/bin/pytest -q                                   # tests, no network
.venv/bin/briefing collect --date 2026-12-11          # raw snapshot -> data/raw/
.venv/bin/briefing run --date 2026-12-11 [--send]     # brief -> briefs/, --send to Telegram
.venv/bin/briefing check                              # local models: installed, digest, one tiny call
```

`config.yaml` `data_source: fixture` uses `tests/fixtures/sample.json` (made-up data) until G1/G3 add live sources.

## Where things live

| What | Where |
|---|---|
| Doc index (status of every doc) | [docs/README.md](docs/README.md) |
| Decisions (why X, not Y) | [docs/decisions/](docs/decisions/) |
| Module flow and `src/` layout | [docs/architecture.md](docs/architecture.md) |
| Brief output format (golden sample) | [docs/specs/brief-format.md](docs/specs/brief-format.md) |
| Design per goal, before code | [docs/specs/](docs/specs/) |
| TODO tree and task plans per goal | [docs/plans/](docs/plans/) |
| Prompt and model evaluation results | [docs/evals/](docs/evals/) |
| Session logs | [docs/sessions/](docs/sessions/) |

Code is the source of truth for behaviour. If a doc disagrees with the code, fix or delete the doc and note it below.

## Change log

| Date | Change | Target | Reason |
|---|---|---|---|
| 2026-11-20 | Placeholder created | CLAUDE.md | Agent docs structure (#3) |
| 2026-11-21 | Rules, common mistakes, doc map; ADR 001–004 added | CLAUDE.md, docs/ | Adopt rule table + change log + ADRs from reference repos |
| 2026-11-21 | Goals and stack links point to docs/goals.md, docs/agentic-stack.md; ADR 004 accepted | CLAUDE.md | README split into docs |
| 2026-11-23 | Test-fixture exception, config/secrets rule, Commands section, architecture + brief-format links | CLAUDE.md | Dev setup before S0 |
| 2026-12-14 | Runtime model → local Ollama; schedule, issue ID rows | CLAUDE.md | ADR 005–007 |
| 2026-12-14 | Skills (superpowers) section | CLAUDE.md | Rules for which skills to use and which to skip |
| 2026-12-14 | Commands filled (S0 skeleton) | CLAUDE.md | #6 |
| 2026-12-14 | Commands: `./briefing` main screen | CLAUDE.md | #23 |
| 2026-12-14 | Session logs started; `log/` PR naming | CLAUDE.md, CONTRIBUTING | User started logging |

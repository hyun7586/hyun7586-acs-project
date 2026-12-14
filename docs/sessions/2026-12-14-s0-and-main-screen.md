# Session: local model decisions, S0 skeleton, checkpoint slide, CLI main screen (2026-12-14)

- Agent / model: Claude Code (VS Code extension); `claude-opus-5-5` and `claude-sonnet-5-5`, switched with `/model` during the session.
- Branch / PR: work PRs #20 (decisions), #21 (skills rules), #22 (S0 skeleton), #24 (main screen, issue #23); this log is in its own `log/` PR.
- Written after the fact, on 2026-12-14, from the session transcript. The session was compacted once, so the wording of early prompts is paraphrased from the summary; the content is not.

## My requests
1. Read the hand-off note from a side session (local model change, module design) and continue the design. List what still has to be designed.
2. Compare local model options in a table and recommend one. List the decisions that follow the model choice.
3. My decisions: models are `qwen3.5:9b` and `gemma4:e4b` only; pin the newest version available today (not the `latest` tag); keep the proposed call settings; cut article summaries first, then reduce the item count; keep the model loaded only during a run; retries 3; "ask twice" later; same client config; separate `collect` and `run`; overwrite on rerun; yfinance profiles once a day; record the prompt version in the output; collect after the US close, catch up missed days, show the time window in US time.
4. Explain decision 12 (issue ID), then grill me with selectable options. I chose: hash of the normalized URL, raw stored apart and merged in the brief, stored per stock, keep the first version.
5. Take the remaining items as the default proposals and open a docs PR with all decisions.
6. I installed the superpowers skills: recommend how to use them in this project. Then add a skills-rules section to CLAUDE.md, a skills usage log to the stack doc, and open a PR.
7. Run S0 (walking skeleton) with the brainstorming skill; explained S0/argparse/dataclass/pyyaml/typer/pydantic when I asked; I chose five stocks and the stdlib-first approach.
8. Pull the Ollama models and fetch the Telegram bot token. Asked whether measuring them is needed at all and what the next step is without it.
9. Summarize today's checkpoint requirements, then recommend a talk strategy (I gave my own idea: design, models, modules, agent techniques, why prompts are logged). Build the slide file and a 3-minute script; build some skeleton before the talk.
10. Report progress as hierarchical bullets, and as an architecture picture. Explain what an ADR is. Make one image by module and one by issue.
11. Explain how to run the CLI and whether the code is really implemented.
12. Design a TradingAgents-style main screen for the terminal (chose Rich + arrow menu, small version first). Compare launcher options by trade-off (chose a root `./briefing` script). Approve the spec and plan, then implement.
13. Explain why session logs are kept and whether a prompt-review skill is a good idea. Then: start logs today, add "agent got wrong" and "prompt I would write differently" sections, remind me about the skill later, and use dedicated branch and PR naming for log PRs.

## What the agent did
- Wrote ADRs 005 (run schedule and time window), 006 (local Ollama models; replaces 002) and 007 (issue ID and data handling); updated the stack, goals, architecture, handoff and TODO docs. PR #20.
- Wrote the "Skills (superpowers)" rules in CLAUDE.md and the usage table in the stack doc. PR #21.
- Wrote the S0 spec with the brainstorming skill and built the walking skeleton: `collect`, `run`, `check` on fixture data, golden-sample brief, tests, CI. PR #22.
- Pulled both models, pinned their IDs (`d63f830f28d5`, `eb2177adf764`), and found that Ollama 0.40.6 returns HTTP 501 for the `format` option on these models; replies are now parsed and checked in code.
- Built the checkpoint slide (one 16:9 pptx with the script in the notes), the script file and three progress images (architecture, modules, issues) outside the repo.
- Explained the CLI, ADRs and S0 terms on request.
- Wrote the main-screen spec and plan (brainstorming and writing-plans skills), created issue #23, then implemented it test-first in five commits without subagents: `pipeline.py` with a progress callback, `./briefing` launcher, status data, the Rich screen, docs. Drove the real screen in a pseudo-terminal. PR #24.
- Wrote session-log rules in CONTRIBUTING and this log.

## What it missed / got wrong
- Installed dependencies with `uv` while another project's venv was active, so packages landed in that project's venv. It removed what it had added, checked that `uv pip check` passed, and disclosed this in PR #22. This is why the `./briefing` launcher exists.
- Sent `format: "json"` to Ollama in `briefing check`; the models answered 501. Found only by running it.
- Listed open decisions as a numbered list without context, so "decision 12" meant nothing to me and I had to ask what it was.
- Used terms (S0, argparse, dataclass, pyyaml, typer, pydantic) in an options question without explaining them; I asked for an explanation before choosing.
- Proposed measuring model speed although I only wanted to use the two models; I asked whether it was needed at all.
- Dated a CLAUDE.md change-log row 2026-12-15 by mistake.
- A macOS (BSD) `sed -i` call without `''` partly failed.
- Image generation: the SVG broke on text containing `<date>`, the system renderer cropped it, and slide text overflowed; each was fixed after looking at the output.
- After I had approved the plan and said "implement", it ended the turn asking me to confirm again. I had to repeat the instruction twice.
- Main-screen bugs found while testing: a placeholder `cfg['_n']` left in `cli.py`; a wrong test assertion (duplicate stage names); the screen quit after one action because `press_any_key_to_continue().ask()` returns `None` on any key. The plan also said "`q` quits", but a shortcut key only selects an item and Enter runs it.

## Prompt I would write differently
- "Pin the model tag to the latest version" -> "Pin the exact tag and digest of the newest version available today; never the `latest` tag." The first wording was read as the `latest` tag.
- "Pull the Ollama models and fetch the Telegram bot token" -> "Pull the models; I will create the Telegram bot myself and put the token in `.env`." The agent cannot create the token; the request left that open.
- "Implement" (after the plan was approved) -> "The plan is approved: implement all tasks, run the tests before each commit, open the PR when they pass; ask only if blocked." It stopped to ask for a second approval.
- "Make the decisions I need to make into a list" -> "List open decisions, each with one line of context and the options." The bare numbers were unreadable.
- Good patterns to keep: "State the plan before researching", "grill me with options", "I decided X; the rest follows your default", and approving a written spec before code.

## My corrections
- Pin "the newest version as of today", not the `latest` tag.
- Asked what decision 12 was and what S0 and the library names meant before deciding.
- Questioned whether model measurement was needed.
- Repeated "implement it" after the plan was approved.

## Result
- Merged to main: #20, #21, #22, #24. Issue #23 is closed by #24.
- The pipeline runs end to end on fixture data; `./briefing` opens the main screen; 15 tests pass.
- Checkpoint slide and script are ready; upload to e-classroom is mine to do.
- Still open: Telegram test message, daily collection (#10), real data for G1–G3, issue-body fixes in #6/#13/#15.

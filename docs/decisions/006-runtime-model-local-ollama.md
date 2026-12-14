# 006: Runtime model — local models via Ollama

- **Status:** Accepted
- **Date:** 2026-12-14
- **Related:** G4, G5, G6, replaces [ADR 002](002-runtime-model-dingo-qwen.md)

## Problem

ADR 002 chose Qwen 3.6 35B on the shared course server (dingo). Using dingo needs reserved GPU slots shared by the whole class; I prefer not to depend on it. The 64k context in ADR 002 was a dingo server setting, not a rule for student models. One call needs only ~3–4k tokens (one stock, ≤10 items).

## Options

| | A. Local Ollama, 2 small models | B. dingo | C. Cloud API |
|---|---|---|---|
| Cost | Free | Free | Paid |
| Dependency | Own MacBook (M5, 16 GB) | Reserved slots, uptime | Key + budget |
| Speed | Medium (to be measured) | Fast when reserved | Fast |

## Decision

A. Two models from the course's "models that run at home" list:

- **`qwen3.5:9b`** — main model.
- **`gemma4:e4b`** — small comparison model for G6 (different family, about half the size).

Rules:

- Pin the **exact current tag** in the config file when pulling (not `latest`), and record the model **digest** in every run's output.
- Call settings: `num_ctx` 8192 set explicitly, temperature 0, fixed seed, thinking off, JSON schema in `format`, timeout. Ollama truncates over-long input silently, so the code checks the input length first.
- Too long: cut article summaries first, then reduce the number of items.
- Keep the model loaded during a run, unload when the run ends.
- Retries: 3 with waits of 1, 2, 4 seconds (to be tuned after measuring). If all fail, the item is "unclassified".
- One OpenAI-compatible client; `base_url` and `model` come from config, so dingo or a cloud model can be swapped in.
- Prompt version is written into each output.
- "Ask twice" verification: **not yet**; add and test later when speed is measured.

## Consequences / follow-ups

- Measure real speed and JSON/quote success on ~20 samples before relying on the choice; G6 decides the main model.
- Replace the dingo variables in `.env.example` when the client is written.
- Docs updated in the same PR: stack, CLAUDE.md, architecture, goals, README, HANDOFF, TODO.

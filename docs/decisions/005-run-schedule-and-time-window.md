# 005: Run schedule and time window

- **Status:** Accepted
- **Date:** 2026-12-14
- **Related:** G1, G3, G5, daily data collection, [ADR 004](004-run-mode.md)

## Problem

When does the agent collect data, and which time range counts as "related issues" for a move?

## Options

| | A. Morning run (Europe), window ends at run time | B. Collect right after the US close |
|---|---|---|
| Window | Previous close → run time (includes after-hours) | Previous US close (ET 16:00) → this US close |
| Fits the data | Needs after-hours data at run time | One full regular session, clean numbers |
| News loss | Same | Same |

## Decision

B.

- `briefing collect` runs right after the US regular-session close (ET 16:00). It needs no LLM.
- **Catch-up:** if the Mac was off or asleep, the next `collect` finds the days missing since the last stored snapshot and fetches them. Prices can be refetched for past days. News usually cannot (the free feed shows only recent items); such days are marked **"news missing"** in the brief.
- **Time window:** previous regular-session close → this regular-session close, shown in **US Eastern time**. News after the close belongs to the next day's window.
- Stored timestamps are UTC; shown timestamps are ET.
- **Holidays/weekends:** no collection; the news of those days joins the next trading day's window. The brief says "market closed" when run on such a day.
- **Partial failure:** a failed source is skipped and listed as "missing: <source>" in the brief. A stock whose prices failed is left out with the reason shown.
- `briefing run` builds the brief from stored data (and the LLM); the brief file is overwritten when re-run for the same day.

## Consequences / follow-ups

- Replaces "morning" wording in docs; the Telegram brief is sent after `run`, any time after collection.
- Trend thresholds and the config format are still open (S0 #6).
- Needs a US trading calendar (holidays, early closes).

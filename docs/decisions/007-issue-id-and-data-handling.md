# 007: Issue ID, merging and evaluation split

- **Status:** Accepted
- **Date:** 2026-12-14
- **Related:** G3, G4, G6, [ADR 003](003-free-data-sources.md)

## Problem

The same article arrives many times (daily collection, several sources, several stocks). G6 labels must keep pointing at the same article, so the ID rule must not change later.

## Decision

- **Issue ID** = hash of the normalized URL (lowercase host, tracking parameters and trailing `/` removed).
- **Raw news** is merged by issue ID: existing items stay, new ones are added. The first received version of an item is kept (never updated), so labelled text never changes.
- Stored per **(ticker, issue ID)** pair; labels and G4 categories are per pair.
- Items from different sources about the same event are stored separately; the **brief** merges items with similar titles into one line with several links.
- **Briefs** are overwritten on re-run for the same day.
- **Stock profiles** (name, business) come from yfinance once a day, cached; on failure use the previous cache, then the ticker name only.
- **Eval split by date:** earlier days are used to tune prompts; the last ~1 week is locked as the final test set and not used for tuning.
- **Tests** use recorded real responses as fixtures and a fake LLM that returns fixed JSON.

## Consequences / follow-ups

- Changing the ID rule later invalidates all labels; treat it as frozen once collection starts.
- Data lost while the Mac is off cannot be recovered for news (see ADR 005).

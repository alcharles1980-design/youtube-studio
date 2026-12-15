---
name: research
description: Sourced research on a question (market, tool, library, paper or prior lab work), with every fact cited and data saved to files. Use when a task needs facts before building.
version: 1.0.0
last_verified: 2026-12-09
---
1. Write the question in one line, plus what would count as an answer.
2. Check internal sources first: `memory/`, `data/SOURCES.md`, `research/` and the video's `claims.yaml` (the trading repos also have `kb/`, `docs/` and experiment ledgers).
3. Then go external: official docs, papers, primary data. Skip SEO blogs.
4. Paginate every API pull to the end, and log the rows fetched against the rows expected.
5. Output: the answer first; then findings, each with a source; then unknowns; then file paths.

## Gotchas
- Search snippets go stale. Fetch the primary page for any figure you report, and note its date.

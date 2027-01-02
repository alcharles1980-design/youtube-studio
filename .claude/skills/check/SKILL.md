---
name: check
description: "Albert's \"check\" / \"run check\": a thorough hunt for flaws, bugs and errors in recent changes, labelled REAL / cosmetic / safe-but-noted, with every REAL issue fixed. Use whenever he says check."
version: 1.2.0
last_verified: 2026-12-09
---
1. `git diff` since the last check, or since the branch point.
2. Hunt for: logic bugs, edge cases, off-by-one errors, sign, denominator or type inconsistencies, races, stale comments, cross-system mismatches, missed call sites, silent truncation (1,000/2,000-row caps), and NULL columns.
3. Run it. Verify behaviour, not just structure. Syntax-check each file on its own (`for f in …; do bash -n "$f"; done`): `bash -n a b c` checks only the first file.
4. Table: issue · file:line · REAL / cosmetic / safe-but-noted · fix.
5. Dogfood: run the change through the repo's own guardrails for real (commit through `.githooks`, run the hooks on real files). Self-triggered false positives count as REAL.
6. Fix every REAL issue (bump the version if the project uses one), then re-run the verifier.

## Gotchas
- Passing build or parity checks proves nothing about behaviour. Run the changed path with a failure input.

## Changelog
- 1.2.0 2026-12-10: syntax-check files one at a time (a multi-file `bash -n` gave a false all-clear)
- 1.1.0 2026-12-10: added the dogfood step (lesson from the first template push: the review missed self-commit false positives)

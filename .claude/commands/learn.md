---
description: Run the learning loop now (digest retros, work the QUEUE, update and test skills)
---
1. `python scripts/learn.py`, then read `learning/QUEUE.md` and `learning/REPORT.md`.
2. Run **skill-smith** on every Urgent item, then on up to 5 Batched items.
3. `python scripts/skill_lint.py` and `bash tests/test_hooks.sh`.
4. Commit on the branch `learning/<date>` and report: skills updated (old→new version), rules added, items left.

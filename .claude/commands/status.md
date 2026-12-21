---
description: Dashboard of every live work copy, the production board and anything waiting on Albert
---
Run `python3 scripts/state.py show` and reply with it, phone-sized (it is already at most 60 lines): the videos and their next steps, "Waiting on Albert" (what blocks work now first, oldest first; "asked" means he was really asked), other live work copies and schedules, and every warning.
Then, if asked for more: the last 50 rows of `sessions/ledger/*.csv` for the last 24 hours, and stale work copies (uncommitted files, far behind main) with a suggestion to merge or remove them.

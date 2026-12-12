---
description: Dashboard of every active session, recent agent activity and anything waiting on Albert
---
Read every file in `sessions/active/` and the last 50 rows of `sessions/ledger/*.csv`.
Reply, phone-sized:
1. One line per active session: branch · objective · status · next step.
2. "Waiting on you": every item under "Blockers / needs Albert".
3. The last 24h: sessions started and ended, which agents ran, and the files changed.
4. Stale sessions (untouched for more than 7 days): suggest archiving them.

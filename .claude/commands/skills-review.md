---
description: Weekly skill maintenance (promote backlog items, re-verify stale skills, retire unused ones)
---
Run **skill-smith**:
1. Promote BACKLOG candidates seen 2+ times.
2. Re-run the test cases of any skill whose `last_verified` is more than 30 days old, or whose integration changed.
3. List skills not used in 60 days (from the ledger) and suggest retiring them.
Reply with a phone-sized table: promoted · re-verified · broken · retire?

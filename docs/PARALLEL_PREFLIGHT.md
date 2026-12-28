# Before starting parallel work (23 Dec 2026, ours; from what went wrong that day)

Before more than one builder starts, the main chat answers in writing: **what will they all need at the same time?** Then it removes or widens each one BEFORE launch. Capping the number of builders is not the fix; removing the cause is.

| Shared thing | Limit | Fix |
|---|---|---|
| Local CPU | 2 cores | no local test suites; every local test, generator or heavy run goes through the 2-slot queue `bash scripts/slot.sh <command>`; slow or many test files go to Hugging Face: `python3 pipeline/cloud_checks.py tests tests/a.py --commit <pushed sha>` |
| Pre-push hook | ran the suite: 14-70 minutes under load | since 25 Dec 2026 the repo's own hook runs the static checks only (lints and the secret scan, about 2 minutes); tests run on GitHub for an open change request and on Hugging Face (`docs/SHIPPING.md`, "At a push, and before a review") |
| GitHub jobs | 20 at once; one run is 10 | older runs of a branch cancel; the Hugging Face suite is the second lane (`python3 pipeline/cloud_checks.py suite --commit <pushed sha>`) |
| Ship queue | one ship at a time | ship trains (ops/fast-merge) |
| Shared record files and their leases | one holder | hold a lease for the minute you write; a records ledger is to remove them (not built) |
| Local disk | 6 GB floor | check before launch; scratch folders removed after use |
| Hugging Face hub | call and commit limits, commit limit unpublished | test fan-out at 8 jobs before 12 |
| Money | the month cap | total the planned paid runs before launch |

**The queue's lanes** (`scripts/slot.sh`): default = 2 slots, stopped at `SLOT_TIMEOUT` (900 s); `SLOT_SHORT=1` adds a third slot for a command that ends within 30 s (it is stopped at 30 s); `SLOT_PRIO=1` adds a slot for ship steps and changes that speed up shipping (the main chat says who). The command does not inherit the lock, so a background process it leaves behind cannot keep a slot.

**Measured, 23 Dec 2026 22:12 ET (reported by the main chat):** 15 agents and no queue put the load at 13.8 on 2 CPUs and every command ran about 6 times slower. The fix is the shared queue (`scripts/slot.sh`) plus the Hugging Face test lane above, which already existed but builders had not been told about it. GitHub tests a push only when the branch has an open change request: open it at the first push.

**Stall rule:** a push, a hook or any command silent for 5 minutes is a stall to look into, not something to wait for.

**History (23 Dec 2026; a record, not an instruction):** from 21:44 ET builders pushed with the hook from the unmerged branch ops/fast-merge to end 20 to 40 minute pushes. A review then found that hook's secret scan skipped merge commits. At 22:21 ET the main chat scanned all seven branches pushed that way with a stronger scan (merge commits included) and all were clean. The hook is being fixed on its branch.

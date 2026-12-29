Area: parked tools, failed rounds per change, topic message, launch questions
REAL findings: 0
Reviewed: 428b0ccad3a9ee18ef2d216c2733b3ed6668a077 (change = origin/main..428b0cca)

| id | label | finding | proof |
|---|---|---|---|
| L1 | safe-but-noted | The questions of the first two videos moved to "later" before he has said SpaceX goes first. If he picks Buffett, they must move back by hand. Nothing is unblocked meanwhile: the field only sorts his list, and a question that a STOP needs is still shown as "now". | 18 asks changed, only in `blocks`. `engine.py` uses the field for ordering. |
| L2 | cosmetic | Two of the 13 bundled settings in `LAUNCH.md` section 8 differ from their own asks. The launch-order ask also proposes topic 33 as third, which the bundle leaves out. The voice ask suggests deciding after the look-up; the bundle says we test another voice and bring him the result. | Compared with `ops/asks.yaml`. |
| N1 | safe-but-noted | Earlier, unchanged: a branch can drop its own log row and lower its count. Not new; `agents.py` refuses it after a review. | Second review. |
| N2 | safe-but-noted | Earlier, unchanged: a message that gives no topic can be put on record as his topic message. Every box ticked this way is listed for him. | Second review. |
| N3 | safe-but-noted | Earlier, unchanged: the opening box can be recorded after the opening changed since its review passed. | Second review. |
| N4 | cosmetic | Fixed: the pages and `ship.sh` now give the limit as five rounds per change; the old rule line keeps its words with a dated correction under it. | Read in the diff. |
| N5 | cosmetic | Fixed: his two decisions stand once. | `memory/` equals main. |
| F1-F5 | cosmetic | All five findings on the parked tools remain fixed. | Those files equal the reviewed 327b3caf. |
| F6 | safe-but-noted | Earlier, unchanged: READY TO SHIP does not judge the tests; `ship.sh` waits for GitHub's green run. | First review. |

**What I checked this time**
- **His answers:** none invented. No ask changed status or gained words, and none was removed. Two were added, both open and marked as our suggestions. All 13 asks named in the bundle exist and are still open.
- **His boxes:** none ticked. No video status page differs from main, and the template adds no ticked box.
- **Rule search:** `past_problems` only adds lines after the results. It handles a missing register and a query with no match. All 100 register rows have the shape it expects.
- **Merge of main:** it needed no hand-made edits in scripts, pipeline, tests, channel or ops. The approve, engine and fix-rounds scripts equal the version I reviewed.

**Tests:** 16 test files covering the changed areas and the static repo check pass on this commit. `pm.py check` shows none overdue. I did not run the whole suite; GitHub's run decides that.

My scratch copy is removed, nothing was pushed, and no paid job was launched. To record this report, pass `--area` with a name from `ops/fix_areas.yaml`.

Verdict: PASS

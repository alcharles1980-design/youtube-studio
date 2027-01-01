# The chief of staff: who decides when Albert is not there
Albert, 31 Dec 2026 23:49 ET: "I need any agent for overall management that acts like me on my behalf"; 23:57 ET, shown three options: "Build out option 2". (His words: `memory/DECISIONS.md`. The rest of this page is ours.)

## In one line
An agent settles routine matters in its own name under a written mandate, so work never stops for a question that did not need him. He can undo any of it with one word.

## The three lanes (`ops/mandate.yaml`)
| The chief decides | Always Albert | Nobody |
|---|---|---|
| one more review round or stop; scripts that meet his standard; pictures in the approved style; draft titles and thumbnails; what is done first; a paid run inside every limit; fixes that carry out his rules; housekeeping | publishing; any spend past a limit; accounts and keys; legal and rights; new or changed rules; deleting for good; what only he knows; his last look at a finished film and its package | writing in his name; trading, orders, the cycles bot |

What is not in the mandate is his. The eight kinds that are always his are written in `scripts/chief.py` too, so an edited mandate file cannot hand them over.

## What makes a decision count
- It names its reason, the evidence and the way back. No way back: his. Not sure: his.
- It is signed "chief of staff, mandate CS1". It is never written in the form of his word, and `memory/APPROVALS.md` is never touched.
- **An open question** it answers stops waiting on him (`engine.load_asks` reads it as `delegated`); the question stays in the file as it was.
- **A review round** (`--review ... --answer accept|another-round`): the engine, the voice guard and the review launcher go by it, under the chief's name. Hard conditions: a script needs 83 or more, this draft's facts PASS and the viewer test PASS; pictures or an opening at most 2 REAL in the last review, all fixed; one round past the limit at most. His own word of the same day wins.
- **Money:** the tool adds it up from `sessions/costs.csv` against the run, video and month limits in `ops/engine.json`.

## How it earns the job, and loses it
- **The exam, 1 Jan 2027: 27 of 31** of his past answers (`ops/chief_backtest.json`): review rounds 10 of 11, scripts 9 of 11, pictures 3 of 3, draft titles and thumbnails 3 of 4. Always giving the commoner answer would have scored 8 of 11 on rounds and on scripts. The questions had two choices each and were written by the main chat after the fact, so this is a good sign, not proof.
- A kind tested on fewer than five of his answers counts as "less sure": its decisions come first in the daily message, for him to look at.
- **Two reversals in a kind's last ten decisions give that kind back to him.** No one has to notice; the tool does it.
- `python3 scripts/chief.py off "<why>"` gives everything back at once. Any agent may run it. Only his words switch it on again.

## Day to day
`queue` (what waits, sorted) · `may` · `decide` · `brief` (the one daily message) · `reverse` · `record` · `check`. Who runs it: `.claude/agents/chief-of-staff.md`, never the agent that made the thing.
The mandate is youtube-studio only. Another project needs his word and its own `ops/mandate.yaml`.

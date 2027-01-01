# The chief of staff: who decides when Albert is not there
Albert, 31 Dec 2026 23:49 ET: "I need any agent for overall management that acts like me on my behalf"; 23:57 ET, shown three options: "Build out option 2". (His words: `memory/DECISIONS.md`. The rest of this page is ours.)

## In one line
An agent settles routine matters in its own name under a written mandate, so work never stops for a question that did not need him. He can undo any of it with one word.

## The three lanes (`ops/mandate.yaml`)
| The chief decides | Always Albert | Nobody |
|---|---|---|
| one more review round, or stop; scripts that meet his standard; which of two pictures, titles or thumbnails; which branch or agreed video goes first; the open questions the mandate sorts to it | publishing; a limit or anything past it; accounts and keys; legal and rights; new or changed rules; deleting for good; what only he knows; his last look at a finished film and its package | writing in his name; trading, orders, the cycles bot |

Spending inside the limits needs no decision: the paid launcher (`pipeline/spend_guard.py`) holds the run, video and month limits by itself.

## Three ways to decide, and no other
1. **A question of `ops/asks.yaml`** that the mandate sorts to the chief (19 of the 90 open on 1 Jan 2027). Every other question is his.
2. **A review that used up its rounds:** accept the work, or allow one more round, never a second one. A script needs 83 or more, this draft's facts PASS and the viewer test PASS. Pictures: at most 2 REAL in the last review, and the commit that fixed them named. An opening is never accepted over its findings.
3. **A pick between things that exist:** files of the video, titles written in its pages, branches, video folders.
There is no free-form decision: a list of forbidden words was tried first, and a reviewer walked past it in plain English.

## What makes a decision count
- It names its reason, the evidence and the way back. No way back: his. Not sure: his.
- **It never goes over his word.** His last yes, no or "not yet" on a review stands until a new round has run after it; an open question of his about the same box stops the chief too.
- It is signed "chief of staff, mandate CS1", in every message and check. It is never in the form of his word, and `memory/APPROVALS.md` is never touched.
- **Its authority is read from `origin/main`,** where a change arrives only after a fresh review. Editing the mandate, the exam or the log in a work copy can take authority away, never add any. The seven kinds it may have are fixed in the code.
- An answered question stops waiting on him (status `delegated`); the file keeps the question as it was, and `chief.py list` shows every standing answer.

## How it earns the job, and loses it
- **The exam, 1 Jan 2027: 27 of 31** of his past answers: review rounds 10 of 11, scripts 9 of 11, pictures 3 of 3, titles and thumbnails 3 of 4, and one each on fixes and the order of work. Always giving the commoner answer would have scored 8 of 11 on rounds and on scripts.
- What that does not prove: two choices a question; written by the main chat after it had seen the answers; the helper had his saved preferences and our rule pages, some of them written from these very answers; housekeeping was never tested. The questions, answers and guesses are in `ops/chief_backtest.json`, so anyone can repeat it.
- A kind tested on fewer than five of his answers counts as "less sure": first in the daily message, for him to look at. Under 80% of five or more: his.
- **Two reversals in a kind's last ten decisions give that kind back to him.** The tool does it by itself.
- `python3 scripts/chief.py off "<why>"` gives everything back. Any agent may run it. Only his words switch it on again.

## Day to day
`queue` · `may` · `decide` · `brief` (the daily message: everything since the last one sent; `--sent` when it has gone out) · `list` · `reverse` · `record` · `check`. Who runs it: `.claude/agents/chief-of-staff.md`, never the agent that made the thing.
The mandate is youtube-studio only. Another project needs his word and its own `ops/mandate.yaml`.

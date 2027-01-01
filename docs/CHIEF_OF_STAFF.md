# The chief of staff: who decides when Albert is not there
Albert, 31 Dec 2026 23:49 ET: "I need any agent for overall management that acts like me on my behalf"; 23:57 ET, shown three options: "Build out option 2". (His words: `memory/DECISIONS.md`. The rest of this page is ours.)

## In one line
An agent settles routine matters in its own name under a written mandate, so work never stops for a question that did not need him. He can undo any of it with one word.

## The three lanes (`ops/mandate.yaml`)
| The chief decides | Always Albert | Nobody |
|---|---|---|
| one more review round, or stop; scripts that meet his standard; which of two pictures of the film; which branch or agreed video goes first; the open questions the mandate sorts to it | publishing; a limit or anything past it; accounts and keys; legal and rights; new or changed rules; deleting for good; what only he knows; titles and thumbnails; his last look at a finished film and its package | writing in his name; trading, orders, the cycles bot |

Spending inside the limits needs no decision: the paid launcher (`pipeline/spend_guard.py`) holds the run, video and month limits by itself.

## Three ways to decide, and no other
1. **A question of `ops/asks.yaml`** that the mandate sorts to the chief (13 of the 90 open on 1 Jan 2027, 11 of them with a suggestion). Its answer is our own written suggestion beside the question, word for word; a question with no suggestion is his.
2. **A review box:** accept the work, or allow one round past the limit, never a second. A script (at any round) needs 83 or more, this draft's facts PASS and the viewer test PASS. Pictures past the limit: at most 2 REAL in the last review, and the commit that fixed them named. An opening is never accepted over its findings.
3. **A pick between things that exist:** picture files of the film, branches, video folders. **Titles and thumbnails are his** (the tool refuses a path with "thumb" in it and any file the package pages name): he answers those himself (1 Jan 2027, after the third review). Pictures he has answered are his too. The order of the agreed videos is the chief's; the launch-order rule (`follow-launch-order`) stays his.
Nothing is typed freely: two reviewers walked past a list of forbidden words in plain English, so there is no list and no free text.

## What makes a decision count
- It names its reason, the evidence and the way back. No way back: his. Not sure: his.
- **It never goes over his word.** His last yes, no or "not yet" on a box stands until every review in that box has run again after it. An open question of his about the same matter stops the chief.
- **What he takes back stays his.** The chief cannot decide that matter again, nor a pick with one of the same things in it; a review box opens to it again only when every review in that box has run again.
- **When he answers a matter himself, his answer is the one in force** and the chief's leaves the list. A newer pick among some of the same things replaces the older one. When main holds words of his that the copy lacks, nothing is decided until main is merged.
- It is signed "chief of staff, mandate CS1", in every message and check. It is never in the form of his word, and `memory/APPROVALS.md` is never touched.
- **What it may decide is read from main,** where a change arrives only after a fresh review. Editing the mandate, the exam or the decisions in a work copy can take authority away, never add any; the seven kinds it may have are fixed in the code. What has been decided is read from this copy's own files, so a fetch changes no page.
- Each decision is one file in `ops/chief/`, under a name no other branch makes, so branches merge by themselves; the same answer twice counts once. Two different answers on one matter: neither counts, and the repo check fails until one is reversed.
- An answered question stops waiting on him; `chief.py list` shows every standing answer.

## How it earns the job, and loses it
- **The exam, 1 Jan 2027: 27 of 31** of his past answers: review rounds 10 of 11, scripts 9 of 11, pictures 3 of 3, titles and thumbnails 3 of 4, and one each on fixes and the order of work. Always giving the commoner answer would have scored 8 of 11 on rounds and on scripts.
- What that does not prove: two choices a question; written by the main chat after it had seen the answers; the helper had his saved preferences and our rule pages, some of them written from these very answers; housekeeping was never tested. The questions, answers and guesses are in `ops/chief_backtest.json`, so anyone can repeat it.
- A kind tested on fewer than five of his answers counts as "less sure": first in the daily message, for him to look at. Under 80% of five or more: his.
- **Two reversals in a kind's last ten decisions give that kind back to him.** The tool does it by itself.
- `python3 scripts/chief.py off "<why>"` gives everything back. Any agent may run it. Only his words switch it on again.

## Day to day
`queue` · `may` · `decide` · `brief` (the daily message: everything since the last one sent; `--sent` when it has gone out) · `list` · `reverse` · `record` · `check`. Who runs it: `.claude/agents/chief-of-staff.md`, never the agent that made the thing.
The mandate is youtube-studio only. Another project needs his word and its own `ops/mandate.yaml`.

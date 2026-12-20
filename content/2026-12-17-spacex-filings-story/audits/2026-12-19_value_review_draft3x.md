Script sha: ceece67433fc
Claims sha: 5446164a8534
Revision: 4104f6f
Claims blob: 7196eb2952133ed50b9ec63944b9a48e0f8b6d2c
Spoken sha: 8c40a0e0fbeb
Screen sha: 1a9b7e6ef16a
Scope: full
Brief sha: f951289ba9e8

# Viewer test, draft 3x, round 10 (frozen copy)

## The three promises
1. **Money today, growth, who pays.** Yes. Rockets bring in about one dollar in eight, Starlink more than a third and AI about half. Starlink sales nearly tripled in two years, rocket sales grew slowly, the group grew about 34% a year and AI grew fastest. Starlink pays for the others: "Starlink's profit was bigger than the losses of the rockets and AI put together."
2. **How it got here, dated.** Yes. The failures in March 2006, March 2007 and August 2008, orbit on 28 September 2008, NASA's deals of 18 August 2006 and 23 December 2008, the landing in December 2015, Starlink from 2019 and 2020, xAI on 2 February 2026 and the share sale that closed on 15 June 2026.
3. **Spending, plans, risks, gaps.** Yes. "Most of that building was for AI." The signed items are the Apollo lease, the backlog and the Moon contract. The plans are Louisiana in 2029, 60 satellites a launch, orbital compute "as early as 2028" and Terafab. The risks are Customer B, Musk's votes, fewer launches and lower revenue per subscriber. The open questions are "The filings leave three questions open."

R14 list (as told): launches, government space programmes, Starlink to homes, firms, governments and phones, Starshield, ads on X, AI services and compute rental (Anthropic), Cursor, Grok, the backlog and Moon contract, Starship, Louisiana, V3, orbital compute, Terafab with Tesla and Intel, the Apollo lease and two airwaves deals (EchoStar).

## What is theirs
- Sales shares and "about a third/half": "OUR ARITHMETIC" on screen.
- SpaceX's 53% of the 2006 deal: on screen.
- "by our arithmetic ... about 34 percent a year".
- "we added up ... SpaceX's own figures" (705m).
- "By our arithmetic, building ran about 10 billion dollars ahead".
- $2.18 / 29c / 91c per dollar.
- "a year's worth of sales".
- Each of these says plainly where it came from.

## What I would tell a friend
SpaceX is now mostly an AI spender kept going by Starlink and by the share-sale cash, and this video shows the sums from its own filings.

## Still fuzzy
- **REAL (ch. 5, p43):** The hook sets $19.6bn against the $14.6bn "taken in from customers", which is a $5bn gap. Chapter 5 says the gap is $10bn, against $9.6bn of "cash" from operations. The script never says why cash from the business is smaller than sales. Fix: add "after paying its running costs" to the 9.6 billion.
- **REAL, R14 (ch. 6, p50):** c92 is left out with no reason in outline.md's left-out list. Texas announced Terafab's first phase in August 2026: more than $16.8bn. The script says "no projects had been decided" as of June, so a December viewer is left with an out-of-date picture. Fix: say it, or add the reason.
- Safe-but-noted: a viewer will wonder whether Customer B is Anthropic. The script rightly leaves it open.

## Could not use or check
- No advice. The close says it is "for education only, not investment advice".
- Every figure carries a date or source, in the voice or in the picture notes.
- Process note: the frozen script.md contains "## Sources" and "## Changes". "## Changes" names an earlier round's score (79/100), which a reviewer should not see. I did not use it.

## Table
| Promise | Taught? (yes / partly / no) | The line that taught it |
|---|---|---|
| 1 | yes | "Starlink's profit was bigger than the losses of the rockets and AI put together" |
| 2 | yes | "Then, on 28 September 2008, on the fourth try, Falcon 1 reached orbit" |
| 3 | yes | "The filings leave three questions open" |

Fixes go in: ch. 6 p50 (c92, R14) and ch. 5 p43 (the cash line).

Viewer test: FIX FIRST

Suggestion: have `review.py launch` strip "## Sources" and "## Changes" from the frozen script.md (i087). Have contract_check flag any ledger row with `kind: primary` and `says: []` whose outline panel was dropped and which has no R14 reason line.

Script sha: 75434a332fba
Claims sha: c18f97d18d6b
Revision: 5e10ca0
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: ec300c84ed90
Screen sha: 4ab36934f413
Scope: full
Brief sha: f951289ba9e8

# Viewer test: 2026-12-17-spacex-filings-story, draft 3h, round 1 (18 Dec 2026)

Viewer test: FIX FIRST

## The three promises
1. **How it makes money, how fast each business grew, which pays for which: partly taught.** I learned the split of sales ("the rockets brought in about one dollar in every eight. Starlink brought in more than a third and the AI business about half") and that Starlink grew fast ("from 3.9 billion dollars to 11.4 billion"). Rocket sales "grew slowly" and "the AI business grew fastest". I also learned who covers whom: "Starlink's profit was bigger than the losses of the rockets and AI put together", and the building is paid from "the share sale's cash". What was missing: I know how rockets earn (launches) and how Starlink earns (subscriptions), but the video never says what the AI business sells. That business is half of all sales, so I could not explain how SpaceX makes most of its money today.
2. **How it got here, each step dated: taught.** It covers the 2006, 2007 and August 2008 failures, orbit on 28 September 2008, the 18 August 2006 NASA deal paid "as each agreed milestone was completed", the 23 December 2008 cargo contract, the December 2015 landing, routine reuse "By 2017", Starlink in 2019 and 2020, xAI "On 2 February 2026" and the share sale closing "on 15 June 2026".
3. **What it spends on and plans, signed against planned, risks, what the filings do not say: taught.** Signed: the backlog, "work customers have signed up for ... 63 billion". Planned: the Louisiana spaceport "targeted for 2029" and orbital AI satellites "as early as 2028". Risks: one customer at 20.9%, Musk's 82.3% of the votes, fewer launches, lower pay per subscriber. What the filings do not say: "The filings leave three questions open".

## What is theirs
- The sales split in the Promise. The card says OUR ARITHMETIC, but the spoken words do not say it is our sum.
- "on our reading of the figures" (Starlink against rockets, ch. 3). The source is clear.
- "by our arithmetic ... about 34 percent a year" (ch. 4). The source is clear.
- The nine-month sum, "We used SpaceX's own figures", matches "the total SpaceX reported" (ch. 5). The source is clear.
- "By our arithmetic ... about 10 billion dollars ahead" (ch. 5). The source is clear.
- "2 dollars and 18 cents". The card says ours, but the spoken words do not.

## What I would tell a friend
Starlink's subscriptions keep SpaceX's businesses running, but the AI build-out is eating through the money from the share sale.

## Still fuzzy
- I don't know what the AI business sells (ch. 4, line "What made the difference was the AI business").
- "Operating profit" and "the cash its operations produced" are never told apart. Nine months made only 705 million of operating profit, yet one quarter produced about 9.6 billion of cash (card), and nothing explains the gap.
- "Bridge loan" and "bonds" are never explained.
- "1.7 gigawatts of nameplate computing capacity" has nothing to compare it with.

## Could not use or check
- No advice found. The Close says "education only".
- Every spoken figure has a date, or a source on its card.

## Table
| Promise | Taught? (yes / partly / no) | The line that taught it |
|---|---|---|
| 1. Money today, growth, who pays for whom | partly | "Starlink's profit was bigger than the losses of the rockets and AI put together" (AI's products never named) |
| 2. How it got here, dated | yes | "Then, on 28 September 2008, on the fourth try, Falcon 1 reached orbit" |
| 3. Spending, plans, risks, gaps | yes | "The filings leave three questions open" |

**Fix first, in chapter 4, the paragraph "What made the difference was the AI business":** add one plain sentence, taken from a filing row, on what the AI business earns its sales from.

Note: the frozen script.md still carried its "## Sources" and "## Changes" sections below the spoken text. I passed over them and did not use them.

Suggestion: have `review.py launch` give the viewer reviewer only the spoken text and the three brief lines (strip the Sources and Changes sections, as i087 asks), and add a check that each "after watching" promise has a spoken answer for every part it names (here: what each business sells).

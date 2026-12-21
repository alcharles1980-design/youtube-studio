Script sha: 600673c96685
Claims sha: 7d15f9283162
Revision: 0f47763
Claims blob: 2d216e079140adb5488df8e1cea24cb3121e391e
Spoken sha: 405cf30cb30a
Screen sha: 37c04d6a9398
Scope: full
Brief sha: f951289ba9e8

# Viewer test, draft 3t, round 8 (19 Dec 2026)

Read: the frozen copy's script.md (spoken words and picture notes; Sources ignored), the three "After watching" lines of brief.md, and for R14 only claims.yaml and outline.md.

## The three promises
1. **Money today, growth, who pays for whom: yes.** Rockets about one dollar in eight, Starlink over a third, AI about half. Starlink sales went from 3.9 to 11.4 billion; rocket sales "grew slowly"; AI "grew fastest". Starlink's profit pays for the others: "Across those nine months, Starlink's profit was bigger than the losses of the rockets and AI put together."
2. **How it got here, dated: yes.** Failed launches in March 2006, March 2007 and August 2008, then orbit on 28 September 2008. NASA's deals on 18 August 2006 and 23 December 2008. A rocket landed in December 2015 and was reused routinely by 2017. Starlink launched in 2019 and opened to customers in 2020. xAI was bought on 2 February 2026 and the share sale closed on 15 June 2026.
3. **Spending, plans, risks, gaps: yes.** Signed work is the backlog of "28.4 billion ... to 63 billion", plus the Moon order. The plans are given as SpaceX's own: Louisiana in 2029, Terafab "though no projects had been decided", and orbital AI "as early as 2028". The risks are the 34.5% customer, Musk's 82.3% of the votes, fewer launches and lower revenue per subscriber. Then: "The filings leave three questions open."

**R14, what the script tells.** Revenue now: launches, government space programmes, Starlink subscriptions (homes, airlines, ships, businesses, governments, phones through T-Mobile), dish kits (on screen), ads on X, subscriptions, data deals, Grok access, renting computing (Anthropic) and Cursor. Plans: Starship, Starbase Louisiana, Terafab with Tesla and Intel, orbital AI satellites, and two airwaves purchases (one in the first half of 2027, EchoStar by November 2027). Deals and partners: xAI/X, Cursor, the Apollo-managed lease, NASA COTS and cargo, crew, national-security and Moon orders (on screen and spoken), the Tesla talks, the IPO and the bonds.

## What is theirs
- Their own sums: "by our arithmetic" 34% a year; "we added up" the three businesses (705 million matches SpaceX's total); "By our arithmetic" building ran about 10 billion ahead of cash; the $2.18 per AI dollar; the shares of sales. The voice says these are sums; the screen tags OUR ARITHMETIC.
- Gathered from named records: the prospectus, the filings, NASA's history (with Shotwell's interview), the FAA's reports and the 8-K of 7 December 2026. Sources are named plainly.

## What I would tell a friend
"SpaceX is really a Starlink business that now pours its share-sale money into AI, and they show you the sums from its own filings."

## Still fuzzy
- **R14 gap (no reason in outline.md):** c96 says $14.1bn of cloud contracts were signed in Q2 2026. c149 says Starshield won over $6bn of multi-year US government contracts in Q2 2026. Neither is spoken or drawn. The ch. 6 picture note itself says "Not drawn now ... R14 items". outline.md plans c96 as a backlog panel and gives no reason to drop it. Fix in **Chapter 6, backlog paragraph**: one spoken clause, or a readable beat on screen, for both.
- Starfall missions (c150) are left out. The reason ("no filing explains it") is in the script note and claims.yaml, not in outline.md. Add it there.
- "Nameplate computing capacity" and "gigawatts" are never explained. Apollo is not explained. "Bridge loan" is not explained.

## Could not use or check
No advice; the close says "education only, not investment advice". Every spoken figure has a date or source in the voice or on its card.

## Table
| Promise | Taught? (yes / partly / no) | The line that taught it |
|---|---|---|
| 1 Money today, growth, who pays | yes | "Starlink's profit was bigger than the losses of the rockets and AI put together" |
| 2 How it got here, dated | yes | "on 28 September 2008, on the fourth try, Falcon 1 reached orbit" |
| 3 Spending, plans, risks, gaps | yes | "The filings leave three questions open." |

Viewer test: FIX FIRST

The one fix: Chapter 6 backlog paragraph (c96 cloud contracts, c149 Starshield). Also give the Starfall reason in outline.md.

Suggestion: have contract_check.py fail any claims.yaml row in the R14 section whose `says` is empty and whose id is in no picture note or outline "left out" line.

Script sha: 5510e0816d86
Claims sha: 842eba7c1edf
Revision: 7d208b7
Claims blob: bcca9bf98e4baac46f1cfa9d6f6a4840a312d429
Spoken sha: 90ce51431449
Screen sha: 4ab36934f413
Scope: full
Brief sha: f951289ba9e8

# Viewer test: 2026-12-17-spacex-filings-story, script draft 3m (round 4, 18 Dec 2026)

Viewer test: PASS

## The three promises
1. **How it makes money today, how fast each part grew, which pays for which: taught.** Three businesses. In Q3 2026 rockets brought in about one dollar in eight, Starlink over a third and AI about half. Starlink grew from 3.9 to 11.4 billion in two years, rockets "grew slowly", and AI grew fastest in 2026. Over nine months Starlink's profit covered the losses of the other two. Taught by: "Of the sales in those three months, the rockets brought in about one dollar in every eight..." and "Starlink's profit was bigger than the losses of the rockets and AI put together."
2. **How it got here, step by step with dates: taught.** The failed launches in 2006, 2007 and 2008 come before the first orbit on 28 September 2008. Next are the NASA deals of 18 August 2006 and 23 December 2008, the landing in December 2015 and routine reuse by 2017. Starlink launched in 2019 and opened to customers in 2020. Then come xAI on 2 February 2026 and the share sale that closed on 15 June 2026. Taught by: "on 28 September 2008, on the fourth try, Falcon 1 reached orbit" and "On 2 February 2026, SpaceX had bought xAI".
3. **What it is spending on and planning, signed versus planned, the risks, what the filings leave unsaid: taught.** In Q3, spending on building ran about 10 billion dollars ahead of the cash the business produced, and most of it went to AI. The 63 billion dollar backlog is signed work. Starbase (2029) and orbital computing (2028) are plans. The risks are Customer A, Musk's 82.3% of the votes, fewer launches and lower subscriber spend. Three questions are left open. Taught by: "That is work customers have signed up for..." and "The filings leave three questions open."

**R14 list (as the script tells them; S = screen only):**
- **Makes money now:**
  - Rockets: launches, plus government space programmes (S).
  - Starlink: home subscriptions, airlines, shipping firms, other businesses, governments, and phones through carriers such as T-Mobile. Starlink kits are sold too (S).
  - AI: ads on X, subscriptions, data deals, Grok access, renting computing to AI firms such as Anthropic, and Cursor.
- **Plans and options:**
  - The share-sale money goes to AI computing, launch and satellites.
  - Starship's first revenue mission has flown. Starship V3 (S).
  - Starbase in Louisiana, first launch targeted for 2029.
  - Orbital AI computing "as early as 2028".
  - The 800 MHz airwaves deal (first half of 2027) and the EchoStar airwaves deal (assumed by November 2027).
  - The stand-alone strategy after the Tesla talks.
  - Terafab (S).
- **Investments and partnerships:**
  - NASA's 2006 milestone deal and its 2008 cargo contract.
  - xAI (which owned X) and Cursor.
  - Anthropic's cloud contracts.
  - The 25 billion dollars of bonds and the bridge loan.
  - The Tesla committee.
  - The Apollo lease, Terafab with Tesla and Intel, Starshield contracts and the Q3 orders (all S).

## What is theirs
Each of these is labelled in the spoken words or on the card, and the source is named on the card each time:
- The Q3 sales shares (card: OUR ARITHMETIC).
- "by our arithmetic... about 34 percent a year".
- "we added up what each of its three businesses made or lost... SpaceX's own figures", ending in 705 million, which matches SpaceX's own total.
- "By our arithmetic... about 10 billion dollars ahead".
- The fall in cash of about 10 billion (OUR SUM) and the 2.18 dollars of building per dollar of AI sales (OUR ARITHMETIC).
- "on our reading of the figures", said twice: the satellite-internet flip and the Payoff.

## What I would tell a friend
SpaceX now earns its profit from Starlink, loses money on rockets and on AI building, and is spending the cash from its share sale faster than the business makes it.

## Still fuzzy
- "Operating profit" and "made from running its business" are never told apart from net profit.
- "1.7 gigawatts of nameplate computing capacity" is never explained and has nothing to compare it with.
- "Bridge loan" is not explained (Ch. 5).
- **R14 against the ledger: no unexplained gap.**
  - Left out with a reason in audits/2026-12-18_r14_coverage.md: c89 (V3 satellites per launch), the Starfall and lunar orders (from c150), Boring Company and other stakes, and Tesla Megapack purchases.
  - Safe-but-noted, not R14 (money raised by SpaceX, not an investment it made): c130, the 2009 private offering of 60 million dollars. The Sources line says it is "on screen only", but no card in the script shows it. The fact-checker should fix the note or the card.

## Could not use or check
- No advice about my own money. The Close says "for education only, not investment advice".
- Every spoken figure has a date in the words, or on its card with a source.

## Table
| Promise | Taught? (yes / partly / no) | The line that taught it |
|---|---|---|
| 1 Money today, growth, who pays | yes | "Starlink's profit was bigger than the losses of the rockets and AI put together" |
| 2 How it got here, dated | yes | "on 28 September 2008, on the fourth try, Falcon 1 reached orbit" |
| 3 Spending, plans, risks, gaps | yes | "The filings leave three questions open" |

Viewer test: PASS

Suggestion: have `review.py launch` strip the "## Sources" and "## Changes" sections from the frozen script.md given to the viewer reviewer (Changes names earlier scorecards, i087), and have contract_check flag a Sources note that says "on screen" for a row (here c130) that no card carries.

Script sha: 4dc1a64ff56d
Claims sha: 83a26cda6fba
Revision: 087eec0b
Claims blob: 0581ed3e38a875ed80c17d641a4259645a893ce6
Spoken sha: aa3597224b4b
Screen sha: 0cbc211cc2ad
Scope: full

# Fact review, draft 9, round 8

Fact integrity: FAIL

Facts: Fix first. The spoken words hold. Two screens say or show something the filings contradict. No spoken word changes.

## Findings

1. **REAL (OVERCLAIM; hurts Anthropic). Chapter 5, picture `an_p34_07`, card: "Amounts for those two sales: not given".**
   - The prospectus gives both amounts: $156,716,898 for June 2025 (c226) and $4,661,437,298 for April 2026 (c118).
   - What it leaves out is how much Dario and Daniela Amodei each sold (c227, c265). The voice says exactly that; the card drops "each" and becomes false.
   - Rewrite: "How much each sold those two times: not given". Rows: c227, c265.

2. **REAL (picture against its row; hurts Anthropic). Chapter 1, picture `an_p11_03`: a page with two thick black bars, under the card "Cloud companies; the letter doesn't name them".**
   - Two bars beside two unnamed companies read as two names blacked out. Row c290 says the opposite: the clouds are simply not named, and what is withheld is figures and one sentence. Its note says "Bars over figures only"; the script's picture note says "never over a name".
   - The card's words are right; the picture is wrong. Use a plain page with no bars.

3. **Safe-but-noted (hurts). Chapter 3, `an_p22_04` and `an_p22_05`: "33 to 35¢".**
   - The script's small print, that the latest cut may be lower, did not reach the plan. Selling costs fell from 22% to 14% of sales between the first and third quarters (c242).
   - Suggested small print: "Nine-month average; the latest quarter may be lower".

4. **Safe-but-noted. Chapter 5, `an_p36_03`: the card shows "about $245bn" while the voice says "some of it came from customers and loans".**
   - "It" is the $132bn of the picture before. The figure is correct (c239), but the viewer may join the wrong pair.
   - Suggested: keep "$132bn: some from customers and loans" here and show $245bn on the next picture.

5. **Safe-but-noted. Chapter 4, `doc_p25_centre`: "It typically buys 12 to 18 months ahead" beside a government report page reading "energy-consuming IT equipment".**
   - The figure is right (c298), but it comes from Anthropic's prospectus. The page and its credit suggest the report says it.
   - Suggested: add "Anthropic's prospectus" to the card.

6. **Safe-but-noted (THIN, as in round 7). Chapter 6, `an_p42_01`: "Subscribers, music publishers, Reddit: alleged".**
   - The prospectus says "putative class action complaints" over how plans were sold (c159). It does not call the plaintiffs subscribers.
   - Suggested card: "Subscription sales, music publishers, Reddit: alleged".

7. **Cosmetic. Row and source labels.**
   - `an_p43_10`, "most spending promises remain", cites c149 (Scherer). The support is c83 and c176.
   - Scene c3c uses c213, from the letter of 10 July 2026, but its source line names only Amazon's 10-Q and the prospectus. Scene c5b (c212, same letter) has the same gap, and scene c6a (c245, the two limits) does not name the prospectus.

Findings: 7
REAL: 2

## Items

All 283 pictures were read in the frozen plan: headline, card, small print, chart titles, labels and values, quote name, date and place, source line.

| Part | On-screen items checked | Mark |
|---|---|---|
| Hook | $17bn; four sales bars; $900bn; 26% ring; three sales; supposed-case bars and quotes | SOURCED |
| Ch 1 | $26.3bn and $6.9bn; $8.1bn; $1.5bn; 7 million copies and fair use; quarter results; 58, 14, 10, 21 and 103 cents; $18.8bn, $4.8bn, 26%; 65 in 100; free users 1%, 2025 only | SOURCED |
| Ch 1 | Black-bar page | Contradicts c290 (2) |
| Ch 2 | Oath, date, three Senate quotes; $300m, at least 10 percent; $580m; 25 years; FTX $500m and $1.3bn | SOURCED |
| Ch 3 | WIRED note; Qatar; MGX; Amazon $18bn, $110bn, 6 times, $239bn, 13 times; 33 to 35¢, 16¢; prospectus quote | SOURCED (3 noted) |
| Ch 4 | DealBook quotes; $50bn, $451bn; $105.7bn; Google $121bn; Broadcom $161bn, $42bn; SpaceX $120bn; Scherer $582bn; after 2030; a fifth; $71bn, $68bn, $4.2bn | SOURCED (5 noted) |
| Ch 5 | $119.5bn; $26bn; $104bn, 91%; $6.6bn, $0.9bn, $2.0bn; $1,153,087; $1.96bn, $280m; $137bn, $132bn, $245bn; 50.1% | SOURCED (4 noted) |
| Ch 5 | "Amounts for those two sales: not given" | OVERCLAIM (1) |
| Ch 6 | Hegseth dates; both rulings; $4.7bn, $11.6bn; 25%, 36%, 21%; 5% to 7%; 4 states, 9 companies; critics and analysts | SOURCED |
| Ch 6 | "Subscribers" | THIN (6) |
| Payoff, close | $300m, $10bn, $121bn; 27%; March 2027; 90 days; results date; "our reading" | SOURCED |

**Spoken text.** Unchanged from round 7. I matched every ledger quote that has a saved file to that file by script: 334 parts, 0 missing. I read the deciding passages for the main deals, cash, lawsuits, rulings and share sales.

**Sums.** Shares, ratios and bar values were compared with their rows. The rounded cents add to 103. Worked figures carry "our sum" on the card or in the chart title.

**Quotes.** Each on-screen quote is word for word. The bankruptcy quote keeps "on a supposed case". Scherer's harder half ("to help mask the deteriorating state of their finances") is on the card before the spoken half, so the cut does not flatter.

**Deals.** Amazon's 10-Q supports $8bn, then two investments of $5bn, and "more than $100.0 billion over 10.0 years". For the other partners I relied on the ledger's counterparty notes.

**Never, first, record.** None on screen. "Paid so far? Not published by Anthropic": my search of the prospectus for payments to the named suppliers found none.

**Lettering in pictures.** I looked at all 283 as thumbnails and saw no stray words or numbers. The seven document pages were viewed larger.

**Limits.** I read the round 7 report before judging, so this is not fully blind. The page was judged from its plan and builder code, not from rendered stills.

**Re-check on upload day.** SpaceX's first fixed period (January 2027), the Washington rehearing, the California appeal, the four-state case.

## Tool runs

- **ai_tells:** SAME FACT TWICE empty; KNOWN-WRONG empty.
- **fact_diff** (against draft 8): 1 gone, 3 new, all names; intended.
- **contract_check:** 0 FAIL, 40 WARN. The three SCREEN warnings were read: the Broadcom cards are narrower than the voice and correct; "Claude's own behaviour" matches c165. SCREEN-CHANGED is why this round exists.
- **facts_check:** no saved data pulls.

Handoff note
1. Done: full fact review of draft 9 with the current picture plan; this file only.
2. Checks run: as listed under Items and Tool runs.
3. Open doubts: who the plaintiffs in the subscription cases are (finding 6).
4. For the next stage: fix findings 1 and 2 in `visuals/parts/`, re-run the join, then a short screen confirmation round.
5. Definition of done met: yes; the verdict is Fix first.
6. The suggestion is the last line.

Suggestion: NEW: have contract_check list every card with "not given", "not stated" or "not published" beside all rows of the same event, so a figure the ledger does hold (c118, c226) shows up against it.

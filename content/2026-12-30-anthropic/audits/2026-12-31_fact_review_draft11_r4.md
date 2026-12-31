   Script sha: 544645ae1875
   Claims sha: 6ac139fb99b2
   Revision: 2a401ab8
   Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
   Spoken sha: e220eef4f669
   Screen sha: d3c2436e7e30
   Scope: full

Fact integrity: PASS

Facts: PASS. No sentence, number, date, quote or on-screen word was found that its source does not support.

## Findings

1. **safe-but-noted, scene h04b picture 2 (`nasa_gsfc_e002027`).** The line "Shown: NASA's Discover supercomputer, 2010" stands for about 1.0 s in the hook build I found (`/tmp/adhook/hook.html`, 31 Dec 12:45: 51.125 to 52.105 s), because it waits for the words "computers that run AI". It cannot be read in that time. It is not a false impression, because the credit "Photo: NASA, May 2010" stands for 1.8 of the shot's 2.0 s and the voice is defining a word, not naming a site. Fix: bring the small line in with the picture.
2. **safe-but-noted, same picture.** NASA's own page describes Discover as the computer of its climate simulation centre, not as an AI machine. The card says "Compute: the computers that run AI". "Shown:" keeps the two apart, so the wording is true; it leans on finding 1 being readable.
3. **safe-but-noted, scene c4b picture 1 (`doc_p25_centre`).** The card "Anthropic's prospectus: it typically buys 12 to 18 months ahead" (c298, right) stands beside a page that is not the prospectus but the Congressional Research Service paper IF12899. The credit names the Service; the scene's source line does not. A quick viewer could take the page for the prospectus. Fix: add "Page shown: Congressional Research Service" as small print.
4. **safe-but-noted, package.** `UPLOAD.md` and `metadata.json` still credit report R48646, and `sources.yaml` still lists `doc_p03_ceo`; neither is in the scene plan now. Harmless extra credit; remove at packaging.
5. **safe-but-noted, scope of the tool.** The attached fact_diff compares with the draft 9 review, and sees spoken text only. The on-screen changes since round 13 were therefore read by eye, below.

Findings: 5
REAL: 0

## Items

**What changed on screen**

| Item | Source opened | Mark |
|---|---|---|
| c4b crop: whole sentence, from "Leading AI developers and some industry analysts have argued" to "agentic AI." | IF12899 PDF page 1 (sha256 matches docs.py) | SOURCED; attribution whole and highlighted |
| Page 3 crop: "Statement of Dario Amodei, Chief Executive Officer, Anthropic, San Francisco, California" | S. Hrg. 118-108, PDF page 10 (sha256 matches) | SOURCED; title whole; not used in the plan now |
| Four other crops viewed: board seats, cloud, $300 million, contents (dated July 25, 2023) | same two PDFs | SOURCED; speakers named where someone speaks |
| NASA e002027 and e002034: "2010", "May 2010", "NASA's Discover supercomputer" | NASA image metadata: taken 5 May 2010 and 3 May 2010; titles "Discover Supercomputer 5" and "1" | SOURCED; the 2017 archive id is not used as a date |
| NASA placement: h04b ("meaning the computers that run AI"), c2c ("But bigger AI needs more computers") | script | General lines; no Anthropic or partner site named |

**Opening, all 11 headlines and every card (paragraphs 0 to 5)**

| Scene | On-screen claim | Rows | Mark |
|---|---|---|---|
| h00 | $17bn in one quarter; July to September 2026; sales, not profit | c48 | SOURCED |
| h00b | More than three years together; bars $41m, $386m, $4.6bn, $17bn | c43, c44, c45, c48 | SOURCED; four bars, values and labels complete; the three years sum to $5.0bn |
| h01 | A $900bn promise; "committed spend"; nearly all for computers | c81 | SOURCED |
| h02 | Who ends up with the money?; three doors | none | Narration |
| h03 | Two awkward facts | none | Narration |
| h03b | Where the computer bill went; ring 26%, at most, our sum; January to September 2026 | c255, c256 | SOURCED; 4.812 / 18.808 = 25.6% |
| h03c | Its chief sold shares; June 2025 to the company, April 2026 to shareholders, November 2026 in the listing | c227, c265, c112 | SOURCED; three of three sales shown |
| h04 | The computers could sink him; Dwarkesh Podcast, February 2026 | c28 | SOURCED |
| h04b | A supposed trillion-dollar order; bars a trillion and $800bn | c28 | SOURCED; "supposed" on every card |
| h04c | No hedge on earth, he said; both quote cards | c28 | SOURCED, word for word |
| h05 | But still buying; why he would not buy that much; quote card | c335, c30 | SOURCED, word for word |

**The rest**

| Item | Mark |
|---|---|
| All ledger quotes | 334 quoted pieces found word for word in their saved sources, 0 missing |
| Own sums | All rows with a sum worked out again; all agree within rounding |
| Chapters 1 to 6, payoff, close: every card and chart in SCENES.yaml read against its rows | SOURCED; no missing bar or period found |
| Claims in words (N13, N18, N20) | No unsourced "first", "record" or "because" found; the two reasons for the third-quarter loss are the filing's own (c62, c63) |
| Quotes in context (N17): bankruptcy line, "risk dial", compute bets, Scherer, Luria, Brookhart | Match the saved passages; the supposed case and the speaker's opinion are said |
| People: Bankman-Fried "convicted", "sentenced"; authors "settle"; lawsuits "unproven" | Right status words (c198, c199, c155, c322, c323) |
| Deals | Other parties' looks are on the rows; SpaceX terms read again in the prospectus (January and March 2027, 90 days) |
| Secondary sources (WIRED, The Block, TechCrunch, JPMorgan recording) | SOURCED; the outlet or event is named in the line or on screen |
| THIN items | None that a viewer would rely on |

## Tool runs

- **contract_script:** 0 FAIL. Read the two CLAIM-WORDS lines (Broadcom cards): the cards are narrower than the voice and right. Read the 67 counterparty exceptions: closed deals, totals or notes, none stale.
- **fact_diff:** 0 gone, 0 new; two Sources lines changed to match the present spoken lines (c155, c157), both right.
- **ai_tells:** no KNOWN-WRONG hit; SAME FACT TWICE empty.
- **facts_check:** no saved pulls to check.
- **My own checks:** quote search, sums, NASA metadata and the two government PDFs, fetched to a folder outside the repo at the caller's request; no other web facts used.

Done: full fact review of draft 11, round 14; this file only.
Checks run: the four attached outputs read; quotes, sums, photo dates and PDF crops checked as listed.
Open doubts: finding 1's timing comes from a local hook build and may differ in the next one.
For the next stage: findings 1 and 3 are small print changes; no spoken word needs to change.
Definition of done met: yes.
Suggestion: NEW: have the scene build fail when a card's "Shown:" line stands for less than 2 seconds, since it is what stops a stock photograph being taken for the company's own.

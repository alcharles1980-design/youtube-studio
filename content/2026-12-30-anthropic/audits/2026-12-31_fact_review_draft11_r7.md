Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: 69b15ea6
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: ffa9b1d65386
Scope: full

Fact integrity: PASS

What was looked at: script, ledger and picture plan from the frozen copy; the saved sources; and 25 stills (one per picture of the opening) that I took from the built page WORK/anthropic/hook.html (16:07 ET), which holds the new words. The existing film (v4, 15:42 ET) is older than these words, and the body is not built, so neither was judged on screen. I opened the round 16 report before finishing; the checks below are my own.

## Findings

No REAL finding.

1. **safe-but-noted, scene h05, first card, "February 2026: why he would not buy that much".** The plan ties this card to c28 only. The words that prove it are in c335: "I can't buy $1 trillion a year of compute in 2027... then you go bankrupt". The card is right; its row list is thin. Suggested: add c335 to `rows` in visuals/parts/00_hook.yaml.
2. **safe-but-noted, scene h04, "Dario Amodei's warning" under "The computers could sink him".** For these two pictures (about 4.8 s) no on-screen word says the case is a supposed one. "Could" carries the condition, and the next headline is "A supposed trillion-dollar order", so nothing false is said. Do not shorten or move h04b away from h04.

Findings: 2
REAL: 0

## Items

### The three changed scenes

| Item | Evidence | Mark |
|---|---|---|
| h04 tag "Dario Amodei's warning" | c28, Dario Amodei, Dwarkesh Podcast, 13 Feb 2026, publisher transcript: "there's no force on earth, there's no hedge on earth that could stop me from going bankrupt if I buy that much compute". Same interview: "that can be ruinous" (c29), "then you go bankrupt" (c335), "if you're off by only a year, you destroy yourselves". It is a warning, in his own words, about his own company. "Warning" is our label and is not shown as a quotation | SOURCED |
| h04 headline "The computers could sink him" (unchanged; the tag is what changed) | Paraphrase of c28, no quote marks; "could" keeps the condition | SOURCED |
| h04 "Dwarkesh Podcast, February 2026"; source line 13 Feb 2026 | c28 | SOURCED |
| h02 tag "Follow the money" | Promises a trail, and the film gives one: the next line is "Following the money turns up two awkward facts"; chapters 1, 3, 4 and 5 trace it, and the payoff answers as "our reading". The film also says what it cannot show: how much each supplier has been paid so far | SOURCED (script's own words) |
| h02 door labels | Gone from the page and the still; no door name before chapter 1 | Confirmed |
| h05 "We're buying a lot. We're buying a hell of a lot." | c30 and the saved transcript, word for word; the sentence after it does not change the meaning. Both quote marks show on the still | SOURCED |
| h05 "But still buying"; Dario Amodei, 13 February 2026, Dwarkesh Podcast | c30; same interview as c28, as the voice says | SOURCED |

### Rest of the opening

| Item | Evidence | Mark |
|---|---|---|
| "$17bn of sales in three months"; "July to September 2026"; "Sales, not profit"; "Anthropic: $17bn in one quarter" | c48: 16,956 million | SOURCED |
| "More than three years together"; "$41m + $386m + $4.6bn" against "$17bn" | c43, c44, c45 add to 5,012 million; c48 | SOURCED |
| "A $900bn promise"; "About $900bn, committed spend, the prospectus calls it"; "Nearly all for computers" | c81: "approximately $900.9 billion, substantially all of which is related to compute and infrastructure" | SOURCED |
| "Two awkward facts"; "The computer bill and the share sales" | c256; c227, c265, c112 | SOURCED |
| "26% at most, on serving paying customers", January to September 2026, our sum | c255: 4,812 / 18,808 = 25.6%, worked out again | SOURCED |
| "Dario Amodei, chief executive"; PAINTED PORTRAIT | c219; shown on screen as a painting | SOURCED |
| "His own share sales": June 2025 to the company, April 2026 to shareholders, November 2026 in the listing | c227, c265, c112 | SOURCED |
| "A supposed trillion-dollar order"; "Supposed case: a trillion dollars a year of computers"; "A trillion" against "$800bn" | c28: "$1 trillion a year for five years", "even $800 billion" | SOURCED |
| "Compute: the computers that run AI"; "Shown: NASA's Discover supercomputer, 2010" | Script's gloss; NASA credit on screen | SOURCED |
| h04c, both quote cards, name, date, podcast | c28, one sentence in two halves, nothing missing; both quote marks show on both cards | SOURCED |
| h04c notes "Supposed case. Hedge: protection if a bet goes wrong"; "On that supposed case" | c28 note; script's small print | SOURCED |

### Rest of the script

| Item | Evidence | Mark |
|---|---|---|
| Quotes | Every spoken quote found in the saved sources; all 300 ledger quotes matched by script to their 55 saved files, ignoring case and punctuation: 0 missing | SOURCED |
| Own sums | All 49 worked out again: 0 off | SOURCED |
| Spoken claims | Every row with spoken words read beside its quote or sum; scope words kept ("up to", "at least", "typically", "mostly", "in their work for it") | SOURCED |
| Claims in words | "every quarter" (c289), "couldn't meet the demand" (c268), "the biggest cost" (c168, c71), "most of its computing" (c216) | SOURCED |
| Accusation words | "Convicted of fraud", 25 years: US Department of Justice (c198, c199). Lawsuits said as disputed and unproven (c157 to c159, c221) | SOURCED |
| Deals | Terms read in the ledger; I did not open the other parties' filings again this round. c92 asks for a re-check before upload | SOURCED |
| Body cards | Script notes read, no conflict with the rows found; not seen on screen | SOURCED |

## Tool runs

- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **fact_diff:** 0 gone, 0 new. The Sources lines for c155 and c157 changed with their sentences; both agree with their rows.
- **contract_check (script stage):** 0 FAIL, 41 WARN. SCREEN-CHANGED is the reason for this round; LEDGER-CHANGED passes.
- **facts_check:** no saved data pulls in this folder; the evidence is in research/sources.

Handoff:
1. Done: fact recheck of draft 11 with the changed opening words; 0 REAL, 2 notes.
2. Checks run: the four tool outputs read; my own quote match, sums and 25 stills.
3. Open doubts: the film (v4) still shows the old words; the body has not been seen on screen.
4. For the next stage: save this review, then refilm the opening from the current page.
5. Definition of done met: yes. Facts: PASS
6. Suggestion: see the last line.

Suggestion: have card_sources.py warn when a card that gives a reason ("why he...") lists no row whose `says` holds that reason; it would have caught the missing c335 on h05.

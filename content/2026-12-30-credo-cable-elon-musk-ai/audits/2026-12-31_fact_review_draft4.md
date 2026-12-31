Script sha: 47222669546d
Claims sha: d65b8c29f0b6
Revision: 751129fe
Claims blob: c595712b20d33467c68350886f89f4cbdaaa0d5e
Spoken sha: 4af0a0010c11
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

## Findings

1. **REAL (N7, contradicted by our own ledger). Script line 27, chapter 1, spoken and on the card.** "We found no source that says how much of xAI's computing runs on these cables"; card HOW MUCH OF XAI RUNS ON THEM, stamp NOT FOUND. Row c09 is such a source: Brennan, call of 1 June 2026, "I don't think we can point to one where we're fully deployed other than xAI." It gives no percentage and comes from the seller, but it speaks to exactly this question. The script never mentions it.
   Rewrite: "In June 2026 Brennan said xAI was the only customer he could call fully deployed. We found no figure for that, and no words from Musk about the cables at all." Card: A FIGURE FOR HOW MUCH OF XAI RUNS ON THEM: NOT FOUND, with c09 as a second line. Add c09 to Sources.

2. **REAL (N2, N7). Script line 46, chapter 4.** "Credo's filings change the letters each time, so the matching is ours." They do not change each time. Customer D is D in the 10-K for the year to 2 May 2026 (33%, 63%), in the 10-Q to 1 August 2026 (33%) and in the 10-Q to 31 October 2026 (12%, 42%); Customer E also keeps its letter in all three. Today's A is B in both the December 2025 10-Q and the June 2026 10-K, then C, then A. Row c28, the source given, does not say it. The note on c244 ("the letters differ in every filing") is wrong too.
   Rewrite: "Credo's filings don't always use the same letter for the same customer, so the matching is ours."

3. Safe-but-noted (N15, THIN). Line 23: "a network engineer from Oracle, Steve Manley". Both saved excerpts of the page say only "Steve"; the surname, employer and job are only in the ledger's own fields. Save the passage that introduces him.

4. Safe-but-noted (N15, THIN). Line 63: "an analyst asked him whether customers might move to light". The saved excerpt starts at the answer; the question is only in the note on c121. Save the question.

5. Safe-but-noted. Line 52: "By December 2026 he was putting it at about six." His words are "beyond the 7 m or 6-m reach for 1.6T", which can also be read as seven or six. "About six, as we read it" is safer, on the card too.

6. Safe-but-noted. Line 56: "Brennan has money riding on this". The award (c156) turns on total revenue and share price. Total revenue includes light, so it is not a stake in copper winning. "Part of his pay rides on Credo's sales" avoids that reading.

7. Safe-but-noted. Line 60, card "OUR SUM: 97%". The $1.3 billion is rounded in the filing, so the true share is about 94% to 101%. Write ABOUT 97%.

8. Safe-but-noted. Line 53, card WHO CREDO NAMES leaves out xAI and Meta, both named by Brennan (c06, c11: "at both xAI and Meta, we're connecting NVIDIA gear"). Head it SOME OF THE NAMES CREDO GIVES, or add them.

9. Safe-but-noted. Line 36, MEANS line "ONE BUYER CUT BACK AND SALES FELL BY ABOUT TWO FIFTHS" drops the second cause in the 8-K ("macroeconomic headwinds"). The voice says both.

10. Safe-but-noted. Line 55, card "NO FINDING AGAINST EITHER". The saved release says an agreement was reached and its terms are confidential; it does not say this. Cut it, or mark it as ours.

Findings: 10
REAL: 2

## Items

**Largest customer.** Every line was read for "Customer A is xAI" stated as fact; none does so.

| Line | Wording | Mark |
|---|---|---|
| 7 | "Its filing says only Customer A... Joining them is our reading" | SOURCED (c26, c04), inference labelled |
| 44 | "the one we read as xAI"; card READ BY US AS XAI | SOURCED, labelled |
| 67 | "which we read as xAI, though no filing names it" | SOURCED, labelled |
| 35, 47 | the 2023 customer is not named and not linked to D | SOURCED |

**Growth and concentration, each sum worked out again.**

| Figure | Result | Mark |
|---|---|---|
| $275M, above the $268.0M of a year before | 275.5; with rounding 272.8 to 278.2, so always above | SOURCED |
| Rise $272M: A +233, D -48, rest +87 | adds up; 85.5% | SOURCED |
| Without A +18%; without A and D +78% | 17.6%, 77.5%; shown together, neither called the real number | SOURCED |
| Latest six quarters: 78, 43, 159, 148, 134, 275 | -45%, 3.7 times, -7%, -9%, 2.05 times; 43 is the lowest | SOURCED; the 148 is worked out from the year |
| 85% spoken | followed by the low starting quarter, so it does not stand alone | SOURCED |
| 63%, matched to D | chain c243, c244, c185 holds | SOURCED |

**Dates, people and other figures.** Apart from the findings and the THIN rows below, these match their saved sources: SOURCED.

**Quotes.** All 14 spoken quotations match their saved source word for word, and none is moved to another subject. Words from transcripts are spoken as reported speech.

**Claims in words.**

| Claim | Mark |
|---|---|
| "how much of xAI's computing", line 27 | OVERCLAIM (finding 1) |
| "change the letters each time", line 46 | OVERCLAIM (finding 2) |
| "nothing from xAI that explains", "no words from Musk", lines 22 and 27 | THIN: statements about our own search, no row |
| "SpaceX's filing doesn't say", line 61 | THIN: the saved copy is an excerpt; the ledger note records the reading |
| "Hock Tan", line 54 | THIN: the saved excerpt does not name the speaker |

**Other party's filings.** xAI rows carry a check of SpaceX's 10-Q (22 October 2026); Marvell, Microsoft and Oracle rows carry one too. The listed exceptions are closed deals or a supplier.

## Tool runs

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff: first review, nothing to compare.
- contract_check: every sum passes; warnings are third-party transcripts and closed deals.
- facts_check: PASS, 75 SEC rows.
- `visuals/spec.py` is still the starter file, so on-screen text was judged from the script's notes only. Built cards need their own check.
- I tried to open two source pages on the web (Credo's website, the 1 December transcript); neither returned usable text. This review rests on the saved copies.

Handoff:
1. Done: full fact review of draft 4; only this file written.
2. Checks run: four attached outputs read; sums reworked.
3. Open doubts: findings 3 to 10.
4. For the next stage: fix findings 1 and 2, correct the note on c244, add c09 to Sources.
5. Definition of done met: yes; Fix first.

Suggestion: have contract_check list every ledger row with an empty `says` beside any "we found no source" or "not found" line, so a row that answers the question (here c09) is seen before review.

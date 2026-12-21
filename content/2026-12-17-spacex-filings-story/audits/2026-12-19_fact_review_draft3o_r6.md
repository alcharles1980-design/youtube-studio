Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: dad2f38
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: deab3d73e24f
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3o, round 19 (hook page payers box fixed)

Fact integrity: PASS

I read the frozen copy at revision dad2f38. I read `learning/agents/fact-checker.md` first, then `pipeline/qa/fact_review_prompt.md`, script.md (the spoken text, the bracket notes and Sources), visuals/hook_page.py (every label), visuals/spec.py, and the claims rows c03, c09, c18, c19, c20, c21, c36, c37, c38, c51, c71, c86, c123, c124 and c129. I opened the saved source for every row the hook page cites. I also compared hook_page.py at 60fa037 with dad2f38 (`git diff`), and checked the stills in `WORK/opening-test-contact.jpg` (0-28 s; written 01:34:31 ET, just before fix commit 73b1c7f at 01:34:46) against the code.

## Findings

No REAL findings. The round-18 REAL finding is fixed.

1. **safe-but-noted (the round-18 fix, checked): the payers path now reads PRIVATE MONEY -> NASA -> STARLINK CUSTOMERS -> SHARE BUYERS** (hook_page.py line 116; the comment on line 114 now cites c21 / c86 instead of c51). Each step has a source:
   - **c21:** the 424B4 says "approximately 10.3 million Starlink Subscribers, up approximately 105% from 5.0 million subscribers a year prior" (saved 424B4, lines 4579-4580, wrapped).
   - **c86:** the Q3 release says "reached 13.6 million Starlink consumer subscribers, up 1.6 million sequentially driven by growth in developed markets" (Q3 release, line 499).
   - **The order on the card holds:** NASA's first award was 18 Aug 2006 (c09). Starlink service began in 2020 (c18; 424B4 line 651: "Since activating service for customers in 2020"). The share buyers came in June 2026 (c37).
   - **The scope word is back (N19):** the box now matches the Payoff card STARLINK'S CUSTOMERS (script line 81) and the voice's "the millions paying for Starlink".
   - **The source strip covers both rows:** the strip on that shot reads "SEC filings; NASA; SpaceX Q3 2026 results; SpaceX 424B4", which names the 424B4 (c21) and the Q3 release (c86).
   - **The stills show the new label:** at 25-26 s the box reads STARLINK CUSTOMERS on two lines, inside the box.
2. **safe-but-noted (carried from round 18): SHARE BUYERS is narrower than the Payoff and can be confused with the first step.** In the fourth box (line 116), SHARE BUYERS is true of the June 2026 IPO (c37). But the PRIVATE MONEY step was also a sale of shares (c129, a Regulation D "private share sale"), and the Payoff card adds bond buyers. Nothing on the card is false. Possible wording: PUBLIC SHARE BUYERS or THE SHARE SALE.
3. **cosmetic (carried): the bracket notes for hook lines 8 and 9 do not describe the page.** Line 8 says "stamp FROM THEIR OWN RECORDS". Line 9 says "the rocket and the counter small in the corners". The page shows THE PAPER TRAIL / FOLLOW THE MONEY and then two figure cards. Every label the page shows has a source (see Items).
4. **safe-but-noted (carried): the body screens are not built.** visuals/spec.py is still the starter template (EXAMPLE: WHAT THIS VIDEO COVERS, FIRST CHAPTER, "Source: document, date"). I read the body cards as the script's bracket notes, against Sources. They are unchanged since round 16. When spec.py is filled in, its cards need this review again.
5. **safe-but-noted: there are no data pulls to re-run.** facts_check reports "no saved pulls in research/data". Every script row rests on a page kept in research/sources/. I checked the six spoken quotes word for word again in the saved files, after joining wrapped lines:
   - c08 (Shotwell): "I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it" (NASA SP-2014-617);
   - c90: "to be paid in increments upon successful milestone completion" (NASA SP-2014-617);
   - "what many deemed impossible" (424B4);
   - "to fund our growth strategy" (424B4);
   - "We expect to begin deploying our orbital AI compute satellites as early as 2028" (424B4);
   - "unable to reach agreement on price and other terms" (8-K of 7 Dec 2026).
   All six were found.
6. **safe-but-noted: two stills catch the counters mid-count.** At 4 s the counter shows $18.9 and at 8 s it shows $10.6. These are in-between frames of the climb (`v=19.6*Q(...)` and `v=14.6*Q(...)`). The value it settles on, and holds, is $19.6 / $14.6, so no wrong figure is held on screen.

Findings: 6

## Items

Hook page labels (hook_page.py, all shots) against claims.yaml:

| On screen | Row / source | Mark |
|---|---|---|
| THREE MONTHS TO / SEPTEMBER 2026; SPACEX · JULY TO SEPTEMBER 2026 | c71, c51 (Q3 2026 = Jul-Sep; fiscal year = calendar year) | SOURCED |
| $19.6 BILLION, SPENT, SPENT ON BUILDING | c71: "Total $19,593" (Q3 release, capex) | SOURCED |
| $14.6 BILLION, TAKEN IN, TAKEN IN FROM CUSTOMERS | c51: "Total $14,575" | SOURCED |
| SPENT MORE / THAN IT TOOK IN; bars to scale 19.6 : 14.6 | c71 > c51; one PX scale for both bars | SOURCED |
| MARCH 2006, KWAJALEIN ATOLL, ITS FIRST ROCKET, ABOUT 30 SECONDS, AFTER LIFT-OFF, FAILED | c03, FAA 2Q 2006, lines 119-121 | SOURCED |
| DOCUMENT: SEC FILINGS / NASA / FAA; THE PAPER TRAIL; FOLLOW THE MONEY | Hook Sources line (424B4, 10-Qs, 8-Ks, EDGAR; NASA SP-2014-617; FAA) | SOURCED |
| WHO HAS PAID FOR SPACEX? AT EACH STEP / SINCE ITS FIRST DAYS | the spoken question, line 9 | SOURCED |
| PRIVATE MONEY | c129 (Reg D, 19 Aug 2002), c123 | SOURCED |
| NASA | c09 (18 Aug 2006), c124 | SOURCED |
| STARLINK CUSTOMERS (third) | c21, c86; service from 2020 (c18 / 424B4 line 651) | SOURCED (round-18 fix) |
| SHARE BUYERS | c37, c38 | SOURCED, ambiguous (finding 2) |
| WHAT IS IT BUILDING WITH ALL THAT MONEY? + $19.6 / $14.6 cards | c71, c51 | SOURCED |
| Source strips (Q3 release 20 Oct 2026; FAA 2Q 2006; SEC filings; NASA; Q3 results; 424B4) | as named | SOURCED |

Spoken script, full scope. The text is the same as at the round-16 PASS (fact_diff 0 gone / 0 new; LEDGER-CHANGED PASS):

| Item | Mark |
|---|---|
| 87 spoken numbers, each in a ledger row; every `own` row worked out again (contract_check) | SOURCED |
| 6 quotes, matched word for word in the saved files (finding 5) | SOURCED |
| N20 "first" claims, each attributed and checked at every level in round 16 (see the list below) | SOURCED |
| N19 Anthropic line: "other companies, such as the AI firm Anthropic" | SOURCED |
| Amounts written in words (three businesses, two stages, two vehicles, nine months, three questions, four things): each counts the items listed after it | SOURCED |
| Months without a year ("in August", "end of November that year"): each is anchored by the line before | SOURCED |

The N20 "first" claims are:
- the FAA's first private liquid-fuelled orbital flight (c07);
- AI's first quarterly operating profit "in the figures SpaceX has published" (c57);
- Starship's first revenue mission, "according to SpaceX" (c87).

## Tool runs

- **ai_tells (round 19):**
  - The KNOWN-WRONG list and the SAME FACT TWICE list are both empty.
  - It flags two months without a year. Both are anchored (see Items).
  - Its other flags (one opener used twice, one self-answered question, triplets) are about style, not facts.
- **fact_diff (round 19):**
  - 0 fact mentions gone and 0 new, against the draft-3n review.
  - The changed Sources lines are draft 3o's Anthropic line, which was checked in round 16.
  - It gives two WARNs for quotes in old Sources notes that the narration does not say ("SpaceX counted 1.7", "In late June it also sold bonds"). These come from old finding notes; the script now says "reported 1.7" and "eleven days after", which match c94 and c45.
  - On-screen text holding words the script no longer says: none.
- **contract_check --stage script (round 19):** 0 FAIL and 3 WARN.
  - Every amount written in words counts the items listed after it.
  - The names WARN is for the voice stage.
  - SCREEN-CHANGED says review r5 read the old Screen sha 67374f36e34b. The new sha deab3d73e24f is the hook_page.py fix that this review covers.
  - LEDGER-CHANGED: PASS.
  - Every `own` row matches.
- **facts_check (round 19):** "no saved pulls in research/data" (finding 5).
- **git diff 60fa037..dad2f38:** only hook_page.py changed in the video's text files: 2 lines (the comment and the label).

Handoff: to the showrunner (`engine.py next` names the next agent). Facts: PASS.
REAL findings: 0. The round-18 REAL finding (CUSTOMERS -> STARLINK CUSTOMERS) is fixed and checked against c21, c86 and c18.
Not REAL: 1 cosmetic (the bracket notes for lines 8-9) and 5 safe-but-noted (the fix as checked, SHARE BUYERS wording, the spec.py placeholder, no data pulls, counters caught mid-count in the stills).
Script, claims.yaml and hook_page.py need no change for facts. SHARE BUYERS -> PUBLIC SHARE BUYERS is optional.
Next: `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`, then `python3 scripts/engine.py next`.
Suggestion: when only the Screen sha changes, have the launcher put the diff of hook_page.py / spec.py into the brief, with the contact-sheet time and the fix-commit time side by side. The reviewer could then confirm at once that the stills were made after the fix (here they were written 15 s before the commit, from the fixed code).

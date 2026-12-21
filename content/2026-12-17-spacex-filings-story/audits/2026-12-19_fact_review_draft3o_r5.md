Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 60fa037
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 67374f36e34b
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3o, round 18 (hook page redrawn)

Fact integrity: FAIL

Read from the frozen copy at revision 60fa037. Read: `pipeline/qa/fact_review_prompt.md`, `learning/agents/fact-checker.md`, script.md (spoken text, bracket notes, Sources), claims.yaml rows c03 c08 c09 c13 c21 c36 c37 c38 c51 c71 c86 c123 c124 c129 c130 plus every script row's quote against its saved file, visuals/hook_page.py, visuals/spec.py, and the stills `WORK/opening-test-contact.jpg` (0-28 s).

## Findings

1. **REAL (OVERCLAIM, N19 scope word dropped): the payers path card says CUSTOMERS, with no scope word, in third place after NASA.** hook_page.py line 116, shot `steps` (stills 25-26 s): `PRIVATE MONEY -> NASA -> CUSTOMERS -> SHARE BUYERS`, with AT EACH STEP / SINCE ITS FIRST DAYS above it. Shown in that order, the card says customers only started paying after NASA's money began (August 2006). The script's own Payoff gives this step a scope: the card there reads STARLINK'S CUSTOMERS (line 81) and the voice says "the millions paying for Starlink" (c21, c86). The hook card drops "Starlink's", and the saved sources contradict the wider claim. (a) FAA 2Q 2006 report, `research/sources/faa-2q2006-quarterly-report.txt` lines 119-121 and 1151: the first Falcon 1 flight, on 25 Mar 2006, was "carrying the U.S. Air Force Academy's cadet-built Falconsat 2 satellite". The FAA's launch table lists the customer as US Air Force (USAF) Academy and the price as $7M. That flight came before NASA's 18 Aug 2006 agreement (c09). (b) c08: Shotwell sought customers "to purchase launch services before SpaceX was able to demonstrate the capabilities of the Falcon vehicles", which is during the NASA years. (c) The code comment backs CUSTOMERS with c51, Q3 2026 revenue. That is all customers in a quarter that came after the June 2026 share sale, so it cannot place customers third, before SHARE BUYERS. Fix: make the third box **STARLINK CUSTOMERS** (or STARLINK'S CUSTOMERS, as the Payoff card has it). Put c21 / c86 in the comment for that box, not c51. The voice does not change.
2. **safe-but-noted: SHARE BUYERS is ambiguous and narrower than the Payoff.** Same card, fourth box. The PRIVATE MONEY step was also share buyers: c129 is about notices of a "private share sale". The Payoff card says SHAREHOLDERS AND BOND BUYERS, FROM JUNE 2026 (c37, c38, c45). Nothing on the card is false, because the IPO buyers did buy shares, but a viewer cannot tell the first step from the last. Possible wording: THE SHARE SALE, or PUBLIC SHARE BUYERS.
3. **cosmetic: the bracket notes for hook lines 8 and 9 no longer describe the page.** Line 8 says "stamp FROM THEIR OWN RECORDS" and line 9 says "the rocket and the counter small in the corners". The page shows THE PAPER TRAIL / FOLLOW THE MONEY and then the two figure cards ($19.6 BILLION SPENT ON BUILDING, $14.6 BILLION TAKEN IN). Every label the page shows is sourced (see Items). Only the notes are out of date.
4. **safe-but-noted: the body screens have not been built.** visuals/spec.py is still the starter template (EXAMPLE, FIRST CHAPTER, "Source: document, date"). The body card text exists only as the script's bracket notes. I read those against Sources, and they are unchanged since round 16. When spec.py is filled in, the Screen sha changes and the cards need this check again.
5. **safe-but-noted: no data pulls to re-run.** facts_check reports "no saved pulls in research/data". The 80 script rows rest on the pages kept in research/sources/. I searched each non-`own` row's quote in its saved file and found every one. c23, c26, c30 and c38 sit in tables with dot leaders: I read them by hand (424B4 lines 15637-15639 and 1616-1619, 6589-6591; Q3 release line 1300-1301, 85,675). The 11 `own` rows were recomputed by contract_check (all PASS).

Findings: 5

## Items

Hook page labels (the change in this round) against claims.yaml:

| On screen (hook_page.py) | Row / source | Mark |
|---|---|---|
| THREE MONTHS TO / SEPTEMBER 2026; SPACEX · JULY TO SEPTEMBER 2026 | c71, c51 (Q3 release; fiscal year = calendar year, so Q3 = Jul-Sep) | SOURCED |
| $19.6 BILLION, SPENT, SPENT ON BUILDING | c71: capex 1,606 + 1,543 + 16,444 = 19,593 (release lines 154-175) | SOURCED |
| $14.6 BILLION, TAKEN IN, TAKEN IN FROM CUSTOMERS | c51: "Revenues of $14.6 billion" (release line 27) | SOURCED |
| SPENT MORE / THAN IT TOOK IN | c71 > c51 (true for capex alone, so also true for all spending) | SOURCED |
| Bars to scale 19.6 : 14.6 | PX x value, same scale for both | SOURCED |
| MARCH 2006, KWAJALEIN ATOLL, ITS FIRST ROCKET, ABOUT 30 SECONDS AFTER LIFT-OFF, FAILED | c03, FAA 2Q 2006 lines 119-121, word for word | SOURCED |
| DOCUMENT: SEC FILINGS / NASA / FAA; THE PAPER TRAIL; FOLLOW THE MONEY | Sources hook line (424B4, 10-Qs, 8-Ks, EDGAR index; NASA SP-2014-617; FAA) | SOURCED |
| WHO HAS PAID FOR SPACEX? AT EACH STEP SINCE ITS FIRST DAYS | the spoken question, line 9 | SOURCED |
| PRIVATE MONEY | c129 (Reg D, 19 Aug 2002), c123 | SOURCED |
| NASA | c09 (18 Aug 2006), c124 | SOURCED |
| CUSTOMERS (third, after NASA) | c51 is Q3 2026; FAA 2006 table and c08 show launch customers before or during the NASA years | OVERCLAIM (finding 1) |
| SHARE BUYERS | c37, c38 | SOURCED, ambiguous (finding 2) |
| WHAT IS IT BUILDING WITH ALL THAT MONEY? + $19.6 / $14.6 cards | c71, c51 | SOURCED |
| Source lines: "SpaceX Q3 2026 results release, 20 Oct 2026"; "FAA, 2Q 2006 launch report"; "SEC filings; NASA; SpaceX Q3 2026 results; SpaceX 424B4" | as named | SOURCED |

Spoken script, full scope. This is the same text as round 16 (fact_diff: 0 gone, 0 new; LEDGER-CHANGED PASS):

| Item | Mark |
|---|---|
| 87 spoken numbers, each in a row (contract_check) | SOURCED |
| 6 quotes. I matched c08, c10, c16, c39, c49 and c90 in the saved files (NASA SP lines 5381 and 5432; 424B4 lines 691, 790, 1386; 8-K of 7 Dec line 50) | SOURCED |
| N20 "first" claims: FAA's first private liquid-fuelled orbital flight (c07, attributed); AI's first quarterly operating profit (c57, every published level checked in round 16); Starship's first revenue mission (c87, "according to SpaceX") | SOURCED |
| N19: Anthropic line, "other companies, such as the AI firm Anthropic" (c140, c141) | SOURCED |
| Word-counts flagged by contract_check: three businesses, two stages, two vehicles, nine months, three questions, four things. Each one counts items the script then lists | SOURCED |
| "in August" (ch. 5) and "end of November that year" (Payoff): anchored by the third quarter of 2026 and by 2027 in the line before | SOURCED |

## Tool runs

- **ai_tells (round 18):** KNOWN-WRONG list is empty. SAME FACT TWICE is empty. Month-without-year flags two lines; both are anchored (see Items). The style flags (same opener twice, F15 self-answered question once) are not facts.
- **fact_diff (round 18):** 0 fact mentions gone and 0 new against the draft-3n review. The changed Sources lines are draft 3o's Anthropic line, which I checked. The two "Sources quotes not in the script" WARNs come from old notes about findings ("SpaceX counted 1.7", "In late June it also sold bonds"). The script now says "reported 1.7" and "eleven days after", which match c94 and c45. On-screen text holding words the script no longer says: none.
- **contract_check --stage script (round 18):** 0 FAIL, 3 WARN. The amounts written in words are counts (see Items). The names WARN is for voice. SCREEN-CHANGED says hook_page.py changed after review r3, and that is the reason for this review. All `own` rows were worked out again and match.
- **facts_check (round 18):** "no saved pulls in research/data" (finding 5).
- **Stills:** I checked WORK/opening-test-contact.jpg frame by frame against hook_page.py. The labels and figures match the code. The bars look to scale.

Handoff: to the scriptwriter / art side, owner of visuals/hook_page.py. Facts: Fix first.
REAL findings: 1 (CUSTOMERS -> STARLINK CUSTOMERS on the payers path; comment rows c21 / c86 instead of c51).
Not REAL: 1 cosmetic (bracket notes for lines 8-9), 3 safe-but-noted (SHARE BUYERS wording, spec.py placeholder, no data pulls).
Script and claims.yaml need no change. After the one-label fix, a short confirmation round on the new Screen sha is enough.
Next: fix hook_page.py line 116, re-shoot the stills, then `python3 scripts/review.py launch fact content/2026-12-17-spacex-filings-story --draft 3o`.
Suggestion: have contract_check compare every hook_page.py label that has a matching Payoff card (same step, same order) with that card's words, and flag a scope word the hook dropped (here STARLINK'S). Also have it check that the row each label's comment cites is dated in the order the card shows.

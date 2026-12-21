Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 325bbaf
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 67374f36e34b
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3o, round 17 (fact-checker, fresh context, 19 Dec 2026)

Fact integrity: PASS

I read learning/agents/fact-checker.md first, then pipeline/qa/fact_review_prompt.md. I read the video's text from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-19_fact_3o).

What changed since round 16 (git diff cc8e300..325bbaf):
- script.md, claims.yaml and spec.py are unchanged. spec.py is byte-identical to the round-15/16 frozen copy.
- The four tool outputs are identical to round 16's, apart from the SCREEN-CHANGED line.
- hook_page.py changed in three ways:
  - the `steps` shot is now a payers path with no years: PRIVATE MONEY -> NASA -> CUSTOMERS -> SHARE BUYERS;
  - its source line is now "Sources: SEC filings; NASA; SpaceX Q3 2026 results; SpaceX 424B4";
  - shot starts were re-timed, and the failure shot uses a new background, `sea_debris_dark_v2` (background_prompts.py).

I checked the contact sheet WORK/opening-test-contact.jpg (0-28 s), and what is on screen matches the code. Every payer stone has a claims row. I opened each row's saved source and found its quote word for word (whitespace normalised).

## Findings
None of the findings is REAL.

1. safe-but-noted. In the payers path (hook, `steps` shot, 24-27 s), the order PRIVATE MONEY -> NASA -> CUSTOMERS -> SHARE BUYERS reads as the main new payer at each stage, not the date each first paid.
   - Customers were sought, and NASA was itself a customer, before the June 2026 share sale. The sources: c08, Shotwell's "convincing potential customers to purchase launch services before SpaceX was able to demonstrate..."; c13, the CRS contract of 23 Dec 2008.
   - Private share sales also ran through 2008 (c129 note).
   - The order matches the Payoff's spoken line, which rests on c123, c10, c21 and c38 and passed. The opening says no years now, so no date claim is made. No fact change is needed.
2. safe-but-noted. The hook_page.py comment backs CUSTOMERS with c51 (Q3 2026 revenue, $14,575m; ex99-1 l.85). That quarter comes after the share sale, while the stone stands before SHARE BUYERS. The rows that support that place are c13 (CRS, 2008) and c30/c29 (Starlink sales of $3.869bn in 2023 and $11.387bn in 2025, 424B4). The label is true. Point the comment at those rows so a screen-only round can tick it.
3. safe-but-noted. SHARE BUYERS = c36/c37 (8-K l.79: "On June 15, 2026, the Company completed its IPO of 638,888,888 shares"). PRIVATE MONEY was also share sales (c129, Regulation D notices), so a viewer could read SHARE BUYERS as the first people to buy shares. The Payoff says "the shareholders who bought into the share sale". The path also leaves out the bond buyers (c45), whom the Payoff names. Both are omissions, not wrong claims. "IPO SHARE BUYERS" would be exact if there is room.
4. safe-but-noted (carried from round 16, finding 3). The source line names "NASA" without the document. The rows behind it are c09 and c10, both from NASA SP-2014-617. "NASA SP-2014-617" would match the other cards. The newly added "SpaceX Q3 2026 results" correctly covers c51.
5. cosmetic. The new failure background shows one whole rocket stage floating half-sunk at sea. The FAA 2Q 2006 report (l.120) says only that the rocket "failed approximately 30 seconds into its initial launch attempt from Kwajalein Atoll in the Pacific". It does not describe what the debris looked like. The picture carries no label and makes no claim, so it is read as illustration.
6. cosmetic (carried from round 16, finding 4). Two script bracket notes no longer match the screen:
   - Hook line 3 still says "stamp FROM THEIR OWN RECORDS".
   - Hook line 4 does not mention the payers path.
   Bring both in line at the next script edit.
7. cosmetic (carried from round 16, finding 6). The fact_diff "SOURCES QUOTES NOT IN THE SCRIPT" check gives two WARNs, for ch. 6 "SpaceX counted 1.7" and ch. 5 "In late June it also sold bonds". These Sources notes have drifted from the spoken wording, but the facts are unchanged (c94; c37 + c45, 15 Jun + 11 days = 26 Jun).

Two round-16 findings are now settled:
- Finding 1: the "2008 FIRST ORBIT" stone is gone, and every stone is now a payer.
- Finding 5: the comment dated "20 Dec 2026" is gone.

Findings: 7

## Items
Hook page, the new and changed labels:

| On screen | Row / saved source | Check | Mark |
|---|---|---|---|
| PRIVATE MONEY | c129, EDGAR list l.11 "2002-08-19 \| REGDEX \| ... paper"; c123, SP-2014-617 "In addition to his own resources, Musk was able to turn to his network of colleagues in Silicon Valley..." | Found word for word; no amount shown, as c123's note asks | SOURCED |
| NASA | c09, SP-2014-617 "On August 18, 2006, SpaceX and RpK signed the first funded Space Act Agreements"; c10 "worth $278 million, to be paid in increments upon successful milestone completion"; c124 "$396 million ... SpaceX financed approximately $454 million" | Found | SOURCED |
| CUSTOMERS | c51, ex99-1 l.85 "$14,575"; c13 CRS 2008; c29/c30 Starlink sales | See findings 1 and 2 | SOURCED |
| SHARE BUYERS | c37, 8-K 15 Jun 2026 l.79; c36, 424B4 price table; c38, ex99-1 l.1300 "85,675" | See finding 3 | SOURCED |
| AT EACH STEP / SINCE ITS FIRST DAYS | The spoken question | No claim | n/a |
| Sources: SEC filings; NASA; SpaceX Q3 2026 results; SpaceX 424B4 | c129, c37 (SEC); c09/c10 (NASA); c51 (Q3); c36 (424B4) | Each stone is covered; NASA document not named | THIN (safe-but-noted, finding 4) |
| FAILED / ABOUT 30 SECONDS / AFTER LIFT-OFF on the new background | c03, FAA 2Q 2006 l.120 | Text unchanged; the picture is illustration | SOURCED |
| All other hook labels: $19.6 / $14.6 BILLION, THREE MONTHS TO SEPTEMBER 2026, MARCH 2006, KWAJALEIN ATOLL, ITS FIRST ROCKET, documents, THE PAPER TRAIL, FOLLOW THE MONEY, the question card | c71, c51, c03 (as round 16) | Code text unchanged; times only | SOURCED |

Spoken text, Sources section and spec.py, full scope (all byte-unchanged since round 16, which passed full scope):
- The six spoken quotes are each found word for word in their saved source file: c08 (Shotwell), c16, c90, the 8-K of 7 Dec 2026, c10 and c39.
- contract_check also gives QUOTES PASS 6/6 and 87 of 87 spoken numbers in the ledger.
- Every `own` row from c62 to c125 was worked out again and PASSes. By hand, c66: 5,211 − 1,211 − 3,295 = 705; c122: 19.593 − 9.631 = 9.962.
- SpaceX's fiscal year is the calendar year, so "the three months to September 2026" and "the third quarter of 2026" are right.
- N20: the chapter 7 "first time" claim (c57) was checked at every published level in earlier rounds, and the ledger has not changed since (LEDGER-CHANGED PASS).
- N19: the ai_tells known-wrong list is empty.
- No accusation words are used.

## Tool runs
- ai_tells (round 17): KNOWN-WRONG is empty and SAME FACT TWICE (F29) is empty. There are two N10 hits ("Anthropic" sentence; "by the end of November that year"), and each has its year in context. The style counts are not fact matters.
- fact_diff: 0 gone, 0 new. The Sources lines that changed are the intended draft 3o ch. 5 Anthropic wording. There are 2 SOURCES-QUOTES WARNs (finding 7). The on-screen check found no stale card.
- contract_check (stage script): 0 FAIL, 3 WARN. The WARNs are:
  - amounts in words, which are counts of things named in the same sentence;
  - voice names, not a fact matter;
  - SCREEN-CHANGED, which this review answers.
- facts_check: "no saved pulls" in research/data. This is expected, because the rows rest on research/sources/*.txt, which I opened for every hook row.

Handoff note (fact-checker -> showrunner):
Facts: PASS, 0 REAL, 3 safe-but-noted on the new payers path and 1 carried THIN source line, 3 cosmetic.
Optional before the render: point the CUSTOMERS comment at c13/c29/c30, name "NASA SP-2014-617" on the path's source line, and consider "IPO SHARE BUYERS".
Script bracket notes for Hook lines 3-4 to be brought in line at the next script edit.
Next: `python3 scripts/engine.py next` (the opening stage 4b continues).
Suggestion: have contract_check read the claims ids in hook_page.py/spec.py label comments and flag a row whose as_of falls after the next label's row on an ordered path (here CUSTOMERS = c51, Q3 2026, placed before the June 2026 share sale), so the order of an undated path is checked mechanically.

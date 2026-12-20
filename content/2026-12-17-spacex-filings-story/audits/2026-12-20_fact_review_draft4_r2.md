Script sha: f5277baf9362
Claims sha: 86c246408bd4
Revision: 7b5aaf2
Claims blob: 26cc16b146eac433d2d19f6a72f5b25e09ff5d20
Spoken sha: ffa225f5754f
Screen sha: 6e269af37661
Scope: full

# Fact review, draft 4 (file label 3za), round 31 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/...). The spoken text and Sources are byte for byte the draft that round 30 passed (Script sha f5277baf9362). So this round reads the screens: every card, tag, stamp and panel in visuals/spec.py, visuals/panels.py, visuals/charts.py and visuals/hook_page.py. The commit diff (84b9b90 -> 4b6d5ff) has three parts. hook_page.py: only timings changed, with no new words or figures. panels.py: a new panel `grew`. spec.py: `grew` in P46, CV('attempts', 1) in P15, a second CV('nine', 1) in P45, and an earlier `aifirst`. I matched each figure on the changed screens against its row and its saved file in research/sources/. Then I checked every panel's own source line (`sub`) against the files. Round 29 ruled that a card pointing at the wrong document is REAL ("anthropic", round 29 finding 2), and I applied the same standard here.

## Findings

1. **REAL, wrong source on screen (new this round; P46, sentence 3 "This backlog grew from 28.4 billion dollars at the end of 2025 to 63 billion nine months later"; panel `grew`, panels.py 348-349, drawn at spec.py 317).** The card shows "BACKLOG GREW / $28.4B TO $63B" with the source line "SpaceX Q3 2026 10-Q". The Q3 10-Q holds only the 30 Sep figure: "Backlog totaled $62,959 million as of September 30, 2026" (saved line 584). It mentions backlog in that one paragraph and gives no 31 Dec 2025 figure. The $28.4B comes only from the 424B4: "Backlog totaled $28,377 million as of December 31, 2025" (c84; saved line 15621). Fix: sub = "SpaceX 424B4 (31 Dec 2025); 10-Q Q3 2026 (30 Sep 2026)".
2. **REAL, wrong source on screen (carried, missed in rounds 29-30; P42, sentence 2 "Its operations brought in 9.6 billion dollars of cash, after paying its running costs"; panel `cashin`, panels.py 437-438, drawn at spec.py 289).** The card shows "$9.6 BILLION" with the source line "SpaceX 10-Q Q3 2026", and it does not say "our arithmetic". That figure is in no filing. It is our sum c76 = c74 - c75: nine months 13,097 (Q3 release line 1215; Q3 10-Q) minus six months 3,466 (Q2 10-Q) = 9,631. The Q3 10-Q and the release give only the nine-month column. Fix: sub = "SpaceX 10-Qs for Q2 and Q3 2026; our arithmetic".
3. **REAL, wrong source on screen (carried; P37, sentence 2 "a stop-gap loan, a bridge loan, taken out earlier that year"; panel `bridge`, panels.py 309-310, drawn at spec.py 253).** The card shows "A BRIDGE LOAN ($20B)" with the source line "SpaceX 8-Ks and Q2 2026 release". The 22 and 23 Jun 8-Ks say only "bridge loan facility", with no amount. The Q2 release does not use the word "bridge" (0 hits). The $20,000 million is only in the Q2 10-Q (saved line 792). The scene's bottom source line names the 10-Q Q2, but the card points at the wrong documents. Fix: sub = "SpaceX 8-Ks of 23 and 26 June 2026; 10-Q Q2 2026".
4. safe-but-noted (P46 timing, not a fact error). CV('backlog', 2) shows "ABOUT 67% EXPECTED AS REVENUE WITHIN A YEAR" at 0.7 of sentence 3, before the voice says "two thirds" in sentence 4. The `quarters` MEANS line ("MUCH OF NEXT YEAR'S SALES ALREADY SIGNED") then lands one sentence before the voice says it. Both are true (c83, c162), but the picture runs ahead of the voice.
5. cosmetic (hook_page.py lines 16-23). The NUMBER_HOLDS descriptions and the "word times" comment still give the old seconds ("3.7-5.1 s", "8.2-9.1 s", "11.4 s", "19.6 3.68-5.14"), while the code now uses the refit times (3.88, 10.84, 17.40 ...). Nothing on screen changed: the words and figures ($19.6 / $14.6 BILLION, MARCH 2006, KWAJALEIN ATOLL, ABOUT 30 SECONDS, the sources) are as round 30 passed them.
6. safe-but-noted (carried from round 30, findings 1-9; the text is unchanged). c170's quote is THIN for "main sources of cash". The Shotwell gloss "WHILE ROCKETS FAILED". "had become real" against "will construct". "as if ... always been one company". "plans to close" for EchoStar's assumed date. "paid" for revenue. The THIN list (c16, c97, c43, c45, c15, c65). "date not yet announced": re-check it on the upload day.
7. safe-but-noted (ai_tells, MONTH WITHOUT A YEAR, script lines 19, 56, 57). Each sentence has its year in the sentence before it or in the chapter title. This is unchanged from round 30, and the showrunner rules on it.

Findings: 7
REAL: 3

## Items

| Item (screen) | Mark |
|---|---|
| `grew`: $28.4B (c84, 424B4) TO $63B (c83, Q3 10-Q), "end of 2025 to nine months later" | figures SOURCED; card source line wrong (finding 1) |
| backlog chart 0-4: $28.4B / $63.0B, 2.2x OUR SUM (62.959 / 28.377 = 2.22), 67%, 3 NASA crew, 18 national security, Moon payload order | SOURCED |
| `quarters`: about 4 quarters at $14.6B (4.32, c157); 67% | SOURCED (finding 4 timing) |
| P15 CV('attempts', 1): Mar 2006, Mar 2007, Aug 2008 crossed, 28 Sep 2008 ORBIT (c03-c06) | SOURCED |
| P45 CV('nine', 1): $13.7B / $27.1B (c98, c99) | SOURCED |
| P50 `aifirst`: +$431M, first in published figures (c57; N20 checked at every level in round 30) | SOURCED |
| Hook: $19.6B, $14.6B, Jul-Sep 2026, March 2006, Kwajalein, about 30 s, FAILED, SEC / NASA / FAA, payers path | SOURCED (unchanged words) |
| `cashin` $9.6B | SOURCED as our sum; card source line wrong (finding 2) |
| `bridge` $20B, $25B, repaid in full, general purposes | SOURCED; card source line wrong (finding 3) |
| `pile` / `bothcash` / `bondsheld`: $100B, $93.5B, $6.5B; $51.3B (Note 7: 26,058 + 21,635 + 3,601), $38.5B government | SOURCED |
| All other panels and stamps (as round 30's table; no word changed) | SOURCED / THIN as round 30 |
| Dates against fiscal year ends: calendar year; Q3 = July to September | correct |

## Tool runs

- ai_tells (2026-12-20_ai_tells_fact_draft4_round31.txt): KNOWN-WRONG and SAME FACT TWICE are empty. TIME RUNS BACKWARDS is empty. MONTH WITHOUT A YEAR has 3 lines (finding 7). The rest is style. The paragraphs read as one storyteller (F12).
- fact_diff (2026-12-20_fact_diff_fact_draft4_round31.txt): it compares against the pictures-review copy (3z), so it lists 93.5bn and 6.5bn as new and three Sources lines as changed. These are the same draft-4 changes that round 30 re-read in the Q2 10-Q (lines 175, 701, 1701), and they hold. "On-screen text holding words the script no longer says": none. It cannot see a wrong source line on a card (findings 1-3).
- contract_check (2026-12-20_contract_check_fact_draft4_round31.txt): 0 FAIL, 3 WARN. Every own sum is worked out again and passes. 98 of 98 spoken numbers are in the ledger. 3 quotations match word for word. The amounts in words are turns of phrase. NAMES is a voice item. SCREEN-CHANGED is answered by this review. LEDGER-CHANGED passes.
- facts_check (2026-12-20_facts_check_fact_draft4_round31.txt): "no saved pulls". This video uses no data pulls, and every row checked here was found in research/sources/.
- My card asks me to run contract_check and facts.py myself. The brief says not to run them and to read the launcher's outputs instead, so I followed the brief.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4 (3za), round 31, screens only (the spoken text is unchanged). Verdict: Fact integrity: FAIL.
2. REAL: 3. All three are card source lines that name a document not holding the figure: `grew` ($28.4B is from the 424B4), `cashin` ($9.6B is our sum of two 10-Qs), `bridge` ($20B is from the Q2 10-Q).
3. The fixes are three `sub=` strings in panels.py (wording in findings 1-3). Re-render those three panels. No script or ledger change.
4. Next: art-director edits panels.py, then a short confirmation fact round on the new Screen sha.
5. Optional: start the 67% box at the start of sentence 4 (finding 4) and refresh the hook_page.py comments (finding 5).
Suggestion: have contract_check read each panel's `sub` source line and check that every figure on that panel appears in a saved file of a document the line names (or that the line says "our arithmetic" when the figure is a `kind: own` row). This would have caught findings 1-3.

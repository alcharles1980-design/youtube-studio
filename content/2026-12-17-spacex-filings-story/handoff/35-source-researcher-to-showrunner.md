# Handoff: source-researcher to showrunner (19 Dec 2026, ledger caught up with script draft 3r)

1. **Done:** I edited only `claims.yaml`, by hand, so its formatting is unchanged. Rows:
   - **c152 (new):** In Q3 2026, the 10-Q's "Customer B" was 34.5% of SpaceX's revenue. Its revenue relates to the SI segment. The quote is re-read from `research/sources/spacex-2026-10-22-10q-q3.txt` (lines 593-596). The note gives line 503 ("the Super Intelligence ("SI") segment (formerly known as the AI segment)"), which backs "of the AI business". I added `stale_after: '2027-01-15'`, as on every other Q3 2026 row.
   - **Says applied:** c150, c50, c147, c87, c10 and c39 now match drafts/says_proposed_draft3r.yaml. c50, c147 and c150 move from [outline] to [script].
   - **c23:** says [] and used_in [outline], set by hand. Its note says why.
   - **c50:** the quote now covers the whole 8-K sentence (line 50: "the Lessor will acquire and lease to the Company certain graphics processing unit pods ... up to approximately $51.3 billion."). The note backs "AI computing equipment" with 10-Q lines 1483-1484 and 159 (the SI segment's compute is counted in GPUs).
   - **c147:** the note dates "Since then": the commitment came on 26 Oct and the lease on 1 Dec 2026, both after 30 Sep.
   - **c150:** the note says Starfall stays out. It also says that "in the third quarter" is our reading of the Q3 release's highlights (lines 354-361).
   - **Fact review round 21, finding 11:**
     - c126's fact now says "Some of the early COTS milestones were financial"; "first" is gone. The note gives the book's lines 5402, 5574-5576 and 7953-7954.
     - c129's fact drops "before any NASA award". It now says five months after incorporation (c01) and four years before the first funded agreements of NASA's COTS competition (c09).
     - c129's note drops "not how much or from whom": we can only say the paper is not online. It also drops "NASA's first award". "Before any NASA money" now rests on NASA SP-2014-617, lines 4979-4983: Musk founded SpaceX in 2002 "using his know-how and capital from a previous venture, PayPal".
2. **Checks run:**
   - `research/tools/check_quotes.py`: 126 quotes, 0 missing (`audits/2026-12-19_source-researcher_check_quotes_draft3r.txt`).
   - `contract_check.py --stage script`: 0 FAIL, 4 WARN (`audits/2026-12-19_source-researcher_contract_check_draft3r.txt`). QUOTES 4; CLAIMS 85 of 85; all 26 own sums worked out again.
     - The WARNs: 12 counts in words; 22 names, including Apollo and Moon.
     - REVIEWED-VERSION: the last fact review is of 3q.
     - LEDGER-CHANGED lists c10, c23, c39, c50, c87, c147, c150 and c152.
   - `facts.py check`: no saved pulls (exit 0). The YAML loads, with 152 unique ids.
   - Script sha e0af80febce7 (= drafts/script_draft3r.md); claims.yaml sha256 2fb4ab423833.
3. **Open doubts:**
   - LEDGER-CHANGED watches only says and quote, so it does not list c126 or c129: only their fact and note changed. The next fact-checker must be told to re-read them.
   - Round 21's finding 10 is still open. Line 17 says "private share sale", but the 2002 paper's kind of security is not online. c129's note now says so.
   - c150's "in the third quarter" is read from a Q3 highlight bullet that carries no date of its own.
   - Chapter 5 names Anthropic as a cloud customer. Chapter 7's "one customer of the AI business" must never be linked to it: the filing names no one (c152 note, N13).
   - The Sources section of script.md is mine, but I did not edit it (parallel mode). Three phrases there are out of date:
     - chapter 7, "c152, proposed";
     - Close, "counting the proposed c152";
     - chapter 5, "which is not yet in a row: c47's note to be widened by the source-researcher". c47's note already quotes 424B4 lines 8110-8113.
4. **For the next stage:**
   - Commit `claims.yaml` and the two audit files.
   - The fact review of 3r re-opens c10, c23, c39, c50, c87, c147, c150 and c152, plus c126 and c129.
   - Boxes to keep ticked, with new evidence:
     - status.md line 35 (claims ledger): 152 rows, 126 primary, 26 own.
     - status.md line 49 (contract_check --stage script, 0 FAIL with scope: all): 19 Dec 2026, draft 3r, 0 FAIL, 4 WARN, the audit file above.
   - Mistakes in the proposals, now fixed:
     - c152 had no `stale_after`.
     - c152's "under 10%" was stronger than the footnote's "did not represent more than 10%".
     - c152 gave no source for SI = AI.
     - c50's old quote held only the price, not "lease it to SpaceX" or the equipment.
5. **Definition of done met:** yes. Every number, date and quote in draft 3r has a row (85 of 85 numbers, 4 of 4 quotes). Rows on primary sources: 126 of 152 (82.9%); every row that is not our own sum is primary (126 of 126), c152 included.
6. **Suggestion:** NEW. `contract_check.py` LEDGER-CHANGED should also list, on a line of its own, rows whose `fact` or `note` changed. Evidence: the finding 11 fixes to c126 and c129 change only those fields, so this round's check would not tell the next fact-checker to re-read them.

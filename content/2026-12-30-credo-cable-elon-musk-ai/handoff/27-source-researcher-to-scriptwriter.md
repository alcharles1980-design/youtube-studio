# Handoff: source-researcher to scriptwriter (31 Dec 2026, card audit of script draft 12)
1. **Done:** all 109 cards in the 48 script lines that show text were checked against their sources: `audits/2026-12-31_card_audit_draft12.md`. 16 cards fail, on 14 lines: 19, 21, 22, 23, 24, 29, 35, 38, 41, 43, 45, 48, 55, 67. Rows c40, c42, c43, c153 and c249 now name the right document; no figure changed. `script.md` untouched.
2. **Checks run:** `evidence_check` 0 FAIL, `xbrl_match` 0 FAIL, `quote_ground` 0 FAIL and 1 WARN (c136, a midpoint, as before). `precheck.py --stage script`: PASS, 0 FAIL of 6. It does not see these faults: no check compares a source line with its rows.
3. **Open doubts:** SEC.gov refused our request, so the prospectuses, the proxy statement, three 8-Ks, Marvell's filed transcript and SpaceX's 10-Q were checked against our saved copies only. Line 23, "XAI TOLD HIM": he says "the folks that I was meeting with" in Memphis; the context is xAI, so the card passes.
4. **For the next stage:** make the changes below in the picture notes only. No spoken word changes. Then the fresh fact review.
5. **Definition of done met:** ledger and audit yes; the cards after your edit.
6. **Suggestion:** NEW: make `contract_check` compare each card's source line with the document and date of every row id in its note (the fact review of round 4 asked for the same; 16 of 109 cards failed by hand).

## Must change: exact text
Only the named card and the source line change. Everything else in the note stays.

**Line 19** (the card drops "about" and the 20)
- Card: `MEANS: ABOUT 20 TO 30 OF EVERY 100 HOURS LOST`
- Clock face: 20 hours shaded dark, the next 10 shaded light.
- Source line: no change.

**Line 21** (the Credo page never names xAI; the Barclays talk does)
- Cards: no change.
- `Source: Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; BofA conference transcript, 4 Jun 2026.`

**Line 22** (the 10-K says "up to seven meters")
- Card: `UP TO 7 METRES BOTH TIMES (c220, c01)`
- Source line: no change.

**Line 23** (his "I don't think" is gone)
- Card: `BRENNAN, 1 JUNE 2026: THE ONLY ONE HE THINKS IS FULLY DEPLOYED (c09)`
- Source line: no change.

**Line 24** (fact review 1)
- Card: `BRENNAN, CALL OF 1 JUNE 2026: "FULLY DEPLOYED", NO FIGURE (c09)`
- `Source: Credo release, 10 Oct 2024; transcript of the 1 Jun 2026 call.`

**Line 29** (fact review 3; the 2024 end of the line also had no document)
- Cards: no change.
- `Source: Credo Forms 10-K, 23 Jun 2023, and 10-Q, 2 Dec 2026; prospectus, 27 Jan 2022; Barclays conference transcripts, 11 Dec 2024 and 10 Dec 2025; our sums.`

**Line 35** (two cards; fact review 4 and 6)
- Dashed line: `EXPECTED: AT LEAST $200M, BRENNAN, 30 NOVEMBER 2022 (c208)`
- Card: `MEANS: ONE BUYER'S CUT, AND A WEAKER ECONOMY, REACHED THE WHOLE YEAR (c101, c227)`
- `Source: Credo Forms 8-K, 14 Feb and 31 May 2023; Credo release, 30 Nov 2022.` The 8-K of 31 May holds the $54.3M, so the 10-Q can go.

**Line 38** (fact review 2)
- Cards: no change.
- `Source: Credo Form 8-K, 31 May 2023; Form 10-K, 15 Jun 2026.`

**Line 41** (the chart's source had no document type and no date)
- Cards: no change.
- `Source: Credo release, 2 Dec 2024; Credo Forms 10-K, filed 2022 to 2026 (SEC data read 30 Dec 2026); our sum.`

**Line 43** (a quotation with no speaker, cut before what it is 50% of)
- Card: `CALL, 1 DECEMBER 2026, BILL BRENNAN: ONE CUSTOMER, "APPROXIMATELY 50% OF TOTAL REVENUE" (c05)`
- Source line: no change.

**Line 45** (four filings, no dates)
- Cards: no change.
- `Source: Credo Forms 10-Q, 2 Dec 2025, 3 Mar, 2 Sep and 2 Dec 2026; Form 10-K, 15 Jun 2026; our sums.`

**Line 48** (a quotation with no author or date on it; the two shares had no heading)
- Under the quotation: `CREDO'S ANNUAL REPORT, 15 JUNE 2026`
- Over 52% and 51%: `LARGEST CUSTOMER'S SHARE OF SALES, THREE MONTHS`
- Source line: no change.

**Line 55** (3.7 times needs the year's sales, which are in the 10-K)
- Cards: no change.
- `Source: Credo proxy statement, 25 Aug 2026; Form 10-K, 15 Jun 2026; Barclays conference transcript, 9 Dec 2026; our sum.`

**Line 67** (41% is our sum and nothing said so)
- Card: `DOWN 41% IN ONE QUARTER, OUR SUM (c107)`
- `Source: Credo Forms 8-K, 14 Feb and 31 May 2023; Form 10-Q, 2 Dec 2026; our sum; our reading.`

## Row tag only (nothing on screen changes)
- **Line 52:** the Amazon card cites `(c153)`, not `(c151 to c153)`. The 10-K the card already names holds all of it, so the source line stays. This settles fact review 5.

## Passed, but could be tighter (your choice)
- **Lines 12 and 16:** small print `SPRING 2024: OUR DATING OF HIS ACCOUNT`. He said "18, 20 months ago", not "spring".
- **Line 20:** Manley's tag could end `PAGE DATED 10 DECEMBER 2025`, as on lines 17 and 19.
- **Line 42:** `TSMC, CHIPS, YEAR TO MAY 2026`. The 10-K speaks of that year.
- **Line 53:** `BROADCOM'S HOCK TAN, 4 MARCH 2026: BETWEEN RACKS, FINE WITH LIGHT`.

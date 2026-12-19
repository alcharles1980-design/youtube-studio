# Handoff: source-researcher to showrunner (19 Dec 2026, rows for the plan of draft 3v, chapters 5-6)

1. **Done:** Only `claims.yaml` was edited, plus two check reports in `audits/`. New section 16, rows c153-c157 (plan `drafts/ch5_6_plan_3v.md`, NEW-1 to NEW-5):
   - **c153 (NEW-1):** 10-Q Q3, MD&A, saved line 1863: capex rise "related to the build out of data centers and related infrastructure as well as space launch facilities and related infrastructure". Note: this covers the NINE MONTHS (+34,223m against 2025), not Q3 alone.
   - **c154 (NEW-2):** 424B4 risk factor, lines 2699-2703, the capex list (satellite constellations ... Terafab, AI compute infrastructure, data centers ...). A plan, dated June 2026.
   - **c155 (NEW-3):** 10-Q Note 7, lines 691-705: government securities 38,487m and corporate debt 74m (sum 38,561m = c81). "government bonds" and "sell within days" are our plain words, never quoted.
   - **c156 (NEW-4):** primary, the CFO's own words (Q2 release line 7): "$100 billion of cash, cash equivalents, and marketable securities"; c78 + c79 = 100,009m agrees.
   - **c157 (NEW-5, ours):** calc c83 / c51 = 62,959 / 14,575 = 4.32 quarters, with caveats in the note.
   - Each new row has `says: []`, `used_in: [outline]` and the plan's words in `says_planned`. A `says` that is not in script.md fails the check. When draft 3v lands, move the words into `says` exactly as the script has them.
   - **c148 note:** the old card wording is replaced by the screens' TERAFAB: A CHIP PLAN WITH TESLA AND INTEL, JUN 2026 and NO PROJECTS DECIDED (JUN 2026). The dates passage now reads 1027-1036 (fact review of 3u, finding 2).
2. **Checks:**
   - `check_quotes.py`: 130 quotes, 0 missing (`audits/2026-12-19_source-researcher_check_quotes_plan3v.txt`).
   - `own_sums.py`: 0 own rows disagree; c157 OK.
   - `contract_check --stage script`: 0 FAIL, c157 worked out again (`audits/2026-12-19_source-researcher_contract_check_plan3v.txt`). LEDGER-CHANGED lists c153-c157 for the fact-checker.
3. **Boxes for the showrunner to tick:** none newly due; the claims box waits for draft 3v's says.
4. **Open:** says for c153-c157 move in once draft 3v is written.
5. **Definition of done met:** yes for the plan's NEW rows (5 of 5; every quote is word for word in its saved copy). Rows on primary sources: 130 of 157 (82.8%). Every row that is not our own sum is primary.
6. **Suggestion:** NEW. `contract_check.py` should accept a `says_planned` field and check its words once the script holds them, so planned rows cannot be forgotten when a new draft lands.

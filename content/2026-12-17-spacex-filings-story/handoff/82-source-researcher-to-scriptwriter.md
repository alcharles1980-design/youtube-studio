# Handoff: source-researcher to scriptwriter (29 Dec 2026, the Anthropic passage in p39)

Conflict, read first: I am Claude, made by Anthropic, the other party to these agreements. Wording kept to the filings; a fact-checker should re-read the saved passages, and one that is not an Anthropic model would be better.

1. **Done:** the filing opened and compared with SpaceX's side. Eight rows added (c238 to c245); notes added to c140, c141, c152, c168, c174; three source excerpts saved in `research/sources/` (Anthropic 424B4; its drafts by date; the press report on Customer B). `script.md` untouched.
   **Verdict on p39, 29 Dec 2026:**
   - 1.25 billion a month: true only as SpaceX's June account of the May 2026 agreements. Said without a date, it is out of date. Now about 3.1 billion a month once all capacity is delivered, expected December 2026 (c238). No filing says it has been delivered.
   - About 15 billion a year: right sum, old fee. At the new fee, about 37 billion (c241, ours).
   - "After the first three months, either side may walk away": wrong today. First periods end in January and March 2027; then 90 days' notice (c240).
   **What was true when:** May 2026: 1.25bn a month, out after three months (c141, c242). By 10 Aug: a July agreement added, about 2.37bn a month, first periods to Aug 2026 and Jan 2027; still so in the 9 Oct draft (c243). From 26 Oct: 3.1bn, up to 120.5bn, Jan and Mar 2027 (c238 to c240). SpaceX's Q3 10-Q gives general terms only (c244); none of its 8-Ks from June to today is about these agreements.
   **Two wordings (31 words each, as the present passage; both hold through January):**
   - A: "By November 2026, Anthropic had agreed to pay about 3.1 billion dollars a month once all the capacity was delivered. From early 2027, either side may cancel on 90 days' notice." (c238, c240)
   - B: "By November 2026, Anthropic's agreed price at full capacity was about 3.1 billion dollars a month, or 37 billion a year. From early 2027, either side may give 90 days' notice." (c238, c241, c240)
   **Sweep of the rest:**
   | Line | State on 29 Dec 2026 |
   |---|---|
   | p39 "customers such as the AI firm Anthropic" | still true (c140, c238) |
   | p51 "The filing doesn't name it, so any name would be a guess" | first half true; second half TO CHANGE: Bloomberg, 29 Oct 2026, citing one unnamed person, says it is Anthropic (c245) |
   | p56 "Who is that one customer?" | true of the filings; TO CHANGE with p51, or it reads as if nobody has reported a name |
   | p51 34.5%; p46 backlog 63bn; p49 1.7 gigawatts; p0, p5, p38, p40 to p45, p50, p53 | still the latest filed figures (10-Q of 22 Oct); each is dated; the next results replace them |
   | p49 Apollo lease 51.3bn; p54, p55 Tesla | still true; newest 8-Ks are 4 and 7 Dec |
   | p47 Starship, p48 Louisiana 2029, p49 Terafab | no newer report found that changes them; a first Florida launch is planned for early 2027 (Space.com, 23 Dec) |
   | p58 results date not announced | still true (muskfilings.com, read today); re-check on upload day |
   | p59 lock-up; p60 two airwaves purchases in 2027 | still true; the second still waits for the FCC, by press reports |
   **Sums that use c141:** c174 (15bn a year, spoken in p39) and c168 (half of AI's Q3 sales, unspoken; do not use).
2. **Checks run:** `contract_check.py --stage script`: 0 FAIL, 19 WARN. `quote_ground.py`: 0 FAIL, 5 WARN, none on a new row. `evidence_check.py --stamp`: 3 files stamped. `xbrl_match.py`: 0 FAIL. `own_sums.py`: 0 disagree. `check_quotes.py`: 1 missing (c205, older).
3. **Open doubts:** which agreement ends its first period in January and which in March is not stated; nor what is being paid now. The Bloomberg page would not open; read second-hand.
4. **For the next stage:** p51 suggestion: "SpaceX's filing doesn't name it. Bloomberg, citing one unnamed source, has reported that it is Anthropic." Screens to change with p39: the p39 picture note, `visuals/charts.py` 276, `visuals/panels.py` 472 and 555, `visuals/r18_body.py` 275 and 277, `visuals/imagery_plan.json` near 5318 to 5361, captions. After the rewrite, move the spoken words into `says` (c238, c240, c241, c245), empty them in c141 and c174, set `rechecked` on c141, c168 and c174, and redo the Sources lines. Until then the upload check stops on those three rows (stale_after 29 Dec), on purpose. A new fact review is due.
5. **Definition of done met:** yes for this task. 185 of 245 rows (76%) rest on primary sources; 7 of the 8 new rows are primary or our own sum.
6. **Suggestion:** NEW. When a row names another listed company as a party, the pre-upload check should also list that company's newest filings, not only ours: this one was public from 26 Oct and the December fact reviews did not catch it.

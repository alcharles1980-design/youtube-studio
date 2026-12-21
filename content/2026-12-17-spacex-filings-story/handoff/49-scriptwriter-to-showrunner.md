# Handoff: scriptwriter to showrunner (19 Dec 2026, draft 3y: fixes for cold review round 9 and viewer test round 10)

1. **Done:**
   - **The draft:** `drafts/script_draft3y.md` (Script sha 34859480184e). It is not landed: script.md is still 3x. Spoken words: 2,659, about 16.6 min at the measured 160 a minute. Still 62 paragraphs.
   - **Main fixes:**
     - **Anthropic and the unnamed customer:** Anthropic is no longer set against AI's sales. It is now "about 15 billion dollars a year if it ran its full course" (c174), and chapter 7 calls the customer "unnamed in the filing".
     - **"Bonds":** the word now means only SpaceX's borrowing. Its holdings are "money it had lent to governments".
     - **Profit and cash:** profit is explained once, as "after paying its own running costs" (c176). Cash "is not the same as profit, partly because it counts money some customers paid up front". The $9.6bn is "after paying its running costs".
     - **Plain context:** Tesla is "the electric-car maker Musk also runs" (c175); gigawatts now read "computing power had nearly tripled in a year" (c173); "rewrote its past figures as if the three had always been one company"; "SpaceX as a whole" replaces "the group".
     - **R16:** new meaning lines after Q3 profits, AI building per dollar, the nine-month gap, the backlog and Terafab.
     - **Story telling:** the failures are told as one story. The Payoff now includes the Apollo-linked investor.
     - **Ending:** three next steps, each tied to the question, ending "Each of those will show who is paying for SpaceX next". EchoStar is on screen only. The Close ends on "Who do you think will pay for SpaceX's next step?".
     - **R14:** Terafab's Texas first phase is now told (c92).
     - **Cold review 16-21 and most cosmetic findings:** fixed as the review suggested.
   - **PL93 (period words):** every period word was checked.
   - **PL96:** the "## Changes" section is gone from the script. It now lives in `drafts/changes_log.md`, newest first.
   - **PL95:** the Sources section is rebuilt by the new `drafts/build_sources.py`. It lists every spoken sentence with its rows, their source and quote; own sums show their calc. Narration lines are labelled, and 0 lines with a digit lack a row.
   - **PL94:** glosses now have rows (c175 Tesla, c176 profit; c171 Apollo already existed). The rest are listed for the source-researcher below.
2. **Checks run** (`audits/2026-12-19_scriptwriter_checks_draft3y.txt`, on a check copy with the proposals applied; the copy is deleted):
   - **contract_check --stage script:** 0 FAIL, 3 WARN. On today's ledger: 93 FAIL, all cleared by the proposals.
   - **check_quotes:** 0 missing, after c176's quote was fixed to a verbatim line.
   - **ai_tells:** the must-be-empty lists are empty. One self-answered question (the Payoff's). 9 sentences over 25 words. Distinct first words 0.60.
   - **say.py --check:** exit 0.
   - **fact_diff 3x -> 3y:** 12 gone, 19 new, all intended. Gone: EchoStar, November and Starlink Mobile from the voice; 82.3% is now "about 82 percent". New: 15bn, 16.8bn, 26 satellites, 2023.
   - **join_check:** exit 0.
   - **note_screen:** 0 FAIL, 0 WARN.
3. **Open doubts:**
   - **Lines to confirm** (gloss lines are listed in the head of the says file):
     - "an investment vehicle linked to the firm Apollo Global Management" (c147; does "linked to" keep the 8-K's scope?);
     - "money it had lent to governments" (c155, c170, c82);
     - "as if the three had always been one company" (c44, the 424B4's "retrospective combination ... for all periods presented");
     - "after paying its running costs" for operating cash (c151).
   - **"Within a year, its computing power had nearly tripled"** is 2.83 times (c173): "nearly" covers it.
   - **Length:** 16.6 min, slightly over 16.
4. **For the next stage:**
   - **Source-researcher:** add c173-c176 (`drafts/claims_proposed_draft3y.yaml`). Apply `drafts/says_proposed_draft3y.yaml` (52 rows, including the narration rows c08, c10, c13, c21, c57, c83, c87 and c153's hook phrase). Set c157 and c168 to used_in [outline]; they are no longer spoken.
   - **Showrunner:**
     - Land with `cp drafts/script_draft3y.md script.md`.
     - Re-run `drafts/build_sources.py script.md claims.yaml` after the ledger lands, so the Sources cite the applied rows.
     - The review launch should freeze script.md, which now has no Changes section.
   - **Art-director:** new notes on p8, p14-p16, p27, p33, p38, p40, p43, p45, p50, p51, p55, p59, p60 and p61.
5. **Definition of done met:** yes for the script. Linters are clean with the proposals applied; the ledger rows are the source-researcher's to apply.
6. **Suggestion:** NEW. Move `drafts/build_sources.py` into `pipeline/qa/` and make it a step of the scriptwriter's checks. Its "has a digit but no row" flag replaces the hand audit behind PL95, which drifted 25-69 places across three drafts. With it, the Sources section can't fall behind the spoken text.

Boxes for the showrunner to tick (status.md section 3), with evidence:
- **REAL findings fixed:** `drafts/changes_log.md`, the entry "Draft 3y".
- **Linters clean with the proposals applied:** the audits file above.
- **PL95 Sources rebuilt and PL96 Changes moved:** the draft itself has no "## Changes", and the Sources section is generated.

# Handoff: scriptwriter to showrunner (19 Dec 2026, draft 3x: fixes for cold review round 8 and viewer test round 9 on draft 3w)

1. **Done:**
   - **The draft:** `drafts/script_draft3x.md`, Script sha 0d8e8493455d. script.md is left at 3w; you land it. Spoken words are 2,616: about 16.4 min at the measured 160 words a minute (17.4 at 150). Still 62 paragraphs. The title line, line 3 and a "Draft 3x" Changes entry all name it.
   - **Cold review, REAL findings:**
     - 1: chapter 5 is scoped to nine months, so it no longer contradicts chapter 7. It now says "So far that year, Starlink was the only one of the three making money from its running", and "pay its own way" is kept only for the building question.
     - 2: p43 says $19.6bn again ("the figure we started with") beside the $9.6bn of cash.
     - 3: the hook says "building data centres, rockets and satellites".
     - 4: the summaries in the hook, p12 and p35 are rewritten, and the ", then," tic is gone.
     - 5: "in other words" and "Put plainly" are gone.
     - 6: the fragment is now "Start with the money coming in."
     - 7: chapter 5 opens on "SpaceX".
     - 8: plain glosses for the SEC, the FAA, "short-term loan", "the same controlling owner", government bonds where the $100bn pile is first said (c170), "July to September", "the investment firm Apollo Global Management", and the orbit lead-in.
     - 9: comparisons for Starship research (74% of rocket sales, c166), the share-sale cash (about 4.6 times 2025 sales, c167), Anthropic (three months is about half of AI's Q3 sales, c168) and Starlink's Q3 profit (about double, c169).
     - 10: long lines split; sentences over 25 words went from 15 to 9.
     - 11: no list is read after a colon.
     - 12: "Later that year, on 18 August".
     - 13: "Right now" is gone.
     - 14: the Sources section is updated in 69 places, with every new line cited.
   - **Cold review, cosmetic findings 15-20 and 25:** taken as the review suggests.
   - **Viewer test:**
     - Starshield is told in chapter 3 (c145).
     - EchoStar and the airwaves are glossed.
     - outline.md has a new section at its end, "R14 items left out of the voice, with the reason", covering c149, c96, c137 and Starfall in c150. I added only that section, as allowed.
2. **Checks run** (`audits/2026-12-19_scriptwriter_checks_draft3x.txt`, run on a check copy with the proposals applied; the copy is deleted):
   - **contract_check --stage script:** 0 FAIL, 3 WARN (amounts written as words, names, no fact review yet). On today's ledger: 54 FAIL, all cleared by the proposals.
   - **check_quotes:** exit 0.
   - **ai_tells:** KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. There are no filler labels and no same-opener runs. Distinct first words are 0.60. The fragment flag on "August 2008 brought a third failure." is safe; the reviewer agrees it is a sentence (finding 22). MONTH WITHOUT A YEAR shows anchored lines only.
   - **say.py --check:** exit 0.
   - **fact_diff 3w -> 3x:** 12 mentions gone, 17 new, all intended. "2006", "Dragon" and "NASA" show as gone only because their sentences now sit next to edited lines; those lines are unchanged. No on-screen card still holds words the script no longer says. The two "Sources quotes" WARNs come from older Changes entries.
   - **join_check:** exit 0.
   - **note_screen:** 0 FAIL, 0 WARN.
3. **Open doubts** (each needs a source line before the fact review):
   - c44: "the same controlling owner" is my plain wording of "common control".
   - c147: "the investment firm Apollo Global Management".
   - c95/c146: "the radio frequencies its satellites need to reach ordinary phones".
   - c142: "another holder of airwaves licences".

   If a source can't be found, the fallbacks are "under the same control" and "an entity managed by an affiliate of Apollo Global Management".
4. **For the next stage:**
   - **Source-researcher:** apply `drafts/claims_proposed_draft3x.yaml` (new rows c166-c170; check the c170 table at Q2 10-Q lines 699-701) and `drafts/says_proposed_draft3x.yaml`. The says file covers:
     - from the review fixes: c02, c03, c09, c10, c15, c20, c40, c44, c45, c50, c51, c56, c66, c71, c76, c82, c83, c89, c98, c115, c122, c124, c129, c140, c142, c143, c147, c151;
     - from the 3v rows: c153-c157, c162-c164;
     - added says: c95, c145.
   - **Art-director:** new picture notes on p1, p8, p9, p25, p29, p33, p36, p38, p40, p41, p43, p47, p50, p51, p59 and p61 (cards for Starshield, the comparisons, the glosses and the MEANS lines).
   - **Voice:** a re-take of the hook and the changed paragraphs.
5. **Definition of done met:** yes for the script; all linters pass with the proposals applied. The ledger rows are the source-researcher's to apply.
6. **Suggestion:** NEW. The cold review's "PERIOD SWITCH" check (finding 1): ai_tells should flag a quarter sentence that follows a nine-month sentence in the same chapter, and "the same three months" when another period sits in between. A second NEW: a Sources-section check that lists quoted "said" phrases the spoken text no longer holds. I ran it by hand here (/tmp script, 126 hits on 3w); fact_diff's WARN only sees notes marked "said as".

Boxes for the showrunner to tick (status.md section 3), with evidence:
- **REAL findings fixed:** the Changes entry "Draft 3x".
- **Linters clean with the proposals applied:** the audits file above.
- **R14 reasons in the outline:** outline.md, the last section.

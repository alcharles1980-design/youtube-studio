# Handoff: scriptwriter to showrunner (19 Dec 2026, draft 3w, trimmed to about 16 minutes; Albert, 18:43 ET, "Trim to 16 mins")

1. **Done:**
   - **The draft:** draft 3w is in `drafts/script_draft3w.md` (Script sha 47caf3ab8e0c). It is not yet in script.md, which is still 3v. To land it, run `cp drafts/script_draft3w.md script.md`. The title line, line 3 and a "Draft 3w" Changes entry all name it.
   - **Length:** spoken words went from 2,925 to 2,560. That is 16.0 minutes at the voice's measured pace of about 160 words a minute (3u's hook.wav + body.wav = 14.78 min for 2,363 words), or 17.1 minutes at the nominal 150. Still 62 paragraphs; none removed.
   - **Kept:** every R16 summary sentence, every R15 context line, the hook without the possessive, the March 2006 anchor, and the whole chapter 5-6 plan.
   - **c89** now reads "SpaceX expects each Starship launch to carry up to 60 of them".
   - **Cut, chapter 1:**
     - the date-only lead-in;
     - the design-review milestones;
     - the Silicon Valley funding line;
     - the "financial struggles" line;
     - part of Shotwell's paraphrase (her quote stays);
     - the causes of the second and third failures.
   - **Cut, chapter 2:**
     - Falcon 9's first-flight date;
     - Dragon berthing at the station;
     - "Dragon carried people";
     - "what many deemed impossible".
   - **Cut, chapter 3:**
     - "solved the technical and production problems";
     - "grew into a big business fast";
     - "profit grew even faster";
     - "It's easy to think of SpaceX as a rocket company".
   - **Cut, chapter 4:**
     - the restated-figures explanation;
     - the banks' extra shares.
   - **Cut, chapters 5-6 (small cuts only):**
     - "with anything left over for general purposes";
     - Cursor paid in shares;
     - "matches the total SpaceX reported";
     - the Starlink sales lines in the Q3 sales sentence (they are already in chapter 3);
     - one sentence before the prospectus quote.
   - **Cut, chapter 7 and Close:**
     - Musk's three titles, now just "its chief executive";
     - "its board dissolved the committee";
     - the Close is shorter.
   - **Ledger proposals:** `drafts/says_proposed_draft3w.yaml` covers 27 rows. Apply it with `drafts/apply_says.py`.
     - **Says changed:** c01, c02, c04, c05, c15, c16, c18, c20, c40, c44, c45, c47, c48, c49, c66, c89, c126, c150.
     - **One phrase dropped, other says kept:** c08, c37, c123.
     - **Says now empty, so `used_in` goes back to [outline] by hand:** c14, c17, c127, c128, c135, c136.
2. **Checks run** (`audits/2026-12-19_scriptwriter_checks_draft3w.txt`, on a check copy with the proposals applied, deleted afterwards):
   - **contract_check --stage script:** 0 FAIL, 3 WARN (amounts written as words, names, no fact review yet). With the ledger as it stands: 48 FAIL, all cleared by the proposals.
   - **check_quotes:** exit 0.
   - **ai_tells:** KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR has the same 2 anchored lines as before. One self-answered question. Distinct first words 0.61.
   - **say.py --check:** exit 0.
   - **fact_diff 3v -> 3w:** 28 fact mentions gone, 0 new, all intended cuts. It also flags 3 spec.py cards holding words no longer spoken:
     - spec.py:85 "GO BACK TO"
     - spec.py:129 "A THIRD TRY"
     - spec.py:433 "After those, in the first half of 2027"
   - **join_check:** exit 0. Joins were not measured, because there is no new hook.wav.
   - **note_screen:** 3 FAIL, 4 WARN. All are the chapter 5-6 pictures still drawn as in 3u:
     - FAIL: p46, the Q2 card with $14.1B and $6B;
     - FAIL: p47, the 60 is drawn on the Starship step;
     - WARN: $100B, $705M, $3B and the 60 at Louisiana are named in notes but not yet drawn.
3. **Open doubts:**
   - **16 minutes holds only at the measured pace.** At 150 words a minute it is 17.1 minutes. Reaching 2,400 words would cost about 160 more words from R14 or R16 lines: candidates are the Moon contract, the Terafab line, chapter 7's ARPU line and "four things come next".
   - **Unspoken facts left on screen:** p14's note still lists the roll problem and p20's the first-flight date. Each can stay as a picture fact or go.
4. **For the next stage:**
   - **Source-researcher:** apply the proposals and set `used_in` on the six emptied rows.
   - **Art-director:** rebuild chapters 5-6 (the 3v notes, unchanged in 3w), add the MEANS lines, and clear the 3 leftover cards.
   - **Voice:** re-voice the changed paragraphs: p7, p11-p15, p19-p22, p24, p26-p28, p30, p33, p36, p38-p41, p47, p49-p50, p53, p55-p56, p59, p62.
5. **Definition of done met:** yes for the script: the linters are clean with the proposals applied. The ledger proposals and the note_screen FAILs belong to the source-researcher and the art-director.
6. **Suggestion:** NEW. `contract_check` could read a proposals file (`--says FILE`), and the tool could take a pace figure for the length target. Both are open in the INBOX (i079, i083). The words-per-minute behind "16 minutes" here had to be measured by hand from the wav files; a length line using the voice's real pace would stop the 150-vs-160 confusion.

Boxes for the showrunner to tick (status.md section 3), with evidence:
- **Draft at the asked length:** 2,560 words, 16.0 min measured (this note and the Changes entry).
- **Linters clean with the proposals applied:** the audits file above.
- **Not tickable yet:** ledger 0 FAIL (waits on the source-researcher) and note_screen 0 FAIL (waits on the art-director).

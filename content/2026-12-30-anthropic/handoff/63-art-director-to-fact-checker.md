# 63: art-director -> fact-checker, then render-engineer (31 Dec 2026, opening fixes before review 6)

1. **Done:** the five points and one reading fault; one by one in `audits/2026-12-31_art_opening_v9fix_checks.md`. New picture an_p02_04 (dr_p02_inflow dropped), pushed to Hugging Face. Spend $0.20 (two jobs, 18 candidates; sessions/costs.csv, visuals/jobs.yaml).
   **Words on screen changed (for the fact recheck):**
   - h00b.0 (9.9 s): added "Facts: Anthropic final prospectus (424B4), 18 Nov 2026." (c43, c44, c45). Figures unchanged.
   - h01 headline: "A $900bn promise" -> "Now, the spending" (no row; c81).
   - h01.0 tag: "A promise to spend" -> "Money going out" (c81).
   - h01.1: title "PROMISED TO SPEND" removed; "committed spend" -> "promised spending"; "About $900bn" unchanged (c81).
   - h02.0: tag unchanged; the picture no longer carries "ANTHROPIC" or "$" signs.
   - h04b.0 tag: "Supposed case: a trillion dollars a year of computers" -> "A trillion dollars a year of computers" (c28; "supposed" stays in the headline on the same screen).
2. **Checks run:** see the audit file. Text fit 0 FAIL; pace PASS at 4.0 s longest (no margin); number holds rewritten by holds.py.
3. **Open doubts:** opening_check has not run on the final state. The fact stamp is stale (SCREEN-CHANGED). Embedding for an_p02_04 comes with the pack.
4. **For the next stage:** fact recheck; then render-engineer films v9 in the cloud (`media_sync.py fetch` first). The hook page is now 70.33 s: pad the narration to the picture's length, as render_video's hook-only mux does (apad to the video's duration), never cut the picture to the voice. Then opening review 6.
5. **Definition of done met:** yes for the five points on stills and a local film; the cloud film and the fresh review are not run.
6. **Suggestion:** NEW: look at every new or drawn picture at full size and refuse drawn flat art under a "realistic" style (dr_p02_inflow passed two rounds); and draft the opening's local film only on request: it took about 12 minutes and held the heavy lock, so art-director checks should be stills (`shoot.py --stills`).

Added by art-anth-v9b after fact review round 21 (1 REAL): h01.0 tag "Money going out" -> "Promised spending" (c81). h01.1 unchanged ("About $900bn / promised spending"), kept on purpose: on the stills the tag names the subject and the next screen gives its figure, and one wording for one fact beats a second term ("committed spend"), which is also what round 21 advised. The opening review may still read it as a repeat. Stills of both screens looked at; text fit 0 FAIL; scene_check, near_copy, shot_kind, layout_variety PASS; note_screen 0 FAIL. No film. Next: short fact recheck of h01.0, then the v9 cloud film.

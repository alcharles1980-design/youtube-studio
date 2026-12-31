# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 10)
1. **Done:** draft 10 landed in `script.md` (2,818 words; draft 9 had 2,825). Only the hook changed, 86 words to 79. At 162 words a minute (word count, not a voiced take): "275 million" at 5 s, "We think it's xAI" at 12 to 13 s, the question ends at 29.3 s.
   - "That's about half of everything it sold." is now "That's about half its total."
   - "Credo's chief, Bill Brennan, has leaned on one buyer before. In 2023 his largest customer cut its forecast, and sales fell..." is now "In 2023 Credo's chief, Bill Brennan, saw his largest customer cut its forecast, and sales fell by about two fifths in a quarter."
   - Sentence 1 keeps draft 9's fix (cold finding 4: say what Credo is and what the money is for).
   - Cut elsewhere: none. Every sentence draft 9 added was read; those that echo a neighbour ("Then that buyer pulled back.", "But he had to wait for it.", "So most of that growth hung on what one customer decided to buy.") are the turns or the plain meaning asked for in round 3.
2. **Checks run:** `contract_check.py --stage script --says drafts/says_proposed_draft10.yaml` 0 FAIL (`audits/2026-12-31_contract_check_draft10_with_says.txt`); without the says 80 FAIL until they are applied, so `precheck.py --stage script` FAILs on that one check of 6. `ai_tells` known-wrong list empty; `fact_diff` against draft 9 read: no fact gone (`audits/2026-12-31_fact_diff_draft10.txt`); `fix_quotes` PASS; `quote_ground`, `note_screen` 0 FAIL; `story_check` PASS (first quote moment at word 262). `claims_sweep` and `number_meaning` read for the changed lines.
3. **Open doubts:**
   - `claims_sweep` flags "largest" in the hook's 2023 sentence; c101's quote says "largest customer", so the row holds it.
   - The hook no longer says in words that Credo "has leaned on one buyer before"; "largest customer" and the fall carry it, and chapters 3 and 4 say it in full.
   - 29.3 s leaves under a second of room; the voiced hook decides. If it runs over, "by" in the 2023 sentence can go.
   - The doubts of handoff 21 on X as a "social network", on copper's cause and on `outline.md` line 202 still stand.
4. **For the next stage:** source-researcher: apply `drafts/says_proposed_draft10.yaml` only (it covers drafts 9 and 10, with new row c262; draft 9's file is marked superseded), and put "In some cases," back at the start of c168's quote and fact. Then precheck, then the fresh reviews. Handoff 21's tables of cards and findings still hold, except the hook lines above.
5. **Definition of done met:** yes, once the says are applied.
6. **Suggestion:** NEW: `contract_check` could count the hook's words to its last question mark and warn above 81 (R2, 30 seconds at 162 words a minute).

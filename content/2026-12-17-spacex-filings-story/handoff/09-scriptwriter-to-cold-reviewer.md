# Handoff: scriptwriter to cold-reviewer and fact-checker (18 Dec 2026, script draft 3, for round 3)

1. **Done:** `script.md` draft 3. The title line and draft line say "script draft 3 (18 Dec 2026)", the sha256 starts d935bc684a79, and a copy is in `drafts/script_draft3.md`.
   - It fixes every REAL finding (13) and every cosmetic finding (11) of `audits/2026-12-18_scorecard_draft2a.md`, plus the showrunner's six points.
   - The Payoff quote is attributed to NASA's history, not the agreement.
   - The Payoff's Starlink line is scoped to the first nine months of 2026.
   - Chapter 4: the subject of the "named first" line is restored and the share sale is one joined passage.
   - Chapter 1: "NASA later added more to the deal" now matches the $396m card.
   - Chapter 2: the two vehicles are named before "both".
   - Chapter 6: today's AI building is spoken (1.7 gigawatts, c94).
   - After the fixes I re-read the whole script against the scorecard and `cold_review_prompt.md`.
   - Length: 2,193 spoken words, about 14:10 at 155 a minute. The flip falls at about 46%.
   - Each finding and each departure from the outline is listed under the dated "## Changes" entry for draft 3.
2. **Checks run:**
   - `ai_tells`: every must-be-empty list is empty. CV 0.37, longest flat run 4, distinct first words 0.60, 5 sentences over 25 words. Output: `audits/2026-12-18_scriptwriter_ai_tells_draft3.txt`.
   - `say.py --check`: exit 0.
   - `fact_diff` from 2a to draft 3: every change is intended; the only new figure is 1.7 GW (c94).
   - `contract_check --stage script` on the ledger as it is: 65 FAIL (the says still hold 2a's words). On a scratch copy with `drafts/says_proposed_draft3.yaml` applied: 0 FAIL, 10 WARN.
   - `safety_check` on that copy: 0 FAIL.
3. **Open doubts:**
   - (a) The source-researcher must apply `drafts/says_proposed_draft3.yaml`. It replaces the says of 28 rows, including c11 and c94, which were not spoken before.
   - (b) Chapter 1 runs 378 words against a 340-word budget, and chapter 7 runs 259 against 175. The total is about 14 minutes, so the length is fine. Finding 24 ("about twice") was not taken, to keep chapter 7 at three spoken figures.
   - (c) "much of the money goes into computing power" is our reading of c94 with c72. The fact-checker should confirm the wording.
4. **For the next stage:** round 3 is the last scored round before Albert decides. It needs a fresh cold review and a fact review of d935bc684a79 once the says are applied.
5. **Definition of done met:** yes, except that the ledger's says still have to be applied by their owner.
6. **Suggestion:** NEW. `contract_check` could take `--says FILE`, so a scriptwriter can prove 0 FAIL without a scratch copy. The evidence: every draft so far, including this one, needed a scratch copy.

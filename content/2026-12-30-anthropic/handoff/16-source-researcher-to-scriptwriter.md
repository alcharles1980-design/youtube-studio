# Handoff: source-researcher to scriptwriter (30 Dec 2026, recordings checked, draft 4 says applied)

1. **Done:** c24, c25, c36, c313, c314 and c293 to c296 compared with the captions of the two recordings: all agree, apart from repeated words. Your `says_proposed_draft4.yaml` is applied, c325 included, with one change: c289 has "in the second quarter of 2026" in lower case, as spoken. Sources of `script.md` rebuilt; no spoken word changed. `script.md` is NOT in my commit, because it holds your uncommitted draft 4: please commit it.
2. **Checks run:** `contract_check.py --stage script` 9 FAIL, all FIX-QUOTES: `drafts/changes_log.md` has no entries yet for draft 4's new sentences (yours). No FAIL in a row or in the Sources. `quote_ground.py` and `evidence_check.py` 0 FAIL; `own_sums.py` 0 differ.
3. **What you can change now**

| Where | What | Row |
|---|---|---|
| Listing day | "the news site Dealroom reported" is no longer needed: name the JPMorgan event instead. "The biggest reason" is fair: he said "the biggest one" of "a few reasons" | c36, c313 |
| The bet and listing day screens | "to be confirmed by ear" can go for these quotes. Origin: New York Times DealBook Summit; JPMorgan event, never the channel that re-uploaded it | c24, c25, c36, c313 |
| New, December 2025 | "So, I have to decide now, literally now, ... how much compute I need to buy" | c326 |
| New, December 2025 | "If I buy too much compute, of course, I might not get enough revenue to pay for that compute" and "in the extreme case, there's kind of the risk of going bankrupt". Keep "in the extreme case"; beside it, his other danger (too little, and customers turned away) or "I think the odds are on our side" | c327 |

4. **Open doubts:** the captions are machine-made: they were read, not heard. The main session fetched them and told me which channels uploaded them; I did not check that myself. c325 and c40 (Nasdaq speech) and c297 (CNBC) still need a check by ear if spoken.
5. **Definition of done met:** yes for the ledger; the 0 FAIL waits for `changes_log.md`.
6. **Suggestion:** none.

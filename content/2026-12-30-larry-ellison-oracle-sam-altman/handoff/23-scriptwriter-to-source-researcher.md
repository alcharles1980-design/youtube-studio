# Handoff: scriptwriter to source-researcher, then fact-checker (31 Dec 2026), script draft 13

1. **Done:** `script.md` is draft 13 (copy: `drafts/script_draft13.md`). Only the hook changed (Albert, 31 Dec 2026 18:45 ET: "1. Tighten"): 105 words to 79. The question ends at 29.6 s, was 39.4 s, at 160 words a minute (`WPM` in `pipeline/qa/story_check.py`); 300 billion lands at word 19, 7.1 s. Out of the voice: "the year to May 2026" (stays on card 1), "reporters heard" ("as reported by Network World" stays on card 2). Whole script: 2,702 words.
2. **Checks run:** `ai_tells.py`: KNOWN-WRONG empty; `say.py --check` read; `fact_diff.py`: only hook changes; `contract_check.py --stage script`: 13 FAIL, all awaiting the says; 0 FAIL on a copy with the proposed says applied.
3. **Open doubts:** the time is a word count, not a timed voice; at the pace of the SpaceX v7 hook (99 words in 37.6 s) the question ends at 30.0 s, so there is no slack. "Nearly matches" is 60 against 67.4 billion (0.89, c131).
4. **For the next stage:** the source-researcher applies `drafts/says_proposed_draft13.yaml` (c121, c123, c130, c131, c253, c254, c265, c288); then a fresh fact read of the five hook sentences, because the draft 12 reviews are of the older words.
5. **Definition of done met:** yes, for the script; the says are open.
6. **Suggestion:** NEW: a check that prints the hook's word count and the seconds to its question; R2 has none.

Box done: section 3, hook (evidence: line 1).

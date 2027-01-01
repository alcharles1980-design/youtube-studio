# 67: scriptwriter -> art-director, voice-producer and the fact reviewer (1 Jan 2027, script draft 13, the hook only)

1. **Done:** the three lines of note 66 made exact (day-to-day loss; the founders' shares named in the 120 billion; investors set beside customers) and the hook trimmed. Chapter 1 to the Close is still draft 11, byte for byte. Visual notes of hook paragraphs 1 and 3 updated. Says applied for nine rows only, by the showrunner's assignment (c28, c50, c66, c81, c109, c110, c115, c182, c184); no fact, value, quote or source changed. Detail: `drafts/changes_log.md`, Draft 13.
2. **Checks run:** contract_check --stage script 0 FAIL, 42 WARN; fix_quotes PASS; ai_tells must-be-empty lists empty; fact_diff `audits/2027-01-01_fact_diff_draft12_to_13.txt`, only intended changes; claims_sweep: no line in the hook.
3. **Open doubts:** length is an estimate from the old takes, 70 to 73 s, best fit about 71 s; the new voice decides. If one number should go from paragraph 3, drop "at 83 dollars each" (the price can stay on the card).
4. **For the next stage:** note 65's picture lists still hold. New on screen: LOSS ON DAY-TO-DAY RUNNING: $567M (c66) and OF IT: PRIVATE SALE $26B, FOUNDERS' OWN SHARES ABOUT $2B (c115, c182). The hook voice and `voice/lines.json` are still draft 11.
5. **Definition of done met:** yes for the draft; the fresh fact review is still to run.
6. **Suggestion:** done: `drafts/apply_says.py` now keeps the screen entries in used_in (note 66).

# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 6)
1. **Done:** draft 6 landed (`script.md`, 2,739 words). One spoken sentence changed (line 67), with that line's card; no other spoken word. Before: "Then sales grew nearly sevenfold in two years, again with one very large buyer." After: "Then sales grew nearly sevenfold in two years, but Credo was still leaning on a few very large buyers." The card now dates each share: 63%, year to May 2025; 33% and 32%, year to May 2026; 51%, three months to October 2026.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 62 WARN, both without and with the proposed says; `ai_tells` must-be-empty lists empty except one hit under FILLER ("weren't really talking about AI": Brennan's own meaning, reported, and unchanged since draft 5); `fact_diff` only the intended change; `fix_quotes` PASS; `note_screen` 0 FAIL; `say.py --check` read. `precheck.py --stage script`: result in the hand-back.
3. **Open doubts:** line 52, "his figure for that next speed was about six", rests on an ambiguous transcript line; the card says AS WE READ IT, the voice does not. Left as it stands, since handoff 13 marks it supported.
4. **For the next stage:** source-researcher: apply `drafts/says_proposed_draft6.yaml` (c215, c231). The 8 cut or refused says of draft 5, answered:
   - c04 (hook), c26 (hook): the xAI reading is spoken as ours ("so we read"); c26 dropped from the line's Sources, which now say the reading is ours. Words unchanged.
   - c04 (line 44): c05 holds the half share, c04 only the date. Words unchanged.
   - c09 (line 27): the Musk half is our own search, spoken as "We found"; Sources now say so. Words unchanged.
   - c28 (line 46): row dropped from Sources; c29, c32 and c185 hold the letters. Words unchanged.
   - c215, c231, c26 (line 67): sentence rewritten; c26 dropped.
5. **Definition of done met:** yes.
6. **Suggestion:** none.

Summary lines read again against the script's own figures (hook, chapter ends, payoff, close): no other mismatch found. The 18 percent is only on the card of line 46, beside the 78.

# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026), script draft 6

1. **Done:** `script.md` is draft 6 (copy: `drafts/script_draft6.md`). One spoken sentence changed, line 50, refused in handoff 11:
   - Was: "It didn't name the customers behind the jump."
   - Now: "On that day's call, by an outside transcript, its chief executive named OpenAI among the customers it had signed, but gave no figure for OpenAI's part of the jump." (c293; told, not voiced as a quotation)
   - Same line's card: THREE CUSTOMERS, NOT NAMED IN THE RELEASE (c236); the call added to its Source note. Its Sources entry now names c293.
   - Lines that could have leaned on the false sentence, read one by one, none changed: 51 (order of events only); 52 ("made public how big July's agreement was": the size was new, not the name); 53 (OpenAI absent from the filings we searched, and no size given: both still true); 54, 58, 65, 66, 67, 68. No line or card says OpenAI's name first came out later.
   - `drafts/says_proposed_draft6.yaml`: says for c293 only. `drafts/changes_log.md` updated. `claims.yaml` untouched.
2. **Checks run:** contract script: 0 FAIL now, and 0 FAIL on a check copy with the says applied, where `safety_check.py` is also 0 FAIL. No FAIL waits for the says, because the sentence has no number: c293's says are empty until they are applied, and no check shows that. `ai_tells.py`: KNOWN-WRONG empty. `fact_diff.py` against draft 5: 0 gone, 2 new, both the name OpenAI in line 50. `claims_sweep.py`: 13 sentences (14 before; line 50 is off the list), the rest unchanged and answered in handoff 08. `precheck.py --stage script`: PASS, 6 of 6. Length: 2,726 words, about 16:50 at 162 words a minute (draft 5: 2,705).
3. **Open doubts:** (a) "gave no figure for OpenAI's part" rests on your reading of the whole call (c293's note); the saved excerpt holds two sentences only, so the fact-checker should read the call page. (b) Line 11's Sources entry still names c123, not c292 and c122 as handoff 11 asked: this task was line 50 only, and naming c292 fails the contract until its says are in. Both can go in together.
4. **For the next stage:** apply the says for c293. For the record, for the packager and the owner: handoff 11 finds the second title's phrase "$300 Billion on Sam Altman" unsupported by the ledger. The lead title the owner chose is "Larry Ellison: From Near Bankruptcy to a $300 Billion Bet". `metadata.json` was not edited: its `title` field, and the first line of `packaging.md`, still hold the unsupported one, not the chosen lead.
5. **Definition of done met:** yes for the draft; the says for c293 are still to be applied.
6. **Suggestion:** NEW: `contract_check.py` could WARN when a Sources entry names a row whose `says` is empty; it would have shown this sentence as unread.

Boxes for the showrunner: none to tick.

# Handoff: scriptwriter to voice-producer (31 Dec 2026), script draft 13 read through

1. **Done:** draft 13 read end to end and every SCRIPT_FLAWS A/B/C entry checked: `audits/2026-12-31_read_aloud_draft13.md`. `script.md` was not touched. Boxes ticked: the read aloud and the contract check (status.md section 3).
2. **Checks run:** `ai_tells.py`: must-be-empty lists empty, apart from two FILLER hits inside his quotes; `contract_check.py --stage script`: 0 FAIL, 57 WARN; `say.py --check` read; `prep_lines.py` in a temporary folder: 175 lines, all read.
3. **Open doubts:** the 8 REAL line findings of the cold review (84) stand, carried on Albert's acceptance. No line failed as unspeakable. Nobody has heard it.
4. **For the next stage:** (a) the hook is lines 0 to 4 of `lines.json`, and its numbers and year come out right. (b) Three body lines need their `say` corrected: table in the audit. (c) `contract_check.py --stage voice` will FAIL on SCORECARD and VALUE_REVIEW: both reports read draft 12, and the hook changed after them. The showrunner settles that before a paid voice job.
5. **Definition of done met:** yes.
6. **Suggestion:** NEW: `prep_lines.py` turns "every 100" into "every a hundred" and "1,200 dollars" into "a thousand, two hundred dollars"; the first also came up in the Credo script. Fix both in the tool.

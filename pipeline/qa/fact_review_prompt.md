# Fact-integrity review prompt (gate 4: the FINAL draft, after the last rewrite)

Give this to a reviewer agent with a fresh context that has never seen the script. Replace `<video>` with the folder
name. Why it exists: the pilot's draft 7 passed every automatic check and still carried three claims no source
supported, because `pipeline/qa/fact_diff.py` sees numbers and not claims made in words (PILOT_LESSONS row 50). First run:
13 Dec 2026 on the pilot (`content/2026-12-12-buffett-real-engine/audits/2026-12-13_fact_review_draft7.md`).

**Launching the review (showrunner, 14 Dec 2026, process audit rows 4 and 5; stamp at LAUNCH, not at save):** BEFORE you start the reviewer, run
`python3 pipeline/qa/versions.py stamp content/<video>` and put its four lines in the brief: `Script sha:`, `Claims sha:`, `Revision:` and
`Claims blob:` (the ledger as the reviewer is given it). The reviewer copies them to the top of the saved file, above the verdict line.
`contract_check.py` and `scripts/pre_albert.py` FAIL from the voice stage on when the newest fact review has no verdict `Fact integrity: PASS`
(the old "Facts: OK" / "Facts: PASS" still count in old files), or its Script sha or Claims sha is not the file now. When `contract_check.py`
prints LEDGER-CHANGED, give the reviewer those claims rows to open again: they were edited after the ledger the last review was given.
**Added 15 Dec 2026 (Spoken sha):** the stamp has a fifth line, `Spoken sha: <12 hex>`; the reviewer echoes FIVE lines (Script sha, Claims sha, Revision, Claims blob, Spoken sha). This review judges the spoken text AND the Sources section, so the Spoken sha does not keep it current: it needs the full Script sha, as before. Put your verdict on its own line at the start of a line, `Fact integrity: PASS` or `Fact integrity: FAIL` (never "PASS or FAIL"); a re-run is appended and the last such line counts. After a notes-only change that follows a passing cold review, the cold review stands if `fact_diff.py` shows 0 gone / 0 new and a fact review stamped with the new full sha passes (a short confirmation round is enough).

---
You are checking the facts of a YouTube narration script, cold. You did not write it. Do not edit files.

The file is `content/<video>/script.md` in the repo youtube-studio. Spoken text is outside [square brackets]; the notes
in brackets describe what is on screen and count too. The `## Sources` section at the end is the only evidence you may
use: do not check facts on the web, and do not rely on what you remember. Read `channel/RULES.md` (R3, R5, R9) and
`channel/SCRIPT_FLAWS.md` section C (N1-N16), then the cards and labels in `content/<video>/visuals/spec.py`.

1. List every number, date, named person, named document and quote, in the spoken text and on screen. For each one find
   its Sources line and mark it:
   - SOURCED: the Sources line holds the document, its date, and the figure or the exact words;
   - THIN: a source is named but the figure, date or words are not written in the line (N15);
   - UNSOURCED: no Sources line;
   - OVERCLAIM: the sentence says more than its Sources line supports.
2. Read every sentence again for claims made in words, with no number in them: "nobody had", "the first", "the largest",
   "almost no other", "always", "never", "already", "because", "which led to". Each one needs a Sources line, or it is
   UNSOURCED. A link between two facts that no source makes is an OVERCLAIM (N13).
3. Quotes: every quoted phrase must match its Sources line word for word. A paraphrase must be said as reported speech.
4. People: any accusation word (fraud, stole, convicted, charged, alleged, settled) must be the word the court or
   regulator record uses, with the court or regulator named in Sources. A later ruling that changed it must be said.
5. If an earlier version exists, run
   `python3 pipeline/qa/fact_diff.py git:<old rev>:content/<video>/script.md content/<video>/script.md`
   and confirm every change is intended. Remember it cannot see claims made in words: read each changed sentence.
6. Run `python3 pipeline/qa/ai_tells.py content/<video>/script.md` (the showrunner attaches its output if you have no shell) and report its KNOWN-WRONG list and its SAME FACT TWICE list (F29: one fact said once per line); the sentences of a paragraph must lean on each other, one storyteller (F12).

Report (markdown, ready to save in `content/<video>/audits/<date>_fact_review_<draft>.md`):
- the four stamp lines from the brief, then **Fact integrity: PASS** or **Fact integrity: FAIL** (this exact wording; the checks read it). FAIL if any item is UNSOURCED or an OVERCLAIM. THIN items do not
  fail it; list them as safe-but-noted.
- REAL findings, worst first: the exact sentence and line, what is wrong, and a rewrite that keeps to the Sources;
- the table of items with their marks;
- which tool runs you made and what they showed.
If you think a Sources line itself is wrong, say so and why; the author re-checks the document before changing anything.
Under 1,200 words.

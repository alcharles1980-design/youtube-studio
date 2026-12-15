# Cold review prompt (rule R11)

Give this to a reviewer agent with a fresh context that has never seen the script. Replace `<video>` with the folder name.

**Launching the review (showrunner, 14 Dec 2026, process audit rows 4 and 5; stamp at LAUNCH, not at save):** BEFORE you start the reviewer, run
`python3 pipeline/qa/versions.py stamp content/<video>` and put its lines in the reviewer's brief: `Script sha: <12 hex>`, `Claims sha: <12 hex>`,
`Revision: <git short sha>` and `Claims blob: <git blob id>` (the ledger as the reviewer is given it; `contract_check.py` lists the claims rows
edited after it). The reviewer copies the four lines to the top of the saved file, then a line `Score: NN/100, fact integrity PASS|FAIL`.
`contract_check.py` and `scripts/pre_albert.py` check the shas against the files now; `scripts/pre_albert.py` checks the verdict (85+ and
PASS; `contract_check.py` checks the fact review's verdict only), so a review stamped when it was saved, or of an older draft, is refused.
**Added 15 Dec 2026 (Spoken sha):** `versions.py stamp` now prints a fifth line, `Spoken sha: <12 hex>` (the sha of the spoken text alone). Put it in the brief too; the reviewer echoes FIVE lines (Script sha, Claims sha, Revision, Claims blob, Spoken sha) at the top of the saved file. This review judges the spoken text, so it stays current while the Spoken sha matches, even after a notes-only edit (header, Sources, Changes, picture notes) changed the Script sha; `pre_albert.py` prints which sha applied. Put your verdict on its own line: `Score: NN/100` and `Fact integrity: PASS` (or FAIL) at the start of a line; a re-run is appended and the last such line counts. Your fact-integrity line reads Sources, so the fact review still needs the full Script sha.
---
You are reviewing a YouTube narration script cold, as a first-time listener would hear it.

The file is `content/<video>/script.md` in the repo youtube-studio. Only the spoken text matters: anything in [square
brackets] is visual direction and is never read out. Ignore the Sources and notes. The spoken sentences, in order, are
also in `content/<video>/voice/lines.json` (field "text") if it exists yet (it is built after this review; if it is missing, read script.md only). A synthetic voice reads every word exactly as written.

Read `channel/RULES.md` (especially R10) and `channel/SCRIPT_FLAWS.md`. The flaws list is a list of known mistakes with
real examples. Check the script against every entry in sections A, B and C, and also look for new kinds of flaw.

Read the whole script in your head, start to finish, as one passage. Then find every place where a real presenter
would not say it that way, or where a sentence means something different from what it says:
1. robotic or stacked lines (A); more than one storyteller, or sentences that do not lean on each other (F12, V13);
2. AI-sounding writing (A);
3. meaning slips (B);
4. a script that contradicts itself (C);
5. story order and seams: time running backwards, a line that reopens a point the last line settled, "those" or
   "that" with nothing to point back to (B: M12-M14);
6. claims with no Sources line, links between facts that no source makes, one year's truth said as a rule (C: N13-N15).
7. what the ear hears: a phrase that can be heard as a slip, a spoken list whose items don't join, one firm with two
   names in a sentence, an action given to the wrong subject, a word naming the thing not the business, a chapter
   with no bridge from the last (A: F26; B: M15-M19). Read each paragraph aloud in your head as a listener would.
One fact said once per line: the same date or period said twice in a row ("fiscal 2026, the year to January 2026") is F29; the SAME FACT TWICE list of ai_tells must be empty.
Also run `python pipeline/qa/ai_tells.py content/<video>/script.md` and use its numbers (rhythm, openers,
self-answered questions, fake suspense, participial tails, AI-word density) as evidence, not verdicts. If an earlier
version exists, run `python pipeline/qa/fact_diff.py git:<old rev>:content/<video>/script.md content/<video>/script.md`
and confirm every listed change is intended and matches the Sources. Do not check facts on the web.
If you believe a fact is wrong, name the Sources line and say why; the author re-checks the source before changing
anything (a reviewer can be wrong: the pilot's first round failed a figure that the source showed was right).

Do not edit files. Report findings ranked worst first. For each one give:
- the exact sentence;
- the problem in a few words;
- the matching flaw ID from SCRIPT_FLAWS.md, or NEW;
- a label: REAL, cosmetic or safe-but-noted;
- a rewrite in natural spoken English that keeps the facts the same.
Then fill in the scorecard. Each criterion is scored 0-100 (0 = the worst case described, 50 = mixed, 100 = the best
case), and each score quotes the line that decided it:
1. Hook and promise: 0 throat-clearing or a roadmap; 100 a concrete noun in line 1, the click confirmed in 5 s, the main question nameable.
2. Story engine: 0 facts joined by "and then"; 100 every chapter turns, re-hooks between chapters, a midpoint flip, a planted ending.
3. Ear fit: 0 long, nested sentences, flat rhythm (CV < 0.35); 100 mostly one-breath sentences, varied rhythm, end focus, every sentence makes sense on its own.
4. AI-pattern load: 0 many tells from SCRIPT_FLAWS A; 100 isolated at most, no fake suspense, no false agency.
5. Specificity: 0 vague quantities and "experts say"; 100 named people, numbers and sources, arithmetic said out loud.
6. Ending: 0 a recap, a moral or "the future looks bright"; 100 it lands on a planted callback or consequence.
7. Fact integrity: PASS or FAIL only. FAIL if any fact, number, name, date or quote differs from the Sources or changed in a rewrite without a reason.
Overall = the mean of 1-6. **The script passes at 85 or more, with fact integrity PASS.** Below that, list the passages
to send back and which stage they go to (outline, draft or line edit). After three rounds of fixes, stop and send the
remaining issues to Albert instead of rewriting again.

End with the scorecard table and a two-sentence verdict. Keep the scored read under 1,000 words.

**Part 1, before the scored read (added 14 Dec 2026, process audit row 3):** an exhaustive sweep, one flaw class at a time
(SCRIPT_FLAWS A, B, C in order), listing EVERY instance with its line, not a sample: on video 2 three sampled rounds
scored 80/83/83 and a later sweep found 38 REAL, including the same repeated date in six places. No word cap on Part 1.
The showrunner attaches the outputs of `ai_tells.py` and `fact_diff.py` to your brief (you have no shell: never ask to run them); if they are
missing, stop with `MISSING INPUTS` (see the added paragraph below). Start your report with the four stamp lines exactly as the brief gives them (Script sha, Claims sha, Revision, Claims blob), then the score line. If the brief has none, say so in your first line.

**Stamp, missing inputs and who saves (added 14 Dec 2026, setup review):** the brief now comes from `python3 scripts/review.py launch <kind> content/<video>`; the report is saved with `review.py save`. Echo the stamp lines exactly as the brief gives them: SIX (Script sha, Claims sha, Revision, Claims blob, Spoken sha, Screen sha), then a `Scope:` line (full or changed-lines) and, for the viewer test, a `Brief sha:` line. If an attached tool output or file the brief names is missing, stop: write only `MISSING INPUTS: <what>` and give no score (`review.py save` rejects such a report). Never run a tool you cannot run: read the attached outputs. Write the report to the path in the brief and nothing else; `review.py save` rejects the review if any other file changed. A changed-lines review counts only as confirmation chained to a passing FULL review. Last line: `Suggestion: <one change to the process or tools that would have caught what you found, or none>`. The handoff note to the showrunner is six lines, at most 250 words; detail goes in the report file.

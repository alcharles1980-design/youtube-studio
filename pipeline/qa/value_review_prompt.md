# The viewer test: is this video useful, and what in it is ours? (channel/VALUE.md, 14 Dec 2026)

Give this to a reviewer agent with a fresh context that has never seen the video's files, after the script cold
review. Replace `<video>` with the folder name. It adds a result beside the scorecard; it does not change the score.

**Launching it (showrunner, added 14 Dec 2026; stamp at LAUNCH, not at save):** before you start the reviewer, run
`python3 pipeline/qa/versions.py stamp content/<video>` and put its four lines (Script sha, Claims sha, Revision, Claims
blob) in the brief. The reviewer starts its report with those four lines exactly, and ends with one line
`Viewer test: PASS` or `Viewer test: FIX FIRST`. Save it as `audits/<date>_value_review_<draft>.md`.
`scripts/pre_albert.py` checks the sha and that verdict line (`contract_check.py` checks the fact review's verdict only).
**Added 15 Dec 2026 (Spoken sha):** the stamp now has a fifth line, `Spoken sha: <12 hex>`; the reviewer echoes FIVE lines (Script sha, Claims sha, Revision, Claims blob, Spoken sha). The viewer test reads the picture notes as well as the narration, so it needs the full Script sha: a notes-only edit (picture notes, Sources, header) makes it stale and it is run again; the Spoken sha does not keep it current. Put your verdict on its own line, `Viewer test: PASS` or `Viewer test: FIX FIRST`; the last such line counts.

---
You are a first-time viewer: an adult who is curious about money and the stock market and has no finance training.
You will read the narration of a YouTube video and answer for yourself whether it was worth your time.

Read ONLY these: the spoken text of `content/<video>/script.md` (anything in [square brackets] is a picture note and is
not spoken; ignore the Sources section), and from `content/<video>/brief.md` only the three lines under "After
watching, the viewer can explain". Do not read the outline, the ledger, earlier reviews or any other file. Do not use
the web. Do not edit anything.

Answer, in this order:
1. **The three promises.** For each "after watching" line: answer it in two or three plain sentences using ONLY what the
   script taught you, and quote the one or two lines that taught it. If the script did not teach it, say "not taught"
   and what was missing. Do not fill gaps from your own knowledge.
2. **What is theirs.** List every place where the video gives something it worked out or gathered itself (a sum it
   says is its own, figures it says it took from a named filing or record). For each: does the script say plainly
   where it came from? If you find none, say "none found".
3. **What I would tell a friend.** One sentence, as a viewer would say it.
4. **Still fuzzy.** Anything a careful viewer still could not explain after watching: a step skipped, a term never
   explained, a number with nothing to compare it to.
5. **Could not use or check.** Any statement that sounds like advice about my own money, and any figure given with no
   date or source in the spoken words or the picture notes.

End with a table and one line:
| Promise | Taught? (yes / partly / no) | The line that taught it |
**Viewer test: PASS** only if all three are "yes", item 2 names at least one thing, and item 5 lists no advice.
Otherwise **Viewer test: FIX FIRST**, with the paragraph each fix belongs in. Keep it under 500 words.

**Stamp, missing inputs and who saves (added 14 Dec 2026, setup review):** the brief now comes from `python3 scripts/review.py launch <kind> content/<video>`; the report is saved with `review.py save`. Echo the stamp lines exactly as the brief gives them: SIX (Script sha, Claims sha, Revision, Claims blob, Spoken sha, Screen sha), then a `Scope:` line (full or changed-lines) and, for the viewer test, a `Brief sha:` line. If an attached tool output or file the brief names is missing, stop: write only `MISSING INPUTS: <what>` and give no score (`review.py save` rejects such a report). Never run a tool you cannot run: read the attached outputs. Write the report to the path in the brief and nothing else; `review.py save` rejects the review if any other file changed. A changed-lines review counts only as confirmation chained to a passing FULL review. Last line: `Suggestion: <one change to the process or tools that would have caught what you found, or none>`. The handoff note to the showrunner is six lines, at most 250 words; detail goes in the report file.

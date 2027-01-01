Reviewed: f72cba7bcc1cfe247a6f0674dc2db4cfbdf6e19f
Verdict: PASS
REAL findings: 0
Area: review-gates

Branch ops/status-autotick, `git diff origin/main...HEAD`. Local origin/main is e55ef6c339ccbb58fad960908137ff30ba025a11 and HEAD contains it. The readiness record for this commit exists. The work copy was only read; its git status was empty after every run.

| Finding | Label | Where | What |
|---|---|---|---|
| finding-1 | safe-but-noted | scripts/precheck.py:208 | An empty "Chapters" section passes when any other filled heading holds the word chapter |
| finding-2 | safe-but-noted | scripts/precheck.py:189, 238, 257 | Some non-answers still pass: "[the question]", "tbd", "n/a" in the brief; "?", "-", "..." in metadata |
| finding-3 | safe-but-noted | scripts/precheck.py:192-206, 254-261 | Some properly filled files are refused |
| finding-4 | safe-but-noted | scripts/pre_albert.py:168-169 | When the input list cannot be made, the record does not say so; a git timeout stops the command |
| finding-5 | safe-but-noted | scripts/pre_albert.py:121-139 | The record leaves out what lies outside the video folder |
| finding-6 | safe-but-noted | tests/test_precheck_placeholders.py, tests/test_pre_albert_record.py | Five of nineteen broken lines were not noticed |
| finding-7 | cosmetic | channel/ENGINE.md:249-250 | "Reads the templates" is the wrong wording; the quoted words are recorded nowhere else |

None of these gives a wrong result on a video in production, so none blocks.

## Part 1: the removal
- `git diff ae34d3d4..HEAD` takes the tool, its tests, the opening stage and their page lines out. What it adds: the kept-branch line, the session notes, the smaller pre-Albert test, and the placeholder tests in a renamed file.
- Searched every tracked file for the tool's name, "provable", the opening stage flag, the removed helper names and the removed test file. The only mentions left are the kept-branch line, which is meant to name them, and unrelated words (`local_sha` in the pre-push hook, "made_from" inside a test's name in tests/test_cloud_locks.py, the voice check's own opening stage, which main has).
- scripts/review.py, pipeline/qa/voice_check.py, pipeline/qa/text_fit.py, tests/test_speedup_precheck.py, all agent cards, channel/CHECKLIST.md and channel/CURRENT_RULES.md have no difference from origin/main. So the launch gate, the stamp rule and `--skip-precheck` are main's exactly.
- An opening review still needs the pictures-stage precheck, as on main. That stage has one new row, the unfilled-file check, because it includes the script rows. This is the only change an opening can meet.
- The kept-branch line is read correctly (full sha accepted); origin/ops/status-report is at that commit.

## Part 2: does it stall live work? No
Run with the real function on every video folder here and on the production branches' folders:

| Video | Result | Right? |
|---|---|---|
| Buffett, NVIDIA, SpaceX (this copy) | PASS | yes |
| SpaceX, next version (its own branch copy) | PASS | yes |
| Anthropic (opening stage) | PASS | yes |
| Credo | PASS | yes |
| Marvell | PASS | yes |
| Oracle | refused: brief, outline and structure fields are the untouched template | yes; its first gate is still open |
| Archived interest-rates Short | refused: empty title, no structure block | correct reading; the folder is archived, so nothing stalls |

The row belongs to precheck only, and so to review launches that need a script, pictures or render stamp. Engine, ship and session end do not call it. A stamp already earned stays valid.

## Findings

### finding-1 (safe-but-noted)
A needed outline heading counts as filled when any heading containing the word has text. On the real Anthropic outline I emptied "5. Chapters as scenes": PASS, because "11. What each chapter must make the viewer feel" has text. On Credo and Marvell an emptied "Chapters" passes through "Chapter detail", which is acceptable there. All other needed sections were caught when emptied, on all three. It takes a writer who deletes the template's own table and leaves the heading, and fresh readers read the outline at its own gate.
Fix: if any heading starts with the word, judge only those headings; use the looser match only when none does. Test: "Chapters as scenes" empty beside a filled "What each chapter must make the viewer feel" is refused.

### finding-2 (safe-but-noted)
Tried on real files, one field at a time.
- Brief, caught: blank, spaces, "<...>", "<fill this in>", "[...]", "...", "???", "-", "TBD", "TODO", "(later)"; blank, third-only-blank and "TBD" viewer questions.
- Brief, passes: "[the question]", "{question}", "tbd", "xxx", "n/a", "to be decided"; a title of "Brief: ...".
- Metadata, caught: blank, "TBD", "<x>". Passes: "?", "-", "...", "tbd", "[title]".
- Outline: single lines with "..." or nothing after the label pass once they differ from the template's line.
Main checked none of this.
Fix: one shared test of an answer for all three files: at least one letter or digit, not wholly inside one pair of brackets, and not one of tbd, tbc, todo, xxx, "to be decided", ignoring case.

### finding-3 (safe-but-noted)
Refused although filled:
- The template's instruction "Only if they left no usable words, write these two lines ..." left in place: refused for its `<why>`. A writer whose person did leave words has no reason to delete it. Shown on the Anthropic outline with those two lines added.
- An answer wholly in round brackets; an answer in bold on the next line; an answer after a blank line; a field written with "*" as its bullet.
- The optional "Our own research" line left as the template has it (from reading the rule and the Oracle result).
Each refusal names the line or field and takes seconds to fix; no real file has any of these.
Fix: skip the template's own instruction lines (those starting "- Only if") and their continuation; accept "*" bullets; let a bold line that is not one of the template's labels count as an answer; skip labels holding "(optional". Say in the message "delete the line if it does not apply".

### finding-4 (safe-but-noted)
`except (OSError, ValueError): read = []` leaves a record with no input lines and no reason. A git call that times out raises `subprocess.TimeoutExpired`, which is neither, so the command ends in a traceback before any check. That fails closed. Nothing reads the list as proof today.
Fix: `except (OSError, ValueError, subprocess.SubprocessError) as e: read = [f'- input list: not recorded ({type(e).__name__})']`.

### finding-5 (safe-but-noted)
The list holds content hashes, not only names; pictures and clips share one hash. On the Anthropic and SpaceX folders I compared it with the renderer's own input list, for the opening and for the full film: nothing missing. The only unlisted non-picture files are media.json and status.md, left out on purpose.
Not covered: the shared scene builder and render engine code, and a voice taken from the WORK folder or Hugging Face instead of voice/. The film's own inputs record names the voice used, with its hash, and pre_albert prints it into the record. The description claims only the video folder, so it is true.
Fix, when the status report is redesigned: add one hash over `versions.shared_screen_files` and copy the narration hashes from the film's record.

### finding-6 (safe-but-noted): missing tests only
I broke nineteen lines one at a time in a scratch copy: fourteen caught. Not caught, with right code today:
- the "still the template's line" comparison (other rules catch the same files, without the line number)
- the "empty field" line rule (same)
- a folder with no date in its name being held to the full rules
- pre_albert's main handing the list to `save_record`
- the newest cold and viewer reviews being listed
The fourth is worth a test: without it the wider record could vanish unseen.

### finding-7 (cosmetic)
The check reads the video's brief, outline and metadata, not the templates. The needed sections apply only to videos dated 29 December 2026 or later. The quoted words of the owner appear only in this heading, not in memory/CORRECTIONS.md.
Fix: "The script stage also checks that brief.md, outline.md and metadata.json are filled in: ..."; add the quote with its source to the corrections page, or drop it from the heading.
The line describes the tool. It asks for nothing the template and the quality standard do not already ask for, so it is not a new content rule.

## Checked and sound
- Tracked files: the unfilled-file check writes nothing; precheck writes only under the git-ignored WORK/precheck. pre_albert writes its record under audits/ as on main, only when it is run for a film; no check, session end or ship runs it.
- The record's "stamp Script sha" lines cannot be taken for a review's stamp: the reader wants the line to start with "Script sha", and reviews are found by file name.
- The list is taken before the checks run, and audits/ is left out, so a second run gives the same list.
- Template with Windows line ends, wider or tighter table bars, or ticked boxes: still refused.
- `python3 scripts/state.py check`: current. `python3 scripts/rules.py check`: current.

## Tests run (one at a time, low priority)
test_pre_albert_record 1 passed; test_precheck_placeholders 3 passed; test_speedup_precheck 4 passed. The whole suite was not run. pre_albert was not run end to end on a real film.

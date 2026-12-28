# MEMORY.md — what the team has learned (durable only)

One line per learning, dated, newest at the bottom. Leave out task status; that goes in sessions/.
Older dated automatic lines roll to `memory/ARCHIVE.md` when this file nears 150 lines (`scripts/learn.py`): read it too. Albert's own words: `memory/CORRECTIONS.md`.
The trading template's data gotchas (PostgREST 1,000-row cap, Alpaca pages, options trades, pg_sleep with pg_net) are in `memory/ARCHIVE.md`: no youtube-studio code calls those services (checked 17 Dec 2026).

## Mistakes not to repeat
- Fixing two of three call sites. Grep all of them first.
- Asserting a cause before reading the logs.
- Treating passing build or parity checks as proof that a feature works.

## Learnings
<!-- archivist appends here -->
- 2026-12-11 · faster-whisper: pass a 16 kHz wav, not mp4 (14 Dec: PyAV can fail with 'metadata_errors'; decode with soundfile) · Kie.ai 'Credits insufficient' = top up or lower resolution
- 2026-12-11 · Seedance/Wan drift on colour and camera angle (state both early); Wan 2.2 5B suits slow prep shots, Seedance the hero shots

## Learnings (auto)

- A fix can undo older fixes (pilot draft 4 brought back N7, N9, N10, F7; v5, 4 more): after any rewrite run ai_tells KNOWN-WRONG and re-read SCRIPT_FLAWS' Wrong examples.
- Test docs by cold start: a fresh agent planning a NEW topic from the repo found a crashing voice job and Buffett text baked into the shared render engine that passing checks never showed.
- A cold reviewer can be wrong on a fact (the $10,000 "fail" was the old note's error): re-check the source before changing the script, and say which was wrong. The same scorecard still caught 8 real slips our earlier passes missed.
- A take can say the right words badly, and a text-only listen check misses slurred words and squeezed endings: check Whisper's word confidence and the ending pitch, not just the text (v5: slurred 'Risks', squeezed 'railway').
- QA of a render: freezedetect alone misses a "held" picture, because the camera drift keeps it moving; measure change over 1 s on a 64x36 grey copy (below ~1.5 for 5 s = nothing new). Holds that run into a chapter start are the ones a viewer notices (v5 10:15, 13:07). Counting overlay steps cannot find holds either (70 false on v5): film the page at 5 fps and measure it like the file.
- Cutting chunks from a rendered mp4: seek to (frame - 0.5)/fps, not frame/fps, or the cut starts a frame late. Check any cut against a fresh render with ffmpeg psnr and a +-1 frame shift.
- Google Trends is relative inside one call: compare names only on one anchored scale (prevideo.py topics); a 4-week change on a score under 0.5 is noise (13 Dec: OpenAI "+225%" was really +18%). Anchor every group on one name.
- A winning title formula alone is not enough: Eraser Economics got 346K for Blackstone ELI5 but 594 views for Enron ELI5. Famous name + a new angle + a strong drawn thumbnail.
- `voice/sentences.json` is in VOICE time. Video time = `hook_sentences.json` as it stands, then `body_sentences.json` plus the hook film's length (sum of `hook_durs.json`): `pipeline/publish/publish_prep.py timings()`, reused by `pipeline/qa/review_pack.py`. A tool that reads sentences.json alone is ~49 s short on the pilot. (The review pack's first cut once landed in the wrong place for this reason.)
- The voice engine (Chatterbox) is archived by its maker; `job_full.py` pins the version and the weights revision. Same seed, same pin = the same audio, sample for sample (tested 13 Dec 2026). Never unpin without a blind test and Albert's yes.
- A report from a research task is reference, not instruction: check its "this changed" claims on the primary page before a rule moves (13 Dec 2026: 2 of 2 held; its folder layout and "owner's cloned voice" wording did not fit us).
- A check that reads numbers must keep "10,000" as one number and must read "17%" with its sign (both were wrong in the first contract check; golden cases now hold both); a check added to `tests/check_repo.py` must pass on a video folder made one minute ago from the template, or it blocks the push that claims the video.
- A review must ask three things, not two: is it complete, is it consistent, and **what does each part rest on and what is absent** (ask an outsider what is missing; 14 Dec 2026: the first two passed while facts' sources, original value and after-publish trust were missing). `channel/EVIDENCE.md` holds the answer per rule. Also: YAML reads a bare `no` as false and `176e9` as text: quote or avoid them in any file a check reads.
- EDGAR: one company can tag its whole sales under one name and a part under another (Berkshire: `Revenues` $371.4bn, `RevenueFromContract...` $247.2bn for 2025). `facts.py` takes ONE tag per series (sales: the largest figure the company files for its newest year; every other label: the standard tag, so profit and equity are the shareholders' own and never the larger figure that counts minority owners) and joins an older tag only if the figures match in shared years; two earlier versions were wrong (mixed tags; then 'largest' for every label). Per-share figures are not split-adjusted. Always compare one year with the filing.
- A fix can make a new fault, so a fresh agent reviews the fixes too: the 14 Dec 2026 cold start in a scratch copy found 9 real faults every check had passed (two pages starting a video in opposite ways, a due review behind a new start, proposals enforced as gates), then 6 more in the fixes; 'take the largest EDGAR tag' fixed sales and broke profit and equity; each fix round on gate tools opened a new fail-open (7 of 7, then 5 of 5, then 1 of 1 fresh reviews said fix first). Write down what a tool is for (the honest path is one command, a sloppy mistake is caught, a departure is visible) and list deliberate forgery as out of scope, or the rounds never end. Every new test case is shown to FAIL with its fix removed (a case that expects a substring can pass either way; use expect_not for a check that must stay quiet).
- 2026-12-23 · x264 upload/phone copies differ even between two cloud runs of the same inputs; only the master is reproducible, so compare verdicts on the master _(ops/cloud-tail, claude-opus-5-5)_
- 2026-12-23 · a retrieval score on questions the builder has seen proves nothing; keep the unseen set outside the repo and score it from the main chat _(ops/rules-kb, claude-opus-5-5)_
- 2026-12-23 · after merging main, re-check every rule main added for plain-worded supersession of older rules and for DECISIONS line pointers in CORRECTIONS _(ops/rules-kb, claude-opus-5-5)_
- 2026-12-23 · the retro must be the last commit before ship; cost rows from a cloud suite land after it, so write the retro after collecting the suite _(ops/rules-kb, claude-opus-5-5)_
- 2026-12-23 · a new R rule needs its CHECKLIST companion line to appear in CURRENT_RULES and stage views; avoid naming another rule id in that line or the KB attaches it there _(ops/r20j-fix, claude-opus-5-5)_
- 2026-12-23 · after any merge of main, check memory/MEMORY.md for dated lines also in ARCHIVE.md or listed twice (merge=union); a check for this belongs in check_repo _(ops/cloud-tail, claude-opus-5-5)_
- 2026-12-23 · ops/fix_rounds.csv is not merge=union, so every merge of main that brings a review row conflicts there; rebuild it as main's rows then the branch's _(ops/memory-union, claude-opus-5-5)_
- 2026-12-23 · a test suite at push time on a small shared machine multiplies with every parallel builder: gates belong on GitHub, not on the workspace _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · before launching parallel builders, name every shared resource they contend for and fix it first (docs/PARALLEL_PREFLIGHT.md) _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · a move-it-to-the-cloud plan lists EVERY step with where it runs and a written reason for each one left local, so nothing is missed until the owner asks _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · the old plan capped builders at three instead of removing the cause: remove the cause _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · check a claim against the code before telling builders (the main chat said GitHub tests every push; it tests only open change requests) _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · never write a bare rule id in a test comment: rules.py attaches the file to that rule _(ops/failure-ladder, claude-sonnet-5-6)_
- 2026-12-23 · A bare rule id in a test comment (a review name followed by the id of a content flaw) made scripts/rules.py attach the test to that rule: stale rules view, GitHub red. Name findings in words in tests. _(ops/ci-apt-cache, unknown)_
- 2026-12-23 · Under set -e a retry written as its own statement is skipped when the command before it fails: write (first || true; retry). _(ops/ci-apt-cache, unknown)_
- 2026-12-23 · The local pre-push test run took 20 to 40 minutes with three pushes at once on 2 CPUs; GitHub tests only branches with an open change request. _(ops/ci-apt-cache, unknown)_
- 2026-12-24 · a test that reads the real repository also reads what only CI has (every remote branch fetched): a page with one line per item needs a cap tested on fixtures with many items, and a CI-only failure is reproduced in a shared clone with all of origin's branches fetched _(ops/pm-report-cap, unknown)_
- 2026-12-24 · OUT OF DATE once ops/lease-merge-scope is on main (then a merge needs leases only on files whose merged version is not main's: docs/AGENTS_PARALLEL.md, "Merging main"): a merge of main that conflicts runs the lease hook over every file main changed and is refused: first set the conflicting record pages back to the merge base in their own commit, merge cleanly, then re-add your rows after main's _(ops/picture-cache, unknown)_
- 2026-12-24 · cloud_checks.py suite --shards 4 puts 194 test files in one job and it cannot finish inside the job time limit; the default 8 jobs is the suite _(ops/failure-ladder, unknown)_
- 2026-12-24 · A page sentence that says an owner decision is in force before the tools do it failed review twice; write NOT IN FORCE until the tool change lands, and test that the pages say the same thing _(ops/failure-ladder, unknown)_
- 2026-12-24 · A test label shaped like a key (the parity sample's chunk name in tests/test_cloud_fast.py) tripped the secret scan on an already pushed commit; history is not rewritten, so it needed one exact fingerprint in .gitleaksignore: name test labels so they do not look like keys _(ops/film-fast, unknown)_
- 2026-12-24 · A stubbed _sleep made a wait loop spin for ever and hung a test: a stub for a wait must advance the fake clock _(ops/film-fast, unknown)_
- 2026-12-24 · The ship stopped at preflight because the builder wrote no retro: the builder's hand-off list must include the retro line, or the shipper writes it before the first ship start _(ops/film-fast, unknown)_
- 2026-12-24 · A lock that is busy must hold the launch, not let a second paid launch through (review 1,: every 'could not take the lock' path is a refusal _(ops/film-fast, unknown)_
- 2026-12-24 · GitHub's secret scan runs gitleaks' default rule generic-api-key, which the local hooks do not: a made-up test label quoted in a retro and in a saved review report passed the local push and failed GitHub's run. Never quote a key-shaped literal in a retro, a report or a commit message: say the label and give file and line _(ops/film-fast, unknown)_
- 2026-12-24 · agents.py register run by a builder from its own work copy needs AGENT_ID=<its id> set, or it is refused as the chat folder _(ops/problem-register, claude-sonnet-5-6)_
- 2026-12-24 · Re-running learn.py after setting processed.txt back to the merge base appends the CORRECTIONS lines a second time: restore memory/CORRECTIONS.md before committing _(ops/problem-register, claude-sonnet-5-6)_
- 2026-12-24 · A guard over a record file must read every field with its type: a half-typed record was read as dead and its lock removed; cannot tell means keep _(ops/stall-monitor, unknown)_
- 2026-12-24 · A command printed for later pasting is checked only when printed: make the command itself unable to launch (YS_PAID_JOBS=off), do not rely on the state at print time _(ops/stall-monitor, unknown)_
- 2026-12-24 · A test that builds its fixture from the same record it matches hides a format gap (12 characters stored, 40 sent by GitHub) _(ops/stall-monitor, unknown)_
- 2026-12-24 · Before adding anything that runs unattended or can e-mail the owner, count how often it would fire on a normal day, not only whether each alert is correct _(ops/stall-monitor, unknown)_
- 2026-12-24 · A frozen area that cannot push is thawed by the redesign route (reviewed page, approval file naming the page's sha256, fix_rounds.py redesign): do not save FAIL reports of another change under that area _(ops/stall-monitor, unknown)_
- 2026-12-24 · Each fix round brought one new flaw, and round four's finding was round one's come back because a later fix dropped the earlier guard: from the second fix round on, every REAL finding of every earlier round needs its own named test _(ops/review-learning, unknown)_
- 2026-12-24 · Identity or order taken from something that can change (a file name, a file time, row position) failed three times; the reviewed commit and git ancestry cannot be typed or reordered _(ops/review-learning, unknown)_
- 2026-12-24 · Two numbers went to the owner before a second reader had recounted them and both were wrong: a figure is reported only after an independent recount, or with its known gap stated _(ops/review-learning, unknown)_
- 2026-12-24 · A builder stopped at a permission prompt while the owner was away: the main chat stopped it and did the mechanical hand-off itself _(ops/review-learning, unknown)_
- 2026-12-24 · The old round counter (scripts/fix_rounds.py table_rows) splits a table row on every bar, so an example row quoted inside a cell made a safe-but-noted finding count as REAL: after review.py save code, compare the count it prints with the report's own REAL findings line before committing _(ops/review-learning, unknown)_
- 2026-12-24 · A budget for a pseudo-video with no end date fills up for good: give a recurring kind of spend a line per calendar month, counted the way the month budget is counted _(ops/test-budget, unknown)_
- 2026-12-24 · A month taken from one clock (the Eastern day) and compared with stamps of another (UTC) leaves hours at each month end in which finished spend is in no total: take the month from the clock that stamps the rows _(ops/test-budget, unknown)_
- 2026-12-24 · A reader that returns no rows for a missing file, or 0 for a cell it cannot parse, is fine for a status line and fails open in a guard: the guard needs its own strict read that names the file and the row _(ops/test-budget, unknown)_
- 2026-12-24 · A scratch repo in a test must hold the files a real work copy always has (the tracked ledger with its header), or a stricter guard breaks the fixture, not the code _(ops/test-budget, unknown)_
- 2026-12-24 · A guard added to a script that test fixtures copy alone (scripts/engine.py) must not import from a folder the fixtures do not copy: the pre-push run showed 12 engine and state tests red for a missing pipeline/spend_guard.py; the one rule now lives in the engine and the money guard asks it _(ops/test-budget, unknown)_
- 2026-12-24 · Values made safe where settings are loaded must carry their problems with them: checking the already replaced figure again downstream reported the stand-in 0, not the bad value _(ops/test-budget, unknown)_
- 2026-12-24 · max(0.0, nan) is 0.0 in Python: check a figure is finite before any clamp _(ops/test-budget, unknown)_
- 2026-12-24 · A check that strips a cell and an adder that does not are two readers: normalise the row once and hand that row to every sum _(ops/test-budget, unknown)_
- 2026-12-24 · A grid harness that calls the readability check itself hides that the entry under test lacks it: the test must call the entry bare _(ops/test-budget, unknown)_
- 2026-12-24 · A test case that passes None for a path falls back to the real file: the type grid wrote two rows into the real ledger until the writer took the guard's own path; a test of writers should check the real file is unchanged _(ops/test-budget, unknown)_
- 2026-12-24 · A weakening that stays green is one of three things: a missing test, a check nothing needs (take it out), or a change that alters nothing (pick another) _(ops/test-budget, unknown)_
- 2026-12-25 · A video name with a space after it lands on the video line but the adder finds none of its rows, so its budget reads 0: refuse a padded name where the name enters the guard _(ops/test-budget, unknown)_
- 2026-12-25 · A command that falls through to its default action when a word is missing (tooling_spend.py add x printed the total, exit 0) hides the mistake: anything it does not know is a refusal _(ops/test-budget, unknown)_
- 2026-12-25 · A hand-made list of guards misses guards: generate the list from the diff with the syntax tree (every if, except, compare, default, strip and return on an added line) and edit each one in a sandbox _(ops/test-budget, unknown)_
- 2026-12-25 · A package directory a sandbox user cannot read imports as an empty package: a stand-in must be chosen by asking for the name (from x import Name), not by import x _(ops/test-budget, unknown)_
- 2026-12-25 · A message that names a file must take the name from the constant the reader uses, never from a second literal _(ops/test-budget, unknown)_
- 2026-12-25 · A detached run dies when the machine shuts down after the last turn: long runs go in resumable chunks with one result file and marker each _(ops/test-budget, unknown)_
- 2026-12-25 · This workspace shuts down a few minutes after the last agent turn ends: a detached local run with no live turn dies; keep local runs inside a live turn in bounded waits _(ops/test-budget, unknown)_
- 2026-12-25 · A new workspace's money guard under-counts: job records of the old workspace are gone; read the true month figure from Hugging Face billing before the first paid run _(ops/test-budget, unknown)_
- 2026-12-25 · ship preflight found three things only at the end: a remote branch turned 8 days old (pm REAL), an inbox id without a claim, finding files counted as code after the review: run ship.sh --preflight-fast BEFORE the counted pass, not after _(ops/test-budget, unknown)_
- 2026-12-25 · tests/test_c9_clean_tree.py runs 440 to over 600 s on GitHub (244 s on an idle 2-CPU box): at 600 s it turned four runs red in a row; split it _(ops/test-budget, unknown)_
- 2026-12-25 · The money guard lets only pipeline/cloud_checks.py book on repo-checks, so a scratch mutation launcher is refused there: never relabel a launcher to get past it; run the guard table through safe_run until cloud_checks has a mutation mode (learning/PROBLEMS.md P47) _(ops/push-fast)_
- 2026-12-25 · a fallback that is weaker than the check, taken in silence, is a fail-open: a hook refuses what it cannot do, and each guard is tested by the words of its own refusal _(ops/push-fast, claude-sonnet-5-6)_
- 2026-12-25 · a new test is run once before it is pushed: an unrun test cost a round of 10 paid runs (the files it planted were untracked, which the scan does not read) _(ops/push-fast, claude-sonnet-5-6)_
- 2026-12-25 · Two tools that judge one commit with different job programs write the same result path on the dataset: the later job writes over the earlier one's result.json and the earlier run reads as 'left no result' (P50). Each job now also sends runs/<tag>.json. _(ops/cloud-gate-core, unknown)_
- 2026-12-25 · A lease rule for a merge must compare the merge RESULT with main, not the files staged against HEAD: undoing main's change stages nothing _(ops/lease-merge-scope, unknown)_
- 2026-12-25 · A commit that origin/main contains is not a version of main: only its first-parent line is _(ops/lease-merge-scope, unknown)_
- 2026-12-25 · Labels like M2 in a test file make scripts/rules.py list that test as the check of rule M2 and CURRENT_RULES.md goes stale _(ops/lease-merge-scope, unknown)_
- 2026-12-26 · In a merge, an exemption that compares a file with HEAD compares with the wrong side; and a file that ends up as main's copy can still have lost the branch's own append-only rows _(ops/lease-merge-scope, unknown)_
- 2026-12-26 · a thread pool sized by the host's core count inside a Hugging Face job runs out of processes (cannot fork): fix the worker count, and require the unchanged copy to be GREEN before reading any weakening as red _(ops/lease-merge-scope, unknown)_
- 2026-12-26 · tests of an append-only file added by example leave holes each review round: build the grid {commit kind} x {every way the file can differ} from the start _(ops/lease-merge-scope, unknown)_
- 2026-12-26 · a machine that runs many test processes must reap orphans and re-check the unchanged copy after the rows, or red rows prove nothing _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · chain a commit on the test's own exit code, never on a grep of its output _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · A mutation job over about 125 mutants passes its own 1650 s guard on a cloud machine: split so each job has about 110, and print the line each 'drop statement' mutant really removed before classing a survivor. _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · bash /home/claude/safe_run.sh --make takes a commit from the main clone: pass the full id of the work copy's commit, not HEAD. _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · Removing a test file that an earlier Fixes commit of the same branch changed fails scripts/failfirst.py (test on HEAD: the test file is not there): run it before deleting test files, and move the regression tests rather than drop them. _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · A scratch copy for a break run needs channel/, sessions/costs.csv, its own git repo and a TMPDIR outside it, else the unchanged copy is red _(ops/cloud-gate-core, unknown)_
- 2026-12-26 · The dataset takes 128 commits an hour and a check job makes 2: a large break run plus a gate needs the count of the last hour first _(ops/cloud-gate-core, unknown)_
- 2026-12-27 · a test that hashes what the code does today is not a check: expected values are written from the spec, rule named _(ops/cloud-gate-core, unknown)_
- 2026-12-27 · an interrupt test must raise at the n-th call only; a hook that always raises is re-raised by a later call and hides the site that swallowed it _(ops/cloud-gate-core, unknown)_
- 2026-12-27 · A claim that an edit changes nothing needs a scenario that runs the edited line and gives it another value; a scenario comparison alone called five real differences equal _(ops/cloud-gate-core, unknown)_
- 2026-12-27 · A sum made from run records reads the stage last written, which is behind for jobs the command did not read: count only from what was just read _(ops/cloud-gate-core, unknown)_
- 2026-12-28 · Automatic voice checks prove words and timing, not sound: echo and breaths passed every check; only his ear found them _(video/spacex-v5-script, unknown)_
- 2026-12-28 · An unquoted heredoc in the shell drops every backticked name: quote it _(video/spacex-v5-script, unknown)_
- 2026-12-28 · A merge that joins two append-only files can put rows in the middle: write main's file first, then the branch's rows, before the first cloud run _(ops/ci-image-v2, unknown)_
- 2026-12-28 · Fixes: trailers need the report's name (report:R1); a bare R1 in a pushed commit cannot be corrected, only a clean branch _(ops/ci-image-v2, unknown)_
- 2026-12-28 · A Fixes: trailer is a claim that a new test fails without the fix: a data repair proven by an existing test names the finding in the text, not in the trailer _(ops/ci-image-v3, unknown)_
- 2026-12-28 · Hugging Face's log client splits lines at U+0085, U+2028 and U+2029 and then reads nothing: take them out of anything a job prints _(ops/check-results-by-log, unknown)_
- 2026-12-28 · A reviewer scanning hundreds of job logs uses up the hub's request limit and slows a running gate: say so in the brief _(ops/check-results-by-log, unknown)_
- 2026-12-28 · Keep the slowest test (test_c9_clean_tree.py) out of a change: a changed test is repeated ten times under a 300 s limit and it needs 233 s or more _(ops/ship-faults, unknown)_
- 2026-12-28 · Run a new timing test ten times on a quiet machine AND under load before its first review: a stand-in that is not really used can pass by luck _(ops/first-look-v2, unknown)_

## Corrections from Albert
- In `memory/CORRECTIONS.md`: part 1 his exact words (each with its source), part 2 what he said in our words, part 3 what did not come from him. No working lesson is kept there; those are above.
- 2026-12-23 · a library with no client timeout and its own thread pools (huggingface_hub upload without hf_xet) cannot be bounded by a thread in the caller: run the call in its own process and kill it at the limit, and test a silence at every stage of the protocol, not only the first _(ops/picture-cache, unknown)_
- 2026-12-23 · a command that may pass 10 minutes (uncached build.py on SpaceX: 538 s) must be run in the background from the start _(ops/picture-cache, unknown)_
- 2026-12-23 · the upscale is in pipeline/render/engine/paths.py and the depth layers in pipeline/imagery/depth_motion.py; a cache that places files and stamps before them needs no change to either _(ops/picture-cache, unknown)_
- 2026-12-23 · a test docstring or comment that names a review finding like a review row id is read by scripts/rules.py as a flaw id and lists that test as the check in channel/CURRENT_RULES.md _(ops/picture-cache, unknown)_
- 2026-12-23 · a content-addressed cache needs its own entry layout in the key and an exact file-set check on read, or old entries are trusted after a layout change _(ops/picture-cache, unknown)_
- 2026-12-23 · huggingface_hub 2.x raises LocalEntryNotFoundError, a subclass of EntryNotFoundError, when the network is down or times out: treat only RemoteEntryNotFoundError as a file that is not there, and make the test fake raise the real classes _(ops/picture-cache, unknown)_
- 2026-12-24 · A read of the hub that fails or answers without labels is not a no: it must leave the run open _(ops/check-results-by-log, unknown)_
- 2026-12-24 · A fake service must answer as the real one does (error class, status, what an uncommitted job leaves), or no test can see the fault _(ops/check-results-by-log, unknown)_
- 2026-12-24 · Cost rows and the board are committed together after a merge of main, or the next suite fails on a stale board _(ops/check-results-by-log, unknown)_
- 2026-12-24 · The newest run of a check is the one launched last (time in its run tag), not the record written last: a job taken over from the hub gets now as its record time _(ops/check-results-by-log, unknown)_
- 2026-12-24 · huggingface_hub returns a file already on disk when the hub cannot be asked: pass force_download when the answer must be the hub one _(ops/check-results-by-log, unknown)_
- 2026-12-24 · A test whose fake crashes can pass for the wrong reason: assert the error class, and break the guarded line once _(ops/check-results-by-log, unknown)_
- 2026-12-24 · A wider guard added later can hide an inner one: assert which limit fired, not only that the command ended _(ops/check-results-by-log, unknown)_
- 2026-12-24 · a command chain that ran on after a refused commit started a mutation run on the old commit: stop on a non-zero commit before anything else _(ops/check-results-by-log, unknown)_
- 2026-12-24 · weaken a guard only in the safe_run copy as nobody, never as root or in a git worktree (rule 47) _(ops/check-results-by-log, unknown)_
- 2026-12-24 · a mutation table must name the test that asserts the guard: two guards mapped to the wrong test read as unproved, one had no test at all _(ops/check-results-by-log, unknown)_
- 2026-12-24 · snapshot_download answers an unreachable hub with the local folder as it is: fetch the listed files one by one with force_download _(ops/check-results-by-log, unknown)_
- 2026-12-24 · a corner named as not expected in practice is not a guard: make it fail closed before handing off _(ops/check-results-by-log, unknown)_
- 2026-12-24 · an --again call that launches nothing can still print a verdict (the run ended inside the call): say whose verdict it is _(ops/check-results-by-log, unknown)_
- 2026-12-24 · a reader of printed advice is only proven on the lines some test shows it: run every mode's full verdict through it once _(ops/check-results-by-log, unknown)_
- 2026-12-24 · one long hold of a shared test slot blocks everyone: split sweeps into parts under 15 minutes that leave a done-mark and can be resumed _(ops/check-results-by-log, unknown)_

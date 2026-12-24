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
- 2026-12-21 · cloud and local chunks match only when local films with the same pinned playwright (render_env.json); ~/.venvs/render holds 1.66.1 and chunks.render_python() picks it _(ops/hf-phase1, unknown)_
- 2026-12-21 · A source-window test (render_video 900 chars) broke when a loop grew: widen windows or keep edits short _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · Test the cap through run() on a raw api with literal numbers and keep the mutations in the test file; fakes must return 404 or the wedge path is never tested _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · huggingface_hub 2.7 transport errors (httpx2) are not OSError: classify by module _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · findings_A.md counted 2 hits from other channels (12 Dec WSJ, More Perfect Union) as breakouts with no ordinary videos of their own; same-channel only, big-number hook is 4/7 against 3/10 _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · Merging main brings main's media into the index and the pre-commit media check blocks the merge commit as if the branch added them; check git diff --cached --diff-filter=A origin/main, then --no-verify with the reason _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · Main added two single-coder SpaceX rows to videos.csv; compare A after the merge gives 11 against 11, so findings_A.md no longer matches a re-run _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · agree --write replaced the earlier round's reliability.json: a round-based record must append; judging on the last round alone hid that chapters fails pooled (21/28) _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · Resolving lesson files in a merge by keeping both sides duplicated lines and reopened done ideas: take main's side, then append only the branch's new lines _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · Calling every gap in a findings table a lead ignored the tool's own lead rule (2x agreement tolerance, 30 points); read the Reading column before grading _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · A reliability rule picked after seeing the counts must say so and what the alternative would change _(structure-study-A, claude-opus-5-5)_
- 2026-12-21 · Seven review rounds on the cloud orchestrator each found a new double charge; patching cases did not converge, so the cloud path was switched off and rewritten minimal (ops/hf-cloud-v2) _(ops/hf-phase1, unknown)_
- 2026-12-21 · A branch passed its own tests and preflight yet broke every local hook film (preloadFor undefined): only a real smoke film caught it; tests/test_local_render_smoke.py now films a real hook _(ops/hf-phase1, unknown)_
- 2026-12-21 · Full exhaustive state tests left ~24 GB of /tmp folders; tests must clean up their own temp dirs _(ops/hf-phase1, unknown)_
- 2026-12-21 · A full test run once wrote 600 MB per 30 s of temp files and nearly filled the disk; tests now clean per scenario with a size guard, and check_repo refuses under 6 GB _(ops/hf-phase1, unknown)_
- 2026-12-21 · The real hub rejects label key 'label' (Invalid key in record); fakes cannot know the hub's key rules: run the real smoke before trusting a launch path _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · Local and cloud chunks differ only by x264 thread count (3 vs 34): bit-identical when the thread count matches; pin it to make parity exact _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · SUPERSEDED (the line above is wrong, kept as written): threads alone were not enough; the sandbox ffmpeg launcher's veryfast partitions, stitchable and faststart also differed. See i437, i438, i439 and R20u / R20v: the whole encode is named in shoot.py and local / cloud chunk files are now byte-identical _(ops/hf-cloud-v2)_
- 2026-12-21 · This sandbox's /usr/local/bin/ffmpeg launcher changes x264 defaults (veryfast partitions, stitchable); name every encode option in the command and compare decoded frame hashes, not bars _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · Frames equal is not files equal: the sandbox ffmpeg launcher adds stitchable and faststart; name them and compare sha256 of the files; pin the cloud ffmpeg/x264 versions and check them per job _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · One chunk key must mean one encoder: compare versions as whole tokens, put the local ffmpeg and x264 builds in the key, refuse the cloud when local is not the pin _(ops/hf-cloud-v2, unknown)_
- 2026-12-21 · A clean three-way merge of an engine file can still be wrong: shoot.py merged without conflict but kept the old window._pre wait that main's per-chunk preloadFor replaced (test_chapter_loading caught it); take main's engine files unless the video-specific change is outside the changed lines. Use main's sync commit (5cddbff6) as the merge base, not the branch's old merge base: 78 conflicts became 20. _(video/spacex-v4-pub, unknown)_
- 2026-12-21 · Tests passed locally but failed on the GitHub runner: test_card_overlap read system font paths and test_r18_imagery_tools imported playwright; a test that needs a browser or a system font must use the repo's bundled fonts (env/fonts) or return early when the library is missing, and a local-only pass is not CI. _(video/spacex-v4-pub, unknown)_
- 2026-12-21 · A mutation can survive because another check fails with a similar message: assert on the guard's own words (test_failfirst, 'no test'). _(ops/quality-system, unknown)_
- 2026-12-21 · preflight-fast does not run test_clock_use or test_card_ownership: run the test files before calling a tooling change done. _(ops/quality-system, unknown)_
- 2026-12-22 · A Fixes: line separated from the last trailer paragraph by a blank line is silently ignored by failfirst _(ops/quality-system, unknown)_
- 2026-12-22 · Adding a new failure code or a None result needs every caller read: falsy reads as pass _(ops/quality-system, unknown)_
- 2026-12-22 · tests that read live repo files (inbox, branches) or count report lines fail on a calendar date with no code change; test every date-driven check with the clock faked forward _(ops/main-date-break, unknown)_
- 2026-12-22 · a rebase over a re-dated evals/INBOX.md clashes on row ids; resolve by keeping main's rows and renumbering only the branch's new rows _(fix/spacex-v4-pack, unknown)_
- 2026-12-22 · parallel reviewers on one machine must use unique /tmp folder names; one deleted another's /tmp/rv2 mid-run _(ops/agent-leases, unknown)_
- 2026-12-22 · identity by folder and AGENT_ID stops honest mistakes, not an evasive agent _(ops/agent-leases, unknown)_
- 2026-12-22 · costs_row in gpu_images.py had one video's branch as its default, so every other video's picture and depth jobs would have been charged to it; a log row takes the branch from cloud_render.branch_of and names the video folder _(ops/hf-phase2a, unknown)_
- 2026-12-22 · A merge can put back into memory/MEMORY.md lines main had already moved to memory/ARCHIVE.md; learn.py then archives them a second time: diff ARCHIVE.md for duplicate lines after learn.py _(ops/hf-cloud-v2-off, unknown)_
- 2026-12-22 · The cloud_render tests use a fake hub but start() checks the real local ffmpeg and x264 against render_env.json: on a machine or CI image with another ffmpeg build they fail; stub or update the pin when the runner image changes _(ops/hf-cloud-v2-off, unknown)_
- 2026-12-22 · a test that re-runs the whole suite inside itself grows past its time limit as tests are added _(ops/agent-leases, unknown)_
- 2026-12-22 · a merge with merge=union on costs.csv can interleave rows and duplicate CRLF lines; append-only test catches it _(ops/hf-cloud-v2-off, unknown)_
- 2026-12-22 · Tesseract on a whole picture misses drawn lettering: BONIK reads only at half size; CONRT, I-LET, HAREK need each text row found, straightened and read several ways (pipeline/qa/ocr_check.py) _(ops/picture-checks, claude-sonnet-5-6)_
- 2026-12-22 · A browser measurement that reads the page before images decode differs between runs: await img.decode() after every render() _(ops/picture-checks, claude-sonnet-5-6)_
- 2026-12-22 · A measurement's staleness hash must cover every input (voice/*.json, visuals data), and the pictures pack measures a copy whose timing files it rewrites _(ops/picture-checks, claude-sonnet-5-6)_
- 2026-12-22 · GitHub's runner has no numpy: modules a guard test imports must not need it at import time _(ops/paid-job-guard, unknown)_
- 2026-12-22 · Flipping a config default that was read by every render mode would have refused --stills, --opening and drafts: apply a default only to the mode it is for, and refuse --path=x so an unread flag cannot send paid jobs _(ops/cloud-on, unknown)_
- 2026-12-23 · A default chosen only under one flag (--chunks) left the plain full render filming locally; test every argv form that reaches the expensive path _(ops/cloud-on, unknown)_
- 2026-12-22 · The workspace restarts and kills long local jobs: run heavy checks of a pushed commit with pipeline/cloud_checks.py (docs/CLOUD_CHECKS.md) _(ops/cloud-checks, unknown)_
- 2026-12-22 · A cloud job that runs repo code takes HF_TOKEN out of the environment first; only the media fetch and the upload get it _(ops/cloud-checks, unknown)_
- 2026-12-22 · auto-merge without a required check merges at once: ship enables it only when main requires the gate job _(ops/fast-ship, unknown)_
- 2026-12-22 · branch protection refuses a bot that pushes to main (archive-session): grep workflows for git push before protecting a branch _(ops/fast-ship, unknown)_
- 2026-12-23 · auto-merge stays on across later pushes and step_done.sh pushes after every agent step: whatever arms it must disarm on every exit and block other pushes while armed _(ops/fast-ship, unknown)_
- 2026-12-23 · a generator step added to a real ship must collect its failure like the other quick checks (tests/test_ship_fast.py) _(ops/fast-ship, unknown)_
- 2026-12-22 · A merge of a new guard with 81 commits of main breaks in files with no conflict: run each new guard's own test after merging (heavy wiring, C9 list, tree guard, evidence lint) _(ops/quality-system, claude-sonnet-5-6)_
- 2026-12-22 · Short finding ids (N1, F1) repeat across review reports; any id check must namespace by report _(ops/quality-system, claude-opus-5-5)_
- 2026-12-22 · A sub-agent cannot commit unleased record files or run learn.py outputs; main chat must finish them _(ops/quality-system, claude-opus-5-5)_
- 2026-12-23 · This workspace's git proxy refuses (HTTP 403) pushes of refs that are not branches; keep shared data on a branch, and test against a server that refuses other refs _(ops/quality-system, claude-sonnet-5-6)_
- 2026-12-23 · Regenerate every generated page (cards, lessons index, state, rules) before a ship; three preflights failed tonight on stale generated files _(ops/quality-system, claude-opus-5-5)_
- 2026-12-23 · Popen(bash -c 'sleep 60; true').kill() kills bash only: the sleep is orphaned and check_repo fails the file as 'left' only if the rest of the file finishes before the sleep does, so it passed locally and failed on the faster runner; start background processes with start_new_session and killpg them _(ops/fast-ship, claude-sonnet-5-6)_
- 2026-12-23 · rules.py treated the ordinary word proposal as a status and dropped six lesson rows from the full text; status now comes from a marker or an explicit record _(ops/rules-kb, claude-sonnet-5-6)_
- 2026-12-23 · Metadata stored beside a rule page must carry a hash of the page line, and guesses must be derived live: a stored guess or status silently outlived the page (rules review 1, T1 and T2) _(ops/rules-kb, claude-sonnet-5-6)_
- 2026-12-23 · A size or word limit tested only on a fixture can be broken on every real video: the SpaceX scriptwriter brief was 1009 words above the rules block against a limit of 800 (T9) _(ops/rules-kb, claude-sonnet-5-6)_
- 2026-12-23 · A test of an approval or provenance claim must use the real cases that over-claim: a mention, a range end-point, a superseded row and an open question all looked like approval _(ops/rules-kb, unknown)_
- 2026-12-23 · A test that lists files with git ls-files passes vacuously in a git archive copy: git init the scratch copy before a fail-first run _(ops/rules-kb, unknown)_
- 2026-12-23 · A new 'not now' outcome (HeavyBusy leaves a job unfetched) must be traced through every caller that closes a record: abandon closed it as abandoned and the paid chunks would have been filmed and paid for again _(ops/cloud-on, claude-sonnet-5-6)_
- 2026-12-23 · Tests that run render_video.py past the path choice need ~/.venvs/render; GitHub's runner has none. Run them once with YS_RENDER_PYTHON=/nonexistent before hand-off _(ops/cloud-on, claude-sonnet-5-6)_
- 2026-12-23 · Write review rows in test comments as hf_rev<N>_<id>; a bare id in a test is counted as a catcher for that flaw _(ops/cloud-on, claude-sonnet-5-6)_
- 2026-12-23 · after merging main, a 3-way merge can interleave sessions/costs.csv; rebuild it as main's file plus this branch's extra rows at the end before committing _(ops/cloud-on, claude-opus-5-5)_
- 2026-12-23 · Tests run slices of render_video.py source (test_not_run_callers, test_pace_not_run): before moving code, grep the tests for the file name and for index() anchors, with no head cut-off; a missed one cost two 15-minute pre-push rounds _(ops/cloud-tail, claude-sonnet-5-6)_
- 2026-12-23 · x264 copies of the same master differ by a few pixels between the local CPU and a cloud job: the master and final_check match byte for byte, per-minute pace counts can differ by 1 _(ops/cloud-tail, claude-sonnet-5-6)_
- 2026-12-23 · huggingface_hub upload progress bars put 200 KB into a render log: disable them in launchers and jobs _(ops/cloud-tail, claude-sonnet-5-6)_
- 2026-12-23 · a CI job limit equal to ship.sh's wait does not shorten a stuck ship; keep validate jobs well under SHIP_TIMEOUT _(ops/ci-timeouts, claude-opus-5-5)_
- 2026-12-23 · order before ship: log reviews, record agents.py reviewed, THEN write the retro last and commit; any commit after the retro makes its fingerprint stale _(ops/ci-timeouts, claude-opus-5-5)_
- 2026-12-23 · any change to validate.yml must also pass tests/test_cloud_checks.py (cloud_checks ci_plan accepts only SHARD in the step env) _(ops/ci-apt, claude-opus-5-5)_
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
- 2026-12-24 · a merge of main that conflicts runs the lease hook over every file main changed and is refused: first set the conflicting record pages back to the merge base in their own commit, merge cleanly, then re-add your rows after main's _(ops/picture-cache, unknown)_
- 2026-12-24 · cloud_checks.py suite --shards 4 puts 194 test files in one job and it cannot finish inside the job time limit; the default 8 jobs is the suite _(ops/failure-ladder, unknown)_
- 2026-12-24 · A page sentence that says an owner decision is in force before the tools do it failed review twice; write NOT IN FORCE until the tool change lands, and test that the pages say the same thing _(ops/failure-ladder, unknown)_
- 2026-12-24 · A test label shaped like a key (the parity sample's chunk name in tests/test_cloud_fast.py) tripped the secret scan on an already pushed commit; history is not rewritten, so it needed one exact fingerprint in .gitleaksignore: name test labels so they do not look like keys _(ops/film-fast, unknown)_
- 2026-12-24 · A stubbed _sleep made a wait loop spin for ever and hung a test: a stub for a wait must advance the fake clock _(ops/film-fast, unknown)_
- 2026-12-24 · The ship stopped at preflight because the builder wrote no retro: the builder's hand-off list must include the retro line, or the shipper writes it before the first ship start _(ops/film-fast, unknown)_
- 2026-12-24 · A lock that is busy must hold the launch, not let a second paid launch through (review 1,: every 'could not take the lock' path is a refusal _(ops/film-fast, unknown)_
- 2026-12-24 · GitHub's secret scan runs gitleaks' default rule generic-api-key, which the local hooks do not: a made-up test label quoted in a retro and in a saved review report passed the local push and failed GitHub's run. Never quote a key-shaped literal in a retro, a report or a commit message: say the label and give file and line _(ops/film-fast, unknown)_
- 2026-12-24 · A read of the hub that fails or answers without labels is not a no: it must leave the run open _(ops/check-results-by-log, unknown)_
- 2026-12-24 · A fake service must answer as the real one does (error class, status, what an uncommitted job leaves), or no test can see the fault _(ops/check-results-by-log, unknown)_
- 2026-12-24 · Cost rows and the board are committed together after a merge of main, or the next suite fails on a stale board _(ops/check-results-by-log, unknown)_
- 2026-12-24 · agents.py register run by a builder from its own work copy needs AGENT_ID=<its id> set, or it is refused as the chat folder _(ops/problem-register, claude-sonnet-5-6)_
- 2026-12-24 · Re-running learn.py after setting processed.txt back to the merge base appends the CORRECTIONS lines a second time: restore memory/CORRECTIONS.md before committing _(ops/problem-register, claude-sonnet-5-6)_
- 2026-12-24 · A guard over a record file must read every field with its type: a half-typed record was read as dead and its lock removed; cannot tell means keep _(ops/stall-monitor, unknown)_
- 2026-12-24 · A command printed for later pasting is checked only when printed: make the command itself unable to launch (YS_PAID_JOBS=off), do not rely on the state at print time _(ops/stall-monitor, unknown)_
- 2026-12-24 · A test that builds its fixture from the same record it matches hides a format gap (12 characters stored, 40 sent by GitHub) _(ops/stall-monitor, unknown)_
- 2026-12-24 · Before adding anything that runs unattended or can e-mail the owner, count how often it would fire on a normal day, not only whether each alert is correct _(ops/stall-monitor, unknown)_
- 2026-12-24 · A frozen area that cannot push is thawed by the redesign route (reviewed page, approval file naming the page's sha256, fix_rounds.py redesign): do not save FAIL reports of another change under that area _(ops/stall-monitor, unknown)_

## Corrections from Albert
- In `memory/CORRECTIONS.md`: part 1 his exact words (each with its source), part 2 what he said in our words, part 3 what did not come from him. No working lesson is kept there; those are above.
- 2026-12-23 · a library with no client timeout and its own thread pools (huggingface_hub upload without hf_xet) cannot be bounded by a thread in the caller: run the call in its own process and kill it at the limit, and test a silence at every stage of the protocol, not only the first _(ops/picture-cache, unknown)_
- 2026-12-23 · a command that may pass 10 minutes (uncached build.py on SpaceX: 538 s) must be run in the background from the start _(ops/picture-cache, unknown)_
- 2026-12-23 · the upscale is in pipeline/render/engine/paths.py and the depth layers in pipeline/imagery/depth_motion.py; a cache that places files and stamps before them needs no change to either _(ops/picture-cache, unknown)_
- 2026-12-23 · a test docstring or comment that names a review finding like a review row id is read by scripts/rules.py as a flaw id and lists that test as the check in channel/CURRENT_RULES.md _(ops/picture-cache, unknown)_
- 2026-12-23 · a content-addressed cache needs its own entry layout in the key and an exact file-set check on read, or old entries are trusted after a layout change _(ops/picture-cache, unknown)_
- 2026-12-23 · huggingface_hub 2.x raises LocalEntryNotFoundError, a subclass of EntryNotFoundError, when the network is down or times out: treat only RemoteEntryNotFoundError as a file that is not there, and make the test fake raise the real classes _(ops/picture-cache, unknown)_

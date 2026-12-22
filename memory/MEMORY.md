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
- 2026-12-17 · A reviewer ran deliver.py on bad input with no dry run and uploaded a test file to HF: every tool that spends or uploads needs --dry-run, and reviewers use it _(process/review-1217-structure, unknown)_
- 2026-12-17 · evals.similar divided by the shorter text and silently dropped lessons: measure overlap against the longer text too and never drop, mark near _(process/review-1217-structure, unknown)_
- 2026-12-17 · Generated files must depend only on tracked files: an ignored voice/body.wav made content/BOARD.md differ on a clean clone _(process/review-1217-structure, unknown)_
- 2026-12-17 · Run the slow tests (not --fast) before ship when a change touches engine evidence: the slow struct test pinned the old count _(process/review-1217-structure, unknown)_
- 2026-12-17 · Collapsing copies can strand a detail that lived only in a copy (render stills every 1-2 s) or point at a stale number in the record (8 s for 4.5 s): verify each archived line's instruction still lives somewhere before merging _(process/one-record-rules, unknown)_
- 2026-12-17 · learn.py wrote a MEMORY line citing an id that broke rules.py lint, found by the new handoff_check: automatic writers must pass the same checks as hand edits _(process/handoff-ready, unknown)_
- 2026-12-17 · A launch-order topic can go stale (SpaceX 'IPO explained' after the IPO happened): re-check every planned topic against today's news at gate 1 _(video/topic-3-research, unknown)_
- 2026-12-17 · NexLev tool output starts with a summary line before the JSON: strip it before saving a .json or the pre-commit jq check blocks the commit _(video/topic-3-research, unknown)_
- 2026-12-17 · A third video in production pushed the generated session notes heading past line 27 on other branches' files: don't repeat a STOP that the Videos list already shows _(video/spacex-filings-story, unknown)_
- 2026-12-18 · ship.sh counts a cancelled run (superseded by a later push) as RED; re-run it with gh run rerun, then ship --resume. ship should ignore a cancelled run when a later run of the same event succeeded _(video/spacex-filings-story, unknown)_
- 2026-12-18 · The story-editor sub-agent had no shell: the main chat must run its card's checks (title.py, contract_check) after it _(video/spacex-filings-story, unknown)_
- 2026-12-18 · Launching two gate reviews at once makes the first one invalid (its launch files change under it): launch, finish and save one review before launching the next; review.py could exempt sibling launch files _(video/spacex-filings-story, unknown)_
- 2026-12-18 · review.py save logged '0 REAL' for a fact review that listed 5 REAL findings: its REAL count parser missed the fact report's format _(video/spacex-filings-story, unknown)_
- 2026-12-18 · An approved outline's spine (first it was NASA) can be false: the source-researcher should check every causal claim in the outline before the script, not only figures _(video/spacex-filings-story, unknown)_
- 2026-12-18 · Each fix round surfaced new wording repeats and scope slips; a self re-read against the full scorecard before relaunching caught most but not all: budget a scored review per draft, not per fix _(video/spacex-filings-story, unknown)_
- 2026-12-18 · a rule added to other pages must be a one-line pointer to its record (rules.py lint), never a copy; run rules.py lint before ship _(rule/five-review-rounds, unknown)_
- 2026-12-18 · make a rule change in its own worktree while a review runs: review.py save rejects a review when another file in the video worktree changed _(rule/five-review-rounds, unknown)_
- 2026-12-18 · after any spoken or card change the fact check finds new screen-label faults (a paraphrase labelled as their words, a dropped scope word): have the scriptwriter sweep every card against its row in the same pass _(video/spacex-filings-story, unknown)_
- 2026-12-18 · his yes on the gate-4 rounds box blocked the never-run viewer test: a decision on one review kind must not close another kind of the same section _(fix/accept-scope-and-live-handover, unknown)_
- 2026-12-19 · git add -A committed the render scratch WORK/ folder; it is now ignored _(video/spacex-filings-story, unknown)_
- 2026-12-18 · after the round limit, every one-line fix made the scorecard stale and the voice gate demanded another scored round: acceptance must be honoured by the gate, with a current fact review as the guard _(fix/scorecard-honours-acceptance, unknown)_
- 2026-12-19 · a push-per-step rule plus a check run on every branch push used ~1,090 Actions minutes in two days on a private repo: check where a new frequent action triggers paid work before adopting it _(ops/actions-minutes, unknown)_
- 2026-12-19 · NEW: a check copy that holds status.md carries Albert's words under another folder name; approve.py check (pre-commit) then blocks every commit. Copy only what the checks read; approve.py skips content/zz-* _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: the voice stage depended on the screens: any spec.py edit made the fact review stalescreen, which un-accepted the scorecard and refused the voice. A scorecard Albert accepted now stays current when only the screens moved _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: a body-only joined-passage file was compared with the whole script from word 0 and refused; it is now checked against the lines.json rows it joins (never pass it with full_row) _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: two pick_takes halves (3.2 GB each) plus a repo test run on the 8 GB machine: the kernel killed a process. Check free -m before heavy work beside a pick _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: the stamp check compared the Screen sha for every kind: a viewer test was rejected (round used) because the pictures were fixed beside it. Only kinds that read visuals compare screens _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: git add of a whole folder (audits/) swept in another agent's new files; with parallel agents add only named files (step_done --add) _(ops/fast-pipeline, unknown)_
- 2026-12-19 · NEW: a process change used on a video branch before it ships needs the same files copied there (identical), or the video branch's own checks (engine STOP, tests) fail its pushes _(ops/fast-pipeline, unknown)_
- 2026-12-19 · stills_prep.py timings overwrote recorded body timings in the pictures pack (924 s estimated against 834.7 s recorded): refused since 19 Dec; pipeline/qa/pictures_pack.py builds the pack with the recorded timings and hybrid estimates for changed sentences _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · the full suite on GitHub takes about 16 minutes; ship.sh waited 15 and stopped a green ship of PR 122; SHIP_TIMEOUT default is now 30 minutes _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · after the cross-fade fix the chunk cache key missed the previous paragraph's beats: a changed chapter-end overlay would have left a stale chapter-start chunk; key v2 _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · a pytest-style test file with no __main__ runner passes without running under check_repo (tests/test_chunks_key.py): check_repo now fails such a file _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · a paragraph left with only a picture note (no spoken words) breaks build.py (steps = sentences): fold its card into a neighbouring paragraph _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · approve.py ask refuses a rounds box that already carries any word of Albert's, so a second round-limit hit cannot be filed with the tool; the ask went into ops/asks.yaml by hand with stop: status-behind-the-work _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · the viewer test reads no visuals: items drawn on screen but missing from the script's picture notes (or noted but never drawn) are invisible to it; keep notes and spec in step _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · a pre-push failure printed only its last line through step_done; the full output is in a /tmp log named by the hook _(video/spacex-filings-story, claude-opus-5-5)_
- 2026-12-19 · Drawn backgrounds kept the generator's paper margin and frame line; the body camera starts at zoom 1.0, so it showed for 20-25% of each drawn scene; 7 pictures rounds missed it (stills later in each step). border_check.py _(video/spacex-filings-story, unknown)_
- 2026-12-19 · A template change re-films every chunk (template hash in every key): land shared-engine fixes in one batch before the pre-film _(video/spacex-filings-story, unknown)_
- 2026-12-19 · contract_check refused a viewer test Albert had accepted while the engine allowed it (PL84, fixed) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Pre-push lint: hand-off notes need a date on line 1 and 6 bold labels; agents wrote them without _(video/spacex-filings-story, unknown)_
- 2026-12-19 · plan_holds passed a hold the seam check caught: a tag drawn under a full-frame cover and a half-faded stamp do not count as new on screen _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Disk filled mid-render: old /tmp renders and stale chunks (PL86) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · A rounds word recorded on the wrong kind's box flipped his accept (PL87) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · pace_check gives different answers on file vs probe; slow stretches found only after render (PL88) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Screens without information and numbers without context passed 8 pictures rounds and 8 viewer rounds: no rule asked for them (PL89, PL90) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Pace target 15 let a slow video pass; NVIDIA is the bar (PL91) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Regenerating voice/lines.json in the folder voided a running viewer test (PL92) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Period drift between chapters (PL93) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Glosses written without sources (PL94) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Sources section behind the text (PL95) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Changes section leaked scores to fresh reviewers (PL96) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Pictures built on a moving draft; fact review reading visuals serialises the voice behind pictures (PL97) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Overlays covered text for two picture rounds (PL98) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Stale lines.json broke the pack (PL99) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Fact fixes introduced new errors (PL100) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Template tilts r=0 stamps (PL101) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Digits in panel ids read as numbers (PL102) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Repeat short answers not recordable (PL103) _(video/spacex-filings-story, unknown)_
- 2026-12-19 · Review rounds found new classes each time; make each REAL class a check (PL104) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Card source lines named documents without the figure (PL105) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Doc-page cards showed our words under a filing label (PL106) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Screen sha misses panels.py/charts.py (PL107) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Background render stopped after reply ended, twice (PL108) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Half-empty cards and bare frame not caught by any check (PL109) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Pace reached by one-card reveals on empty dark grid (PL110) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Event scene used as wallpaper in the variant pool (PL111) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Subject scenes on the neutral backup list, reshuffled each round (PL112) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · Pack copy lacked scene_plan.json; judged other pictures (PL115) _(video/spacex-filings-story, unknown)_
- 2026-12-20 · The repo's object store is 7.8 GB (SpaceX backgrounds); a --no-hardlinks clone in a test no longer fits the workspace disk: use --local clones _(tools/imagery-rules, unknown)_
- 2026-12-20 · Pointer lines must name a check file that mentions the lesson id; a new check file needs a 'Holds PILOT_LESSONS N' line _(tools/imagery-rules, unknown)_
- 2026-12-20 · The SpaceX branch's unpushed background-image history reached 7.9 GB and a push through the proxy failed: sync process files to main on a media-free branch; keep images on Hugging Face _(tools/process-sync, unknown)_
- 2026-12-20 · spend test test_video_total_over_five already failed before this work (the $5 vs $7.50 limit change); thresholds 0.85 and 0.6 are not yet calibrated on real pictures _(ops/overnight-engine, claude-sonnet-5-5)_
- 2026-12-20 · ship.sh waited on 'pending' though GitHub showed the run completed: its query reads runs by head_sha and an in-flight duplicate keeps it pending; it cleared on its own after a few minutes _(ops/overnight-engine, unknown)_
- 2026-12-20 · spend_check summed ESTIMATE and ACTUAL rows of one job; read $11.29 for $5.47 spent _(ops/overnight-engine, unknown)_
- 2026-12-20 · Doc paths and the c9 script list are checked only by the 25-minute run: the fast preflight now runs check_repo.py --no-tests _(ops/overnight-engine, unknown)_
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
- 2026-12-22 · tests that read live repo files (inbox, branches) or count report lines fail on a calendar date with no code change; test every date-driven check with the clock faked forward _(ops/main-date-break, unknown)_
- 2026-12-22 · a rebase over a re-dated evals/INBOX.md clashes on row ids; resolve by keeping main's rows and renumbering only the branch's new rows _(fix/spacex-v4-pack, unknown)_
- 2026-12-22 · parallel reviewers on one machine must use unique /tmp folder names; one deleted another's /tmp/rv2 mid-run _(ops/agent-leases, unknown)_
- 2026-12-22 · identity by folder and AGENT_ID stops honest mistakes, not an evasive agent _(ops/agent-leases, unknown)_
- 2026-12-22 · costs_row in gpu_images.py had one video's branch as its default, so every other video's picture and depth jobs would have been charged to it; a log row takes the branch from cloud_render.branch_of and names the video folder _(ops/hf-phase2a, unknown)_
- 2026-12-22 · A merge can put back into memory/MEMORY.md lines main had already moved to memory/ARCHIVE.md; learn.py then archives them a second time: diff ARCHIVE.md for duplicate lines after learn.py _(ops/hf-cloud-v2-off, unknown)_
- 2026-12-22 · The cloud_render tests use a fake hub but start() checks the real local ffmpeg and x264 against render_env.json: on a machine or CI image with another ffmpeg build they fail; stub or update the pin when the runner image changes _(ops/hf-cloud-v2-off, unknown)_
- 2026-12-22 · a test that re-runs the whole suite inside itself grows past its time limit as tests are added _(ops/agent-leases, unknown)_
- 2026-12-22 · a merge with merge=union on costs.csv can interleave rows and duplicate CRLF lines; append-only test catches it _(ops/hf-cloud-v2-off, unknown)_

## Corrections from Albert
- In `memory/CORRECTIONS.md`: part 1 his exact words (each with its source), part 2 what he said in our words, part 3 what did not come from him. No working lesson is kept there; those are above.

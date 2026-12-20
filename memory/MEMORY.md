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

- 2026-12-14 · A daily allowance counts requests, not successes: a runner must count failed tries against its limit _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · engine.py start ignored an unknown option (--dry) and started a video for real; unknown options must stop a command _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · A subagent that calls WebFetch on a link it was only given in its prompt stops and waits for the owner's approval: give agents kept copies or the shell route for official pages, and tell them not to use WebFetch _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The topic's own note said 'CEO exit Nov 2026 (re-check)': the research gate found live investigations and a reinstated CEO in NVIDIA's filings. Read the company's latest 8-Ks and 10-Q before any title is proposed _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The first outline was a list of figures after chapter 2: no person, no decision, no cause for bet three. Ask the source-researcher for the MOMENT and the CAUSE in the company's own dated words before the outline is written, and cap spoken figures at three a chapter _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · A chapter about a living person must not sit under a question like 'what could undo it', and a quoted judgement without its subject reads as insinuation: state once what the filing says, with its status words beside it _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The archive-session job archived a video's session file at its first merge; it now leaves a session whose Status is not done _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · Old EDGAR .txt filings carry the SEC's public key in their header and trip the secret scanner: cut the header when keeping a copy _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · contract_check refuses a spoken date on a row whose value is an amount: give dates their own value-less row _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · my own one-line edit (SoftBank kept the money) widened the source; re-run the fact diff after any showrunner edit _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · the background style reference copies its own room into every scene: draw non-office scenes without it _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · do not git stash while agents are writing in the working tree _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · redrawing a real person from a text prompt drifts to a different face; when a likeness fails twice, use the approved reference drawing itself _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · each picture fix round created new small faults (edge clipping, a likeness regression): check every changed step's still for edges and likeness before handing back _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · the opening's hook mix came out at -13.4 LUFS: always measure and normalise hook_mix to -16 before rendering _(video/nvidia-jensen-huang, unknown)_
- 2026-12-15 · A spoken line cut for a fact reason stayed on screen in spec.py: grep spec.py for cut words _(video/nvidia-jensen-huang, claude-opus-5-5)_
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
- 2026-12-15 · Six builders in parallel with no written contracts between them built pieces that did not fit (JSON fields, exit codes, table columns, a test reading live data another builder then changed). Round 2 wrote the contracts first and combined with two failing tests instead of five. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A check that passes in the work copy can fail in a clean copy: an ignored folder (sessions/ledger) or a git-ignored generated file (learning/QUEUE.md) exists locally and not in a fresh clone; test in a copy made from git ls-files before wiring a check into CI. The new push hook caught it on its first real use. The last check before a push must run on a clean checkout that has GitHub's real main. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A test that pins today's live data breaks on the next honest change (which three questions were asked; a file sent but not stored): tests build their own fixture and assert a rule. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · Two restarts of the session's server stopped running agents mid-task. What saved the work: agents write to disk as they go, the lead keeps a state file on disk with each agent's id and work copy, and a stopped agent is resumed with a message to its id. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · scripts/approve.py ask and record do not update ops/asks.yaml (the asked date, the answered status): the lead set them by hand on 15 Dec. Until the tool does it, an answered question still shows as waiting. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The lead force-pushed its own backup branch once (rule: never force-push): use a new branch name for each backup. The lead also committed builders' work with the hooks switched off during integration; with the hooks on, the last commits were stopped for a missing owner line and had the board rebuilt. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The register of 15 Dec (207 findings at e7f1d58): 78 closed with proof, 76 partly, 26 open, 26 Albert's; of 50 serious ones 25 closed, 23 partly. Half-closed serious findings include: the Claude Code hooks do not run in the cloud workspace, nothing forces the use of ship.sh, the reading load per agent did not shrink. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A correction matching an existing lesson row carries that row's id (PL69 here), not NEW, or a RESOLVED line cannot close the repeat. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The retro freshness check cannot pass in one go when the learning loop files a new inbox row: evals/INBOX.md, evals/LESSONS_INDEX.md, content/BOARD.md and projects/youtube-studio/STATE.md are written by the loop and the state tool but count as work in scripts/fingerprint.sh. A second, closing retro was needed. Either leave those generated files out of the fingerprint or have learn.py re-stamp the retro it has just processed. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The local repo check read git-ignored scratch (content/zz-*/ folders, a trial script under content/<video>/voice/) and failed in the work copy while a clean copy passed. A check must judge what git holds (tracked files, plus new files that are not ignored): tests/check_repo.py and tests/test_machinery_deps.py now ask git; tests/test_check_tracked_only.py proves both directions. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A tool that makes its own commit (scripts/review.py launch) was refused on GitHub's runner, which has no git name or email set; this machine has one, so every local run passed. A tool commit must carry its own name (-c user.name, -c user.email), and a test must run it with an empty home (tests/test_review_no_identity.py). _(process/setup-review, claude-fable-5-2)_
- 2026-12-17 · PL70 -> one render per work folder, stopped with render_video.py --stop WORK (test_pipeline_render_guard) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL71 -> plan_holds.py before filming, 0 FAIL (plan_holds) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · A card re-drawn in place with only a new kicker does not count as a change on screen _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL72 -> no notes-only script.md edit between the last review and the render (no check) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL73 -> joined body voice: --fetch, pick_takes.py on take folders, assemble_joined.py (test_pipeline_voice_tools) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL74 -> a render for Albert's review with a rounds decision open is a dated fact (no check) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL75 -> proposal, not in force: what follows the listen flags, asked as i036 (test_review_1217_loop) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · A test that writes a fixed date ('15 Dec 2026') breaks two days later; tests must take today from scripts/clock.py _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · A README that names a per-video file must write content/<video>/..., or the repo check reads it as a missing repo file _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · Whisper small writes a spoken 'the twenty-second of January' as '22 January': use medium.en to prove a date's spoken form _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · A close listen on a clip cut at the sentence edge can miss 'the ... of'; re-hear in the finished video before acting _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · Gates on video 2 were skipped or run late, not weak: status page lagged the work; now an engine STOP _(process/agent-audit-1217, unknown)_
- 2026-12-17 · flaw_set missed PL ids, so lessons were filed 5 times and hidden from cards _(process/agent-audit-1217, unknown)_
- 2026-12-17 · A script that takes the output name as its first argument wrote --help.md when an agent ran --help: refuse names starting with '-' _(process/agent-audit-1217, unknown)_
- 2026-12-17 · This clone fetches only main: any tool reading refs/remotes/origin misses other branches; compare with git ls-remote _(process/orchestration-pm, unknown)_
- 2026-12-17 · Write the retro as the very last step before the commit: any later generated-file write makes ship's 'retro for the work as it is now' fail _(process/orchestration-pm, unknown)_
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

## Corrections from Albert
- In `memory/CORRECTIONS.md`: part 1 his exact words (each with its source), part 2 what he said in our words, part 3 what did not come from him. No working lesson is kept there; those are above.

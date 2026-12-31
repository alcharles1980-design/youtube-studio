# Production process: every step from idea to published video and back (the one map)

Albert, 13 Dec 2026: one clear process for every step of making content, research and ideas through to publishing and
learning. This page is the map. Each step names who does it, the tool, what it produces and when it is done, and links
to the detailed page. Each video's `status.md` (copied from `content/_template/`) is the same steps as ticked boxes. The gate
numbers match `channel/QUALITY_STANDARD.md`. The bar is `channel/BENCHMARK.md`; how to pass each gate first time is in
`channel/FIRST_CUT.md`.

**Albert approves five times:**
1. the topic, title and angle (step 3);
2. the 45-second opening (step 13);
3. the full cut (step 16);
4. the package (step 17);
5. the upload (step 19).

Everything else Claude does and records in the repo, the same day.



(Dated line, 24 Dec 2026 ET; change ops/topic-yes, which puts in force Albert's decisions of 23 Dec 2026 21:30 ET ("yes, you can work on that provision for the first version.") and 23:21 ET ("YES is the answer"). For a video started from 23 Dec 2026, his topic message (a company plus a content type or objective) is his yes to two boxes only: the topic box and the opening approval. When the video is started the showrunner puts the message on record: `python3 scripts/approve.py topic-message content/<folder> --words "<his message, exactly>" --date "<D Mon YYYY he sent it>" --source "<where and when he sent it>"`. At those two boxes `engine.py next` then prints RECORD; run `python3 scripts/approve.py record-topic content/<folder> --box topic|opening` and do not `approve.py ask`. `record-topic` refuses while a box above is open, and for the opening without a saved PASS of the fresh opening review. A [~] box counts only with its stated reason it does not apply ("n/a" or the exception and why, written after the box text; a note that the work is waiting or deferred does not count), and no [~] in section 4b counts. The same message for a second video needs `--again "<why>"`. Known limit: the tool cannot prove the words are his (the same trust as `record`), so `engine.py check` and the board list every box ticked this way, with the words and source. He is still sent the outline and the opening, for information (the box before the opening approval). His review of the first full version, the package, the upload, the title at upload, spend above the caps and new content rules stay his. With no topic message on record, ask him as before.)

(Added 14 Dec 2026, setup review: these are the five gating approvals. The template also holds other yeses of his: the gate 4 decision after three scored rounds, the joined voice while it is a trial, the media and GitHub clear-outs (18c, 18d), the A/B start and his numbers after the upload. About thirteen touches a video in all.)

**Who is first to handle each step (a specialist agent per stage), the contract checks between stages and the handoff
note:** `channel/TEAM.md` (on trial). **How the agents are trained:** `evals/README.md`.

**Running this process continuously with agents** (the board, the next step, the brakes, how to ask Albert):
`channel/ENGINE.md` and `python3 scripts/engine.py board`. **The target in numbers and what to do after publishing:**
`channel/GROWTH.md`. **The one-time channel setup:** `channel/LAUNCH.md`. Added 13 Dec 2026 (system review): five
steps were added (17b, 18c, 18d, 19b, 22b; the word "three" here was wrong, corrected 14 Dec 2026), step 1 names the command that makes the folder, and step 20 says in words what it
already meant (Albert posts and pins; Claude drafts); no other step was changed.
Added 13 Dec 2026 (agents-and-tools research, on trial): steps 2b (the claims ledger) and 15b (the review pack), and the
paragraph above that points to `channel/TEAM.md`; no other step was changed.
Added 14 Dec 2026 (Albert: the skeleton, what is ours, followed every time): steps 2c, 4b, 7c, 18e and 22c; no other step was changed.
The pages behind them: `channel/VALUE.md`, `channel/EVIDENCE.md`, `data/SOURCES.md`, `research/structure/README.md`.

## Phase 0. Ideas (ongoing, monthly)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 0a | Keep the topic list | Claude | Monthly scan: `pipeline/research/comp.py`, `ytr.py trends`, `ytr.py channels` (CONTENT_GUIDE.md section 7) | `content/topics/*.csv`, CONTENT_GUIDE.md sections 6 and 10 dated | each topic has a pillar, a demand note and a place in the launch order |
| 0b | Pick the next topic | Claude proposes, Albert decides | the launch order (CONTENT_GUIDE.md section 6); topical news can move one up | the next topic | Albert says which |

## Phase 1. Research and plan (gates 1-1b)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 1 | New folder | Claude | copy `content/_template/` to `content/<yyyy-mm-dd-slug>/` (`python3 scripts/engine.py start <topic #>` does the copy, fills the title and marks the topic's row); `bash scripts/session.sh start` on a branch | the video folder | status.md "Now" line set |
| 2 | Research gate | Claude | `yt-video-research` skill (`pipeline/research/prevideo.py`): demand, winning titles, thumbnails, structure, our angle; facts from primary sources | `research/research.md`, `winners.csv`, `thumbnails.jpg`; Sources in `script.md` | every number has a primary, dated source |
| 2b | Claims ledger (on trial, 13 Dec 2026) | source-researcher | `claims.yaml`: a row for every number, date and quote, with its dated source, primary wherever one exists; our own arithmetic as a `calc` (format: `content/_template/claims.yaml`) | `claims.yaml` | `python3 pipeline/qa/contract_check.py content/<folder> --stage script` shows no CLAIMS failure; kept current until the script is final |
| 2c | Our own data and the value plan (14 Dec 2026) | source-researcher, scout | `python3 pipeline/facts/facts.py ... --out content/<folder>` (what may be shown: `data/SOURCES.md`); `brief.md`: type and blueprint, three "After watching" lines, our own data, our own analysis (`channel/VALUE.md`) | `research/data/` with manifests; `brief.md` | `facts.py check` passes; `contract_check.py --stage script` shows no VALUE or SOURCES warning left by the end of the script stage |
| 3 | Packaging plan | Claude, **Albert approves** | PACKAGING.md sections 1-2: rival titles logged, 10 title candidates linted, titles A and B, thumbnail words with the name on both | `packaging.md`, `brief.md` | **Albert approves the topic, title A and the angle** |
| 4 | Story outline | Claude | `outline.md`: question by 0:30, chapters that turn, each chapter's bridge line and its last-line picture, the other side, planted ending; fresh-agent read | `outline.md` | a fresh agent can name the question and each chapter's turn |
| 4a | R27 -> lead, turning points, quotes in outline (contract_check) | Claude | `channel/STORY_STANDARD.md` | `outline.md`, `metadata.json` "lead" | |

## Phase 2. Script (gates 2-4)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 4b | Structure choices (14 Dec 2026) | story-editor | the outline's table in the codebook's words, copied to `metadata.json` (`structure`): blueprint version, hook, order, ending, title formula, one planned change | `outline.md`, `metadata.json` | every field filled; the rivals studied are in `research/structure/videos.csv` |
| 5 | Write | Claude | from the outline, R10 natural speech, the blueprint for the pillar (`channel/blueprints/`) | `script.md` | written to length (about 150 words a minute) |
| 6 | Own pass | Claude | `python3 pipeline/qa/ai_tells.py script.md` (all lists empty, KNOWN-WRONG included); read aloud; SCRIPT_FLAWS A-C | fixes | the checker is clean |
| 7 | Cold review | a fresh agent | `pipeline/qa/cold_review_prompt.md`; after every rewrite `fact_diff.py` | `audits/*scorecard*` | 85+ with facts PASS (at most 3 rounds, then Albert) |

(Added 30 Dec 2026, advice, no gate: after the script lands and **before the first fact or cold review**, the scriptwriter and source-researcher run `python3 pipeline/qa/claims_sweep.py content/<folder>` and answer each line in the handoff. It is a list of claim lines with their ledger rows, not a verdict; what it catches and misses: `research/process/2026-12-30_anthropic_review_findings.md`.)

- R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)

Step numbers (added 14 Dec 2026, setup review): "4b" in this table is the structure-choices step; to avoid the clash with `status.md` section 4b (the opening), say "step 4s" for it. The viewer test's file is named `audits/<date>_value_review_<draft>.md` in practice; `versions.py` accepts `viewer_test` or `value_review`.

## Phase 2b. Hook and opening test (moved here 14 Dec 2026, process audit row 1; gates 5, 8 and 9 for the hook only)
Straight after gate 4 (step 7) passes: only the hook (the first 45 s) goes through lines, voice, hook page and the opening
test. Albert's yes on the opening comes BEFORE the body pictures and body voice are made, so a note on the opening never
makes body work stale. Video 2's opening tests v1 to v3 came late and cost four picture rounds. The full render stays
where it was (step 14, Phase 5). No step number changes.

(Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)

(Added 30 Dec 2026, P117: the pictures pack and the listen-back named in the steps below run in the cloud, on the pushed commit, and the main chat runs them: `python3 pipeline/cloud_checks.py pictures content/<folder>`, `python3 pipeline/cloud_checks.py listen content/<folder>`. An agent does not run them on this machine: a local run holds the heavy lock the film needs.)

Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
Step 7c (the viewer test) runs inside gate 4, before Phase 2b and the opening test: `scripts/pre_albert.py --opening` already refuses an opening until a viewer test of the current script has passed (added 14 Dec 2026, setup review). Step 7c is listed under Phase 3 below only because it was added there; its place in time is before step 8 (hook only).

| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 8 (hook only) | Hook lines | Claude | `prep_lines.py` for the hook lines; `say.py --check`; one test line for each new name | the hook's `voice/lines.json` rows | every number, year and name reads right |
| 12 (hook only) | Hook voice | Claude | the hook's lines voiced (passages joined where Albert said yes (joined voice: join_check)), `pick_takes.py`, `hook_gaps.json`, `hook_mix` measured at -16 LUFS; `listen_check.py` on the hook | the hook's audio | 0 NUMBER?; every flag listened to |
| 9 (hook only) | Hook page | Claude | `visuals/hook_page.py`, R1, P26, P27 (pre_albert, opening_check) | `visuals/hook_page.py` | contract_check 0 FAIL for the hook |
| 13 | Opening test | Claude, **Albert approves** | `render_video.py VIDEO WORK --opening` (punches and effects: `hook_punch.json`, `sfx.py`); `python3 pipeline/qa/pace_check.py <opening-test.mp4> --opening` PASS; `python3 scripts/pre_albert.py content/<folder> --opening`; stills every 1-2 s looked at and the piece listened to | an opening test file | **Albert approves the opening** (approval 2) |

## Phase 3. Pictures (gates 5-7b)
**Order from 14 Dec 2026:** the hook's opening test (step 13, Phase 2b) comes before the body pictures and body voice; see QUALITY_STANDARD section 2.
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 7c | Viewer test (14 Dec 2026; numbered 7c from 14 Dec so it is not confused with gate 7b, the seam check) | a fresh agent | `pipeline/qa/value_review_prompt.md`: the three "After watching" lines answered from the script alone; what is ours named | `audits/<date>_viewer_test.md` | Viewer test: PASS |
| 8 | Lines | Claude | `prep_lines.py script.md voice/lines.json`; `say.py --check`; one test line for each new name | `voice/lines.json` | every number, year and name reads right |
| 9 | Backgrounds and spec | Claude | `pipeline/cf_image.py`; `visuals/spec.py` and `hook_page.py` (from the pilot) | `visuals/` | R1 (RULES); a late step on each chapter's last line; first cards after each cut |
| 10 | Picture review | Claude, then a fresh agent | `stills_prep.py` (on a zz- copy) and `render_video.py --stills`; `visual_review_prompt.md` | `audits/` | every REAL finding fixed and re-shot |
| 11 | Seam and hold check | Claude | `python3 pipeline/qa/seam_stills.py WORK` | `WORK/seams/` | 0 HIGH; every seam sheet looked at |
(Added 19 Dec 2026: rows 10-11 in one command, `python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_review_rN`: the check copy, the recorded timings once the body is voiced (estimates before), stills, map, the hook every 0.5 s, the chapter breaks and the seam sheets; it prints the `review.py launch pictures` line.)
(Added 29 Dec 2026, scene films, after the voice is joined: `bash scripts/after_voice.sh content/<folder>` runs the free gates, then the cloud listen and pictures jobs together, and ends with one table and the next command.)

(Added 29 Dec 2026, step 8b for the first order, changed 30 Dec: order only after the scene plan places each picture under its words. `python3 pipeline/imagery/gpu_images.py plan content/<folder>` gives advice before any money; on a new video `run ... --sample 16` first, look, then `run`. One version a picture by default; `--versions 2|3` for the hard ones, then `pipeline/imagery/picks.py sheet|confirm`. Charts and number cards come from ledger rows, named in `content/<folder>/visuals/SCENES.yaml` (`pipeline/render/graphics/graphics.py`). The pack's SCENES line also names a setting used twice anywhere in the film, as advice: `docs/PICTURE_FIT.md`.)
(Added 30 Dec 2026) A scene film copies no builder code from an earlier video: `python3 pipeline/render/scene/new_video.py content/<folder> ...` makes the start and `build_page.py content/<folder> WORK/<name>` builds the pages from plan and voice; all commands in order: last entry of `pipeline/render/engine/README.md`.

(Added 20 Dec 2026: step 8b, before row 10.)
PL150 -> step 8b: GPU image batch, archive pull, depth/motion pass, before the pack (unique_images)
Detail: art-director batch-generates images on Hugging Face (models from `channel/models_allowed.yaml`, jobs logged in `sessions/costs.csv` and `content/<folder>/visuals/jobs.yaml`); source-researcher pulls archive candidates (`scripts/archive_fetch.py`, a stub) into `content/<folder>/visuals/sources.yaml`; schemas in `channel/SOURCES_YAML.md`.

### Before the voice: the two early reads (scene films; added 30 Dec 2026; advice, no gate)
After the script passes and before the voice is made, when a mended card still costs no film time:
1. **Card read** (as soon as `content/<folder>/visuals/SCENES.yaml` is joined): `python3 pipeline/qa/card_sweep.py content/<folder> --all`, then a fresh fact-checker with `pipeline/qa/early_card_read_prompt.md`.
2. **Early look** (once the pictures exist): `python3 pipeline/qa/early_look.py content/<folder> WORK/early_look`, then a fresh agent with `pipeline/qa/early_look_prompt.md`.
On the Anthropic video (30 Dec) the card read found 39 real faults and the early look 22; the sweep alone found 6 of them, so the readers are the step.

## Phase 4. Voice and opening (gates 8-9)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 12 | Voice | Claude | `launch_job.py` (four takes, about $1.40), `pick_takes.py`, `hook_gaps.json`, `assemble.py`; `listen_check.py` on hook and body; seam check again on real timings | `voice/`, audio on Hugging Face | 0 NUMBER?; every flag listened to |
| 13 | Opening test | moved to Phase 2b (14 Dec 2026) | see Phase 2b above; the body voice (step 12) starts after Albert's yes on the opening | | |

## Phase 5. Render and quality (gates 10-10d)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 14 | Render | Claude | copy `hook_mix.wav` over WORK/voice/hook.wav; `render_video.py VIDEO WORK --chunks` (the final-file check runs at the end) | master, upload copy, phone copy; `final_check.md` | 0 CRITICAL, 0 HIGH |
| 15 | QA report | Claude | `qa_report.py` with the final check and both listen-backs; compare with BENCHMARK.md row by row | `audits/<date>_qa_report_<v>.md` | 0 CRITICAL, 0 HIGH; every MEDIUM answered |
| 15b | Review pack (on trial, 13 Dec 2026) | qc-inspector | `python3 pipeline/qa/review_pack.py content/<folder> <phone copy>`: the opening, one clip from every chapter at its riskiest moment, the riskiest of the rest, the end card | `review-pack.mp4` (sent, not kept in git), `audits/<date>_review_pack.md` | sent with the cut; **an addition to step 16, never in its place** |
| 16 | Albert's watch-through | **Albert** | phone copy, upload copy and QA report sent | his notes | **approved**, or each note becomes a flaw, a check and a new version (`--chunks`; only changed lines re-voiced) |
(Changed 23 Dec 2026: row 14 films its missing body chunks on Hugging Face, `docs/PIPELINE.md`; no pre-filming on this machine, and `prefilm.py start` refuses unless a person asks for it with `--path local`.)
(Added 22 Dec 2026, applies when a person pre-films with `--path local`: reviews that decode a cut (the opening review's stills and pace check, the pictures pack) now wait for the pre-film, which holds the heavy-job lock while it films: start them with `YS_HEAVY_WAIT=<seconds>` or after `prefilm.py status` says not running. Reviews that only read text or sheets already made run meanwhile.)

(Correction, 14 Dec 2026 ET (setup review): step 14 no longer needs the copy of `hook_mix.wav`; the render picks the narration itself (`pipeline/qa/voice_check.py pick_narration`).)
(Added 17 Dec 2026, NVIDIA v2 fix: PL78-81 -> listen reports in `audits/`; LISTEN-BODY 0 FAIL; `at_time.py`; `retake_passages.py` (contract_check).)
(Corrected 17 Dec 2026, agent audit: replaces step 14's "copy `hook_mix.wav` over WORK/voice/hook.wav": never copy it; the render picks `voice/hook_mix.wav` itself (the 14 Dec line above). Before step 14 films anything: `python3 pipeline/qa/plan_holds.py content/<folder>` 0 FAIL (4.5 s into a chapter break; every hold number in `channel/AGENT_STANDARDS.md` section 3a), and `render_video.py` runs `contract_check --stage render` itself and refuses on LISTEN-BODY. One render per work folder; stop one only with `render_video.py --stop WORK`. Step 16: the cut and the QA report reach Albert only through `python3 scripts/deliver.py` (Hugging Face, `media.json`, `scripts/pre_albert.py`; it refuses on a FAIL); no sub-agent sends anything to him.)
(Added 17 Dec 2026, agent audit: who does each step, where the "Who" column says "Claude". Phase 2b is shared: the voice-producer does steps 8 and 12 for the hook, the art-director step 9 for the hook (`visuals/hook_page.py`), the render-engineer step 13. The render-engineer does steps 13-14, 18, 18c and 18d; the qc-inspector step 15 and 15b; the packager step 17, the compliance-officer the review in 17b; the analyst steps 20-22c. Step 23 (and gate 13, Albert's notes the same day): the showrunner writes the PILOT_LESSONS / SCRIPT_FLAWS rows and the pointers the same day, the coach locks each lesson with a check or a test and changes card text, the analyst only proposes. Every step ends with a `handoff/` note; the showrunner ticks the status boxes from it as the work happens. Owners are checked by `tests/test_card_ownership.py`.)
(Added 17 Dec 2026, structure review: the analyst's steps are 18e, 19b and 20-22c, not only 20-22c; step 23 (lessons written back, status section 12) is the showrunner's box, the analyst only proposes. The router sends a published video's numbers or comments to the analyst and an agent card, skill, prompt or check change to the coach.)
(Added 30 Dec 2026: before the fresh opening review of Phase 2b, `python3 scripts/precheck.py content/<folder> --stage opening --cut WORK/opening-test.mp4` passes (the hook's own checks only). `python3 scripts/status_sync.py content/<folder>` lists the open boxes a check proves, with the line to put; it writes nothing.)

## Phase 6. Package, store, publish (gates 11-12)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 17 | Package | Claude, **Albert approves** | `channel/PACKAGING.md`: thumbnails A and B (layout 6; drawn caricature, `thumb_b.py`), description, 8-15 tags, 3 hashtags, chapters, pinned comment, A/B pairs | `metadata.json`, `UPLOAD.md`, `thumbnail/`, `packaging.md` | `package_check.py` 0 FAIL; **Albert approves** |
| 17b | Safety, captions and upload extras (gate 11b), **before Albert's package approval in step 17** | Claude, then a fresh agent | `python3 pipeline/publish/publish_prep.py content/<folder>` (captions from the voice timings; end screen, ad breaks, AI-question facts into UPLOAD.md); `python3 pipeline/qa/safety_check.py content/<folder>`; `pipeline/qa/compliance_review_prompt.md` | `captions.srt`, the "Upload-day extras" block in `UPLOAD.md`, `audits/<date>_compliance_review.md` | 0 FAIL; every WARN answered in `status.md`; the review says "Clear to publish" |
| 18 | Store and export | Claude | upload files to Hugging Face and update `media.json`; `python3 scripts/export_video.py index`; `export_video.py video <folder> OUT` for other storage; merge the branch | content/INDEX.md, the Master Library copy | INDEX shows nothing missing |
| 18c | Clear old media (after every new version, and once the cut is final) | Claude plans, **Albert says yes** | `python3 scripts/media_prune.py plan content/<folder>`: keeps `final/`, `voice/` and the newest phone preview; lists older previews and test renders. Send him the list; only on his yes, `apply ... --yes`. Deleted files stay in the store's history until it is squashed; squashing is permanent and is a second, separate yes from him | Hugging Face holds only what is needed; `media.json` matches | the plan shows nothing left to delete |
| 18d | Tidy GitHub (once the cut is final) | Claude lists, **Albert says yes** | list what is superseded in the video's `drafts/` folder (old script drafts, old beat lists, anything marked superseded) and send him the list; on his yes remove them in one commit. Keep `audits/`: they are the evidence behind the checklist. Branches: GitHub deletes a branch when it is merged (repo setting "Automatically delete head branches", Albert switches it on once) | the folder holds the final version and its evidence | the list is empty |
| 18e | Upload-day check (14 Dec 2026) | Claude | `python3 pipeline/qa/contract_check.py content/<folder> --stage upload` | the result in `status.md` | 0 FAIL: no figure past its re-check date; a changed figure goes to Albert |
| 19 | Upload | **Albert** (until the API audit) | YouTube Studio: upload `upload-1080p.mp4`; title A; description; tags; thumbnail A; Education category; not made for kids; altered/synthetic label as UPLOAD.md says; add to the playlist; end screen; schedule or publish; then A/B Testing, "Title and thumbnail", with the two pairs from `metadata.json` | the video id in status.md | **Albert publishes** |
| 19b | After-upload checks | Claude with Albert | the video's UPLOAD.md extras, "After publishing": audience still "not made for kids", captions track live, playlist, end screen, pinned comment, A/B test started | the video id in `status.md` | every line confirmed by Albert |

(Dated line, 23 Dec 2026 ET; Albert, 23 Dec 2026 22:49 ET: "Yes..." to deleting scratch chunks and job bundles from the Hugging Face dataset after each video is delivered. This covers a job bundle whose results are collected AND whose cut has been delivered to him, and a cut's scratch chunks once a newer cut has been delivered or the video is published, and nothing else; scope in `memory/DECISIONS.md` (23 Dec 22:51 ET, as corrected by the line of 24 Dec 00:10 ET) and `docs/CLOUD_PLAN.md` H4. It is to be done by a listing tool that is not built yet: until it exists, delete nothing under this yes. Steps 18c and 18d still need his yes for everything else.)


Correction under step 19 (ours, proposed 14 Dec 2026, awaiting Albert; step 19 above keeps its words): title A and thumbnail A repeat each other's words, and our own lint `title.py` calls that pair a duplicate. `metadata.json` `ab_test` already pairs each thumbnail with the title it does not repeat. Proposed: upload with pair 1 from `ab_test`. If Advanced features are not granted, publish with pair 1 and write "no A/B test" in `status.md`. Nothing waits on this; the question is in `channel/LAUNCH.md` section 7.

## Phase 7. Learn (after publishing)
| # | Step | Who | Do | Output | Done when |
|---|---|---|---|---|---|
| 20 | First 48 hours | Claude drafts, **Albert posts** | `/yt-comment` for replies (Albert posts them); Albert posts and pins the comment from UPLOAD.md (posting is his: ENGINE.md section 5) | replies drafted | done |
| 21 | A/B result | Claude | when YouTube ends the test (up to 2 weeks): log the winner and watch-time shares | `packaging.md`; tally in CONTENT_GUIDE.md section 4 | logged; after about 5 videos Albert picks the thumbnail style |
| 22 | 7- and 28-day review | Claude | `/yt-retention` on the retention export; what held and what lost viewers | `audits/<date>_retention.md` | lessons written |
| 22b | Scoreboard | Claude, from Albert's numbers or a Studio screenshot | `python3 scripts/scoreboard.py add <folder> 48h ...` (then 7d, 28d), then `report`; act on its flags by the rules in `channel/GROWTH.md` section 5 | `business/scoreboard.csv`; the month's row in `business/TRACKER.md` | logged at each checkpoint |
| 22c | Structure results and corrections (14 Dec 2026) | analyst | `python3 pipeline/research/structure_study.py ours`; any error found: `business/corrections.csv` and a drafted note (`channel/POLICY.md`, third read, A; **Albert posts**) | the blueprint's Evidence block; the corrections log | the planned change's result is written down |
| 23 | Lessons into the system | Claude | new mistakes go to PILOT_LESSONS.md, SCRIPT_FLAWS.md and `known_wrong.tsv`, with a check where possible; decisions to `memory/DECISIONS.md`; retro (`scripts/retro.py`, `learn.py`) | updated docs | merged the same day |

Shorts are on hold (Albert) and blocked until a 9:16 tool exists (ROADMAP "Before video 2").

Added 17 Dec 2026 (orchestration and project management): no step was changed. Across videos, the **project-manager** (`channel/TEAM.md`) keeps the plan and Albert's queue in order: `python3 scripts/pm.py report` shows what is in production, what waits on Albert and for how long, what is overdue, spend against the budgets and open branches; `pm.py plan` names the next three videos and what each waits on (step 0b stays Albert's); the weekly sweep is `pm.py sweep`.

Added 19 Dec 2026 (Albert, 04:45 ET: "comprehensively review these processes and optimize them starting from now"): no gate was removed; more of them now run at the same time. Pictures are built in parts by several art-directors and joined (`scripts/spec_join.py`), the body voice runs beside the pictures, the fact and pictures reviews run side by side, and each round's findings are fixed in one batch before one re-review (`channel/ENGINE.md` section 10). A paid run up to $3 goes ahead (Albert, 19 Dec 2026; it was $1).

## Added 20 Dec 2026 (Albert 21:42 ET: R19 visibly different pictures; no gate added or removed)
At the pictures stage (gate 7) the pack's map.md header also carries COUNT, NEARCOPY, SCENES and SHOTS (R19a-d): about 16 different images a paragraph (8 at least), none a near-copy of another, 12+ scene types, shot labels written by the art-director. The embedding runs once (`python3 pipeline/qa/scene_similarity.py content/<folder> --embed`, CPU or in the GPU batch job) before precheck. Strict for videos from 2026-12-21 and SpaceX v5+.

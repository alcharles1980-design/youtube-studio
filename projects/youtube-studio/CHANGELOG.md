# Changelog

## 2026-12-11
- Repo set up from agent-team-template v5.2: project charter, channel bible (draft), pipeline doc and pilot code, 11 yt-* skills, video template, production playbook, integration cards, research notes, business tracker.

## 2026-12-14 (Albert's decisions: prices, our own research, titles, our own research tools)
- Albert's four answers recorded in his words, with our reading beside each: prices on screen only from a company's own filings; results from the research lab and research run for a video may be used; the planned titles are edited as we go (no cap rule); our own YouTube research tools before the connectors.
- `pipeline/facts/facts.py keep` (a result of our own research, kept with a manifest that says whose research it is); `templates/video_study.md`; the ledger's `study` and `method` fields; `contract_check.py` counts a kept research result as the video's own analysis; 11 golden cases (99).
- A fresh review of this work found 10 real faults before the merge, all fixed: study checks could be switched off by adding a calc; the untouched study template passed; `keep` overwrote silently; the watch runner counted finished parts, not requests, and named notes by part number; four pages put our own conditions in Albert's mouth; the "graded results only" condition had been dropped (restored as condition 4). A second pass found 3 more in those fixes, also fixed: `keep --replace` could delete another result whose name starts the same; the study template's labels could pass as a method; an ungraded lab result now needs Albert's yes for that use.
- `pipeline/research/watch_notes.py` (our own watch route: list, output folder and tool as arguments; resumes; stops at the daily allowance) replaces `research/video-notes/watchrun.py`; registry entry `gemini-watch`.
- Pages: `data/SOURCES.md` ("Our own research"), `data/sources.yaml`, `channel/VALUE.md`, `channel/POLICY.md` third read F, blueprints 1-4, `channel/GROWTH.md` section 3, `research/structure/README.md`, the research skill (version 1.3), two agent files, the video template.

## 2026-12-14 (gap audit: the skeleton, what is ours, the evidence)
- Value: `channel/VALUE.md`, `pipeline/qa/value_review_prompt.md`; `contract_check.py` gains VALUE, SOURCES and FRESH (`--stage upload`); template brief, outline, metadata, status and claims gain their fields.
- Facts: `data/SOURCES.md`, `data/sources.yaml`, `pipeline/facts/facts.py` (EDGAR company figures, Treasury debt, BLS, FRED; manifests; selftest), `integrations/public-data.md`, two feeds, `scripts/check_feeds.py` date fix; the pilot's `research/data/` example pull.
- Evidence: `channel/EVIDENCE.md` (24 rules graded); every blueprint has a version and an Evidence block.
- Structure: `research/structure/` (method, codebook, `videos.csv` with ten videos coded twice, `agreement.md`, `sample_A.csv`), `pipeline/research/structure_study.py`; `scoreboard.py report` by structure choice.
- Policy: `channel/POLICY.md` third read (corrections, upload-day check, complaints, living people, logos, data); `business/corrections.csv`.
- Fixes from the audit: four stale API-upload lines, type alignment across STRUCTURE and blueprints, length range, audience definition, economy news blocked, registry entries for the picture maker, vidIQ and the voice engine.
- Agents: each specialist file gains its 14 Dec duties; process steps 2c, 4b, 7b, 18e, 22c; quality gate 1a.
- Fresh review before the merge (12 real findings, all fixed): the facts tool takes one tag per series (Berkshire 2025 sales now $371.4 billion, was $247.2 billion); agreement no longer counts blanks (13 of 17 fields); the value check needs a sum built from ledger rows, a manifest beside a pull, three real lines; `rechecked` clears a stale row; structure blocks checked in full; evidence rows 6 and 15 to D.
- Second fresh review, of those fixes (7 real findings, all fixed): only sales use the "largest tag" rule (profit and equity are the shareholders' own: Berkshire 2025 profit $67.0 billion, not $67.3 billion); notes for conflicting figures and gaps; `--years` counts years; a sum must rest on sourced rows and never on itself; a made-up example counts only in an explainer; a kept source is `research/sources/` or a pull whose manifest matches; a future `rechecked` fails; `expect_not` in the test harness; coders' files kept and the agreement recomputed by the repo check. Third pass (1 real): the year window and balance-sheet rows no longer hang on the sales tag alone; a manifest vouches only for its own file; 88 golden cases.

## 2026-12-13 (agents-and-tools research: the team, the ledger, training; all on trial)
- Team: 15 specialist agent files in `.claude/agents/`, `channel/TEAM.md`; `scripts/engine.py` prints `agent:` in `next` and shows it on the board.
- Ledger and contracts: `content/_template/claims.yaml`, `pipeline/qa/contract_check.py` (CLAIMS, QUOTES, NAMES, LINES, PICTURES, NUMBERS, TIMINGS), `pipeline/voice/known_names.txt`, the pilot's `claims.yaml` (hook, worked example); handoff note template.
- Training: `evals/README.md`, `scripts/evals.py` (run, lessons, log, scorecard), `evals/golden/` (62 cases), `evals/levels.yaml`, `evals/gate_log.csv`, `evals/LESSONS_INDEX.md`; the repo check runs the golden cases and holds the agent files to their limits.
- Review pack: `pipeline/qa/review_pack.py`; the pilot's list in its `audits/`.
- Voice: `pipeline/voice/job_full.py` pins chatterbox-tts 0.1.7 and the weights revision; README section "The pin".
- Policy: `channel/POLICY.md` "second read" (API uploads, the November wave, invented quotes); marked the old lines in POLICY, LAUNCH, PIPELINE and ROADMAP.
- Template: status.md gains the ledger box and three contract-check boxes; README, process step 2b, quality-standard and checklist pointers.

## 2026-12-13 (system review)
- The production engine: `channel/ENGINE.md`, `scripts/engine.py` (board, next, start, check; `next --free` for two agents), `content/BOARD.md`, `ops/engine.json`, `/engine` command, router route.
- Gate 11b: `pipeline/qa/safety_check.py`, `pipeline/qa/compliance_review_prompt.md`; gate 4 fact review prompt `pipeline/qa/fact_review_prompt.md`.
- Upload extras: `pipeline/publish/publish_prep.py` (captions.srt from the voice timings, end-screen window, ad breaks, playlist, the facts for YouTube's AI question); the export includes the captions file.
- After publishing: `scripts/scoreboard.py`, `business/scoreboard.csv`, `business/channel_snapshots.csv`, `channel/GROWTH.md`; `business/TRACKER.md` now shows the 8,000-hour bar.
- Launch: `channel/LAUNCH.md`. Policy: `channel/POLICY.md` re-check of 13 Dec 2026 (sources listed there).
- Guards: `.claude/hooks/publish_guard.py` (wired in `.claude/settings.json`); `.agent-team.yaml` so CI and the pre-push hook run `tests/check_repo.py`; the check now also tests the board, the template counts, the end hold and the guard.
- Template: the close holds the end card 15-20 s; status.md gains the fact-review prompt, gate 11b, upload extras, after-upload and scoreboard boxes; metadata.json gains topic_id and pillar; UPLOAD.md gains the upload-day extras block.
- Pilot: gate 11b run (compliance review saved in its audits/); a death tag removed; the description says the pictures are AI-made; two source lines completed; captions.srt added; thumbnail A's wording is with Albert. No re-render.
- Voice: the reference clip `pipeline/voice/fenrir_ref.wav` is now in git and in the media dataset (a fresh clone could not voice a video before).


## 2026-12-14 (late evening, setup review: state generated, handoff rebuilt)
- `scripts/state.py` (`show`, `write`, `check`, `bundle`): the session file, state.json, the Now block of STATE.md and content/BOARD.md are generated from the engine and git; freshness is content, never file time. Stop hook, `session.sh end` and the session-start hook use it.
- `ops/asks.yaml` (Albert's queue, oldest first, with days) and `ops/legacy_exceptions.yaml` (the pilot's opening box has no recorded words of his; visible, never invented). The engine's board lists both and shows every STOP brake.
- `scripts/handoff.sh` now builds the bundle with `state.py bundle`: about 13,000 words (was 62,000), state and instructions first, the video's status page, an END line, a wider key scan; `--full` for everything. `continuity/BOOTSTRAP_PROMPT.md` rewritten for this repo; `continuity/INTAKE.md` says how work from another AI comes back.
- Engine: `start` fills media.json's folder; two open boxes for one approval are warned about; dates use the US Eastern clock; "newer than status.md" reads git commit times.

## 2026-12-15 (setup review, round 2: state and engine)
- Generated files (session file, state.json, the Now block, the board) carry no clock time and no commit id: writing twice, or after an unrelated commit, changes nothing.
- `ops/legacy_exceptions.yaml` and the code for it are removed. A ticked approval with no recorded words of Albert's is a STOP on that one video, listed through its ask (`pilot-opening-words`); other videos are not held.
- `python3 scripts/engine.py check --json` follows the fixed contract (fields `level, code, video, box, message, listed, ask`; exit 0 / 3 / 1 / 2). One function, `engine.moves()`, says which video may move and what its next step is; a held video is offered nowhere.
- Gate 4: `engine.round_limit()` reads `max_fix_rounds` (3); with more scored rounds than that the gate is open whatever the box says, and an agent's `[~]` never closes a box that is Albert's or that says he decides. His "no" (form `**Albert (D Mon YYYY, no):** "words"`) means: rework, then ask again.
- `ops/asks.yaml` is ONE queue of 90 questions (from the old 37 and the 82 of the setup review), each with a plain question, why, `blocks` (now / first-upload / later), a suggested default marked "(ours)" and a repo source; only three carry an `asked` date (the ones really sent on 14 Dec).
- `python3 scripts/state.py objective "<objective>" --task "<task>"` is the one hand-set field; `check` and the Stop hook insist on it. `show` lists the questions that block work now first, what he said in the last 7 days, and the evals inbox count.
- Handoff bundle: key scan reads `.githooks/secret-patterns.txt` and fails closed; it keeps itself to 15,000 words by cutting the longest page with a visible "CUT: read <path>" line; `--external` says what it removed and replaces names from `continuity/private_terms.txt`; text from another AI lands only in `continuity/handback/`.


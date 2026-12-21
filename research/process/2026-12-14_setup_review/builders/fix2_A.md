# fix2_A: state and engine, round 2 (builder A)
Work copy /tmp/wt/A2 (branch fix2/A). Nothing committed. Scratch copies deleted.

## Findings -> change -> test -> proof it failed before (round-1 commit 32c48c3)
Tests build a scratch repo (tests/state_fixture.py); none reads live videos, asks or topics. Each fails on 32c48c3 and was broken once by a mutation in a scratch copy and caught.
1. Generated files carry no clock or commit: scripts/state.py (session md, state.json, Now block, board), continuity/state.schema.json. Test tests/test_state_idempotent.py. Before: "write after an unrelated commit changed files", "holds a clock time". Mutation: clock back in text -> caught.
2-6, C1. `check --json` fields exit_code/stop/warn/items(level,code,video,box,message,listed,ask); exit 0/1/3, 2 on unreadable files; listed needs same video and covers phrase in that box; legacy mechanism and ops/legacy_exceptions.yaml removed; `next --json` works; engine.moves() is the one "may it move" answer. scripts/engine.py (brake_items, listed_ask, moves, run_check, main). tests/test_state_check_json.py, tests/test_state_asks.py. Before: KeyError 'box' / 'blocks'. Mutations (covers check removed; blocks check removed) caught.
7. CAN RUN WITHOUT ALBERT skips held videos, waiting boxes, covered boxes: state.py without_albert. test_state_show.py.
8, 16. ops/asks.yaml: 90 asks, blocks/default "(ours)"/source in repo; "asked" only on the three really sent. Order: now first, oldest first. test_state_asks.py.
9. Secret scan reads .githooks/secret-patterns.txt, fails closed, names the file: state.py load_patterns, scripts/handoff.sh fallback. test_state_bundle.py (Python and shell paths; missing, empty, bad pattern; a new list line refuses a file). Mutation (fail-closed removed) caught.
10. Bundle 15,000-word budget with "CUT: read <path>"; --external counts. Also fixed here: --external left the owner name in headings (state.py assemble). test_state_bundle.py. Mutation caught.
11. Eastern commit times under TZ=UTC and Asia/Tokyo. Mutation (TZ removed) caught.
12. INTAKE.md, BOOTSTRAP_PROMPT.md: holding area continuity/handback/ and untrusted rule. test_state_bundle.py.
13. objective command, check fails with the exact command, Stop hook exits 2: state.py, .claude/hooks/stop.sh. test_state_generated.py.
14. Gate 4: round_limit() (ops/engine.json, pinned 3), rounds counted as the larger of gate_log.csv and scorecards, over-limit box forced open, his yes dated on/after last round closes it, his "no" -> "Albert said no on <date>: rework, then ask again". tests/test_engine_gate4.py. Before: no rounds_allowed; no rework. Mutations (limit check off; limit 5) caught.
15, 17. show: recent-approvals (7 days), evals inbox line or "not available", counts; ET labels. test_state_show.py; mutation caught.
C9. session.sh end and Stop hook write no tracked file (learn.py --dry-run; ledger only if ignored). test_state_generated.py; mutation caught.

## Not closed
- tests/check_repo.py (4 builders' files): test_machinery_deps (huggingface_hub, librosa, playwright imports not in requirements-tests.txt); test_review_gate4 (review.py gate-4 test expects old behaviour with "his word"); pipeline/voice/README.md names voice/pronounce.json (missing); check_repo treats engine exit 3 as a crash and says "no legacy exception" - it must accept exit 0 and 3 and read the new JSON. tests/engine_stops.py and test_machinery_engine_stops.py use the old JSON shape.
- Old key shapes (Bearer, token=, unquoted KEY=) are no longer refused: the shared list lacks them.
- learn.py without --dry-run writes tracked files.

## For another builder
- Lead: untrack sessions/ledger/ (D2 adds .gitignore); ops/legacy_exceptions.yaml is deleted (index shows D).
- Copy review reports 04, 11, 00_* into research/process/2026-12-14_setup_review/ (asks cite 01-10 only).
- ~/.claude/youtube/voice.md differs from channel/voice.md (show warns).
- Add the missing key shapes to .githooks/secret-patterns.txt.

## Engine says next
- Pilot (buffett-real-engine): HELD by a STOP; check exit 3, listed via ask pilot-opening-words.
- NVIDIA video 2: gate 4 waiting on Albert (rounds decision, seven rounds) and opening v4.
- Topics: ASK Albert, launch-order topic 31 (SpaceX IPO).

## state.py show (branch video/nvidia-jensen-huang)
```
WHERE WE ARE  2026-12-15 00:35 ET  branch video/nvidia-jensen-huang  last commit 32c48c3 Rebuild the board after combining the six builder branches (14 Dec 23:54 ET)
Objective: build a faceless YouTube channel business
NEXT (agent): ASK: Ask Albert which topic starts next. The launch order says #31: The SpaceX IPO Explained Like You're 5
VIDEOS
- buffett-real-engine: 10. Package (gate 11) | HELD by a STOP
    held: 2026-12-12-buffett-real-engine: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** "his words": "v5 opening test...
- nvidia-jensen-huang: 4. Script cold review (gate 4) | WAITING ON ALBERT
WAITING ON ALBERT: 90 open; 14 block work NOW (oldest first), then 32 before the first upload, 44 can wait (ops/asks.yaml)
- [not asked yet; raised 13 Dec 2026] (follow-launch-order) May the engine follow the launch order without asking you each time? And should topic 33...
- [asked 14 Dec 2026, 1 day] (joined-voice-standard) Voicing the video in whole passages (read in one go, not sentence by sentence) is still a trial....
- [asked 14 Dec 2026, 1 day] (nvidia-opening-v4) Is opening test v4 (the first 25 seconds only) for the NVIDIA video right? Say yes, or give notes.
- [asked 14 Dec 2026, 1 day] (pilot-opening-words) What were your exact words when you approved the pilot opening (the Buffett video, test v5) on 13...
- [not asked yet; raised 14 Dec 2026] (brief-promise-3) The third promise in video 2’s brief was reworded so the viewer test would pass: “which two t...
- [not asked yet; raised 14 Dec 2026] (chapter7-wording) Chapter 7 of the NVIDIA video (the investigation): use the filing’s own verb (“resulted in a...
- [not asked yet; raised 14 Dec 2026] (clear-local-folders) A standing yes to clear local work folders once a version is final and safely stored?
- [not asked yet; raised 14 Dec 2026] (dates-spoken-form) Should dates be said the way a narrator says them (“the fifth of March”) instead of “five M...
- (+6 more that block now)
RECORDED AS ALBERT'S WORDS IN THE LAST 7 DAYS (memory/APPROVALS.md)
- 14 Dec | 2026-12-14-nvidia-jen... | Video 2 topic, title A and the angle | "Angle A / Title A"
- 14 Dec | 2026-12-14-nvidia-jen... | Video 2: make the content useful, ins... | "We have enough research on structure to procee...
- 14 Dec | 2026-12-14-nvidia-jen... | topic, title A and the angle (status.... | "Angle A / Title A"
- 13 Dec | 2026-12-12-buffett-re... | Old media cleared (process step 18c) | "Yes"
- (+31 older rows in memory/APPROVALS.md)
evals inbox: 11 open, 0 overdue pointer(s) (oldest 1 days)
CAN RUN WITHOUT ALBERT (before a turn ends, schedule your own wake-up for these): nothing
OTHER LIVE WORK COPIES
- /home/claude/youtube-studio on process/setup-review: 0 uncommitted file(s), 6 commit(s) behind origin/main
- /home/claude/youtube-studio-structure-study-A on structure-study-A: 3 uncommitted file(s), 83 commit(s) behind origin/main
- /tmp/wt/A on fix/state: 0 uncommitted file(s), 6 commit(s) behind origin/main
SCHEDULES: secret-scan-full-history Sun 04:23; feed-health weekdays 08:40; weekly maintenance Sun; engine pass OFF; monthly review OFF; coach weekly weekly; learning-loop nightly ~02:17 (07:17 UTC); structure study nightly 03:10 (08:10 UTC)
FILES SENT TO ALBERT, WHERE STORED (media.json)
- buffett-real-engine: Greattests/youtube-studio-media videos/2026-12-12-buffett-real-engine/ (8 file(s): final/upload-1080p.mp4, final/master-1080p.mp4, final/thumbnail.png, ...)
- nvidia-jensen-huang: Greattests/youtube-studio-media videos/2026-12-14-nvidia-jensen-huang/ (5 file(s): voice/hook.wav, voice/hook_mix.wav, previews/opening-v4-hook.mp4, ...)
WARNINGS
- local main is 87 commit(s) behind origin/main (as last fetched; add --fetch to re-ask GitHub)
- 36 uncommitted file(s) in this work copy: commit them, or the next AI cannot see them
- STOP: 2026-12-12-buffett-real-engine: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** "his words": "v5 opening test approved b...
- ~/.claude/youtube/voice.md differs from channel/voice.md: the yt-* skills would load another voice. Fix: bash scripts/sync_voice.sh
- automatic checks on GitHub are not read here: run bash scripts/ci_status.sh (red = unknown until you do)
THEN READ: AGENTS.md; channel/AGENT_STANDARDS.md; the video's content/<folder>/status.md. Rules, not state.
```

## engine.py check (exit 3)
```
WARN  no channel yet: 1 video(s) are at the package or upload stage and cannot be published (channel/LAUNCH.md is Albert's list)
STOP  2026-12-12-buffett-real-engine: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** "his words": "v5 opening test approved by Albert 13 Dec 2026 04:17 ET (Hugging Face " (only Albert's own words tick an approval)  [waiting on Albert: ask pilot-opening-words]
WARN  2026-12-12-buffett-real-engine: status.md lacks 26 box(es) the template has (first: "Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B "): add them or mark them [~] n/a with the reason (a template change does not reach a live video by itself)
WARN  2026-12-14-nvidia-jensen-huang: status.md lacks 6 box(es) the template has (first: "Hook voiced: passages joined (V13, on Albert's yes), four ta"): add them or mark them [~] n/a with the reason (a template change does not reach a live video by itself)
WARN  8 of the next 10 titles use one formula ("Explained Like You're 5"). Albert, 14 Dec 2026: "we will edit those as we go along": look at each title again at packaging (channel/GROWTH.md, Title mix)
1 STOP, 4 WARN  (videos in production 1/2; 2026-12 $4.47 logged)
```

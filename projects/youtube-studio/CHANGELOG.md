# Changelog

## 2026-12-11
- Repo set up from agent-team-template v5.2: project charter, channel bible (draft), pipeline doc and pilot code, 11 yt-* skills, video template, production playbook, integration cards, research notes, business tracker.

## 2026-12-13 (system review)
- The production engine: `channel/ENGINE.md`, `scripts/engine.py` (board, next, start, check; `next --free` for two agents), `content/BOARD.md`, `ops/engine.json`, `/engine` command, router route.
- Gate 11b: `pipeline/qa/safety_check.py`, `pipeline/qa/compliance_review_prompt.md`; gate 4 fact review prompt `pipeline/qa/fact_review_prompt.md`.
- Upload extras: `pipeline/publish/publish_prep.py` (captions.srt from the voice timings, end-screen window, ad breaks, playlist, the facts for YouTube's AI question); the export includes the captions file.
- After publishing: `scripts/scoreboard.py`, `business/scoreboard.csv`, `business/channel_snapshots.csv`, `channel/GROWTH.md`; `business/TRACKER.md` now shows the 8,000-hour bar.
- Launch: `channel/LAUNCH.md`. Policy: `channel/POLICY.md` re-check of 13 Dec 2026 (sources listed there).
- Guards: `.claude/hooks/publish-guard.sh` (wired in `.claude/settings.json`); `.agent-team.yaml` so CI and the pre-push hook run `tests/check_repo.py`; the check now also tests the board, the template counts, the end hold and the guard.
- Template: the close holds the end card 15-20 s; status.md gains the fact-review prompt, gate 11b, upload extras, after-upload and scoreboard boxes; metadata.json gains topic_id and pillar; UPLOAD.md gains the upload-day extras block.
- Pilot: gate 11b run (compliance review saved in its audits/); a death tag removed; the description says the pictures are AI-made; two source lines completed; captions.srt added; thumbnail A's wording is with Albert. No re-render.
- Voice: the reference clip `pipeline/voice/fenrir_ref.wav` is now in git and in the media dataset (a fresh clone could not voice a video before).


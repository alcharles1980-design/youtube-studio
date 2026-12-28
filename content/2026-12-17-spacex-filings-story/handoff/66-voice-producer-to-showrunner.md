# Handoff: voice-producer to showrunner (28 Dec 2026)

1. **Done:** sample A3 (clean sound, A's takes) in /home/claude/v5_handoff; pipeline/voice/directed.py (full narration, not launched); pipeline/qa/sound_check.py; launch_job.py counts a row's own takes; job_full.py writes word times; hook_words.json re-anchored.
2. **Checks run:** test_pipeline_launch, test_pipeline_voice_tools, test_sound_check all good; contract_check --stage voice on v5_joined_lines.json 0 FAIL 4 WARN; directed launch dry run; analyse-pick-assemble dry run on 16 sample takes; A3 listen_check 0 flags. Report: audits/2026-12-28_v5_voice_sound.md.
3. **Open doubts:** nobody has listened by ear; the in-job word timing has not run; assemble_joined.py and assemble.py still add the echo (not changed: they rebuild older videos).
4. **For the next stage:** after Albert's yes: `directed.py launch content/2026-12-17-spacex-filings-story --version A --go`, then fetch --into DIR, assemble --takes-dir DIR.
5. **Definition of done met:** yes for the sample and the preparation; the full narration is not made.
6. **Suggestion:** NEW: drop aecho and the added noise from assemble.py and assemble_joined.py for new videos, and run sound_check in contract_check; evidence: audits/2026-12-28_v5_voice_sound.md.

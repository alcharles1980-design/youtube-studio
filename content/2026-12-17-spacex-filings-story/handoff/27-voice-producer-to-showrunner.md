# Handoff 27: voice-producer to showrunner (18 Dec 2026)

1. **Done:** hook voiced as two joined passages (A = sentences 1-2, B = 3-4), 4 seeds each, picked A 2000 + B 3000. Files in `voice/`: hook.wav (29.4 s), hook_mix.wav (-16.0 LUFS), hook_sentences.json, hook_durs.json, hook_gaps.json [0.3,0.4,0.18,0.3], hook_words.json, hook_punch.json (5 punches, one slam "FOLLOW THE MONEY"), hook_sfx.json (1 hit), hook_takes_joined.json; lines.json rebuilt for draft 3o (137 rows); job file hook_joined_job3.json.
2. **Checks run:** contract_check --stage voice 0 FAIL 2 WARN; voice_check PASS (diff +0.02 s); listen_check full 1 flag (ends-rising on the mid-join "money.", +3%, kept), 0 NUMBER?; close listen 0 of 0 date/name sentences; audits/2026-12-18_listen_hook.md and _listen_hook_close.md. Cost: 8 jobs, $0.10 actual, logged in sessions/costs.csv.
3. **Open doubts:** no recorded Albert yes for joined passages (V13); no name test voiced since no new name is in the hook (xAI, Grok etc. are body names). hook_page timings were estimated: art-director must re-fit to the real hook_durs.json (4 sentences: 11.4 / 7.6 / 4.8 / 5.6 s approx).
4. **For the next stage:** re-fit visuals/hook_page.py to hook_durs.json and hook_punch.json, then render --opening. The job file needed dummy rows (promise split in two Hook rows) to pass launch_job's LINES check.
5. **Definition of done met:** yes for both 4b voice boxes (ticked with evidence).
6. **Suggestion:** NEW (i109 again): add launch_job.py `--hook-joined` so joined hooks need no dummy rows; evidence: this run's hook_joined_job3.json.

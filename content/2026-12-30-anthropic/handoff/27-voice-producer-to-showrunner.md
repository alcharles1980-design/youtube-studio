# 27: voice-producer -> showrunner (30 Dec 2026, voice files moved to script draft 11)

1. **Done:** `voice/lines.json` (199 lines), `anth1_direction.json`, `anth1_joined_lines.json` (89 passages), `directed_A_job1..8.json` (4 takes a passage, 356 takes; jobs 1-2 = hook and chapter 1), `names_test_anth.json` (22 takes: every name contract_check flags, plus Amodei respelt). Raw chain. Draft 10 changed one sentence (chapter 1): direction, lines, the joined passage and job files 1-2 moved (passages shared out again between the two); jobs 3-8 and the names test unchanged. Draft 11 changed one sentence (the lawsuits sentence): direction, lines, the joined passage and job files 3-8 moved; jobs 1-2 and the names test unchanged. **Nothing launched.** No box ticked (Albert has not decided on the script).
2. **Checks run:** prep_lines: 199 lines, no digit left in `say`. say.py --check read. contract_check --stage voice: LINES PASS (lines.json and the joined file), DATES PASS; 4 FAIL, all review gates: REVIEWED-VERSION, GATE-4, SCORECARD, VALUE_REVIEW. directed.py prepare ran. Launch dry runs were NOT re-run for drafts 10 or 11 (the call was blocked by the session's auto mode); on draft 9 every job, the names test too, was refused by the STAGE GUARD while gate 4 was open, and gate 4 is still open. Command flags read in the scripts' code. Money: video $2.23 logged of $7.50 (spend_check PASS); month $35.48 logged of $40.
3. **Open doubts:** names not yet heard; the month has $4.52 left for everything, pictures included.
4. **For the next stage (in this order, from the repo root, after gate 4 is closed).** `V=content/2026-12-30-anthropic`. Estimates are at $0.40 an hour; "worst" is every job running to its timeout.
   - **A. Names test** (about $0.07, worst $0.40 as the guard counts it, about 10 min):
     `python3 pipeline/voice/launch_job.py spxanthnames $V/voice/names_test_anth.json --timeout 900 --round-jobs 1 --go`
     `python3 pipeline/voice/launch_job.py --fetch JOB_ID spxanthnames --into WORK/anth_names`
     `python3 -c "import glob; from faster_whisper import WhisperModel as W; m=W('medium.en',device='cpu',compute_type='int8'); [print(f, ''.join(s.text for s in m.transcribe(f,language='en')[0])) for f in sorted(glob.glob('WORK/anth_names/wav/*.wav'))]"`
     Listen to each. Fix a wrong name in `voice/pronounce.json`, then re-run prep_lines and `python3 pipeline/voice/directed.py prepare $V --version A --name anth1 --takes 4 --jobs 8 --quotes`.
   - **B. Chapter 1** (jobs 1-2, about $0.18, worst $0.33, about 15 min):
     `python3 pipeline/voice/directed.py launch $V --version A --name anth1 --first-only --timeout 1500 --go`
     `python3 pipeline/voice/directed.py fetch $V --version A --name anth1 --first-only --into WORK/anth_takes`
     `python3 pipeline/voice/directed.py assemble $V --version A --name anth1 --takes-dir WORK/anth_takes --first-chapter`
     Send him `WORK/anth_takes/out/chapter.wav` to hear.
   - **C. The rest** (jobs 3-8, about $0.64, worst $1.00; all 8 together worst $1.33):
     `python3 pipeline/voice/directed.py launch $V --version A --name anth1 --timeout 1500 --go`
     `python3 pipeline/voice/directed.py fetch $V --version A --name anth1 --into WORK/anth_takes`
     `python3 pipeline/voice/directed.py assemble $V --version A --name anth1 --takes-dir WORK/anth_takes --out $V/voice`
     `cp $V/voice/hook.wav $V/voice/hook_mix.wav && python3 $V/visuals/v5/push_voice.py`
     Then, with D=2026-12-30:
     `for x in hook body; do python3 pipeline/voice/scrap_check.py $V/voice/$x.wav $V/voice/${x}_sentences.json --out $V/audits/${D}_scrap_$x.md; done`
     `for x in hook body; do python3 pipeline/qa/listen_check.py $V/voice/$x.wav $V/voice/${x}_sentences.json $V/audits/${D}_listen_$x.md; done`
     `python3 pipeline/qa/listen_check.py $V/voice/body.wav $V/voice/body_sentences.json $V/audits/${D}_listen_close.md --close`
     `python3 pipeline/qa/listen_check.py $V/voice/hook.wav $V/voice/hook_sentences.json $V/audits/${D}_listen_close_hook.md --close`
     `python3 pipeline/qa/voice_check.py $V`
   - Total for A to C: about $0.89; worst about $1.73.
5. **Definition of done met:** no: no voice yet, by instruction.
6. **Suggestion:** NEW: the STAGE GUARD also refuses a names test (a few names, cents), so names cannot be proven while the script is in review; let a `names_test_*` file through without gate 4.

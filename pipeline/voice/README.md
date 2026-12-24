# Channel voice (from 12 Dec 2026): Chatterbox "voice D"
Chosen by Albert after a blind-ish comparison (research/voice-test/2026-12-12-naturalness): Chatterbox (Resemble AI,
MIT licence, commercial use OK), conditioned on our own Kokoro am_fenrir clip (`fenrir_ref.wav`, 12 s: **this clip is the channel's voice**; it is kept in git at `pipeline/voice/fenrir_ref.wav` since 13 Dec 2026, with copies on Hugging Face in `Greattests/cu-tts-test` and `Greattests/youtube-studio-media` under `brand/voice/`). Settings since 13 Dec 2026:
exaggeration 0.65, cfg_weight 0.35 (the job's defaults; 0.45 / 0.4 were the v1-v4 settings). Kokoro (Fenrir 0.9) = free CPU fallback.
**Standard from 13 Dec 2026 (rule R13, punchy but flowing):** livelier settings (exaggeration 0.65, cfg_weight 0.35),
FOUR takes of every line, and the takes picked together so the read sounds like one performance.
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. **The voice round (the default; Albert, 23 Dec 2026: "Cloud picks"):** `python pipeline/voice/launch_job.py <prefix> content/<video>/voice/lines.json`
   (dry run: prints the cost), then add `--go`. Up to 12 t4-small jobs, each makes all four takes of its lines and scores them in the job; about
   $0.65 for ~63 passages, worst case $2.40. A round is known by what it voices (each line's spoken text, row, seeds, settings, clip and
   engine), not by prefix, split, video folder or clone: the same command again launches only what is missing, finished audio is never voiced or
   paid again (`--again` included; to voice anew give other `--seeds`), and the hook's takes are reused by the full round. The row number is in the key because the take seed comes from it, so an inserted or removed
   line voices every line after it again. A changed scorer, or a
   known name added that a line holds, re-scores that finished audio in a score-only job (cents); collect refuses until it has run. Money: the worst case of the
   whole round against the per-run limit ($3, `ops/engine.json` `run_limit_usd`) and the video and month budgets; above them a recorded approval
   (`--approval`). A body round is refused before gate 4 is done and the opening approved. A job that fails twice needs its cause fixed, then `--again`.
3. `python pipeline/voice/launch_job.py <prefix> content/<video>/voice/lines.json --collect PICK_DIR --wait` (with the launch's `--seeds`, `--exag`,
   `--cfg`, `--hook-only` if any): ACTUAL costs from the hub's record in any clone, the best path over all the lines'
   scores, `PICK_DIR/wav/NNN.wav` + `takes.json`. **These picks are the reference.** A failed job is fixed and run again in the cloud.
   `pick_takes.py` on this machine is not the reference: it needs `--local "why"` and never writes over cloud picks.
4. Hook gaps: write `voice/hook_gaps.json` (one gap per hook line): ~0.18 s when the next line continues the thought,
   ~0.30-0.45 s where the story turns, ~0.3 s before the question. Without the file, assemble.py uses the same rule.
5. `python assemble.py lines.json PICK_DIR/wav OUT` (the hook count is read from `HOOK_PARAGRAPHS` in spec.py and the Hook rows of
   lines.json; they must agree; there is no default; an optional 4th argument must match them) -> hook.wav, body.wav, sentences.json, hook_sentences.json, body_sentences.json, hook_durs.json (`durs` per sentence, `pdurs` per paragraph; mastered,
   -16 LUFS). Optional hook speed-up: `ffmpeg -af atempo=1.04` at most, and divide hook_durs by the same factor.
6. `python pipeline/qa/listen_check.py hook.wav hook_sentences.json` and `... body.wav body_sentences.json`: any NUMBER? line
   means a take said a wrong number: re-pick or re-voice it (0 allowed). Listen to every UNCLEAR?, RUSHED END? and ENDS
   RISING/FLAT? line and swap the take where it sounds wrong; flags you listened to and kept are fine (the benchmark had 49).
7. Hook punches and effects. To place them on spoken WORDS so they survive a re-voice (fixed seconds break every time the
   voice changes): write a word list in the video's voice folder, named hook_words.json (format and example: `pipeline/audio/anchor_punches.py`,
   `pipeline/audio/hook_words.example.json`), then `python pipeline/audio/anchor_punches.py <hook wav> <the word list> <the video's voice folder>`
   writes both files below; check them by ear and by eye, and tune by hand if needed. The files: `voice/hook_punch.json` (zoom punch on key words, `hit` for a shake on the biggest
   numbers, at most 2-3 slammed phrases with `txt`, each starting as the phrase starts and gone before the scene cuts)
   and a sparse effects list mixed with `python pipeline/audio/sfx.py hook_sfx.json hook.wav hook_mix.wav`
   (hits on the biggest numbers, a whoosh only where the story turns, nothing over sad or serious lines).

8. No copying: the opening test and the full render both play `voice/hook_mix.wav` when it exists, else `voice/hook.wav`
   (`pipeline/qa/voice_check.py pick_narration`, prints the sha256), and stop when a narration file's length and its timing file
   (`hook_sentences.json`, `body_sentences.json`, `hook_durs.json`) differ by more than 0.5 s. Run `python3 pipeline/qa/voice_check.py content/<video>`
   yourself after step 5.

Pronunciation: names and abbreviations the voice says wrongly go in the VIDEO's own `content/<video>/voice/pronounce.json` (`{"respell": {...}, "after": {...}}`; a video voiced before 14 Dec 2026 may add `"splitter": "v1"` to keep its old sentence splitting, the Buffett pilot only;
read by prep_lines.py; shared code keeps only general rules; codes such as H100 / B200 / 3M are spelled by the general rule); Chatterbox general respellings in
`prep_lines.py` (`CB`), Kokoro respellings in the brand skill's `say.py` (`PRON`); never respell inside script.md.
`listen_check.py` confirms them. New names on a new topic (e.g. Vanguard, Bogle, S&P, SPIVA, ETF): voice one test line
each first.

Older steps (v3, kept for reference):
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. Upload lines.json + fenrir_ref.wav to the private HF dataset Greattests/cu-tts-test (v3/), run `job_full.py` as an HF Job
   on t4-small (~25 min for 190 sentences, about $0.20). Output v3/wav.tar.
3. `python assemble.py`: trims each clip, adds pauses by sentence length/punctuation/paragraph/section, room tone,
   EQ, compression, -16 LUFS -> hook.wav, body.wav, sentences.json (timings for the renderer).
4. `python pipeline/qa/listen_check.py body.wav sentences.json` (pilot v3: 5 of 181 flagged, all number formatting/name spelling).

## The pin: the engine is archived, so its version and weights are fixed (13 Dec 2026)
Resemble AI's site now lists Chatterbox under its research archive, no longer offered as a product, and second-hand
reports say the project's README calls it retired research, no longer maintained (we could not read that notice
ourselves). The licence is MIT, so we may keep using it, but nobody will fix it and its files could be withdrawn.
- `job_full.py` installs **`chatterbox-tts==0.1.7`** (released 26 Mar 2026; the newest release, and the one every
  pilot voice job got) and loads the **five weight files at revision `5bb1f6ee58e5`** of `ResembleAI/chatterbox`
  (last changed 10 Jun 2026, so also what the pilot used): `ve.safetensors`, `t3_cfg.safetensors`,
  `s3gen.safetensors`, `tokenizer.json`, `conds.pt`, 3.2 GB together. Same files and same loader as before; only the
  version and revision are now written down. (The package itself fixes torch, transformers and diffusers at exact
  versions; the smaller libraries those pull in are not fixed.)
- **Checked 13 Dec 2026** with a one-line job (`launch_job.py pintest ... --only 1`, 111 s on a T4, $0.01): the pinned
  engine gave back the pilot's own take of line 1 (same seed): same length, 3.32 s, and no sample differing by more than
  one part in a million. So the pin changes nothing about the voice.
- Environment switches, for a test only: `CHATTERBOX_VERSION`, `CHATTERBOX_REV`, `CHATTERBOX_WEIGHTS` (a repo that
  holds the five files; this is how our own copy would be used).
- **Not done, Albert's call:** keeping our own copy of the five files (3.2 GB) in a private Hugging Face model repo,
  so the voice survives if the public files are withdrawn. **Also his call:** a blind test of a successor voice
  (candidates named in the research: Qwen3-TTS and VoxCPM2, both reported as Apache 2.0; not tried by us). Either
  changes the channel's voice only through a blind test and his yes (QUALITY_STANDARD section 5).


## The voice round and its picks (23 Dec 2026, `docs/VOICE_SPEED.md`)
Steps 2-3 above. About 10 minutes (trial) against about 30 for four one-take jobs and picking here. The listen-back (step 6) gates every take,
as before. `takes.json` carries each take's `prosody` measures; they do not affect the pick. `--single` starts one unscored job (test takes,
e.g. a NAMES warning): `--fetch JOB_ID PREFIX --into DIR`, then listen; no video's picks come from it.

## Joined passages: a TRIAL (flaw V13; standard only on Albert's word)
(Added 19 Dec 2026: his word came, 04:28 ET: joined passages are the STANDARD for every voice, "perfectly seamless" (channel/RULES.md R13); this section's trial wording is history.)
`pipeline/voice/assemble_joined.py` builds the hook from passages voiced as one piece (sentences 1-3, then 4-5) instead of one clip a sentence, cutting each
passage at the quietest point between sentences and keeping the voice's own pause. Used for the NVIDIA hook (14 Dec 2026); until Albert says it is the standard,
`assemble.py` is. Usage (see the file's docstring): `python pipeline/voice/assemble_joined.py voice/lines.json voice/hook_gaps.json OUT --passage A.wav:3:billion,before --passage B.wav:2:us`
(`:N` = sentences in the passage; the optional word list = the transcript's last word of each sentence but the last). It records `say` for every sentence.
Check: from the NVIDIA takes (`videos/2026-12-14-nvidia-jensen-huang/voice/hook_joined_inputs.tar` on Hugging Face) it gives hook_raw.wav byte for byte,
the same sentence times and durations as the approved hook, and a master that differs from hook.wav by at most 0.009 in amplitude (the room-tone noise).
**Body from joined passages (15 Dec 2026):** the job voices `content/<video>/voice/body_joined_lines.json` (one row per passage; `say` is what is voiced, `idx` the lines.json rows it holds) as `wav/NNN.wav`, NNN = the passage number; `pick_takes.py` reads that file as it is (it only needs `text`). Then
`python pipeline/voice/assemble_joined.py body content/<video>/voice/body_joined_lines.json voice/lines.json PICK_DIR/wav OUT` -> `body.wav` (-16 LUFS), `body_sentences.json` (voice time, from 0; per-sentence `say`), `body_joins.json`, `body_passages.json`. Sentences are cut at the quietest point by Whisper word times; the voice's own pause is kept inside a passage (0.30-0.50 s); after a passage the gap is assemble.py's body rule. `voice_check.py` reads the result unchanged. Test: `tests/test_pipeline_joined_body.py`.

## Joined body: the full command sequence (added 16 Dec 2026, from video 2's first joined body; PILOT_LESSONS 73)
Three steps were done by hand on 16 Dec 2026 (the tar download, the take-folder path, the combined timings); the tools now do them.
(Steps 1-3 replaced 23 Dec 2026 by the voice round.)
1. `python3 pipeline/voice/launch_job.py <P> content/<video>/voice/body_joined_lines.json --status content/<video>/status.md` (dry run), then `--go`.
2. `python3 pipeline/voice/launch_job.py <P> content/<video>/voice/body_joined_lines.json --collect PICK --wait`
3. PICK holds the reference picks (`wav/NNN.wav`, `takes.json`).
4. `python3 pipeline/voice/assemble_joined.py body content/<video>/voice/body_joined_lines.json voice/lines.json PICK/wav OUT` -> body.wav,
   body_sentences.json, and `sentences.json` = the hook's `hook_sentences.json` (OUT's, else the video's `voice/`) + the body's rows.
5. Copy body.wav, body_sentences.json and sentences.json into `content/<video>/voice/`; `python3 pipeline/qa/voice_check.py content/<video>`;
   `python3 pipeline/qa/listen_check.py voice/body.wav voice/body_sentences.json` (what to do with its flags: `channel/PILOT_LESSONS.md` row 75,
   a proposal awaiting Albert); `python3 pipeline/qa/contract_check.py content/<video> --stage render` (TIMINGS, HOLDS).
Tests: `tests/test_pipeline_voice_tools.py`, `tests/test_pipeline_joined_body.py`.

Dates (flaw V14, added 17 Dec 2026; Albert, NVIDIA full video v1): `prep_lines.py` says "22 January" as "the twenty-second of January" and "January 22" as
"January the twenty-second" (`spoken_dates()`; not for splitter v1, the pilot). `contract_check.py --stage voice` DATES fails on a bare number before a
month in `voice/lines.json`; in the listen-back, listen to every date. Test: `tests/test_pipeline_spoken_dates.py`.

## Close listen, saved listen-back, retakes, video time (added 17 Dec 2026; NVIDIA v2 fix, PILOT_LESSONS 78-81)
Albert watched full video v2 and had no more notes (17 Dec 2026, 02:18 ET); these are the steps the v2 fix did by hand, now tools.
- **Whisper small cannot prove a date or a name** (PILOT_LESSONS 78). With no prompt it writes a spoken "the twenty-second of January" as
  "22 January" and "CUDA" as "cootie". `pick_takes.py` now hears every take of a date line (and of a line where small missed a known name) again
  with medium.en (env `PICK_CLOSE_MODEL`, '' to switch off) and keeps only takes heard saying the form (`spoken_forms.py`); it prints
  `CLOSE-LISTEN: line N` where no take is, and `takes.json` carries `heard_close` and `forms_missing`. Then the close listen:
  `python3 pipeline/qa/listen_check.py content/<video>/voice/body.wav content/<video>/voice/body_sentences.json content/<video>/audits/<date>_listen_close.md --close`
  (medium.en on every date and known-name sentence, each cut out; FORM? when the form is missing: re-pick, re-voice, or answer it in status.md).
- **Both reports are saved in the video's audits/** (PILOT_LESSONS 79), never left in /tmp: the full pass as `audits/<date>_listen_body.md`
  and the close listen as `audits/<date>_listen_close.md`. Each starts with a Stamp line (the sentences file's sha256, the model, the mode).
  `contract_check.py --stage render` LISTEN-BODY FAILs when either is missing or stamped with older timings (a re-assembled body needs both again).
- **Retaking a few passages of a joined body** (PILOT_LESSONS 80; ~45 minutes on 17 Dec 2026, by hand):
  1. `python3 pipeline/voice/retake_passages.py subset content/<video>/voice/body_joined_lines.json content/<video>/voice/retake_<name>_lines.json --rows 14,15 --grep CUDA`
     (prints "subset row N = passage K"; each row keeps `full_row`).
  2. A voice round on the subset file, with a prefix of its own: `launch_job.py <P> .../retake_<name>_lines.json --go`.
  3. `launch_job.py <P> .../retake_<name>_lines.json --collect RETAKE_PICK --wait` (its wav/NNN.wav are numbered by the subset row).
  4. `python3 pipeline/voice/retake_passages.py swap .../retake_<name>_lines.json FULL_PICK RETAKE_PICK NEW_PICK --lines content/<video>/voice/body_joined_lines.json`
     (FULL_PICK = the previous full pick folder, copied, never written over; NEW_PICK/retake.json records each swap).
  5. `assemble_joined.py body ... NEW_PICK/wav OUT`, copy into `voice/`, `voice_check.py`, both listen reports again, then the render (cached chunks re-used).
  **Keep every pick folder on Hugging Face:** `Greattests/youtube-studio-media`, `videos/<folder>/voice/picks/<name>/` (wav/ and takes.json). On
  17 Dec 2026 the previous full pick lived only in /tmp; a workspace reset would have meant re-voicing the whole body. No tool uploads it yet (INBOX i044).
- **Albert's note times are video times** (PILOT_LESSONS 81): `voice/sentences.json` body rows start again at 0 (voice time, about the hook's
  length behind the video). `python3 pipeline/qa/at_time.py content/<video> 2:46 3:03` names the sentence playing at each video time.
Tests: `tests/test_pipeline_close_listen.py`, `tests/test_pipeline_retake.py`, `tests/test_pipeline_at_time.py`.

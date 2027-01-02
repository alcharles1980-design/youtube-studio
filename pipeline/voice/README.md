# Channel voice (from 12 Dec 2026): Chatterbox "voice D"

**The listen-back runs in the cloud (30 Dec 2026, P117):** the main chat runs `python3 pipeline/cloud_checks.py listen content/<folder>` on the pushed commit and the reports come back into `audits/`. Wherever this page says `listen_check.py`, that is meant; do not run it on this machine (a local run holds the heavy lock the film needs).
Chosen by Albert after a blind-ish comparison (research/voice-test/2026-12-12-naturalness): Chatterbox (Resemble AI,
MIT licence, commercial use OK), conditioned on our own Kokoro am_fenrir clip (`fenrir_ref.wav`, 12 s: **this clip is the channel's voice**; it is kept in git at `pipeline/voice/fenrir_ref.wav` since 13 Dec 2026, with copies on Hugging Face in `Greattests/cu-tts-test` and `Greattests/youtube-studio-media` under `brand/voice/`). Settings since 13 Dec 2026:
exaggeration 0.65, cfg_weight 0.35 (the job's defaults; 0.45 / 0.4 were the v1-v4 settings). Kokoro (Fenrir 0.9) = free CPU fallback.
**Standard from 13 Dec 2026 (rule R13, punchy but flowing):** livelier settings (exaggeration 0.65, cfg_weight 0.35),
FOUR takes of every line, and the takes picked together so the read sounds like one performance.
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. `python pipeline/voice/launch_job.py <prefix> voice/lines.json` (dry run: prints the cost), then add `--go`. The same command again never launches a second job (it adopts the one that is out; a finished one needs `--again`; `pipeline/paidjob.py`). Run FOUR
   jobs in parallel, one take each, each on its own prefix: `<prefix>` plain (the 1000+i take), then `<prefix>s2000
   --seeds 2000`, `<prefix>s3000 --seeds 3000`, `<prefix>s4000 --seeds 4000` (a three-seed job takes ~2.5 h and hits
   the timeout: measured 13 Dec 2026, ~17 s a take). About $0.35 each, ~$1.40 for ~170 lines. launch_job.py counts the worst case for the WHOLE round (4 x price x timeout = $2.40 at the defaults), refuses above the per-run limit ($3 from 19 Dec 2026, `ops/engine.json` `run_limit_usd`; it was $1.00) without a recorded approval (`--approval`), refuses a body job before gate 4 is done and the opening approved (`--hook-only` voices the hook after gate 4), logs the estimate itself, and `--fetch JOB_ID PREFIX` / `--settle` fill the actual cost. Untar both into take folders for step 3.
3. `python pick_takes.py lines.json PICK_DIR TAKE_DIR [TAKE_DIR ...]`: Whisper accuracy (numbers included), pitch
   kept close between neighbouring lines, statements ending falling, clean tails; best path over the whole read.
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
   R13 -> no sound effects for now: `sfx.py` gets a file holding `[]` (Albert, 1 Jan 2027); an opening he approved is never re-mixed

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
- **Our own copy, made 29 Dec 2026** (Albert, 21:33 ET: "Yes"): private model repo `Greattests/voice-engine-chatterbox-copy`, revision `ffe8d751a260`:
  the five files (3.19 GB; each one's size and sha256 equal to the original at the pinned revision), the package 0.1.7 (wheel and source), its
  MIT LICENSE and the original README. The engine's own README now says it itself: retired since August 2026, no longer maintained (read 29 Dec 2026).
- **Revision to use: `1625f89ea19608d2234b02c1c5a32efb063077f1`** (30 Dec 2026): the same files plus `resemble-perth` 1.0.1 (the maker's
  watermark package, wheel 34 MB, sha256 `65e9c37531b1a128a4a56226b75dece4521683cf3611b0b2a5ffe234f00c9342`, and its MIT licence, which allows
  keeping a copy when the notice stays with it).
- **The switch: `launch_job.py ... --from-copy`** (off by default; `directed.py launch` does not pass it). The job then installs the engine and
  perth from the copy and loads the weights from the copy; without it, PyPI and the maker's public weights as before.
  Proven 30 Dec 2026: a weights-only job and a `--from-copy` job (`6b34b3a4d7c8c7969f527247`) each gave the same take as the original
  (research/tools/2026-12-30_voice-copy-proof.md, on the video's branch until merged).
- **Still from PyPI, not in the copy** (versions of the successful job `6b34af17d7c8c7969f526951`). Small packages that could vanish:
  `s3tokenizer==0.3.0`, `conformer==0.3.2`, `spacy_pkuseg==1.0.2`, `pykakasi==2.3.0`, `pyloudnorm==0.2.0` (no other package from the maker).
  Ordinary ones, version noted only: `torch==2.6.0+cu124`, `torchaudio==2.6.0+cu124`, `transformers==5.2.0`, `diffusers==0.29.0`,
  `librosa==0.11.0`, `numpy==1.26.4`, `safetensors==0.5.3`, `gradio==6.8.0`, `omegaconf==2.4.0`, `huggingface_hub==1.33.0`.
  Only those the engine's own package file fixes are fixed at install; the job image and PyPI are not copied.
  **Also his call:** a blind test of a successor voice
  (candidates named in the research: Qwen3-TTS and VoxCPM2, both reported as Apache 2.0; not tried by us). Either
  changes the channel's voice only through a blind test and his yes (QUALITY_STANDARD section 5).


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
1. `python3 pipeline/voice/launch_job.py <P> content/<video>/voice/body_joined_lines.json --status content/<video>/status.md` (dry run), then `--go`; R13: the
   same for `<P>s2000 --seeds 2000`, `<P>s3000 --seeds 3000`, `<P>s4000 --seeds 4000`.
2. After each job: `python3 pipeline/voice/launch_job.py --fetch JOB_ID <P> --into /tmp/cu_takes/<P>`: logs the actual cost AND downloads
   `<P>/wav.tar` (or `wav_seeds.tar`; a `partial_` tar after a timeout, flagged PARTIAL) from Greattests/cu-tts-test and unpacks it to
   `/tmp/cu_takes/<P>/wav/NNN.wav`.
3. `python3 pipeline/voice/pick_takes.py content/<video>/voice/body_joined_lines.json PICK /tmp/cu_takes/<P> /tmp/cu_takes/<P>s2000 ...`: give the take
   folders, never their `wav/` subfolders (it now refuses a wav folder and names the parent).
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
  2. Four jobs on the subset file (`launch_job.py <P> .../retake_<name>_lines.json`, seeds 2000 / 3000 / 4000 as in step 1 above), `--fetch ... --into`.
  3. `python3 pipeline/voice/pick_takes.py .../retake_<name>_lines.json RETAKE_PICK <take folders>` (its wav/NNN.wav are numbered by the subset row).
  4. `python3 pipeline/voice/retake_passages.py swap .../retake_<name>_lines.json FULL_PICK RETAKE_PICK NEW_PICK --lines content/<video>/voice/body_joined_lines.json`
     (FULL_PICK = the previous full pick folder, copied, never written over; NEW_PICK/retake.json records each swap).
  5. `assemble_joined.py body ... NEW_PICK/wav OUT`, copy into `voice/`, `voice_check.py`, both listen reports again, then the render (cached chunks re-used).
  **Keep every pick folder on Hugging Face:** `Greattests/youtube-studio-media`, `videos/<folder>/voice/picks/<name>/` (wav/ and takes.json). On
  17 Dec 2026 the previous full pick lived only in /tmp; a workspace reset would have meant re-voicing the whole body. No tool uploads it yet (INBOX i044).
- **Albert's note times are video times** (PILOT_LESSONS 81): `voice/sentences.json` body rows start again at 0 (voice time, about the hook's
  length behind the video). `python3 pipeline/qa/at_time.py content/<video> 2:46 3:03` names the sentence playing at each video time.
Tests: `tests/test_pipeline_close_listen.py`, `tests/test_pipeline_retake.py`, `tests/test_pipeline_at_time.py`.

## Scraps of voice at the joins (added 29 Dec 2026, Albert on SpaceX v5: "like sounds of text a voice being cut off or spoken word being cut off, and then starts")
- The engine leaves a scrap of voice or a breath in the first 0.02 to 0.45 s of some takes (25 places in 81 takes of v5). A transcript counts it as a word, so listen-back passes it.
- `directed.py assemble` cuts it before joining (`scrap_check.py`: forced alignment of the known words; only what stands apart from them, 8 ms fade).
- Every finished narration: `python3 pipeline/voice/scrap_check.py NARRATION.wav sentences.json --out audits/<date>_scrap_check.md` must PASS. A CLIPPED word cannot be trimmed: take another take.
- Not judged by it: sounds in the middle of a take (breaths between phrases). Tests: `tests/test_pipeline_scrap_check.py`, `tests/test_pipeline_directed_extra.py`.


## Voicing only new passages (directed.py prepare --new-only)
- `--new-only --takes-dir DIR` skips every passage that a take in DIR or a job file already holds (by its words).
- `--quotes` (on `prepare`) voices a passage the direction marks as a quote a little calmer; without it nothing changes. v6's quote takes were made this way.
- `launch` and `fetch` refuse a job file prepared under another `--name`; job files that record no name need `--from-job` for any name but v5.
V18 -> no scrap of voice at a take's ends; measure the sound before joining (test_pipeline_scrap_check)

## The first-chapter check: advice on a new voice (added 30 Dec 2026; P71, P89, PILOT_LESSONS 225)
**Advice only: nothing is held.** The limits rest on very few recordings. The switch `block` in `pipeline/qa/first_chapter.json` is off; turn it
on only when at least two more recordings have been judged by Albert and he says yes.
- **Directed narration:** `directed.py prepare` gives hook to chapter 1 their own jobs, numbered first. `launch --first-only`, `fetch --first-only`,
  then `python3 pipeline/voice/directed.py assemble content/<video> --version A --name <v> --takes-dir DIR --first-chapter`: it joins the raw takes,
  writes `DIR/out/chapter.wav` (his sample to hear), prints the table and records `content/<video>/voice/first_chapter.json`. Then `launch` for the rest.
- **Plain takes:** `launch_job.py ... --only N` (N = the lines through chapter 1), assemble them, then
  `python3 pipeline/qa/first_chapter.py check content/<video> CHAPTER.wav CHAPTER_sentences.json` (a directed video also needs `--name` and `--version`).
- **The advice** "it sounds flatter / more distant than the voice he accepted: listen before voicing the rest" means: listen, and let him hear it.
  Flatter = two of: pitch movement between sentences under 0.78 st, pace variation under 0.08, loudness variation under 0.27 dB. More distant =
  clarity under 8.4 dB. Breaths, long pauses, pitch inside a sentence, pitch spread and echo time are shown and never decide.
  Limits and the recordings behind them: `pipeline/qa/first_chapter.json`. His ear decides.
- `launch` leaves a chapter 1 job out only when that very job file was voiced and fetched under this name (the run record on this machine).
  After a changed setting or line, fetch into a NEW takes folder: takes are matched by their words, so an old take could be picked.
Tests: `tests/test_first_chapter.py`.

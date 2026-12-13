# Channel voice (from 12 Dec 2026): Chatterbox "voice D"
Chosen by Albert after a blind-ish comparison (research/voice-test/2026-12-12-naturalness): Chatterbox (Resemble AI,
MIT licence, commercial use OK), conditioned on our own Kokoro am_fenrir clip (`fenrir_ref.wav`, 12 s). Settings since 13 Dec 2026:
exaggeration 0.65, cfg_weight 0.35 (the job's defaults; 0.45 / 0.4 were the v1-v4 settings). Kokoro (Fenrir 0.9) = free CPU fallback.
**Standard from 13 Dec 2026 (rule R13, punchy but flowing):** livelier settings (exaggeration 0.65, cfg_weight 0.35),
FOUR takes of every line, and the takes picked together so the read sounds like one performance.
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. Upload lines.json and job_full.py to the private HF dataset Greattests/cu-tts-test under a new prefix, run `job_full.py`
   as an HF Job on t4-small with env `VOICE_PREFIX=<prefix> EXAG=0.65 CFG=0.35 SEEDS=2000,3000,4000` (plus a second job
   with no SEEDS for the 1000+i take; it uses the same R13 defaults). About $0.80 for ~170 lines and four takes. Output <prefix>/wav.tar.
3. `python pick_takes.py lines.json PICK_DIR TAKE_DIR [TAKE_DIR ...]`: Whisper accuracy (numbers included), pitch
   kept close between neighbouring lines, statements ending falling, clean tails; best path over the whole read.
4. Hook gaps: write `voice/hook_gaps.json` (one gap per hook line): ~0.18 s when the next line continues the thought,
   ~0.30-0.45 s where the story turns, ~0.3 s before the question. Without the file, assemble.py uses the same rule.
5. `python assemble.py lines.json PICK_DIR/wav OUT 9` -> hook.wav, body.wav, sentences.json, hook_durs.json (mastered,
   -16 LUFS). Optional hook speed-up: `ffmpeg -af atempo=1.04` at most, and divide hook_durs by the same factor.
6. `python pipeline/qa/listen_check.py hook.wav hook_sentences.json` and the same for body: only name spellings or
   number formatting may be flagged; any NUMBER? line means a take said a wrong number: re-pick or re-voice that line.
7. Hook punches and effects: `voice/hook_punch.json` (zoom punch on key words, `hit` for a shake on the biggest
   numbers, at most 2-3 slammed phrases with `txt`, each starting as the phrase starts and gone before the scene cuts)
   and a sparse effects list mixed with `python pipeline/audio/sfx.py hook_sfx.json hook.wav hook_mix.wav`
   (hits on the biggest numbers, a whoosh only where the story turns, nothing over sad or serious lines).

Older steps (v3, kept for reference):
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. Upload lines.json + fenrir_ref.wav to the private HF dataset Greattests/cu-tts-test (v3/), run `job_full.py` as an HF Job
   on t4-small (~25 min for 190 sentences, about $0.20). Output v3/wav.tar.
3. `python assemble.py`: trims each clip, adds pauses by sentence length/punctuation/paragraph/section, room tone,
   EQ, compression, -16 LUFS -> hook.wav, body.wav, sentences.json (timings for the renderer).
4. `python pipeline/qa/listen_check.py body.wav sentences.json` (pilot v3: 5 of 181 flagged, all number formatting/name spelling).

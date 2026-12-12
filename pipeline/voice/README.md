# Channel voice (from 12 Dec 2026): Chatterbox "voice D"
Chosen by Albert after a blind-ish comparison (research/voice-test/2026-12-12-naturalness): Chatterbox (Resemble AI,
MIT licence, commercial use OK), conditioned on our own Kokoro am_fenrir clip (`fenrir_ref.wav`, 12 s), exaggeration 0.45,
cfg_weight 0.4, seed 1000+sentence. Kokoro (Fenrir 0.9) stays as the free CPU fallback (brand skill voice.py).
1. `python prep_lines.py script.md lines.json` (say.py years/names + Chatterbox respellings + numbers in words).
2. Upload lines.json + fenrir_ref.wav to the private HF dataset Greattests/cu-tts-test (v3/), run `job_full.py` as an HF Job
   on t4-small (~25 min for 190 sentences, about $0.20). Output v3/wav.tar.
3. `python assemble.py`: trims each clip, adds pauses by sentence length/punctuation/paragraph/section, room tone,
   EQ, compression, -16 LUFS -> hook.wav, body.wav, sentences.json (timings for the renderer).
4. `python pipeline/qa/listen_check.py body.wav sentences.json` (pilot v3: 5 of 181 flagged, all number formatting/name spelling).

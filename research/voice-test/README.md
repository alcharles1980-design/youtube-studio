# Voice test (12 Dec 2026)

Same ~30-second script (script.txt) read by Kokoro v1.0 (free, open source, runs in the workspace via kokoro-onnx;
model files from github.com/thewh1teagle/kokoro-onnx releases, not committed). Voices: am_michael, am_adam,
am_fenrir, am_puck (US male), bm_george, bm_lewis (UK male), af_heart, bf_emma (female). Speed 1.0 reads fast
(~76 words in 18-23 s); use about 0.9 for narration. Making audio takes ~0.7 s per second of audio on 2 CPUs, so a
20-minute video is ~15 minutes of compute, at no cost.

ElevenLabs (checked 12 Dec 2026 on elevenlabs.io/pricing): billed in credits, 1 credit per character on the standard
models, 0.5 on Flash/Turbo. Free 10k credits (no commercial use), Starter $6 / 30k, Creator $22 / 121k, Pro $99 / 600k.
A 15-20 minute script at ~150 words a minute is ~2,250-3,000 words, about 14k-18k characters.
ElevenLabs side of the test needs Albert's account (free plan is enough for a test).

**Pick (Albert, 12 Dec 2026): Kokoro am_fenrir** (US male). Speed samples 0.9 and 0.95 made for the final pace.

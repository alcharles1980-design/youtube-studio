# Handoff: voice-producer to showrunner (28 Dec 2026)

1. **Done:** merged origin/content/v5-voice-variety (monotony check); v5 voice sample A and B plus the v4 passage in /home/claude/v5_handoff/; job_full.py takes per-row "takes" settings; voice/v5_sample_lines.json, voice/v5_sample_direction.json, voice/v5_sample/.
2. **Checks run:** test_monotony_gate 14 passed; test_pipeline_launch and test_pipeline_voice_tools all good; contract_check --stage voice on the sample lines 0 FAIL (5 WARN); listen_check full and close, join_check, monotony measures: audits/2026-12-28_v5_voice_sample.md and v5sample_*. Spend $0.156.
3. **Open doubts:** nobody has listened by ear; join_check says "pasted-like" for A and B; B runs 20% longer than v4 (A 10%), about 3 min (1.5 min) on the whole video if carried through; settings differ from R13's 0.65/0.35 (needs Albert's yes).
4. **For the next stage:** the sample is paragraphs 6-9 (lines.json p 6-9, the look sample's passages); picture timings for B are in voice/v5_sample/sample_B_sentences.json. The full narration needs the directed assembly moved into assemble_joined.py (lighter compressor, no dynamic loudnorm) before it is made.
5. **Definition of done met:** yes for the sample; the full narration is not made.
6. **Suggestion:** NEW: assemble_joined.py body mastering flattens section loudness (single-pass loudnorm, compressor 2.5); give it a directed mode with fixed gain; evidence: v4 loudness sd 0.41 dB over 157 sentences.

# Handoff: voice-producer to art-director and showrunner (29 Dec 2026, v7 voice: p39, p51, p56)

1. **Done:** passages 51, 73 and 79 of `voice/v7_joined_lines.json` re-voiced (18 takes, job 13, takes 051_04r13, 073_01r13, 079_01r13, raw, one gain as v6) and joined. Every other stretch of the narration is sample for sample v6; hook.wav and hook_mix.wav are identical. New length 17:16.7 (v6 17:09.5, +7.24 s). Timing files in `voice/` replaced; hub `voice/v7/final/` and `voice/picks/v7_full/` (media.json).
2. **Checks run:** scrap_check PASS, 0 in 87 takes (`audits/2026-12-29_v7_scrap_check.md`); voice_check PASS; contract_check --stage voice 0 FAIL on v7_joined_lines; the three passages heard with their joins by Whisper small.en and medium.en: every word right, "Bloomberg" and "3.1 billion" right in all takes; loudness -16.7 to -16.9 LUFS against neighbours -16.7 to -17.5; monotony report saved (`audits/2026-12-29_v7_monotony_body.md`, its one flat stretch 3:49.8-4:21.1 is unchanged v6 sound).
3. **Open doubts:** THE CLOUD LISTEN-BACK HAS NOT RUN (it needs a pushed commit; this run was told not to push), so contract_check --stage render has 2 LISTEN-BODY FAILs. Nobody has listened by ear. 10:07.9 "...all the computing power was delivered." ends rising (+22%) and "delivered" is quick (best of 6 takes); the passage's last sentence also lifts slightly. "Cursor helped too" was heard as one word ("CursorHelp2") on three unused takes, clean on the picked one.
4. **For the next stage (video times, from the start of the film):**
   p39 starts 9:52.74 (not moved). "Cursor helped" 10:02.9, "By November" 10:07.9, "would pay" 10:11.3, "3.1" 10:11.8, "once all" 10:13.9, "From early" 10:16.4, "cancel" 10:19.0.
   p40 to the start of p51 moved +1.91 to +1.92 s.
   p51 starts 14:27.67 (was 14:25.76, +1.91). "name it" 14:38.4, "In October" 14:39.2, "Bloomberg" 14:41.1, "Anthropic" 14:43.9, "But if that one customer left" 14:45.0.
   From there to the start of p56: +6.18 s.
   p56 starts 15:43.86 (was 15:37.82, +6.04). "Will SpaceX" 15:46.4.
   Everything after p56's question: +7.24 s.
   Word times: `voice/narration_words.json`. Captions (`captions.srt`) are still v6's: run `pipeline/publish/publish_prep.py` for them.
   **Showrunner:** push, then `python3 pipeline/cloud_checks.py listen content/2026-12-17-spacex-filings-story --commit <sha> --wait 2400` (about 1 cent), save and answer its flags.
5. **Definition of done met:** no: the listen-back is due.
6. **Suggestion:** NEW: a `directed.py` step that replaces named passages (hand-built joined file, v6's gain and room tone kept so the rest stays identical); done by a throwaway script today (/home/claude/v7_voice/asm2.py).

## Update, 30 Dec 2026: draft 6e, p60 re-voiced (the times above p60 stand)
- Take 085_00r14 (chosen over the picker's 085_05r14, which ran "cash" into "Once again" with 0.1 s; this one has 0.28 s). New length 17:17.7 (+1.01 s on the first v7).
- p60 starts 16:48.50 (was 16:48.55). "One will be paid" 16:57.1, "partly" 16:58.2, "not only cash" 17:00.1, "Once again" 17:01.2. p61 starts 17:05.10 (+1.01); end 17:17.7.
- `captions.srt` is rebuilt from the v7 voice (288 captions). scrap_check PASS (`audits/2026-12-30_v7_scrap_check.md`), voice_check PASS. Monotony report `audits/2026-12-30_v7_monotony_body.md`: 2 flat stretches, a report only. Cloud listen-back launched after the push, result still to be read (/tmp/v7_listen2.log).

# 42: voice-producer -> art-director (1 Jan 2027): Credo hook voice v4 (draft 15's sentence)
1. **Done:** `voice/hook.wav` = `hook_mix.wav` (38.2 s, 7 sentences). The last passage (sentences 5-7) read again whole: take 003_01r3 beside the kept 001_02r2. One join, at 0:17.9. media.json: `voice/v4/final/`, takes `voice/v4/takes/hook_takes.tar`.
2. **Checks run:** scrap check and voice_check (`audits/2027-01-01_scrap_hook_v4.md`), join_check (`audits/2027-01-01_join_hook_v4.md`: "pasted-like"; level step 0.92 st is nearer the joined reference, mean pause 0.39 s is not), cloud listen (`audits/`).
3. **Open doubts:** nobody has heard it. Listen: 2 soft flags (rushed end "quarter.", "company."), close listen 0 missed; Whisper small hears "and a quarter" at 0:26 (the voice job's Whisper and the letter model read "in a quarter": listen to it). Pauses of about 0.47 s before "So why" and 0.62 s before "By the end" are the take's own, as the direction asks.
4. **For the next stage:** the hook page has no card for the new sentence (handoff 40) and every cue after 0:17 moves: add it, then `visuals/hook_page.py` and `holds.py`.
5. **Definition of done met:** hook voice yes, but for the ear.
6. **Suggestion:** none

Later, 1 Jan 2027 (hook voice v5, replaces the timings above): 37.8 s; pauses before "So why" and "By the end" set to 0.35 s by `voice/hook_assemble.py` (PAUSES), same takes; join_check joined-like. `voice/v5/final/` in media.json.

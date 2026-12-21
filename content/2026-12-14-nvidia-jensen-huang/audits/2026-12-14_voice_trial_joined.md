# Voice trial: the hook as joined passages (video 2, NVIDIA), 14 Dec 2026

Albert's note: the presentation sounds like sentences spoken one at a time, not joined up. Cause: one Chatterbox generation per sentence, so pitch and pace restart each line.

## What was done
- Rebuilt `voice/lines.json` from the current script (prep_lines.py). The hook's first two lines are the new ones.
- Two passages, each ONE generation: A = hook sentences 1-3 (38 words, ~13 s), B = hook sentences 4-5 (36 words, ~12 s). Both under the ~25 s safe length. Same reference clip, exaggeration 0.65, cfg_weight 0.35, same pinned engine (job_full.py / launch_job.py, unchanged). Small lines file: `voice/trial_joined/lines.json`.
- Four takes (R13): prefixes v2nvjoin (plain), v2nvjoins2000, s3000, s4000; 4 small jobs on a T4, 2 passages each. Takes in `voice/trial_joined/takes/`.
- **Cost: about $0.20 total** (jobs ran 6.0, 7.7, 6.4 and 9.5 min at $0.40/h, scheduling included; worst case by timeout was $0.20 each, never reached). Logged in `sessions/costs.csv` with the folder name.
- Picked by Whisper words, pitch continuity, falling ends, tails (pick_takes.py logic, run without its text-ratio cut because Whisper's punctuation made all takes score 0.89-0.96 although every word and number came back right in all 8 takes).
  - **A = plain take (000)**: ends falling (end/median pitch 0.81; the s2000 take ended rising at 2.02), clean tail, clearest words. Takes 3000 and 4000 ran sentences 2-3 together with a comma ("before, yet"), losing the stop.
  - **B = plain take (001)**: one unbroken question. s3000 split the question after "big?" with a rising end and a 6.8 semitone jump into "And what did each one cost?" (a mid-question reset: rejected). s4000 jumped 8 st going into the question; s2000 sat 3 semitones higher than A. Cost of the pick: plain B is the flattest take (pitch spread 2.5 st against 4.2-4.6 for the others). **Listen to B for dullness.**
- Split back into 5 sentences at the quietest point between sentences (Whisper word times), assembled with `voice/trial_joined/assemble_joined.py` (same room tone, EQ, compression, -16 LUFS chain as assemble.py).
  - The take's own pause is kept where it is 0.15-0.50 s, so the pitch carries across. Pauses: after s1 0.15 s (own pause was 0.07, padded), after s2 0.30 s ("Yet": turn), A|B join 0.30 s (by meaning, from hook_gaps), after s4 0.30 s (before the question). Old gaps were 0.20 / 0.40 / 0.30 / 0.42.
  - Files written (assemble.py format): `voice/hook.wav`, `hook_sentences.json`, `hook_durs.json` (5 entries, HOOK_PARAGRAPHS stays 5), `hook_gaps.json` updated to the gaps used, `sentences.json` (new hook + unchanged body, voice time).
  - Hook is **25.2 s, was 29.5 s** (shorter first two lines, shorter pauses). Scene timings that were set against the old length need re-fitting.
- Old files kept as `voice/trial_joined/old_*` (hook.wav, hook_mix.wav, sentences, durs, gaps, words, punch, sfx). Note the old hook was the pre-change text.

## Punches and effects
- `hook_words.json` cut to three entries: hit on "billion" (+0.2 s), "31 TIMES" on "31" with a pop, whoosh on "Yet". Dropped the "MANY NEARLY DOOMED US" slam (two punches maximum, and the old hook_punch.json already had only two). anchor_punches.py: all words heard.
- `hook_punch.json`: hit at 6.00 s, "31 TIMES" at 7.46 s. `hook_sfx.json`: hit 6.00, pop 7.46, whoosh 10.30. Check them by eye and ear.
- `hook_mix.wav` made with sfx.py came out at -13.3 LUFS (like v1's -13.4). Re-normalised (two-pass loudnorm, linear): **-15.9 LUFS integrated, true peak -3.9 dBFS**, LRA 1.1. `hook.wav` itself: -16.4 LUFS, peak -1.5 dBFS. The un-normalised mix is `trial_joined/hook_mix_pre_norm.wav`.

## Measured at the 4 joins (median pitch, voiced frames, 1.0 s each side of the gap; semitones, next start minus previous end)
| join | old gap | old jump | new gap | new jump |
|---|---|---|---|---|
| 1 sentence 1 to 2 | 0.20 | +4.1 | 0.15 | +7.3 |
| 2 sentence 2 to 3 ("Yet") | 0.40 | +4.6 | 0.30 | +5.9 |
| 3 sentence 3 to 4 (A to B) | 0.30 | +6.0 | 0.30 | +1.6 |
| 4 sentence 4 to 5 (to the question) | 0.42 | +3.7 | 0.30 | +1.1 |
| mean absolute jump | | 4.6 | | 4.0 |

Median pitch of each whole sentence (Hz): old 139, 118, 139, 149, 144 (steps -2.8, +2.8, +1.2, -0.6 st); new 139, 145, 145, 141, 144 (steps +0.7, 0.0, -0.5, +0.4 st). So the **level carries from sentence to sentence now**, and the two joins that were separate generations before (A to B, statement to question) are the smoothest. Honest limits: joins 1 and 2 are not better by this measure (the new sentence 2 opens high on "thirty-one", which is emphasis; the voice jumps there inside one generation too), and pyin F0 on soft or unvoiced starts is noisy (0.4 s windows often had no voiced frames, hence the 1.0 s windows). Pitch numbers are a proxy, not a listen.

## Checks
- listen_check.py on the new hook: **0 NUMBER?** (215.9 and 31 heard right). One flag: UNCLEAR? on "nine" in sentence 2 (confidence 0.7). All four A takes had "nine" at 0.51-0.71, so another take would not fix it. Could not be listened to by me (no audio playback); **Albert or qc-inspector must listen to "nine years before"**. Report: `audits/2026-12-14_hook_listen_joined.md`.
- `contract_check.py --stage voice`: **0 FAIL**, 2 WARN (names; the old ones, already test-voiced).
- `contract_check.py` (render): LINES pass, **TIMINGS FAIL, and it is not from the hook**: script.md changed at 20:13 (after my first rebuild) in body sentence 77 (index 76): now "NVIDIA counted the money it lost on the deal as a cost in the year to January 2023." The body audio still says "in its fiscal 2023, the year to January 2023". That one line needs a re-voice (four takes, then re-pick and body re-assemble, which shifts every body time after it). Not done: outside this trial's brief. lines.json is now rebuilt to the new script; sentences.json keeps the voiced body text, so the check fails honestly until the line is re-voiced.

## Faults and open points
- Not listened to by ear: the join sounds (A-internal pauses, the A|B join at 12.99 s of voice time, the quote-to-question pause) and B's flatness.
- The picked B take reads "Many nearly doomed us" with Whisper confidence 0.42 on "Many" (all takes lower, 0.02-0.05; a capitalised word after a comma).
- Not committed, branch not switched. Nothing outside voice/, audits/ and sessions/costs.csv touched.
- If Albert likes it, the voice step for the body could use the same idea (joined passages of 2-4 sentences, under ~25 s). The assembler `assemble_joined.py` is trial code, not in pipeline/.

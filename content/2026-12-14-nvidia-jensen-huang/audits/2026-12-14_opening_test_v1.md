# Opening test v1 (gate 9) - render-engineer, 14 Dec 2026

File: /tmp/v2render/opening-test.mp4 (1080p, 29.53 s); phone copy /tmp/v2render/opening-test-phone.mp4 (720p).
Not copied into the repo: .gitignore excludes *.mp4 and the pilot keeps no such file in git. Narration: voice/hook_mix.wav
(punches and effects). Work folder /tmp/v2render (outside git). Render took 1 min 53 s.
Note: the hook is 29.5 s, not 45 s. It covers hook paragraphs P0-P4 only; chapter 1 starts at 0:47.6 in the full video.

## What it covers
- 0:00-0:09  $215.9 BILLION counter and bar, FISCAL 2026 tag with its "year to January 2026" gloss (P0)
- 0:09-0:13  $6.9 BILLION fiscal 2017 bar, "31 TIMES" punch, then the 31X stamp (P1)
- 0:13-0:17  NV1 card "nearly went under" (P2)
- 0:17-0:23  Quote "Many nearly doomed us", name card JENSEN HUANG (P3)
- 0:23-0:29.5  Main question: "HOW DID THREE BETS TAKE IT FROM A FAILED CHIP TO SALES THAT BIG?", three ? cards, Analyst face, "AND WHAT DID EACH COST?" (P4)

## Stills looked at (every 2 s, 0-28 s; plus 9.0-11.5 s and 20.1-20.7 s for the effects)
Faults:
1. 9.9 s: the "31 TIMES" punch overlaps the "$6.9 BILLION" label (text over text, both partly unreadable for about 0.6 s). Cosmetic, MEDIUM for polish; the label sits under the punch.
2. 20.4 s: the punch MANY NEARLY DOOMED US lands at 20.36 s (as planned in hook_punch.json) but the typed quote under it only reads "Many nearly do" and finishes "doomed" about 0.8 s later, so the punch is ahead of the typing. Name card and punch also overlap at 20.4 s (card partly under the punch) for about 0.3 s.
3. 22 s: the headline slides in cut off at the top edge (transition frame); fine by 24 s. Not a fault, noted.
No other faults: counter reaches $215.9B by about 3.5 s after the hit at 3.02 s (in sync); pop at 9.3 s matches the "31 TIMES" word; the whoosh at 13.16 s matches the cut to NV1.

## Sound check
- Integrated loudness -13.4 LUFS (target -16): 2.6 LU too loud. True peak -0.9 dBFS (limit -1.0 is usual). LRA 1.4 LU. mean_volume -16.5 dB, max -1.0 dB.
- The hook_mix.wav is therefore hotter than the target. The full render's final file check may also flag it; the body's level should be compared and the hook mix lowered about 2.5 dB (voice-stage job, not done here).
- Not listened by ear (no audio device); the check is measured only.

## Showrunner fixes and re-render (14 Dec 2026)
- Loudness: hook_mix.wav was -13.4 LUFS; rebuilt from hook.wav + hook_sfx.json and normalised to -16 LUFS (true peak -1.5);
  the re-rendered opening measures -16.0 LUFS.
- The slammed "MANY NEARLY DOOMED US" landed before the typed quote reached "doomed" and then covered the name card: removed
  (the typed quote card already carries the words; two punches remain: the hit on "billion" and "31 TIMES").
- Looked at stills every 1.5-2.5 s through the new file (1 s to 29 s). Still cosmetic: the counter passes through rounded
  values ("$131 BILLION", "$216 BILLION") before landing on $215.9 billion; "31 TIMES" overlaps the "$6.9 BILLION" label for
  about 0.6 s at 9.6-10.2 s.

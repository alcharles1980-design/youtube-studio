# Pace mismatch, SpaceX v4 (21 Dec 2026, qc-inspector)

Verdict: (a) REAL slow stretches in the finished film that the pack missed. The meter is the same code in both places; the pack's input was different.

## Confirmed
- pace_check on WORK/full_v4/phone-720p.mp4: 737 changes, 43.8 a minute, longest 7.4 s, FAIL. Slow: 6.8 s at 3.0, 7.0 s at 114.4, 7.4 s at 298.4, 5.8 s at 798.0, 6.2 s at 880.2, 7.3 s at 1002.2 (end card, exempt).
- Run on the body only (--start 36.2): 44.4 a minute, the same four body stretches (7.0, 7.4, 5.8, 6.2 s). So leaving the hook out does not explain the difference. Only the 3.0 s one is in the hook.
- Both pack and finished check use the same function, which resamples to 5 fps and 320 px first. Full frames versus the page's probe film is therefore not the difference.

## What the stills show (every 0.5 s, phone copy)
- 114.4-121 s (paragraph with the "TO BE PAID IN INCREMENTS" document card): the card is frozen for 7 s. Only the background behind it slowly dissolves and drifts, rocket to pen to desert. My own 1-s pixel measure reads 25-60% moved there, but never in one step, so the per-frame scene score stays under 0.08.
- 298.4-305 s (Starlink operating-profit timeline): the card builds in the first 2 s, then is still for about 4.5 s with only a slow background crossfade at about 3.5 s.
- 3.0-9 s (hook, $19.6 billion bar): bar and text land by about 5 s, then only a faint background drift (1-3% of pixels) until 9.0 s.
- 798.0 and 880.2 s: card static with only background fades (see the pixel row in the run: 0.1-0.25 between the big steps).
- 1002.2 s: end card (0.00 from 1004 s), exempt.
So the picture is not really moving in a way the strict counter misses. A slow background dissolve under a frozen card is real stillness for a viewer, and the stricter count is right to treat it as no change.

## Why the pack said 5.0 s
- Pack map.md line: "43.8 a minute, longest 5.0 s" is exactly the finished film's rate. It was measured on probe_5fps.mp4 from the pack's own work folder (WORK/pictures_v6_work, content copy zz-...-pics), not on the finished render. That probe is deleted (disk cleanup), so I could not re-measure it.
- After the pack, the render engineer changed the page (split-card sizing, p36y1 regenerated, four stamps moved). The finished film is a separate filming with different background-change timing. The slow stretches sit where a card holds and a background crossfade sits inside it; shifting a crossfade by a fraction changes whether the scene score clears 0.08 at 5 fps.
- Likely cause, not proven: pack and film differ in the timing of those crossfades. I could not prove it without the probe.
- The pack's "0 over 5 s" with longest "5.0" is also on the edge of the 5 s limit, so a small shift flips it.

## Fix
- Art director, paragraphs at about 114 s (document card), 298 s (timeline), 798 s, 880 s, and the hook beat at 3-9 s: add a real cut, new card or chart step inside the stretch at least every 5 s, rather than relying on the background dissolve. Re-run the pack and the pace check.
- Pack side: pictures_pack.py pace_into_map should pace_check the finished render when one exists (or re-film the probe after any page change), and print the pack's longest stretch to two decimals with a margin warning if under 0.5 s from the limit. Also keep probe_5fps.mp4 (a few MB) so the mismatch can be diffed; the cleanup deleted it. This should go to the render engineer (change not made here).

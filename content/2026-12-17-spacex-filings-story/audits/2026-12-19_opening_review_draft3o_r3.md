Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 72ec258
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: a6661ef4914b
Scope: full

# Opening review: 2026-12-17-spacex-filings-story, draft 3o, round 3 (cold reviewer, 19 Dec 2026)

Inputs read: `pipeline/qa/visual_review_prompt.md`; `channel/SCRIPT_FLAWS.md` section E; the frozen `script.md` (Hook) and
`voice/hook_*.json`; `audits/2026-12-19_contract_check_voice_opening_draft3o_round3.txt` (0 FAIL, 2 WARN; NUMBERS PASS);
`audits/2026-12-19_pace_check_opening_opening_draft3o_round3.txt` (19 changes in 29.3 s = 38.9 a minute, longest gap 3.4 s, PASS);
`WORK/opening-test.mp4` (1920x1080, 29.33 s). Stills taken by me at 2, 4 and 10 fps under /tmp/op3w and /tmp/op3. Word times
from a faster-whisper (base.en) pass on the cut's own audio; they agree with `voice/hook_sentences.json` (t0 0.00 / 10.92 /
17.82 / 22.97) to within ~0.3 s.

What works: the opening image (0-3 s) is a rocket on the pad with a large SPACEX label, so the company is named in the first
frame. Every spoken number is on screen while it is said: $19.6 billion lands at 4.9-5.0 s ("nineteen point six billion" 3.60-5.56 s),
$14.6 billion at ~9.0 s (8.14-9.28 s), MARCH 2006 at 11.5 s (11.68 s), ABOUT 30 SECONDS at 15.5 s (15.72 s). SEC / NASA / FAA
cards land on their words (18.5 / 19.2 / 20.0 s), FOLLOW THE MONEY at 22.0 s. The two bars are to scale (measured at 10.0 s:
heights 210 and 156 px, ratio 0.743 against 14.6/19.6 = 0.745), centred, inside the frame with headroom, and they show the
comparison the voice makes (dashed line at the red bar's height over the yellow one). No overlay sits within 3 vh of an edge
once settled. Pace is lively without the old 7-11 s rush.

## Findings

1. **P3 (22.97-26.4 s), the year timeline is too brief and its numbers are never said.** At 25.0-26.4 s four cards build in
   ~1.4 s: 2002 PRIVATE MONEY, 2006 NASA DEAL, 2008 FIRST ORBIT, 2026 SHARE SALE. All four are fully on screen together for only
   ~0.4 s (26.0-26.4 s) before the cross-fade to the question card; the 2026 card is up ~0.5 s in all. None of these years is
   spoken (the voice says "at each step since its first days"). That is four numbers on screen well under 2.5 s, and numbers on
   screen that are not said (Albert's rule: numbers on screen when they are said). 2008 FIRST ORBIT is also not a payer under a
   "who has paid" heading. Flaw P27 (and P10 in spirit). **REAL.** Fix: drop the four year cards and keep AT EACH STEP / SINCE
   ITS FIRST DAYS over one moving picture (e.g. the opening rocket or the stepping stones from Chapter 1 without dates); or, if
   the timeline stays, give it ≥2.5 s fully built with no years, words only (PRIVATE MONEY -> NASA -> CUSTOMERS -> SHARE SALE).
2. **P1 (15.0-17.6 s), the wreckage reads as ammunition.** The failure scene is strewn with pointed, copper-banded cylinders and
   thin spikes (full-res still at 15.2 s): they look like artillery shells, cartridges and spears, not the pieces of one small
   rocket. Under a FAILED stamp in a SpaceX story this suggests a weapons scene. Flaw NEW (picture suggests the wrong object;
   prompt item 4). **REAL.** Fix: regenerate the background as one broken white rocket body (no fins) and a few panels on the
   reef/sea, smoke trail kept; no bullet-shaped objects.
3. **P0 (8.4-10.95 s), the spent-vs-taken-in comparison holds ~2.0 s at its final values.** Both bars are up from ~8.4 s, the
   $14.6 BILLION label settles ~9.0 s and SPENT MORE / THAN IT TOOK IN from ~9.5 s; cut to the atoll at 10.95 s. Just under the
   2.5 s reading of P27, but the voice says both numbers over it and both return as corner cards at 26.5-29.3 s. Flaw P27.
   **safe-but-noted.** Fix if any time is freed: hold the chart 0.5 s longer (start the atoll at the sentence boundary 11.1 s).
4. **P1 (11.0-14.9 s), the rocket has fins.** "Its first rocket" (Falcon 1) had no fins; the drawn rocket over the atoll is a
   finned retro rocket. Few viewers will know. Flaw NEW (wrong object). **cosmetic.** Fix: finless slim two-stage rocket in the
   next regeneration of this background.
5. **P3 (23.0-24.6 s), the airliner carries a red leaf logo and scribbled lettering.** The red leaf on the tail recalls a real
   airline's mark (one not named in the sources); a few pseudo-letters sit on the fuselage. Small and brief. Flaw NEW (fake
   lettering / suggests a real company). **cosmetic.** Fix: plain tail, no lettering, in the next regeneration.
6. **P0 (8.0-10.95 s), chart header.** When the yellow bar arrives the kicker changes from SPACEX · JULY TO SEPTEMBER 2026 to
   TAKEN IN FROM CUSTOMERS, which then heads both bars (for ~0.1 s at 8.2 s it heads the red bar alone) and drops the period.
   Flaw P10 (label out of step with what it heads). **cosmetic.** Fix: keep SPACEX · JULY TO SEPTEMBER 2026 as the kicker for
   the whole scene; the bar labels SPENT / TAKEN IN already say the rest.
7. **P0 (3.3-4.9 s and 8.3-9.0 s), counters climb through interim values** ($2.8, $17.0, $19.5; $5.6, $9.6, $12.1) while the
   number is being said; during the climb at 8.5 s the moving label briefly overlaps the yellow bar's top edge. This is the
   planned counter and it starts with the voice, not before it. Flaw P25/P17. **safe-but-noted.**
8. **P0 (0.5-3.0 s), the push-in crops the rocket's nose at the top edge.** Picture only, no overlay is clipped; the SPACEX
   label stays well inside. Flaw P23 does not apply to the drawing itself. **safe-but-noted.**

Findings: 8

Not checked: audio itself (I cannot hear it; timing judged from the transcript and the JSON); the Analyst face against the
channel's character sheet (not a real person, no ref needed under P24). The contract check's NAMES warning (27 names the voice
has not said before) does not touch the pictures; the whisper pass heard "SpaceX", "NASA's", "FAA's" and "atoll" clearly.

## Improvement ideas

1. Replace the year timeline (finding 1) with a picture that moves rather than a list of dates: e.g. the red/yellow bars and
   the atoll rocket shrinking into the corners on "at each step", which also sets up the corner cards of the question card.
2. One regeneration pass on the two atoll backgrounds together (findings 2 and 4): a finless Falcon 1 shape lifting off, then
   the same rocket broken on the reef, so the pair reads as one event.
3. Keep the chart kicker constant through a scene (finding 6) as a house rule for every two-bar comparison.

## Verdict

The opening is quick, names SpaceX in its first frame, puts every spoken number on screen as it is said and draws the
comparison to scale, so it meets most of Albert's notes. Two things a viewer would notice break rules: four unspoken years
flashed for under half a second (P27) and rocket wreckage drawn like ammunition.

Opening review: FIX FIRST

Suggestion: have `opening_check.py` NUMBER_HOLDS also flag any on-screen number (years included) that is not in the spoken words of the sentence it sits on, and count the time a card is fully built, not from its first appearance.

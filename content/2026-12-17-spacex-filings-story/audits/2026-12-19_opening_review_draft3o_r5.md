Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: e80d157
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: deab3d73e24f
Scope: full

# Opening review: 2026-12-17-spacex-filings-story, draft 3o, round 5 (cold reviewer, 19 Dec 2026)

Inputs read: `pipeline/qa/visual_review_prompt.md`; `channel/SCRIPT_FLAWS.md` (P10, P22-P27); the frozen copy's
`voice/hook_sentences.json`, `voice/hook_words.json` and `visuals/hook_page.py` (NUMBER_HOLDS, payer chain);
`audits/2026-12-19_contract_check_voice_opening_draft3o_round5.txt` (0 FAIL, 2 WARN; NUMBERS PASS; REVIEWED-VERSION PASS on
fact review r6, which read screen deab3d73e24f); `audits/2026-12-19_pace_check_opening_opening_draft3o_round5.txt` (20 changes in
29.3 s = 40.9 a minute, longest gap 3.4 s, PASS); `WORK/opening-test.mp4` (1920x1080, 30 fps, 29.33 s). Stills I took: 4 fps
contact sheets with timecodes, and full-resolution frames at 2.0 / 3.1 / 9.0 / 10.3 / 16.0 / 21.0 / 23.3 / 24.3 / 25.1 / 26.6 /
26.8 s, all under /tmp/op5. Word times: faster-whisper base.en on the cut's own audio track. Fact review r6's line numbers
and judgements were not re-checked; the facts are that review's job.

What works. The first frame is a rocket on its pad under a large SPACEX label, so the company is named in the opening image.
Each spoken number shows up on screen as it is said:

| Spoken (word time) | On screen |
|---|---|
| "2026" (1.64 s) | SEPTEMBER 2026 at 1.25 s |
| "19.6 billion" (3.60-4.88 s) | $19.6 counter from 3.75 s, lands $19.6 / BILLION at 5.0-5.25 s |
| "building" (6.36 s) | SPENT ON BUILDING at 6.5 s |
| "14.6 billion" (8.14-8.96 s) | $14.6 counter from 8.25 s, lands at 8.75 s |
| "March 2006" (11.52 s) | MARCH 2006 at 11.5 s |
| "atoll" (13.22 s) | KWAJALEIN ATOLL at 13.0 s |
| "first rocket" (14.28 s) | ITS FIRST ROCKET at 14.5 s |
| "failed" (15.20 s) | FAILED at 15.25 s |
| "30" (15.72 s) | ABOUT 30 SECONDS at 15.5-15.75 s, with a timer counting 0 to 30 |
| "filings / NASA's / FAA's" (18.14 / 19.16 / 20.04 s) | the three document cards at 18.25 / 19.25 / 20.0 s |
| "follow" (21.70 s) | FOLLOW THE MONEY at 21.75 s |
| "who" (23.10 s) | WHO HAS PAID at 23.0 s |
| "at each step" (24.28-25.02 s) | AT EACH STEP at 24.75 s |
| "what" (26.94 s) | the question card at 26.75 s |

The bars are to scale. At 10.3 s the red bar is 618 px tall and the yellow one 458 px, a ratio of 0.741 against
14.6 / 19.6 = 0.745. Both are centred and inside the frame with headroom, and the dashed line shows the comparison the voice
makes. No overlay sits within 3 vh of an edge; the source lines are about 5 vh from the bottom. The round-4 suggestion on the
payer chain has been taken up: the boxes now build 0.25 s apart (24.3 / 24.55 / 24.8 / 25.05 s), and the third box reads
STARLINK CUSTOMERS (fact review r6 checked it against c21, c86 and c18).

## Findings

1. **P3 (24.3-26.7 s): the payer chain is still a lot to read in a short time.** Six text items share the screen:
   - the heading, AT EACH STEP;
   - the subheading, SINCE ITS FIRST DAYS;
   - four payer boxes (PRIVATE MONEY, NASA, STARLINK CUSTOMERS, SHARE BUYERS), which the voice never names.

   The whole chain is fully built for about 1.5 s (25.25-26.7 s) before the question card replaces it. It carries no numbers,
   so P27 does not strictly apply, and it is better than in round 4. Flaw: NEW (Albert's "not too fast to take in").
   **cosmetic.** Fix: hold the chain until "what" (26.94 s) and start the question card there, which adds about 0.2 s. Or
   drop SINCE ITS FIRST DAYS (the voice says it) so the eye goes only to the four boxes.
2. **P1 (15.0-17.6 s): the wreckage still reads as a tipped paper cup or tin can.** It is one white truncated cylinder with a
   torn rim lying in the sea, with no nozzle and no panels (full-resolution still at 16.0 s). Under FAILED it passes, but the
   shape is cup-like. Carried from round 4. Flaw: NEW (a picture that suggests the wrong object). **cosmetic.** Fix: at the
   next regeneration, draw a slim broken rocket body with an engine bell or torn panels on the reef, and keep the smoke.
3. **P0 (8.25-10.95 s): the chart kicker changes to TAKEN IN FROM CUSTOMERS when the yellow bar arrives.** From then on it
   heads both bars, including the red SPENT bar. The SPENT / TAKEN IN tags under the bars keep it readable. Carried. Flaw: P10.
   **cosmetic.** Fix: keep SPACEX · JULY TO SEPTEMBER 2026 as the kicker for the whole scene (hook_page.py line 91).
4. **P1 (11.0-15.0 s): the first rocket over the atoll has fins.** Falcon 1 had none. Carried. Flaw: NEW (wrong object).
   **cosmetic.** Fix: a finless slim rocket at the next regeneration.
5. **P0 (0-3.0 s): the opening rocket has scribbled fake lettering on its body.** There are illegible marks like "Dr. I" on the
   interstage, visible full-size behind THREE MONTHS TO / SEPTEMBER 2026 (crop at 2.0 s). They are small but sit in the
   opening image. Flaw: NEW (fake lettering). **cosmetic.** Fix: plain body panels at the next regeneration, or soften that
   band in the background file.
6. **P3 (23.0-24.2 s): the airliner's tail carries a red flower-like logo and scribbled lettering on the fuselage.** It is
   small and on screen about 1.2 s. Carried. Flaw: NEW (fake lettering; a livery that looks like a real airline's).
   **cosmetic.** Fix: a plain tail with no lettering.
7. **P0 (1.25-2.95 s): the SEPTEMBER 2026 card is up for about 1.7 s, and NUMBER_HOLDS in hook_page.py does not list it.**
   That list starts at 2.9 s, so the tool never checks this card. It is a date said at the same moment, it is two words, and
   the chart kicker repeats JULY TO SEPTEMBER 2026 straight after it, so a viewer is unlikely to miss it. Flaw: P27.
   **safe-but-noted.** Fix: add (0.75, 2.95) to NUMBER_HOLDS, so the check either passes it on purpose or flags it.
8. **P0 / P1: two number holds fall just under 2.5 s.** Both numbers are spoken over each one, so neither is REAL.
   - The two-bar comparison holds about 2.2 s at its final values (8.75-10.95 s). $19.6 has been up since 5.0 s, and both
     figures come back as corner cards from 26.75 s.
   - ABOUT 30 SECONDS is up about 2.1 s (15.5-17.6 s). FAILED and the timer carry the same idea from 15.25 s.

   Flaw: P27. **safe-but-noted.**
9. **P3 (23.75-24.2 s): FOR SPACEX? is fully readable for only about 0.45 s before the hard cut to the chain.** The voice says
   the words over it, and the question continues on the next card. Flaw: P27 does not apply (words only).
   **safe-but-noted.**
10. **Process (not visible on screen).** The contract check is clean (0 FAIL) but carries 2 WARN: 27 names have not been voice
    tested and 12 figures are written as words. Fact review r6 notes that the script's bracket notes for hook lines 8-9 no
    longer describe the page; they still mention a FROM THEIR OWN RECORDS stamp and a rocket in the corner. Neither shows in
    the opening. **safe-but-noted.** Fix: update the two bracket notes so the next reviewer's map matches the page.

Findings: 10

Not checked: the audio itself (I cannot hear it). Timing was judged from a transcript of the cut, which heard "SpaceX",
"NASA's", "FAA's", "atoll" and "liftoff" cleanly. The Analyst face is the channel's character, not a real person, so P24 does
not apply. There is no visuals/refs/ folder in the frozen copy.

## Improvement ideas

1. Give the payer chain its last bit of air (finding 1): start the question card on "what", or let the chain shrink into a
   corner strip as the question arrives, so the four payers stay readable while the question is asked.
2. Do one regeneration pass for the three hand-drawn objects together (findings 2, 4, 5): a finless Falcon 1 lifting off, the
   same rocket broken on the reef, and a pad rocket with no scribbles. Then the opening's pictures read as one true story.
3. Make a constant chart kicker a house rule for every two-bar comparison (finding 3), and have hook_page.py assert it.

## Verdict

The opening is quick but readable. It names SpaceX in its first frame, puts every spoken number on screen as it is said, and
draws the spent-against-taken-in bars to scale inside the frame; the round-4 payer-chain note has been acted on. What remains
is cosmetic drawing detail and short holds that a viewer is unlikely to miss, so nothing here breaks a rule on screen.

Opening review: PASS

Suggestion: have hook_page.py work out NUMBER_HOLDS from every overlay that contains a digit (dates included), instead of a
hand-kept list, so a short number card like SEPTEMBER 2026 at 1.25-2.95 s cannot fall outside the check.

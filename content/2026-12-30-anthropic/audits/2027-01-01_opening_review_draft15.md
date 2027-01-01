Script sha: bd53116035d5
Claims sha: 2cc8de10591b
Revision: c732adf4
Claims blob: b69926c990b4d22ca4bbef05cb53b8162a213d9d
Spoken sha: 3070d3955f61
Screen sha: e90d0c1981a8
Scope: full

Opening review, round 7. Film read: WORK/anthropic-hook/opening-test.mp4 (sha256 87bc9b09..., the one pre_albert passed). Watched in stills every 0.5 s, 24 larger frames from the film and frame runs at the cuts. Sound was measured, not listened to. The Dario Amodei portrait (0:37) is being repainted and is not counted.

## Albert's notes: does this film answer them?
- **Voice "isn't very sharp": answered by measurement, his ear decides.** The film carries the finished sound he picked ("Voice 3"). Share of energy against the raw narration: 2-4 kHz -14.6 to -9.1 dB, 4-8 kHz -20.8 to -15.7, 8-12 kHz -25.8 to -21.2. -16.1 LUFS, no clipping.
- **Green shop "has no relevance": answered.** The first picture is a phone showing CLAUDE, MADE BY ANTHROPIC. No shop anywhere.
- **What was sold "not clearly stated": answered by the voice, only partly by the picture.** The voice says it plainly. The two cards that show it leave before the words are spoken (finding 3).
- **What the viewer gains: answered.** BY THE END, YOU'LL KNOW, with three lines arriving as they are said (0:18-0:24).
- **17 billion without context: answered.** Beside costs (0:10), money raised (0:34) and promised spending (0:47), all drawn to scale.
- **How many shares: answered.** Said, and shown as ABOUT 1.1 BILLION SHARES X $83 (0:29).
- **"103 cents sounds off": answered.** Gone from voice and screen; about 17.5 billion against 17 billion replaces it.

## Findings
1. **REAL. P0 S2, 0:13-0:15.7. "DAY-TO-DAY LOSS: $567 MILLION" reads as a loss of $567 million a day.** The period label left with the bars, so nothing on this screen says it is one quarter. The script's tag is LOSS ON DAY-TO-DAY RUNNING: $567M (c66). NEW. Fix: "LOSS ON RUNNING THE BUSINESS: $567 MILLION", second line "July to September 2026". The small line "Before the re-valuing of notes" means nothing to a viewer here; if it must stay, "Before changes in the value of its loan notes".
2. **REAL. P0 S2, 0:08-0:09.4. "RUNNING CLAUDE, DAY TO DAY" is the wrong thing.** The voice says "running the business". The $17.5bn is every operating cost: computers, staff, selling, everything else (c58 to c61). Chapter 1 then says at most about a quarter of the computer bill served paying customers, so this card contradicts the film. "Cost of running it" under the next bar inherits the error, because the picture before it says CLAUDE. NEW. Fix: "RUNNING THE BUSINESS, DAY TO DAY", the screen in the picture to read ANTHROPIC, and the bar label "Cost of running the business".
3. **REAL. P0 S1, 0:05.4-0:08.7. The SUBSCRIPTIONS and USAGE FEES cards are on the wrong words.** They show while the voice says "to September 2026" and are gone by about 0:07.6. The voice starts "in subscriptions" after its pause at 0:07.05 and ends "usage fees" at 0:08.7, under SALES, NOT PROFIT and RUNNING CLAUDE.  NEW. Fix: hold $17BN to 0:07.0, bring each card in on its word, cut to the cost picture at about 0:08.9.
4. **REAL. P2 S2, 0:29-0:31.3. The share card runs off the bottom of the frame.** Its last line, "$83: the listing price", sits about 10 px above the edge and the panel is cut. That line explains the $83. P22-P26 (3 vh rule). Fix: lift the card by at least 60 px, or put "November 2026, listing price $83" on one line.
5. **REAL. P5 S1, 0:56.8-0:57.7. "COMPUTE: THE COMPUTERS THAT RUN AI" is solid for about 0.8 s.** Six words cannot be read in that time, it comes before "compute" has been said, and it is missing when the word ends the quote at 1:09. P27/P30. Fix: drop it here and put "Compute: the computers that run AI" beside the hedge line on the quote card.
6. Safe-but-noted. P0 S2, 0:10-0:12.8: the 17.5bn chart has no source line and no OUR SUM, though the script asks for both (the figure is our addition). Fix: "Facts: Anthropic 424B4. $17.5bn: our sum."
7. Safe-but-noted. P2 S3, 0:31.5-0:37.5: the headline WHAT ANTHROPIC RAISED sits over $119.5bn, of which about $2bn went to the founders (c109 note). "Founders' shares included" covers it. Fix: headline "WHAT THE SALE RAISED".
8. Cosmetic. P1 S1, 0:14.75-0:15.7: the question is being asked for about a second while the loss card is still up. Fix: cut at 0:14.8.
9. Cosmetic. Four pictures are one idea, a big name on a dark screen (0:08, 0:13.5, 0:29, 0:32), and at 0:31.5 two ANTHROPICs fade over each other. Fix: give the private sale a picture without the name.
10. Cosmetic. Yellow headline covers the corner of the ANTHROPIC sign (0:25-0:26); MONEY GOES INTO ANTHROPIC butts against SUBSCRIPTION on the phone (0:16-0:17.7); "A TRILLION" has no dollar sign beside "$800BN" (1:01).

Findings: 10
REAL: 5

Checked and right: 17.0, 17.5, 119.5, 900, 1.1 billion x $83, 26, 2, 3,378,378 and 280 million against claims.yaml; the bars are to scale; the quote is word for word and marked SUPPOSED CASE; no melted hands, faces or fake lettering seen; pace 46.1 changes a minute, longest still stretch 3.2 s. The voice check says the fact review of the screen text is out of date: renew it before sending.
Not checked: how the names sound. The word-timing file heard "Amodei" two ways ("Amode", "Amadi"), which may only be the transcriber: listen at 0:39 and 0:55.

## Improvement ideas
1. Put "July to September 2026" on every screen with a quarter's figure, not only on the chart.
2. Print the two ways of paying with the $17BN still above them, so what was sold and how much are one picture.
3. Number the three "you'll know" lines, as the script asks.

## Verdict
The voice answers every one of Albert's wording notes and the order is clear. Five screens need small text or timing fixes first; two of them (1 and 2) say something untrue to a viewer reading without sound.

Opening review: FIX FIRST

Suggestion: add a check that compares each card's on-screen window with the time its own words are spoken (hook_words.json) and fails a card that leaves before its words, stays solid under 1.5 s, or comes within 3% of the frame edge.

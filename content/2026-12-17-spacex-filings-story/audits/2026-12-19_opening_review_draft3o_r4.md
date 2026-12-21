Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 33baa7f
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 67374f36e34b
Scope: full

# Opening review: 2026-12-17-spacex-filings-story, draft 3o, round 4 (cold reviewer, 19 Dec 2026)

Inputs read: `pipeline/qa/visual_review_prompt.md`; the frozen copy's `voice/hook_durs.json`, `hook_sentences.json`,
`hook_words.json`, `hook_punch.json`; `audits/2026-12-19_contract_check_voice_opening_draft3o_round4.txt` (1 FAIL, 3 WARN;
NUMBERS PASS); `audits/2026-12-19_pace_check_opening_opening_draft3o_round4.txt` (20 changes in 29.3 s = 40.9 a minute,
longest gap 3.4 s, PASS); `WORK/opening-test.mp4` (1920x1080, 30 fps, 29.33 s). Stills taken by me at 4 fps (contact sheets),
10 fps around 24.0-24.8 s and full resolution at 0.3 / 2.5 / 10.3 / 12.5 / 16.0 / 23.3 / 24.05 / 25.6 / 26.6 / 28.5 s, all
under /tmp/op4*. Word times from a faster-whisper (base.en) pass on the cut's own audio; they agree with
`hook_sentences.json` (t0 0.00 / 10.92 / 17.82 / 22.97) to within ~0.3 s.

What works: the first frame is a rocket on its pad under a large SPACEX label (company named in the opening image).
Every spoken number is on screen as it is said: SEPTEMBER 2026 at 1.5 s ("2026" 1.64 s); the $19.6 counter starts at 3.75 s
and lands $19.6 / BILLION at 4.75-5.25 s ("19.6 billion" 3.60-4.88 s); SPENT ON BUILDING at 6.5 s ("building" 6.36 s);
$14.6 at 8.75 s ("14.6 billion" 8.14-8.96 s); MARCH 2006 at 11.5 s (11.52-11.68 s); KWAJALEIN ATOLL at 13.0 s ("atoll" 13.22 s);
FAILED at 15.25 s ("failed" 15.20 s); ABOUT 30 SECONDS at 15.5-15.75 s ("30" 15.72 s) with a timer that runs to 30;
AFTER LIFT-OFF 16.75 s; SEC FILINGS / NASA / FAA at 18.25 / 19.25 / 20.0 s (18.14 / 19.16 / 20.04 s); FOLLOW THE MONEY 21.75 s
(21.70 s); WHO HAS PAID 23.0 s (23.10 s); AT EACH STEP 24.75 s (24.28 s). The two bars are to scale (measured at 10.3 s:
313 and 233 px at half size, ratio 0.744 against 14.6/19.6 = 0.745), centred, inside the frame with headroom, and they show
the comparison said (dashed line at the red bar's height over the yellow bar). No overlay sits within 3 vh of an edge.
Both REAL findings of round 3 are fixed: the unspoken year cards are gone (the payer chain now carries words only), and
the failure scene no longer shows ammunition-like debris.

## Findings

1. **P3 (24.3-26.7 s), the payer chain is quick to take in.** PRIVATE MONEY, NASA, CUSTOMERS and SHARE BUYERS build in
   ~0.75 s (24.3-25.0 s) with AT EACH STEP and SINCE ITS FIRST DAYS over them; everything is fully built for ~1.5 s before the
   question card at 26.75 s. Words only, no numbers, so P27 does not apply, and each label is up 1.7-2.4 s; the four payers
   are not spoken (the voice says "at each step since its first days"), so the viewer reads them alone. Flaw NEW (Albert's
   "not too fast to take in"). **cosmetic.** Fix: start the question card on "what" (26.94 s) and build the four boxes
   0.25 s apart from 24.3 s, so the full chain holds ~1.9 s; or drop SINCE ITS FIRST DAYS to cut the reading load.
2. **P1 (15.0-17.6 s), the wreckage reads as a tipped paper cup or tin can.** The new background is one white truncated
   cylinder with a torn rim lying in the sea (full-res still at 16.0 s). Under FAILED it passes as rocket debris, but the
   shape (wider at the open end, no nozzle or panels) is cup-like. Flaw NEW (picture suggests the wrong object). **cosmetic.**
   Fix: in the next regeneration, a slim broken rocket body with an engine bell or a few torn panels on a reef, smoke kept.
3. **P0 (8.25-10.95 s), chart kicker.** When the yellow bar arrives the kicker changes from SPACEX · JULY TO SEPTEMBER 2026 to
   TAKEN IN FROM CUSTOMERS, which then heads both bars, including the red SPENT bar. Carried from round 3 (finding 6). Flaw P10.
   **cosmetic.** Fix: keep SPACEX · JULY TO SEPTEMBER 2026 as the kicker for the whole scene.
4. **P1 (11.0-14.9 s), the first rocket has fins.** Falcon 1 had none; the drawn rocket over the atoll is a finned retro
   shape. Carried from round 3 (finding 4). Flaw NEW (wrong object). **cosmetic.** Fix: finless slim rocket at the next
   regeneration.
5. **P3 (23.0-24.3 s), the airliner's tail carries a red leaf-like mark and scribbled lettering.** Recalls a real airline's
   livery; small and on screen ~1.3 s. Carried from round 3 (finding 5). Flaw NEW (fake lettering / suggests a real company).
   **cosmetic.** Fix: plain tail, no lettering.
6. **P0 (8.75-10.95 s), the two-bar comparison holds ~2.0-2.2 s at its final values** before the cut to the atoll. Just under
   P27's 2.5 s, but both numbers are spoken over it, $19.6 has been up since 4.75 s, and both return as corner cards from
   26.75 s to the end. Flaw P27. **safe-but-noted.** Fix if time is freed: start the atoll on "Back" (11.16 s).
7. **P3 (23.0-24.3 s), the town scene is short.** WHO HAS PAID 1.3 s, FOR SPACEX? ~0.55 s, then a hard cut to the chain.
   The question is spoken over it and the chain follows straight on, so nothing is lost. Flaw P27 does not apply (words).
   **safe-but-noted.**
8. **Process, not pictures: the contract check is not clean.** FAIL SCORECARD (the cold-review scorecard read script
   5510e0816d86; the script is now 06907713904d) and WARN SCREEN-CHANGED (the fact review read screen a6661ef4914b; the
   screens are now 67374f36e34b, so the new payer-chain and corner-card text has not had a fact review). Neither is visible
   in the opening, but both gate the voice stage. **safe-but-noted.** Fix: run the cold review and a fresh fact review of
   the screen text before the voice gate.

Findings: 8

Not checked: the audio itself (I cannot hear it; timing judged from a transcript of the cut and the JSON). The NAMES warning
(27 names not yet voiced) does not touch the pictures; the transcript heard "SpaceX", "NASA's", "FAA's" and "atoll" cleanly.
The Analyst face is the channel's character, not a real person, so no P24 reference applies.

## Improvement ideas

1. Give the payer chain a touch more air (finding 1): stagger the four boxes and start the question card on "what", or let
   the chain shrink into the corners as the question card arrives so it stays readable a little longer.
2. One regeneration pass for the two atoll backgrounds together (findings 2 and 4): a finless Falcon 1 lifting off, then the
   same rocket broken on the reef, so the pair reads as one event.
3. Make a constant chart kicker a house rule for every two-bar comparison (finding 3), checked by the hook-page script.

## Verdict

The opening is quick but readable, names SpaceX in its first frame, puts every spoken number on screen as it is said, draws
the spent-versus-taken-in bars to scale and inside the frame, and fixes both REAL findings of round 3. What remains is
cosmetic picture detail and a process step (stale scorecard and screen-text fact review) that does not show on screen.

Opening review: PASS

Suggestion: have the pace check also report, per scene, how long every overlay is fully built before the cut (not just the gap between changes), so a fast multi-box build like the payer chain is flagged by the tool instead of by eye.

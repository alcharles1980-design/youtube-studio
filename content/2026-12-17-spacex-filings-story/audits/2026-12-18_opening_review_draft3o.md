Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: cf90c4a
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: d751a517b5a4
Scope: full

# Opening review, draft 3o, round 1 (fresh reviewer, 18 Dec 2026)

Inputs read: contract_voice (0 FAIL, 2 WARN), pace_opening (27 changes in 29.3 s = 55.2 a minute; longest still 2.7 s; PASS), the frozen voice/hook_sentences.json, hook_words.json, hook_punch.json, hook_gaps.json, visuals/hook_page.py, audits/2026-12-18_listen_hook.md, and the cut as stills. I had no shell in this run, so I could not run ffmpeg. I judged the pictures from WORK/opening-test-contact.jpg (one frame a second, 0-28 s). I could not tie that sheet to the film's sha256 (7c9b43da...), and I did not check opening-test-phone.mp4. Shot times are from hook_page.py SHOTS x hook_durs [10.915, 6.908, 5.145, 6.396]. Word times are worked out from the punch words: "billion" #1 at about 4.96 s, "billion" #2 at about 9.0 s, "2006" at about 11.7 s.

What passes: the company name is in the opening image (SPACEX wordmark over the pad, 0-2 s). The bars are to scale (about 1.36:1 measured on the 9 s still, against 19.6:14.6 = 1.34) and sit inside the frame. Every number on screen matches the narration and its source line. Every number shot holds 2.5 s or more (2.84 / 2.62 / 2.61 / 2.55 / 2.69 / 2.68 s), so 7-11 s is not too fast. No real person is drawn. No background is used more than twice. Pace is well above target.

## Findings

1. **P0 (hook number sentence): the number cards run ahead of the voice.** The $14.6 BILLION "TAKEN IN FROM CUSTOMERS" card and its bar land at 5.68-6.3 s. At that point the voice is still on "...billion dollars on building things". "Fourteen point six billion" is spoken only at about 8.1-9.0 s. By then the screen has moved on to "SPENT MORE THAN IT TOOK IN" (8.30 s). So the viewer reads the second number about 2.5 s before hearing it, and reads the conclusion while the number is being said. $19.6 also lands (about 3.4 s) slightly before "nineteen point six" (about 3.9 s). Flaw P25 ("no number card until the voice says the number"). **REAL.** Fix in hook_page.py SHOTS for paragraph 0: `quarter` 0.11-0.33, then `spent` 0.33-0.72, so the counter lands on "nineteen point six". Add one visible change inside `spent`: the SPENT ON BUILDING slam timed to "building", about 6.0 s, so no still runs past 4 s. Then `taken` 0.72-1.00: the yellow bar rises on "more than the fourteen point six", and the SPENT MORE / THAN IT TOOK IN stamps land after "billion" (about 9.2 s) on the same, larger bars. This replaces the separate `gap` shot, which would leave `taken` under 2.5 s. Re-fit NUMBER_HOLDS, then re-run pace_check --opening and opening_check.

2. **P3 (closing question): the cards lead the clause and then repeat it.** "AND WHAT IS IT BUILDING?" appears at 24.89 s, under "at each step since its first days". Then "WHAT IS IT BUILDING WITH ALL THAT MONEY?" (26.68 s) shows the same question again, so two cards in a row carry nearly the same words. Flaws P6 / P13. **cosmetic.** Fix: `paid` 0.00-0.56 (adding "AT EACH STEP" as a second slam on "at each step"), drop `building`, and `question` 0.56-1.00 (about 2.8 s hold). Or keep `building` as a 1 s mood cut with no words.

3. **P1 (the 2006 failure): the screen order is the reverse of the voice.** The 30 SECONDS stopwatch runs from 13.47 s, under "on a Pacific atoll, its first rocket". FAILED lands at 16.16 s, after the voice has said "failed about thirty seconds". Flaw P6. **cosmetic.** Fix: make the FAILED stamp land on "failed" (about 14.6 s), then the stopwatch on "about thirty seconds after lift-off", ending on 30. Keep 2.5 s+ on the stopwatch by shortening `atoll`.

4. **P2: the payoff line has no picture.** "let us follow the money" ends on "FROM THEIR OWN RECORDS". hook_words.json and hook_punch.json carry the text "FOLLOW THE MONEY" at 21.78 s, but render() in hook_page.py uses PUNCH only for zoom and shake and never draws `txt`. Also, "THEIR OWN RECORDS" over NASA and FAA covers can read as if those were SpaceX's own records. Flaw NEW (punch text planned but never drawn) and P10, mild. **cosmetic.** Fix: draw the stamp FOLLOW THE MONEY at 21.78 s for 1.2 s (it must end before 22.97 s), and change RECORDS to "THE PAPER TRAIL", or drop it.

5. **P1: the rocket over the atoll (11-13 s) is a finned cartoon rocket with portholes.** Falcon 1 was a slim two-stage rocket with no fins. Flaw P3. **cosmetic.** Fix: regenerate atoll_rocket_dusk with "slim two-stage rocket, no fins, no windows" in the prompt.

6. **P3 question card: the kickers are too small to read on a phone.** "SPENT ON BUILDING" and "TAKEN IN" above the $19.6 / $14.6 BILLION corner cards are 22 px. On the 1 fps sheet only "BUILDING" can be made out. Flaw P15. **cosmetic.** Fix: 34 px or more, or drop the kickers and use "$19.6B SPENT" / "$14.6B IN".

7. **Delivery: I judged this from the files only, since I cannot hear.** Paragraph 3 runs at about 3.4 words a second (22 words in 6.4 s), against 2.5-2.75 for paragraphs 0-2, so the closing question may sound hurried. listen_hook flags RUSHED END on "money." (0.26 s), followed by a gap of only 0.18 s into "So who has paid". The joins are short (0.3 / 0.4 / 0.18 / 0.3 s), which is consistent with one joined-up take. listen_hook also says "0 sentences carry a date or a known name", yet the hook says September 2026, March 2006, SpaceX, NASA and FAA, so no close listen was run on the hook. Flaws V12 / V14. **safe-but-noted.** Fix: listen to paragraphs 2-3 by ear before Albert sees the cut. Run listen_check --close on hook_mix.wav. If the question sounds rushed, re-take it at about 2.8 words a second.

8. **Not checked.** These need full-resolution stills I could not take: possible lettering on the drawn rocket at 0-2 s (P1); the cuts between whole seconds (1.2, 16.16, 17.82, 20.5, 22.97 s); the 3 vh margin on the source lines (36 px from the bottom, just inside); and the phone cut. **safe-but-noted.** Fix: take stills at 0.5 s either side of each shot start, plus one full-size still of the 0 s pad.

Findings: 8

## Improvement ideas

1. Time the hook shots to the words, not to fractions of a paragraph. hook_words.json already holds word anchors; use them to start `spent`, `taken`, FAILED and the question, so a re-voice cannot move a number ahead of its sentence.
2. Make opening_check fail any number card that lands more than 1 s before the word that says the number (P25). This is the same test as finding 1, done by code.
3. End paragraph 2 on the strongest words: "FOLLOW THE MONEY" landing on "money" is a natural cut into the question, and it fixes the rushed-sounding join.

## Verdict

The opening is fast, readable, to scale, names SpaceX in its first image, and holds every number for 2.5 s or more, so it answers Albert's earlier notes on pace. But in the key 5-10 s stretch the second number and the conclusion run a whole shot ahead of the voice, which undoes the "one joined-up" feel. That is a two-line timing fix in hook_page.py.

Opening review: FIX FIRST

Suggestion: have the launcher hand the reviewer stills at 0.5 s either side of every shot start (from the film, with its sha256) plus a word-timed map (each shot's start against the word spoken then), so timing findings are measured, not worked out.

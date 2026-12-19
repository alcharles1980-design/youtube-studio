Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 2154a64
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 13731a985445
Scope: full

# Opening review: 2026-12-17-spacex-filings-story, draft 3o, round 2 (19 Dec 2026)

Reviewer: fresh agent, first sight of this video. Inputs read: `pipeline/qa/visual_review_prompt.md`; the frozen copy of `script.md` (Hook, 4 paragraphs) and `voice/hook_*.json`; the contract check (`audits/2026-12-19_contract_check_voice_opening_draft3o_round2.txt`) and pace check (`audits/2026-12-19_pace_check_opening_opening_draft3o_round2.txt`); `channel/SCRIPT_FLAWS.md` P20-P27; `WORK/opening-test.mp4` (1920x1080, 30 fps, 29.33 s).
Method: stills at 4 per second (117 frames, timestamped sheets), full-size frames at 0.5 / 9.5 / 25.75 / 25.9 s, and a 10 fps strip of 25.4-26.8 s. Word times are from a faster-whisper (base.en) run on the video's own audio track; I cannot hear it.

## Timing: numbers and labels against the words

| Said (s) | Words | On screen (s) | OK? |
|---|---|---|---|
| 0.0-2.4 | "three months to September 2026" | SPACEX label 0.0; THREE MONTHS TO 0.75; SEPTEMBER 2026 1.25 | yes; company name in the opening image |
| 3.60-5.56 | "19.6 billion" | counter climbs 3.75, lands $19.6 at 4.75; BILLION 5.25; hit sfx 5.16 | yes |
| 6.36-7.26 | "building things" | SPENT ON BUILDING 6.5 | yes |
| 8.14-9.28 | "14.6 billion" | yellow bar and counter 8.25, lands $14.6 at 8.75; BILLION 9.0 | yes; bars to scale (630 px : 470 px = 0.746; 14.6/19.6 = 0.745) |
| 7.52-10.34 | "more than ... took in" | SPENT MORE 9.25; THAN IT TOOK IN 9.75; dashed gap line 9.25 | yes (see finding 2) |
| 11.52-12.58 | "March 2006" | MARCH 2006 11.5 | yes |
| 12.90-13.78 | "Pacific atoll" | KWAJALEIN ATOLL 13.0 | yes |
| 14.06-14.86 | "its first rocket" | ITS FIRST ROCKET 14.5 | yes |
| 15.20-15.44 | "failed" | FAILED stamp + wreck scene 15.25 | yes |
| 15.72-16.10 | "30 seconds" | timer 0 -> 30 from 15.5, lands 16.25; ABOUT 30 SECONDS 15.6 | yes |
| 16.84-17.36 | "lift-off" | AFTER LIFT-OFF 16.75 | yes |
| 18.14 / 19.16 / 20.04 | filings / NASA's / FAA's | SEC FILINGS 18.25 / NASA 19.25 / FAA 20.0 | yes |
| 21.70-22.42 | "follow the money" | THE PAPER TRAIL 21.0; FOLLOW THE MONEY 21.75 | yes |
| 23.10-24.28 | "who has paid for SpaceX" | WHO HAS PAID 23.0; FOR SPACEX? 23.9 | yes |
| 24.80-26.36 | "at each step since its first days" | AT EACH STEP 25.0; SINCE ITS FIRST DAYS 25.7; five bars 25.0-26.6 | words yes; bars see finding 1 |
| 26.94-28.84 | "what is it building with all that money?" | question card 26.75; $19.6B / $14.6B chips; the Analyst | yes |

Pace (launcher's file): 22 changes in 29.3 s = 45 a minute, longest still 3.4 s: PASS. Nothing feels too slow; the one place that is close to too fast is the failure scene (finding 6). No placeholder numbers: each counter appears only as its number is said and keeps one colour (P25 clear).

## Findings

1. **P4 (24.8-26.6 s), "at each step since its first days": five unlabelled bars with no data and no purpose.** Yellow and white bars rise left to right with no values, no axis, no labels and no source; they read as a growth chart of something (money raised? spending?) that the voice never names. They sit in the left 70% of the frame with the right side empty, and each new bar slides up from below the bottom edge, cut off for two to three frames (25.55, 25.75, 26.0 s). This is exactly Albert's P22 note ("not in scale and has no purpose"). Flaw: P22 (and P23 for the clipped entries). **REAL.** Fix: replace the bars with a picture that carries the "steps": a centred path of four stepping stones labelled 2002 PRIVATE MONEY / 2006 NASA / 2008 ORBIT / 2026 SHARE SALE, lighting one by one (each fact is already in the script and ledger), all inside 3 vh of every edge; or, if bars stay, real scaled values with a label and source. Enter by fade or scale, never from beyond the frame edge.
2. **P1 (9.25-11.0 s): "$14.6 BILLION" sits directly above "SPENT MORE / THAN IT TOOK IN".** When the yellow bar arrives, the $19.6 headline is replaced by $14.6, and neither bar carries its value. A phone viewer skimming the left column reads "$14.6 billion, spent more". The small red header TAKEN IN FROM CUSTOMERS and the bars rescue it on a careful look. Flaw: NEW (the label stack pairs a number with the wrong claim). **cosmetic.** Fix: put each value on its own bar ($19.6B above red, $14.6B above yellow), keep the big left number as $19.6B, and move the SPENT MORE THAN IT TOOK IN tag beside the dashed gap line.
3. **P1 (0-3 s): the opening rocket is not a SpaceX vehicle.** The pad rocket has a flared base with fins, like a Soyuz, and fake markings ("Bt 1") on its body. The SPACEX label carries the company name, so Albert's rule is met, but anyone who knows rockets sees a different rocket. Flaw: picture problems (fake lettering; wrong object). **cosmetic.** Fix: redraw as a plain, finless Falcon 9 (single core, smooth body, no lettering) on the pad.
4. **P2 (11.0-15.0 s): the drawn Falcon 1 has large tail fins.** Falcon 1 had none, and the script calls it "its first rocket". Flaw: picture problems (wrong object). **cosmetic.** Fix: a slim, finless two-stage rocket, no markings.
5. **P1 (3.0-3.7 s): an empty chart.** Only the header and the baseline show for about 0.7 s, while the voice says "SpaceX spent". Flaw: picture problems (empty frame), short. **cosmetic.** Fix: start the red bar and counter on the cut at 3.0 s.
6. **P2 (15.25-17.65 s): the failure / 30-seconds scene holds about 2.4 s, and the final "30" about 1.4 s.** This is just under the ~2.5 s hold for a card carrying a number (P27). The number is simple and is said aloud while it shows, so it reads. Flaw: P27. **safe-but-noted.** Fix if retimed: cut to the office 0.2 s later.
7. **Entry animations clip at the frame edge for a frame or two:** "WHAT IS IT" enters from the top with its letters cut (about 26.65 s), and the bars in finding 1 rise from below the edge. These are transient, but they break the 3 vh rule in the stills. Flaw: P23. **cosmetic.** Fix: fade or scale in from inside the safe area.
8. **Process, outside this review's scope:** the launcher's contract check shows 1 FAIL (the scorecard is stale: it read script 5510e0816d86, and the script is now 06907713904d). It also shows SCREEN-CHANGED: the screen text changed (13731a985445) after the last fact review read it, so a fresh fact review of the on-screen text is needed before this opening ships. **safe-but-noted.** Fix: `python3 scripts/review.py launch fact ...` and `... launch cold ...` as the check says.

Findings: 8

## Improvement ideas

1. Make P4 the payoff of the money story rather than filler. A four-stone path (private money, NASA, orbit, share sale), each stone with a coin dropping, previews chapters 1-4 and gives "at each step" something concrete to show.
2. Keep both headline numbers on screen through the whole first sentence, as value labels on their bars. The comparison the voice makes ($19.6B against $14.6B) then sits in one picture for 5 s, not as two numbers in turn.
3. Draw the rockets as real SpaceX vehicles throughout: a finless Falcon 1 at the atoll, a Falcon 9 on the opening pad. The opening's credibility rests on "from their own records", and a wrong rocket undercuts it for informed viewers.

## Verdict

The opening's timing is good. Every number and label lands on its word, the spend/take-in bars are to scale, the company name is in the first frame, and the pace (45 changes a minute, no still over 3.4 s) is neither slow nor rushed. One thing stops it: the "at each step" bars carry no data or purpose and enter from beyond the frame edge. That breaks Albert's P22 note directly, so it needs a purposeful replacement before this opening passes.

Opening review: FIX FIRST

Suggestion: have `opening_check.py` flag any bar or chart element with no value label or source in the hook spec (a "chart with no data" rule for P22), and flag any overlay whose bounding box leaves the frame in any rendered frame, not only in the settled still.

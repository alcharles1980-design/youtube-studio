Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: 05f8cdb
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: c0531f7c6520
Scope: full

# Pictures review: SpaceX filings story, draft 3s, round 5 (19 Dec 2026)

Step timings come from spec.py and charts.py (frozen copy); clock times from map.md and seams.md. I could not check these because the sheets have no still of them: P19 S2, the third card of P34 S1, P35 S1, P49 S1, the pie in P52 S1, the second bar in P53 S1, and P57 S2-S3.

## Findings

1. P16 (chapter 2 opens, 3:21). Under "ONLY MONTHS LATER / NASA OFFERS WORK" and "REGULAR WORK PAYS", the page reads "NASA CONTRACT / COTS, 2006". The work NASA offered after September 2008 was the 23 Dec 2008 cargo contract (P17). The 2006 deal was the milestone agreement (P9, P18), and the video never explains "COTS". P10. REAL. Fix: charts.py line 320, change 'COTS, 2006' to 'CARGO FLIGHTS, DEC 2008'; rebuild the payslip pictures.

2. P38 S0 (chapter 5). One line of about 6 s shows three charts full of numbers. The year-apart chart (+161%) is the only picture of the comparison the voice makes, and it is up for about 2.3 s (frac 0.1-0.5). Then P5's 12/36/52 split comes back with "GREW FASTEST" printed right after "52%", which reads as "grew 52%". P27, P10. REAL. Fix: spec.py index 34, make S0 = CV('q3', 1, 0.1) + stamp('AI GREW FASTEST', 'red', x=1300, y=240, r=-3, frac=0.6); open S1 with CV('q3seg', 0, 0.02); delete "GREW FASTEST" from charts.py q3seg stages 1-4.

3. P25 S1 end (~5:35). The 2025 bar (frac 0.82) and "2.9x, OUR ARITHMETIC" (frac 0.92) arrive in the last ~1.3 s and then the chart cuts away, so the 2.9x is on screen for about 1 s. P27. REAL. Fix: delete that stamp (spec.py line 206). Add stamp('SALES 2.9x IN TWO YEARS, OUR ARITHMETIC', 'red', x=1180, y=345, r=-3, frac=0.1) to P26 S0, under "FASTER THAN SALES".

4. Breaks 2, 4 and 8 (3:21.1, 6:32.1, 13:22.5). The new background carries text: the payslip and contract pages, the prospectus page and the PRIVATE MONEY box. At +0.15 s the old cards, the new text and the chapter band fade together, and the title is never on screen alone. P21. REAL. Fix: spec.py indexes 12, 26 and 53, set bg=P and bring the page in as the first overlay: CV('payslip', 0, 0.2) / CV('doc', 3, 0.12) / CV('payers', 0, 0.35).

5. P45 S1 (~10:09). "ALMOST DOUBLED: +97%" (frac 0.2) covers the bottom of the "SALES + SPENDING" tag for about 2.4 s. P19. REAL. Fix: spec.py line 337, change frac 0.2 to 0.47, so the chart cover hides the tag first.

6. P61 S0. The card with two quotes (NASA's "paid in increments", the prospectus's "to fund our growth strategy") no longer fits the changed line about dated sources. P6. cosmetic. Fix: a card listing the dated documents (SEC index, FAA reports, NASA SP-2014-617, 424B4, 10-Qs, 8-Ks), headed "MOST FROM SPACEX'S OWN FILINGS".

7. P32 S0. The voice says "under common control, as the filing puts it", but the card quotes "retrospectively recast for all periods presented". P6. cosmetic. Fix: quote '"between entities under common control"', from the same 424B4 sentence (claims.yaml line 574).

8. Hook 11-15 s, P8 and P13 draw Falcon 1 with fins; the real rocket was slim and had none. P14 gives both stages nose cones. P3. cosmetic. Fix: regenerate atoll_rocket_dusk_v3, rocket_high_sky and stages_separate as a slim two-stage rocket without fins.

9. P31. The merger is shown in an exchange hall with a bell and a board of fake characters, but SpaceX was still private and listed four months later. P1. cosmetic. Fix: spec.py index 27, set bg=P; keep exchange_hall for P35.

10. P53 S1. The voice says "35 launches" while only the 44 bar is on screen; the 35 bar arrives only at frac 0.5. P6. cosmetic. Fix: spec.py line 411, change frac 0.5 to 0.12.

11. Layout:
   - P12: the quote card cuts the page's red header to a sliver.
   - P18: the note overlaps the split card.
   - P57: the two bottom stamps touch.
   - P44: the dashed $1.00 line crosses "$0.91".
   - P39 card lines and P57 chart labels are about 27 px, under the 34 px note size.
   P15, P19. cosmetic. Fix: P12, make the last step DROP() + [quote, stamp]; delete the P18 note ($396M is already on P11); move the P57 stamps to y 790/920; give the value labels a paper-coloured box over the dashed line; one number per P39 card.

12. Repetition. The flat Dragon/station drawing appears three times in about 30 s, and in dragon_c the Earth is on top. One document template appears six times. P13. safe-but-noted. Fix: flip dragon_c; highlight each filing's key line on its page (R7).

13. contract_check HOLDS FAIL (7.6 s into a break, 11:08.9-11:16.5). It was measured on the recording of 137 sentences, which its own TIMINGS check fails: that is chapter 7 without the four new lines. In the plan, P49 S3 changes at 0.5/0.62/0.8, and break_7 shows the last step in place. P20. safe-but-noted. Fix: re-run contract_check --stage render after the retake; HOLDS must pass.

14. seams.md lists 27 LOW holds of 5-7.2 s. None is over 8 s or runs into a break; the longest is P50 S2. P20. safe-but-noted. Fix: CV('good', 2, 0.35) plus a stamp at 0.75.

Findings: 14
REAL: 5

## Improvement ideas
- Bring the hook's "who paid" staircase back as each chapter's last step, adding one box per chapter. It links the chapters and gives every break a late change.
- Replace the generic document pages with highlighted crops of the real filing line.
- End card: show the three choices (failed launches, Starlink, AI spending) as tags.

## Verdict
The charts are to scale and inside the frame, the hook is fast with readable numbers, and no real person is drawn. Five faults a phone viewer would notice remain: a wrong 2006 contract label, two numbers shown too briefly, three muddy chapter cuts and one overlap.
Pictures review: FIX FIRST

## Handoff note
**Done:** pictures review, draft 3s round 5 (this report).
**Checks run:** none (brief); read contract_check render (6 FAIL, 2 WARN) and seams.md (27 LOW, no HIGH).
**Open doubts:** the durations in findings 2-3 are estimated from frac and line length; finding 13 rests on old timings.
**For the next stage:** art-director fixes 1-5 and re-shoots P16, P25-P26, P38, P45 and the three seams; the fact review of the screen text is out of date (SCREEN-CHANGED).
**Definition of done met:** yes for this review; the video is FIX FIRST.
Suggestion: NEW: add a body number-hold check to plan_holds.py, requiring at least 2.5 s from each number-carrying step (frac) to the end of its paragraph. It would have caught P25's "2.9x" (frac 0.92) and P38's year-apart chart.

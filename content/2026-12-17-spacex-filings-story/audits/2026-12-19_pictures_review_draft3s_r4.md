Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: 76b975b
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: d9e56d76648e
Scope: full

# SpaceX filings story: pictures review of draft 3s, round 6 (19 Dec 2026)

Read: map.md, seams.md, every attached sheet, the round-6 contract_check output and the frozen spec.py, charts.py, hook_page.py and script.md; steps no still shows were judged on their cover files, timed from voice/sentences.json and the spec fracs. No earlier review read.

## Findings
1. P49 S1 (Apollo lease line). At 0.4, cv_compute_2 adds "TERAFAB, WITH TESLA (MAR 2026) / AND INTEL (APR 2026) / A PLAN / PROJECTS NOT YET DETERMINED / TEXAS: A FIRST PHASE, $16.8B+": never spoken, a fragment headline, about 20 words and a number in about 7 s over another sentence. P10, P27. REAL. Fix: drop stage 2 of charts.py compute(), keeping a change near 0.5 with a stamp "THE LESSOR BUYS, SPACEX LEASES"; if R14 needs Terafab, give it a spoken clause and its own card.
2. P26 S0. Stamp "SALES 2.9x IN TWO YEARS, OUR ARITHMETIC" (x=1070) ends at the right frame edge, with ARITHMETIC alone on line 2 (early_03, late_03). P23, P15. REAL. Fix: "SALES 2.9x, OUR ARITHMETIC" on one line.
3. P46 S3-S4. cv_backlog_2, "ABOUT 67% EXPECTED AS REVENUE WITHIN A YEAR", lasts from 0.75 of S3 (recorded 8.69 s) to cv_backlog_3 at 0.05 of S4: about 2.5 s, too short to read aloud. P27. REAL. Fix: CV('backlog', 3, 0.3), still before the Moon line (about 4.5 s).
4. P19 S3 ("Later, Dragon carried people as well.", 2.84 s). "FIRST CREW FLIGHT 2020" and "78 CREW FROM 20 COUNTRIES (424B4, JUN 2026)" arrive with dragon_c and leave with the scene: about 12 words and three numbers (late_02). P27. REAL. Fix: cut the screen-only 78-crew stamp.
5. P30. Both blocks steps (ROCKETS, STARLINK, then + AI on "It showed a third business.") sit under the prospectus cover CV('doc', 3) and never show (late_04: only the stamp A THIRD BUSINESS). P5, P7. REAL. Fix: open S1 with DROP(0.02) so the paper and the three blocks show with the stamp, or delete both steps.
6. P36 S1, chapter 4's last line. Unspoken "AND GENERAL PURPOSES" at 0.85 flashes about 0.8 s before the dissolve (break_5: absent 8:10.3, present 8:11.0, cut 8:11.3). NEW. cosmetic. Fix: frac 0.5, or drop it (the cards at 0.35 and 0.65 already change the line).
7. P52 S1 (no still; cv_vote_pie_0). The white slice's edge cuts through the 3 of "82.3%". P15. cosmetic. Fix: set the number low in the red area (charts.py vote_pie).
8. P24 S1, P49 S1-S3. note(' ', big=False), used to clear a note, leaves an empty white box in the bottom-left corner (late_03, early_07, late_07, break_7). NEW. cosmetic. Fix: the engine draws nothing for an empty note.
9. Widows that split phrases: P56 "A TESLA / COMBINATION?", P58 "STARLINK / MOBILE", P59 "LEAVE THE / LOCK-UP", P60 "AIRWAVES / PURCHASE", P61 "YOU / MOST?". P15. cosmetic. Fix: break by sense ("AIRWAVES DEAL FOR / STARLINK MOBILE", "WHICH TURN / SURPRISED YOU MOST?").
10. Touching or covered: P12, cut header letters above the Shotwell quote; P29, A ROCKET COMPANY? on SATELLITE INTERNET; P57, the two closing stamps; P50 and P57, first-cover labels under the chapter band (break_7, break_8 at +1.5 s). P5, P19. cosmetic. Fix: 30-40 px apart; chart labels above y 900.
11. Picture content: Falcon 1 drawn with fins (hook 11-15 s, P8, P13); both P14 stages have nose cones; gibberish on the opening rocket; a red tail emblem above "E.G. UNITED AIRLINES" (P24); P31's trading floor suggests a February listing. P3, P1, P8. cosmetic. Fix: at the next regeneration "two-stage rocket, no fins, no lettering, plain tail"; paper for P31.
12. P6 S0. After the band the date card sits alone on bare paper for about 3 s (break_1 at +3.0 s). P12. cosmetic. Fix: a larger centred card, or CV('doc', 0) at 0.6 of S0.
13. contract_check HOLDS FAIL (7.6 s, 11:08.9-11:16.5) maps P49's four steps onto the three recorded sentences and drops step 3 (0.95 x 8.02 s, plus the 29.36 s hook). On the plan the last line changes at 0.1-0.8 and break_7 ends on AS EARLY AS 2028. P20. safe-but-noted. Fix: HOLDS must PASS after the retake.
14. P28 S2, P29 S2. The S1 card is re-added at 0.12 after a cover hides it, so "$3 BILLION" and SATELLITE INTERNET may blink for 0.4-0.7 s; no still shows it: not checked. P25. safe-but-noted. Fix: stills at 0.05; if it blinks, draw the card into the cover.
15. script.md's notes and Sources call these on screen, but nothing draws them: $14.1B cloud contracts and Starshield (P46), AI's $12.7B of $20.7B building spend (P34), BACKLOG 2.2x (P50), the lock-up and Terafab small print (P55, P56). P6. safe-but-noted. Fix: correct the notes; count no R14 item from them.

Findings: 15
REAL: 5

## Improvement ideas
- Engine guards: refuse a step a later cover hides, an empty note, and a stamp box within 32 px of an edge (findings 2, 5, 8).
- Check every item script.md calls "on screen" against spec.py and charts.py, and flag screen-only names the voice never says (findings 1, 15).
- Quotation marks on every quote card (P10, P12, P20 and P55 have none).

## Verdict
The hook, the eight chapter breaks, the chart scales and the Musk and Shotwell name-card route hold up, and every chapter's last line changes on the plan. Five REAL findings remain, all picture-only; none needs a voice retake.
Pictures review: FIX FIRST

## Handoff note
Done: this report only (content/2026-12-17-spacex-filings-story/audits/2026-12-19_pictures_review_draft3s_r4.md).
Checks run: none (reviewer); read contract_check render round 6 (5 FAIL, 2 WARN; HOLDS is finding 13; GATE-4, VALUE_REVIEW, TIMINGS and the stale pictures review are not picture faults) and seams.md (0 HIGH, 0 MEDIUM, 29 LOW).
Open doubts: findings 3, 4 and 6 mix recorded and estimated timings; 1 and 7 were judged on cover files; 14 is unchecked.
For the next stage: the art-director fixes 1-5 and re-shoots P19, P26, P30, P46 and P49; round 7 is the last without Albert's word (R11).
Definition of done met: yes for this review; the pictures gate is not passed.
Suggestion: give plan_holds.py a body NUMBER_HOLDS pass (WARN when a cover, stamp or tag with a digit stays under max(2.5 s, words / 2.6), from spec fracs and voice timings); it would have caught findings 3 and 4 (P27).

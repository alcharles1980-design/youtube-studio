Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: c6f2b20
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: ae0940156848
Scope: full

# Pictures review: 2026-12-17-spacex-filings-story, draft 3s, round 3 (fresh reviewer, 19 Dec 2026)

Read: contract_check render output, map.md, seams.md, every attached sheet, RULES R1-R13, SCRIPT_FLAWS E. I read cards that no still shows from visuals/backgrounds/. I read no earlier pictures review.

## Findings

1. **P38 S1** ("Those sales came from launches ... and from ads on X and AI services."), cv_q3seg_3/4: both Starlink lines say "INCLUDES $0.77B OF DISH KITS". That figure is all kit sales and the 10-Q does not split it between the lines (ledger c137: "never add it to them"), so the card counts it twice. P10, R3. **REAL.** Fix: delete both lines, or put one line under STARLINK: "OF WHICH DISH KITS $0.77B, NOT SPLIT".
2. **P21 S2** ("one had been reflown 34 times"): the stamp "ONE BOOSTER, 34 FLIGHTS" contradicts the voice and the chart's own "34 REFLIGHTS" (34 reflights = 35 flights; ledger c16 warns about this). Chapter 2 ends on it. P10, P6b. **REAL.** Fix: "ONE BOOSTER, REFLOWN 34 TIMES".
3. **P24 S1** ("...and governments, and reaches ordinary phones through carriers such as T-Mobile."): the S0 note "ABOUT 9,600 SATELLITES, 164 COUNTRIES AND MARKETS" hides the top half of "GOVERNMENTS" and the start of the T-Mobile kicker. P5, P19. **REAL.** Fix: clear the note when S1 starts, or set the four tags below 60 vh.
4. **Chapter 7 cut (11:52.7), P50 S0** ("There is good news in the same filings, too."): at +0.15 s the old quote card and stamps, the new $1.2B bar and the chapter strip fade together. At +0.5 s the chart and "IN THE SAME FILINGS" are already up, so the title never shows alone. The same happens more mildly at chapter 6 (10:04.6, the P45 S0 tag at +0.5 s) and chapter 8. P21. **REAL.** Fix: show the strip alone first, as at breaks 1-5; new steps from +1.5 s.
5. **P6 S1, P12 S1, P52 S0**: the Musk and Shotwell name cards sit beside an empty office, desk and boardroom. Nobody named is drawn, and visuals/refs/ holds no drawing. P18, R12 (R6 allows a card instead; a recorded decision would make this safe-but-noted). **REAL.** Fix: draw both from refs Albert approves (P24), with each card beside its person; or record the decision and set the cards on a document.
6. **P49 S3** (the 2028 quote; I take this to be the chapter 7 break): contract_check HOLDS FAIL, "one picture 7.6 s into the chapter break (11:08.9-11:16.5)". The plan now puts a quote card and stamp on that line, so the stale voice (TIMINGS FAIL, 137 vs 139 lines) is the likely cause. The FAIL stands until a re-run passes. P20. **REAL.** Fix: re-run `contract_check.py --stage render` after the retake. If it still fails, frac-reveal "as early as 2028".
7. **P33 S0** tags "1.8X" and "34% A YEAR" end about 1.5 vh from the right edge. The **P55 S1** card "STAND-ALONE STRATEGY CONTINUES" ends about 2 vh from the bottom. P23. **REAL.** Fix: move each 4 vh inward.
8. **P38 S1, P39 S1, P46 S3-S4, P49 S1** (cv_compute_2: Terafab, Intel, "TEXAS: A FIRST PHASE, $16.8B+"): small print the voice never says, unreadable on a phone. P39's kicker "CLOUD CONTRACTS, E.G. ANTHROPIC" puts Anthropic's own $1.25B a month (c141) under all cloud contracts. NEW. cosmetic. Fix: keep one spoken line per card; drop the Terafab box; kicker "ANTHROPIC'S DEAL, MAY 2026".
9. Labels that don't match the voice: **P56** says "IPO MONEY" (everywhere else it is "share sale") and "BLOCKED THE TESLA DEAL" (no deal existed). Chapter 5's title "THE THIRD QUARTER OF 2026" opens on June events (P37). **P45**'s bars have no years. **P26**'s second "2025" row is rocket sales under a Starlink-profit title. **P61** keeps the S0 source line after its cards leave and says "education only" twice. P10, P16. cosmetic. Fix: "SHARE-SALE MONEY", "WHICH OTHER TERMS?", start chapter 5 at P38 or retitle it, add years, "ROCKET SALES 2025", one disclaimer.
10. Holds: seams.md lists 23 LOW holds of 5.0-6.6 s. **P25**'s chart is empty (axis, no bars) under S0. **P59**'s single card fills its whole ~8 s sentence (the early and late stills are identical; it is not on the hold map). P20, R1. cosmetic. Fix: frac reveals on the longest holds; draw the 2023 bar with S0; add a P59 stamp "LOCK-UP ENDS" on "comes to an end".
11. Touching: **P5** the Analyst's hair on the chart box; **P18** the note on both cards; **P46 S2** "BACKLOG" over "SOME ALREADY PAID FOR"; **P15** "28 SEPTEMBER 2008" and **P57** "MILESTONES, DELIVERIES" on their box edges; **P38 S0** "+161%" on its caption. P15, P19. cosmetic. Fix: 2 vh gaps.
12. Sameness: ten desk-and-window scenes (hook 18 s, P6, P7, P9, P12, P16, P18, P30, P58, P59). One code-drawn station scene is used three times (P17, P19 twice); it has flat ovals for continents, and Earth is upside down in P19 S3. P13. cosmetic. Fix: swap three offices for filing crops (R7), the factory or launch control; use one ink-style station picture.
13. Details: Falcon 1 is drawn as a finned 1950s rocket (hook 11-15 s, P8, P13), though it had no fins; a CRT monitor sits in a 2026 office (P58); at hook 15.5 s "FAILED" lands beside a "0 SECONDS" timer. P3, P17. cosmetic. Fix: "slender two-stage rocket, no fins"; a flat screen; bring FAILED in when the timer reaches 30.
14. The Analyst reacts at only one twist in the body (P5). It is absent at the failures (P13-14), the AI loss (P34), Customer B (P51) and the end of the Tesla talks (P55). NEW (R7). cosmetic. Fix: a face at each.

Findings: 14
REAL: 7

## Improvement ideas
1. Show the filings: highlighted crops of the 424B4 and 10-Q lines (Customer B's 34.5%, the backlog, 82.3% of votes, the lock-up date), as R7 asks. They would also replace look-alike offices.
2. Give the story faces: draw Musk and Shotwell, and bring in the Analyst at each turn. After the hook, the body is mostly paper and empty rooms.
3. Move every fact the voice doesn't say into the description, with its source.

## Verdict
The charts are to scale, the screen quotes match the ledger word for word, and five of the eight chapter cuts are clean. But two cards state wrong facts, one hides words, no named person is drawn and one chapter cut is muddy, so findings 1-7 need fixing, re-shooting and a contract_check re-run before the full render.

Pictures review: FIX FIRST

## Handoff note
Done: wrote the full-scope pictures review of draft 3s to this file; I changed nothing else.
Checks run: I ran none (read-only). I read contract_check --stage render (7 FAIL, 3 WARN), map.md, seams.md and all sheets, plus eight images no still shows (cv_q3_1, cv_q3seg_4, cv_compute_2, cv_payers_2, cv_payers_4, cv_launches_1, dragon_c, dragon_docked).
Open doubts: I was launched with the cold-reviewer card for a gate-6 pictures review and followed visual_review_prompt.md. The timings are estimates. Not seen: the P52 S1 pie (82.3%), P25's "2.9x" stamp, P35 S0-S1, P53 S2's first card and P19 S2. P38 S0's three cards may each hold under 2.5 s (P27; check on the render). The break in finding 6 is inferred.
For the next stage: art-director. Findings 1-4 and 7 are spec edits; 5 needs Albert (refs or a recorded decision); 6 may clear with the voice retake.
Definition of done met: yes for the review (each finding has an ID, line, label and fix); the pictures are not ready.
Suggestion: Have review.py launch print each image card's words in map.md and attach the cards' final frames. Today the map prints raw HTML for about 60 cv_*.jpg cards and only the kickers of tags. Finding 1 sat in such a card, and contract_check NUMBERS passed it because 0.77 is in the ledger.

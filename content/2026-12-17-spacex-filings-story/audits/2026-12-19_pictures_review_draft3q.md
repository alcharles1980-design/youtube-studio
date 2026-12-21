Script sha: 146e7f49c396
Claims sha: fd75f6f9ba1f
Revision: 4e2c2ba
Claims blob: c660cc92421a2b1ec03a57692c92d43fd59ce1b4
Spoken sha: 1f3912e939ca
Screen sha: 76bd71fdb0a2
Scope: full

# Pictures review, draft 3q, round 2 (cold-reviewer, 19 Dec 2026)

Read: the frozen script, spec.py, charts.py and claims rows; contract_check render; map.md; seams.md; every attached sheet. P = script paragraph, [n] = spec index. Holds are judged on the plan (showrunner's correction); contract_check seconds are the recorded voice. Round 1 not read (my card, INBOX i027): everything checked fresh. Not on any still, checked from the files: P19 S3, P47's first note, P53 S1.

## Findings

1. **P46 [42]**: stamps "NEW IN Q3: 3 STARFALL MISSIONS / AND A STARSHIP MOON LANDING", which the script leaves out (c150); "moon landing" turns a payload contract into an event. P10, N19. REAL. Fix: delete both; optionally one stamp at 0.45: 3 NASA crew missions, 18 national security launches (the note's words).
2. **P50 [46]**: the AI box says "FIRST QUARTERLY OPERATING PROFIT", dropping the scope the voice and note keep ("in the figures SpaceX has published"); the segment includes X, so a bare "first" is unchecked. N20, P10. REAL. Fix: good(): "FIRST OPERATING PROFIT IN SPACEX'S PUBLISHED FIGURES".
3. **P35 [31]**: the $86.25B bar is labelled "EXTRA SHARES (OUR SUM)"; the extra shares were $11.25B. P10. REAL. Fix: ipo() label "WITH EXTRA SHARES (OUR SUM)", size 30.
4. **P38 [34]**: "UP 161%" (all sales) outlives its chart and sits by STARLINK 36%, reading as Starlink's growth; "AI GREW FASTEST" sits by ROCKETS. The note's revenue lines (R14, c133-c139) never show: only q3seg stage 0 is used. P10, P7. REAL. Fix: draw 161% into cv_q3_1, not a stamp; stamp beside the AI bar; CV('q3seg', 1, 0.75), kept as P39's S0 background, or drop the lines from the note.
5. **P49 [45]**: the compute plate (three boxes, five figures) is up about 5 s, too short to read (P27); the kin "COMPUTING POWER ON THE GROUND" stays over the orbit picture into the chapter 7 break (P10). REAL. Fix: only the 1.7 GW box (lease and Terafab need about 8 s or a spoken line); step 1: kin('IN ORBIT: A PLAN'). Milder: P47's kin "2025 RESEARCH BILL" stays over the 2026 flight.
6. **P57 [53]**: payers() draws "JULY TO SEPTEMBER 2026" under the kin, so $19.6B, $9.6B and the gap show undated. P5, R3. REAL. Fix: "JUL-SEP 2026" in both bar labels.
7. **P21 [17]**: contract_check FAILs a 5.2 s hold into the chapter 3 break and WARNs 8.1 s before it: the last step comes at 10% of the last sentence, on P20's picture. P20. REAL. Fix: CV('reuse', 0, 0.45) on S1, CV('reuse', 1, 0.5) on S2, "34 REFLIGHTS" as a stamp at 0.85 instead of in the chart.
8. **P4 [0]**: the three blocks land within 1.3 s, so AI shows before it is named (the note: "each fills in as it is named"), then nothing moves: contract_check WARN 8.4 s, over R1's 8 s, right after the hook. P20. REAL. Fix: three cards at frac 0.38, 0.5, 0.88.
9. **P25 [21]**: starlink_sales() ignores its stage, so the S1 cover changes nothing: all three figures show during S0, before they are said, then about 7 s with one small stamp (seams MEDIUM). P7, P20. REAL. Fix: stages axis, 2023 bar, the rest; covers at 0.55 and 0.82.
10. **P17, P19 [13, 15]**: Dragon is drawn as a ball with portholes beside a satellite-like station; dragon_docked (P19 S3) is a winged cylinder: the wrong object for the video's best-known vehicle. P3, NEW. REAL. Fix: redraw as a blunt cone capsule on a trunk at a station module, or use a card. Milder: the landing booster (P20, P21) has a nose cone.
11. **Breaks**: all eight are clean by +0.5 s (the P21 fix works), but in breaks 2 (P16 card) and 8 (P57 kin) the first overlay is already arriving then, so the title never shows alone; chapter 7's "Q3 2025" label hides under the band. P21. cosmetic. Fix: frac 0.45 for both; good() base 810.
12. **Settings**: thirteen scenes share one office with a city window (hook, P6, P7, P9, P12, P16, P18, P30, P51, P52, P54, P58, P59), and P58 has a 1990s CRT. P13, P3. cosmetic. Fix: redraw four or five elsewhere (hangar, control room, satellite line).
13. **Screen text**: repeats (P9 kin and stamp, P15 stamp and plate, P37 "BONDS", P39 "$1.25B A MONTH", P45 "3.5X", P59 card and stamp); big=False notes (P18, P24, P37) are under the spec's own 34 px phone size. NEW. cosmetic. Fix: drop the repeats; big=True.
14. **Lost note steps**: nine stage 3 (P45), P53's subscriber line, the payoff's returning counter; P42's CASH, NOT PROFIT box sits by the building bar, not "under the cash bar". P7. cosmetic. Fix: draw them or update the notes.
15. **People**: Musk (P6, P52) and Shotwell (P12) are name cards beside empty rooms; R6 allows that, R12 and P18 want a drawn person, and there is no visuals/refs/. P18. safe-but-noted: Albert's call.

Findings: 15
REAL: 10

## Improvement ideas
- One colour per business in every chart (P5, P30, P38 and P40 swap them; P40 highlights ROCKETS -$1.2B for no reason).
- Give screen-only R14 facts (lease, partnerships, revenue lines) a spoken line and a 6-8 s beat.
- A sheet of every stamp and kin that outlives a cover change, drawn on the new picture: findings 4 and 5 would show at once.

## Verdict
Ten REAL: six screen texts say more than, or other than, the voice (P46, P50, P35, P38, P49, P57), and four are pace or drawing faults (P4, P21, P25, Dragon). The hook, the eight breaks and most changed entries hold up, so the fixes are local; then new stills and round 3.

Pictures review: FIX FIRST

## Handoff note
Done: pictures review of draft 3q, round 2: 15 findings, 10 REAL, written to this file only.
Checks run: read contract_check render (6 FAIL, 5 WARN), map.md, seams.md, every sheet, spec.py, charts.py, claims c91 and c150; ran no tool.
Open doubts: round 1 not read (i027); three moments not on stills; seam seconds are word-count estimates.
For the next stage: art-director fixes 1-10; 4 and 5 may need a scriptwriter line (R14); contract_check's stale reviews and TIMINGS FAILs also block the render.
Definition of done met: yes for this review; the pictures gate, no.
Suggestion: add a NOTE-SCREEN diff to contract_check (on-screen strings missing from the paragraph's visual note, and note items never drawn); it would have caught findings 1-4 and 14.

# Handoff: story-editor to scriptwriter (18 Dec 2026, outline revision 2)

1. **Done:**
   - `outline.md` revision 2 answers Albert's note (18 Dec 2026 00:57 ET, chat): "Have we included revenue numbers and growth 7 chapters is fine too". Seven chapters are kept.
   - Added "The revenue-growth thread" table under the chapter table, one chart that grows across the video:
     - ch. 3 beat 3: segment growth 2023-2025, spoken "Starlink $3.9bn to $11.4bn" (c30, c29); screen Starlink $3.9/7.6/11.4bn and operating income $0.47/2.0/4.4bn, rockets $3.6/3.8/4.1bn, 2.9 times (c68 OURS);
     - ch. 4 beat 1: group sales $10.4/14.0/18.7bn on screen straight after the recast line (c25, c24, c44; c69 OURS), no new spoken figure;
     - ch. 5 beat 1: Q3 $14.6bn up 161% (c51) on screen; nine months by segment on screen once rows exist;
     - ch. 6 beat 0 (new): growth against spend, spoken "nine-month sales $13.7bn to $27.1bn" (c51 quote); building spend $13.8bn -> $48.1bn on screen (c71 quote).
   - Ch. 6's turn now reads "sales growing fast, but spending growing faster -> what is signed and what is only planned". Spoken figures stay at three or fewer in every chapter; word budget 2,220 (was 2,200), about 14 minutes.
   - `metadata.json` `structure` unchanged (still 7 chapters, the same one planned change); no edit needed.

2. **Checks run:** manual only (file tools, no shell): every new number has a claim id; three spoken figures or fewer per chapter; the recast is still said once (ch. 4). Arithmetic for the proposed OURS rows done by hand: (18,674 / 10,387)^0.5 - 1 = 34.1%; 27,083 / 13,714 - 1 = 97.5%; 48,069 / 13,846 = 3.47. No report to save in `audits/`.

3. **Open doubts:**
   - Albert asked for the chart at the end of ch. 3 with the group totals. The 2023-2025 group totals include xAI and X, which the story meets only in ch. 4, so ch. 3 shows the segments and the group line joins the same chart in ch. 4.
   - Rows still needed (outline.md, "Rows to ask", item 6, R6): nine-month revenue 2026 vs 2025 (in total and by segment), nine-month capex, and OURS rows for 34.1% a year, +97% and 3.5 times. Today these figures sit only inside the quotes of c51-c54 and c71.
   - Optional item 7: AI segment revenue for 2023 and 2024 (needed only for a fully stacked chart).
   - Earlier doubts still stand (handoff 02): brief.md has no "After watching" lines yet, and title A is not picked.

4. **For the next stage:** write ch. 3, 4, 5 and 6 from the growth-thread table. Keep the yearly values on screen and speak only the pairs named there. Do not state 34%, +97% or 3.5 times until the R6 rows exist. Never give a group total in ch. 3.

5. **Definition of done met:** partly. The outline is updated. Still to run: the R6 rows (source-researcher) and the fresh outline read (showrunner).

6. **Suggestion:** NEW. The card's "Before you hand off" could add "revenue by year and its growth has a place" for company stories. Albert had to ask for it (18 Dec 2026 00:57 ET), and the 17 Dec outline had segment figures but no growth thread a viewer could follow.

# 61: art-director -> showrunner (31 Dec 2026, opening review 5 fixed)

1. **Done:** 2 REAL. (a) Share-sale timeline: three dates only, month over year, large; title and the three captions removed. (b) Blank coins gone: 9.9 s is a three-row list of earlier years' sales (new drawn ground dr_p00_years); 22.3 s is drawn notes and dollar coins going into a slot marked ANTHROPIC (new dr_p02_inflow). Both pushed to Hugging Face. Other screens: ring screen cut from about 24 words to 12; "About $900bn" small print cut; envelopes' tag now up from the picture's start. Cosmetic: source lines and portrait label larger and further in (3); warning quotation's source line stands from its start (7).
   **Words on screen changed (for the fact recheck):**
   - h00b.0 (9.9 s): old: tag "Against 2023 to 2025". New: "SALES BY YEAR; 2023 $41m; 2024 $386m; 2025 $4.6bn" (c43, c44, c45). The tag is no longer drawn.
   - h01.1: "committed spend, the prospectus calls it" -> "committed spend" (c81).
   - h02.0: same tag "Money goes in"; the picture now carries "ANTHROPIC" and "$" signs (no figure).
   - h03b.1: title "COMPUTER BILL, JAN TO SEP 2026 (OUR SUM)" -> "OUR SUM" (the period stands on the screen before, the computer bill in the headline); "at most, on serving paying customers (grey: the rest)" -> "at most, to serve paying customers (grey: the rest)" (c255, c256).
   - h03c.1: removed "HIS OWN SHARE SALES", "Sold to the company", "Sold to shareholders", "Sold when shares went public"; dates unchanged (c227, c265, c112).
2. **Checks run:** `audits/2026-12-31_art_opening_r5fix_checks.md`: opening check PASS (37.8 a minute, longest 3.8 s, -16.2 LUFS, 10 of 10 holds); text fit 0 FAIL (50 steps). Spend $0.
3. **Open doubts:** the fact stamp is stale. The three years stand whole only about 1.3 s (the figures repeat on the next screen). The background dissolve at 59.4 s stays: without it one picture stands about 7 s. Not done: 4 (door names: fact review r16 said none), 5, 6, 8 (tail on the test cut), 10, 11. media_manifest labels the drawn files "GPU job" (as note 57 says of the older two). number_meaning FAILs on script sentences; no spoken word was changed here. dr_p00_years and dr_p02_inflow have no embedding yet (pack stage).
4. **For the next stage:** fact recheck; re-film (render-engineer; media_sync fetch first); fresh opening review.
5. **Definition of done met:** yes for the 2 REAL on a local film; the fresh review is not run.
6. **Suggestion:** NEW: put the legibility reading-time rule (0.3 s a word) on the hook page too; legibility.py and text_fit.py read only the body page (i762).

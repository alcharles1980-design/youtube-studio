# Handoff 58: art-director to showrunner (21 Dec 2026)
1. Done: PACE (end card now lands at 0.4 of the last sentence, its question shows first over p61c; 5.0 s), FRAME (P26 takes p26e; P54 gets a card with the script's words), TEXTFIT (engine tl head box 104 to 116 px in pipeline/render/engine/page_tmpl.html, outside visuals/; text does not move, no check changed); also fixed a broken-image icon on the end card (boardroom_empty.jpg is not in this video). Full pack rebuilt: all strict header lines PASS, R19 lines WARN, seam map 0 HIGH (audits/pictures_pack_v11_2026-12-21.txt). No GPU, no spend; opening and 0:17 atoll untouched.
2. Left open: PACE has no margin (longest still stretch exactly 5.0 s of 5 s). Render gate 8 has 2 FAIL, both stale reviews (SCREEN-CHANGED fact r16, PICTURES-REVIEW r3).
3. Order: `python3 scripts/review.py launch fact content/2026-12-17-spacex-filings-story --draft N`, then `launch pictures` with the attach line at the end of WORK/pack4.log; then contract_check --stage render.
4. Pictures review rounds: handoff 57 item 4 still applies (one more round needs Albert's word on the rounds box).
5. Boxes done: none ticked. Evidence for the fixes: the audit file above.
6. Suggestion: NEW (the screen sha covers spec.py and hook_page.py but not r18_body.py, which holds the body's on-screen cards; a card change there does not stale a review by itself).

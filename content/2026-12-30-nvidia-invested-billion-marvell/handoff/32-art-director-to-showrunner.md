# 32 art-director -> showrunner (1 Jan 2027): ready for voice, not yet for the pictures review
1. **Done:** mv_p35_02 is now molten gold poured into small moulds: no lettering, no coins. No picture is marked faulty any more. `metadata.json` has `ai_disclosure: true`, which the disclosure check asks for.
2. **Checks run:** scene_similarity PASS on cloud embeddings (258 pictures, 180 scene types, 0 FAIL), by `research/tools/embed_scenes.py`, because `cloud_checks.py pictures` fetches the narration first. near_copy, shot_kind and spend_check PASS. **Pictures precheck: FAIL, and it cannot pass yet** (lines 3 and 4).
3. **Open doubts:** (a) No voice: there is no narration, so no page can be built. That alone stops unique_images (stay times), variety_check (movement), text_fit, and in contract_check SCENE-PAGE, CHART-COMPLETE, GRAPHIC-EMPTY, CARD-OVERLAP and PACE.
   (b) **A new fact review is needed (changed lines); not launched.** `visuals/SCENES.yaml` is byte for byte the round 9 version except 35 values: 11 credits (PAINTED PORTRAIT to ILLUSTRATION) and 24 shot labels (11 kind, 6 framing, 5 place, 2 angle). No word, number, source or row changed. Even so the Screen sha moved from 123d57fac2c2 to 54f575c8d5c6, and the Claims sha from 2d6424793317 to a04d67b84922 (rows c319 and c320, handoff 31). The repo has no command that re-confirms a stamp without a review.
   (c) contract_check also fails SCORECARD: the draft 9 scorecard is 84, the bar is 85. Yours to settle.
   (d) SCENE-UNMEASURED: no field says which words an archive picture belongs at; the message says only Albert may drop it.
   (e) Not run here, for the cloud pictures job: OCR (no English dictionary on this machine) and the picture-against-note match (258 pictures).
   (f) Advice only: 16 pairs look like one setting used twice, above all three chess boards (p06_01, p26_09, p39_01) and two coin piles (p04_03, p18_03).
4. **For the next stage:** voice first; then `python3 pipeline/cloud_checks.py pictures content/2026-12-30-nvidia-invested-billion-marvell` on the pushed commit; then the precheck; then the pictures review.
5. **Definition of done met:** for the picture, the similarity check and the comparison, yes; for "precheck PASS", no.
6. **Suggestion:** NEW: let `cloud_checks.py pictures` make the embeddings, OCR and note match when a film has no narration yet.

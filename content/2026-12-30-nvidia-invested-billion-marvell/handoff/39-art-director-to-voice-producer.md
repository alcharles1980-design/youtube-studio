# 39: art-director -> voice-producer (1 Jan 2027): cards for draft 11's hook sentence
1. **Done:** scene h04b now "By the end, you'll know" with three cards on the new words: "What Nvidia got for its money" (new mv_p02_12), "Why we think it paid" (mv_p02_06), "What Marvell's boss gives up in deals like this" (new mv_p02_13). Chapter 6 card's source line adds 9 Dec 2026; its picture note says the filing of that date gives a reason (fact review draft 11, findings 1, 3, 4).
2. **Checks run:** page built and looked at with stand-in word times for the new sentence (test copy, then deleted): legibility 0 FAIL, 1 WARN; note_screen 0 FAIL; shot_kind and near_copy PASS; card_sweep 0 FAIL; cloud OCR after the push.
3. **Open doubts:** real times unknown; "Why we think it paid" was about 2 s on the stand-in.
4. **For the next stage:** after paragraph 3 is voiced (new `hook_words.json`, `hook_mix.wav`): `python3 visuals/hook_page.py VIDEO WORK`, then `python3 pipeline/render/scene/holds.py VIDEO WORK`; no picture or card needs changing. Showrunner: `script.md` and `drafts/script_draft11.md` are modified and NOT committed (bracket notes only): commit with `Agent: scriptwriter`. The screen changed, so the fact review's screen sha is old.
5. **Definition of done met:** yes but for the new timings.
6. **Suggestion:** none

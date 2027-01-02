# Review 1 of the picture self-check by machine (screen_selfcheck.py)

Area: pictures
Reviewer: reviewer-selfcheck (fresh context)
Reviewed: branch ops/picture-selfcheck, commit 7c7728cd1fd4fe1ea6a78abd550cdae4ea19d4fc, against its merge base on main. Read and run in clones under /tmp; the worktree and the film worktrees were not changed.

| id | Label | Where | Finding | Fix |
|---|---|---|---|---|
| check-1 | REAL | screen_selfcheck.py `items_of`, `publisher_of`, `source_lines` | The source-line FAIL blocks correct source lines. On the Anthropic film (dated 30 Dec 2026, so judged) it gives 9 source-line FAILs and all 9 are wrong: each named document is in claims.yaml and is used by that very screen. Cause: every word up to a stop word or a digit is taken as the publisher, and all of them must stand in the row's source, in that spelling. Also fails "Nvidia Q3 call, 19 Nov 2025" against a row "third quarter fiscal 2026 earnings call, 19 Nov 2025" (a quarter in front of "call" is ordinary wording). | FAIL only on a positive contradiction (another company's document of that kind and date, or the same publisher and kind with another date); an item whose publisher words are only partly found is a WARN. Or: when one of the screen's own rows has the item's date and any of its publisher words, it is not a FAIL. Add the nine Anthropic lines as must-pass cases. |
| check-2 | REAL | screen_selfcheck.py `run`, the `pinned` lines; `mirrored` | A mirrored pair inside an opening Albert approved and pinned still FAILs, against the docstring ("findings on hook pictures are WARN when the opening is pinned"). The exemption compares `where` with beat ids (h00.0); for mirrored-copy `where` is a picture file name (mv_p00_01), so it never matches. near_copy.run has the same FAIL with no pin and no exception path, so the contract check blocks too. | Map picture names to their beats: WARN when both pictures are hook pictures of a pinned opening (one in the body stays a FAIL, the body one can change). Do the same in near_copy.run, and let it read the same reviewed exception. Test both. |
| check-3 | REAL | screen_selfcheck.py `excused` | A reviewed exception is tied only to (check, place), not to what was read. It passes a later, different fault at the same place, printed as "(reviewed exception)", which is untrue. An excuse for the pair p1 + p2 also passes p1 + p9. An entry with `where: '-'` turns "not measured" (no page, no voice, no claims) into a pass for good. | Give each entry a `text:` (the label, the source item, the second picture) that must be in the finding's message; refuse `where: '-'`. Test a changed text, a second partner and '-'. |
| check-4 | safe-but-noted | `FIGURE`, `number_voice` | A bare "m", "bn", "million" or "billion" counts as money with no $ or "dollars": "Up to 7 m of cable" reads as $7m and FAILs against "200 million dollars"; "1 billion phones" FAILs against "3 billion dollars". Built cases only: over the built packs of the three films this happened nowhere. | Money needs $ or "dollars", or both sides the same noun. |
| check-5 | safe-but-noted | near_copy.py `mirrored`, called by the self-check | Pictures missing from the disk are dropped without a word, so the self-check run alone shows no mirrored-copy line on a clone without media. precheck still fails in its near_copy row ("2 of 2 pictures are not on this disk"). | Say "not measured: n pictures not on this disk". |
| check-6 | safe-but-noted | near_copy.run and the self-check | The mirrored comparison takes 34 s on the Oracle film and runs again in the self-check, near_copy, the contract check, the pack and the plan gate; no cache. | Cache by the pictures' sha256. |
| check-7 | safe-but-noted | near_copy.py is part of every pack's code | Merging makes every existing cloud pack stale, the final Marvell one too: precheck then says "not measured" until a new pack is made. Right by the packs rule, but it costs one pack per open film. | Plan it; say it in the hand-over. |
| check-8 | cosmetic | tests | Two guards can be removed with all 14 tests green: the WARN for a pinned opening, and "no textfit.json" for edge. | One test each (the first comes with check-2). |
| check-9 | cosmetic | scripts/precheck.py `screen_selfcheck` | A broken claims.yaml, SCENES.yaml or exceptions file fails (right), but the table says only "crashed: ^" or "crashed: )". | Catch the yaml error in `run` and name the file. |

REAL findings: 3

## Evidence

False alarms, by running it with the named pack (`--work`):

- Marvell, pack d8dc2e2a (opening pinned): 0 FAIL, 29 WARN. 53 s, 173 MB.
- Oracle, pack b3e8f296: 0 FAIL, 17 WARN. 57 s, 180 MB. (Pack cf7315a7 is newer by commit; its labels were covered in the sweep below.)
- Credo, pack 2356417b: 3 FAIL, all right. I looked at both mirrored pairs side by side: cr_p25_07 / cr_p29_06 is one pallet of purple cable, cr_p29_03 / cr_p32_04 is one hand with a pen. The label at c5a.3 reaches 1075 px, the same fault the fourth Credo review called REAL.
- Anthropic (no built page yet): 15 FAIL. 3 are "not measured", right. 3 are own-words at c5b.9: our words are highlighted on a card drawn as a document (the builder makes `lines` a document graphic), right. 9 are source-line, all wrong (check-1):
  - c1e, c3e, p3 "letter to the SEC, 10 Jul 2026": rows c272 and others are "Anthropic, PBC, response letter to SEC staff (DRSLTR), 10 Jul 2026". SEC is replaced by "securities and exchange", and "letter", "to", "the" must all be found.
  - c2a, c2b, p1 "US Senate hearing record, S. Hrg. 118-108": rows c13 to c15 hold "US Senate Judiciary subcommittee ... S. Hrg. 118-108, official transcript"; "hearing" and "record" are not in it.
  - c2c "FLI Podcast, 4 Mar 2022": rows c08, c09 "Future of Life Institute Podcast ... 4 Mar 2022".
  - c4b "NYT DealBook recording, 3 Dec 2025": rows c326, c327 "New York Times DealBook Summit, 3 Dec 2025".
  - c6e "OPB/NPR and Bloomberg Government, 16 Dec 2026": rows c163 and c221, both 16 Dec 2026.
- SpaceX, Nvidia and Buffett: "not judged", exit 0. The date and scene-film limits hold.
- Label, number and edge checks over every kept pack of the three films (`pictures_*_work`): 18 different FAILs. All are right or arguable; the one arguable is Oracle i2.3 in an older pack ($41.4bn and $59.3bn on screen, "$143" for every $100 in the voice).

Pinned opening (check-2): in a clone of the Marvell branch with the pin in force, the second sharp hook picture was replaced by the first one flipped. Result: `FAIL mirrored-copy mv_p00_01: mv_p00_01 and mv_p00_02 are the same picture, one of them flipped (262 matching points)` from the self-check, and the same FAIL from near_copy.run.

Exceptions (check-3): an entry {own-words, a1.0} written for an old line also passed "Totally new invented words"; {mirrored-copy, p1} passed p1 and p9; entries with '-' took a film with no built page from 3 FAIL to 0 FAIL, and the precheck row from FAIL to NOTE.

Misses, at the commits that saved the reviews, with the pack of that time:

- Marvell review 1 (41e408cc, pack 9a8686b8): found as FAIL the two highlighted lines of c7d.0 (finding 4); as WARN the split list row cz1b.1 (finding 8). The mirrored pairs (finding 7) could not be run again: Hugging Face now holds the new picture under the old name. This agrees with the builder's 2 + 1 of 9, one of the two not re-run.
- Credo reviews 1 to 4 (5a15d78c, 3465e510, 09a76857): FAIL for Broadcom's call called Credo's (c5d, c5e), the wrong Barclays year and the release that never was (c2j, po6), $54.3M / $32.1M against "184 million" (c3f.4), "Name: none" (c4e.3), word cards in a row (c6d.4, po5.2), the flash labels (c4l.2, c1g.0, c2f.0) and the label at the edge (c5a.3): 7. WARN for the man beside Brennan (c1h.1), the worker beside Brennan (c4a.2), "He already owns" (po5.2) and "May 2025" (c4k.2): 4. Agrees with 7 + 4 of 26. Each claimed kind fired on real material.
- Five more source-line FAILs there ("Credo Form 8-K, 30 Nov 2022" and the like, where the rows are press releases) were fair: the film changed them to "Credo release".

Missing inputs: no page, no claims.yaml and no opencv each give a FAIL said aloud; broken yaml gives a FAIL in precheck (check-9); precheck never crashed. The cloud pictures job installs requirements-tests.txt from the commit, so it gets opencv; the prebuilt image is keyed on that file and falls back to a normal install.

Weight: 33 to 57 s and under 200 MB a film, no browser, no model. No lock is needed.

Guards broken, one at a time, then put back: the 1 s limit, the two-in-a-row limit, the 15-character reason and the flip itself each turn a test red. The pinned-opening WARN and "no textfit.json" do not (check-8). Tests as shipped: 20 passed (this file, near-copy, machinery deps).

Not checked: the full repo suite (stopped at my time limit), a live GitHub or Hugging Face run, and the Marvell mirrored pairs as they were.

Verdict: FAIL

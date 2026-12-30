Area: pictures
REAL findings: 0
Reviewed: c41689cb2b8f44dcccecb88579a4f7b9efe68023 (change = origin/main..c41689cb)

| id | label | finding | proof |
|---|---|---|---|
| A1 | safe-but-noted | v7 still cannot go green: five same-setting (his 27 Dec rule) findings block it, as they did on main. One of them, "72 number steps with no number_style", is at least partly a tagging gap: the plan reader gives plain text tags no style. Albert was told v7 fails "mostly because they misread this film style", so tell him these five remain. Fix the picture plan, or ask him about them by name. | Real v7 data: 3 office passages, 12 alike cuts, 72 with no style, 9 neighbouring repeats, 3 of 6 styles. |
| A2 | safe-but-noted | One of the nine earlier mutations still stays green: `ADVISES` in `run_check.py` accepting any check's name. Three on the new code also stay green: the "and N more" same-setting (his 27 Dec rule) line in the contract, and the "nothing to read" case of SHOTS in the pack and in precheck. The code as written is right in each case. | 19 mutations: 15 red, 4 green. |
| A3 | safe-but-noted | If `frame_fill.py` crashes or finds no stills on a scene film, the pack prints FRAME NOTE and its own FRAME verdict is true, but no `frame_fill.txt` is written. The contract then says there is no pack and PACE fails. This errs on the safe side, but the message points away from the cause. | Read, plus the builder's test of the no-stills case. |

**Boardroom case repeated:** the contract and precheck now FAIL first on "a setting belongs to one passage and never returns"; the 13 rotation, chapter and label findings follow as one NOTE.

**New faults looked for:** classing (5 blocking, 13 advising on real v7, every blocking one a `v5:` finding), the pack's verdict, old against new contract on v7 (20 FAIL became 17; only FRAME, MOTION and SHOTS lines differ), non-scene films (identical output), the pages, `state.py fill`: none found.

**Tests run:** scene_advisory, scene_limits, motion, v5_pictures, r19_shot_kind, pack_copy, pictures_pack, render_gate, state_generated and the three cloud tests all pass.

**Not checked:** a full pack or browser build, a cloud job, precheck end to end on v7, the whole suite.

(Shortened by the main chat from the reviewer's report of 29 Dec 2026, 20:01 ET.)

Verdict: PASS

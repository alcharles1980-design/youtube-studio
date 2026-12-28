Area: SpaceX v5 build branch, the parts no earlier report covers (voice direction, monotony and sound checks, one video's own budget, precheck / plan / export tools, today's test repairs, the merge with main)
REAL findings: 0
Reviewed: a41d8e574663af48ffaaf0eb2bd380d2eeb9c3ad (against origin/main acf4824aadcd1e02aa3f96a1e542646e6495ecfc)

| id | label | finding | proof |
|---|---|---|---|
| N1 | safe-but-noted | Fix before the next directed voice job. A job with fewer than 8 takes a passage never saves its takes part-way: the save runs only after take 8, 16 and so on, and the default is 6. The older 25-row save is skipped for these rows. A job that hits its timeout loses every take, although the file says it gives them back. Not REAL here: a 1500 s job risks at most $0.17, and the launcher refuses a job without 20% spare time. Fix: save after each passage. | the real loop of job_full.py run with stubs, 10 passages: 6 takes = 0 partial saves, 8 takes = 10. `pipeline/voice/job_full.py`, `if t%8==7` |
| N2 | safe-but-noted | The v5 narration is only on this machine. media.json does not list it, and Hugging Face still serves an older body (969.2 s; the v5 timings end at 898.1 s). A fresh copy of the repo would fetch the old one. The checks stop it, but the v5 audio is lost if this machine is. Upload it before handing over. | `contract_check.py --stage render` in a clean clone: MONOTONY FAIL "not from the same take"; local body.wav is 898.15 s |
| N3 | safe-but-noted | monotony_gate accepts a yes row in memory/APPROVALS.md without approve.py's own check of the row, which the money guard does use. A row typed by hand would pass this one gate until the repo check (approve.py check, run before a ship) refuses it. No such row exists. | accepted_by_albert() on a scratch ledger with a typed row returned its words; approve.row_problem() refuses the same row |
| N4 | safe-but-noted | directed.py is written for this one film: the job prefix is always `spxv5` and the hook is always paragraphs 0 to 3. A second video would write over these takes and cut its hook in the wrong place. Make both depend on the video before reuse. | read: prefix(), assemble(), assemble_raw() |
| N5 | safe-but-noted | The last fact review is older than the last two screen changes, so the render gate says SCREEN-CHANGED. The gate works; a fresh fact review of the screens is due. | review saved 05:25 ET; visuals/v5 changed 06:46 and 06:59 ET; contract_check render |
| N6 | cosmetic | The cost row of a directed job says "x 1 take" when each passage has 6 or 8. The dollar estimate counts them correctly. | sessions/costs.csv, the spxv5a1 to spxv5a9 rows |
| N7 | cosmetic | No test runs directed.py's prepare, pick or join, or the directed loop of job_full.py (N1 would have shown). | tests/ |

What was checked and held
- Money (ran): SpaceX gets $16; every other video folder and near-miss names get $7.50. SpaceX stands at $11.91 and the month at $29.90. Refused without a recorded approval: a $3.01 run, SpaceX at $15.50 plus $1, the month at $39.50 plus $1. The $16 rests on his words of 28 Dec 03:33 ET in memory/DECISIONS.md.
- Older videos (ran in two clean clones): contract_check at script, voice, render and upload gives the same exit codes and lines for Buffett and NVIDIA as origin/main. The only difference is one added PASS line at render and upload (MONOTONY: voiced before the rule). Ten other checks and precheck give the same results.
- Approvals (ran): all six rows dated 27 and 28 Dec pass approve.row_problem; his yes to two more picture reviews is recorded as rounds, not as acceptance.
- Test repairs (read, ran): no limit was lowered and no assertion dropped. The font test follows the new page to its template and fails one without the css; the R19 tests still hold v4 and v5 apart; the lock test covers directed.py.
- Merge (ran): 20 files changed on both sides. No line of main's is lost except regenerated counters (board, lessons index, three agent pages).
- Records (ran): test_append_only.py against the real origin/main: every protected line kept.
- Secrets (ran): token patterns, e-mail addresses and the shared secret list: none. Local folder paths appear in some records, as they already do on main.
- SpaceX v5 folder (ran): script and voice stages 0 FAIL; export copies the new scene files; no crash apart from docpage_quotes, which stops when the pictures are not on disk and passes when they are.
- Single test files (ran, all exit 0): video_budget, sound_check, monotony_gate, no_external_fonts, plan_gate, r19_count, heavy_wiring, v5_pictures, v5_builder, v5_scene_tools, scene_check, gpu_style, spend_one_source, r18_spend_check, pipeline_launch, pipeline_voice, pipeline_voice_tools, pipeline_plan_holds, speedup_precheck, r19_shot_kind, r18_ai_disclosure, lessons_inbox, one_record, card_ownership, docs_quotes, rules_view, evidence_lint, machinery_deps, machinery_secrets, check_tracked_only, pm.

What I did not reach
- The full suite and check_repo.py (the cloud run was in progress; its result was not read).
- directed.py assemble on the real takes, and any real voice job: read only.
- A render, a pictures pack, and the facts and pictures of the film itself.
- The picture limits VARIETY, LAYOUT, UNIQUE, SHOTS and PACE: left for Albert, not counted.

Verdict: PASS

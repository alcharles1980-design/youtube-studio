Area: ship-checks

# Fresh-context review 9 (merge check) of ops/quality-system

Scope: `git diff 5e6c8b2a HEAD` (b50f4d15 review 8 save, 399e98b5 merge of origin/main = PR 134 picture checks, 29cb6523 retro/cards/state).
Files changed on both sides (branch since merge-base ada4a189, and since 5e6c8b2a): channel/CURRENT_RULES.md, evals/INBOX.md, learning/agents/coach.md,
learning/processed.txt, learning/retros/ops-quality-system.jsonl, memory/CORRECTIONS.md, memory/DECISIONS.md, memory/MEMORY.md, ops/fix_rounds.csv,
pipeline/qa/contract_check.py, pipeline/qa/pictures_pack.py.

| id | label | finding | evidence | fix |
|---|---|---|---|---|
| R9-1 | REAL | Main's `pipeline/qa/legibility.py` launches Chromium (`measure()`: `p.chromium.launch()`) with no heavy lock. This branch's Q12 rule and its own test require every browser/paid-job launcher to take it (its sibling `text_fit.measure` does). `tests/test_heavy_lock.py` FAILS on HEAD; it is not in `tests/slow_tests.txt`, so check_repo (pre-push `--fast` and ship) fails too. The merge brought in code that breaks a branch guard in a file with no conflict, which is the case lesson i452 warns about. | `python3 tests/test_heavy_lock.py` under tempcap: rc=1, `test_every_heavy_entry_point_takes_the_lock: pipeline/qa/legibility.py starts heavy work without the heavy lock` | In `legibility.measure` add `sys.path.insert(0, .../render/engine); import heavylock; heavylock.acquire('legibility')` as in text_fit.py:57. It is re-entrant under pictures_pack (`ours()`), so the pack path is unchanged. Re-run test_heavy_lock and test_legibility. |
| R9-2 | safe-but-noted | The standalone `ocr_check.py` run (tesseract, 2 threads; about 12 min on a first run per docs/PICTURE_CHECKS.md) and `note_match.py` run (CLIP ONNX) take no heavy lock. The test's launcher regex (`api.run_job(` / `chromium.launch(`) does not see them. Inside `pictures_pack.main` they run under the pack's lock (line 267), and contract_check only reads caches (light, I7). | code read: pictures_pack.py:267, 307; ocr_check.py:183; note_match.py:29 | Optional: lock `ocr_check.run` / `note_match.run` when they are called standalone, or name them light with a reason. |
| R9-3 | cosmetic | evals/INBOX.md: main's rows i442-i444 were appended after the branch's i452, so the ids are out of numeric order. Both sides' rows are kept and the ids are unique. | `python3 scripts/ids.py check` -> `ids: ok`; INBOX lines 380-383 | none needed |
| R9-4 | safe-but-noted | learning/agents/coach.md: i452 and i038 now sit behind "... and 2 more" because i442-i444 took the visible slots. The card is generated and current. | `python3 scripts/evals.py cards --check` -> 16 cards current; `lessons --check` current | none |
| R9-5 | safe-but-noted | memory/MEMORY.md: 8 lines dated 2026-12-17/18 were removed on main's side and moved to memory/ARCHIVE.md (+8). The file is 141 lines, under 150. | 3 sampled lines grep-found in ARCHIVE.md | none |
| R9-6 | cosmetic | Retro 9da0760334ab (added in 29cb6523) records "went_well: targeted tests of both sides run one by one found what the clean merge broke", yet test_heavy_lock was failing at that commit. | R9-1 | Re-run each guard's own test after a merge (i452); the next retro should note that this one was missed. |

## Checks run (one at a time; repo tree unchanged after each, tree_guard `changed=''`)
- `python3 tests/test_append_only.py`: pass ("the rule works; this copy keeps every protected line")
- `python3 scripts/fix_rounds.py check --base origin/main`: `fix rounds: ok`
- `python3 scripts/ids.py check`: `ids: ok`
- `python3 -m pytest -q tests/test_fix_rounds.py`: 11 passed
- main's picture tests under tempcap (1500 MB cap) + tree guard: test_picture_checks.py rc=0, test_picture_note.py rc=0, test_ocr_check.py rc=0, test_legibility.py rc=0 (peak temp 0 MB, nothing left changed)
- `python3 tests/test_heavy_lock.py` under tempcap: **rc=1** (R9-1)
- extra: test_heavy_wiring.py rc=0 (it covers ffmpeg callers only), test_tree_guard.py rc=0, `evals.py cards --check` / `lessons --check` current, `rules.py check` current
- contract_check.py merge: `check_picture_content` was added beside the branch's render/upload checks. It runs nothing and only reads caches, so it needs no lock. The pictures_pack merge calls the new step inside the locked `main`, before the copy is removed. Both are correct.

Verdict: FAIL
Reviewed commit: 29cb65237b02a74e07c734c49f265451031f34cd
REAL findings: 1

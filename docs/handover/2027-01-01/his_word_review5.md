Reviewed: 2e0ae9b6eaedafb26cc406fb769e77489b102e54
Verdict: FIX FIRST
REAL findings: 3
Area: review-gates

Read only; the copy is unchanged. Everything was run in scratch clones, now deleted. Main moving on is not counted.

In short: all three REAL of the fourth review are closed. Three doors in the new rule itself remain. Two let a check pass on something he never saw; one refuses a genuine yes. None affects a yes recorded today, as far as I could find.

| Name | Label | Where | What is wrong (reproduced) | Exact fix |
|---|---|---|---|---|
| finding-1 | REAL | pipeline/qa/his_word.py:23 (`changed_at`), used by every reader through `yes_for` :46 | A change merged in after his yes does not expire it when it was committed on another branch before his yes: git gives the old commit time. Reproduced: plan as he saw it, another branch commits a new SCENES.yaml on 22 Dec, his yes 25 Dec, merge 27 Dec. PICTURES-REVIEW passes ("after the last picture change"), his picture-order yes stands, and `opening_yes` is True (that box leads to the paid body voice). Two reviews called this safe-but-noted and asked for a problem row; there is none. I count it as REAL: it is a door in the one rule, the module's own rule 4 ("expires at any later change") is false here, and on main the pictures check has no such pass at all. The pattern is normal in this repo: origin/video/anthropic-pics took five script.md changes by merge on 30 Dec, 2 to 51 minutes after they were committed. I found no recorded yes that is wrong because of it. | Keep the time rule and add a second one: find the commit that added his ledger row (git blame on the row, as approve.py `line_committed` does) and require `git diff --quiet <that commit> HEAD -- <paths>`. No such commit yet: use HEAD, with a clean tree. The script exception stays. Test: the merge above, for the pictures box and the opening. |
| finding-2 | REAL | pipeline/qa/contract_check.py:556 (`pictures_accepted`); scripts/approve.py:521 (`opening_inputs`) | A film that uses the shared scene builder (it has visuals/scene.yaml) is also drawn from the files in pipeline/render/scene/. `versions.shared_screen_files` lists them and `screen_sha` counts them, so a change there makes the review stale. His yes ignores them. Reproduced: yes on 25 Dec, page2.html changed on 27 Dec: the screen sha changes, yet PICTURES-REVIEW passes and the opening yes stands. On main that pictures check fails. No film in any work copy has visuals/scene.yaml yet; films started with the shared builder's new_video will. | Add `versions.shared_screen_files(v)` (absolute paths, same repo) to the paths in `pictures_accepted` and in `opening_inputs`. Do not add it to PLAN: the picture order is not moved by builder code. Test: the change above expires both. |
| finding-3 | REAL | scripts/approve.py:213 (`record`, `box = ...[:90]`, then [:60]) against scripts/engine.py:177 (`row_names_box`) | A genuine yes, recorded the documented way, can count for nothing. `record` cuts the label with "(asked 30 Dec 2026)" still on it. When the box text is about 84 to 88 characters (54 to 58 on a rounds box) the cut falls inside that note and the row ends in "(as". `box_head` does not strip a cut note, so the row no longer names its box. Reproduced with ask then record on an 86-character box: "recorded, box ticked", then `approve.py check` FAILS ("not in memory/APPROVALS.md"), which refuses the commit, and the engine says his word is recorded for another box. Main has no box match, so this branch introduces it. It fails closed. No live box of his has that length today (all work copies scanned; one is 89). | In `record`, strip the note before the cut: take the label from `text` (already without "(asked ...)"), not from `b.group(4)`. Test: ask then record on boxes of 80 to 92 characters, and on a rounds box of 50 to 62: the word counts each time. |
| finding-4 | cosmetic | scripts/engine.py:232 (`held_elsewhere`), called from scripts/approve.py:338 | A page word with an impossible date ("31 Nov 2026") now ends `approve.py check` with a ValueError traceback instead of the plain FAIL line main prints. It still exits non-zero. | Return False on ValueError. |
| finding-5 | cosmetic | scripts/engine.py:190 | The comment says "from BOX_FROM every word does". No such name exists, and a yes now needs its own box whatever its date. | Reword it to match the comment above `NO_BOX_FROM`. |
| finding-6 | cosmetic | scripts/approve.py:351; ops/asks.yaml (nvidia-opening-box-word) | Still open from the fourth review: "all in memory/APPROVALS.md" is printed although three words are HELD, and his 16 Dec words are quoted without "ill review" and without a mark that they are cut. | Say "all but N held"; quote the words whole. |
| finding-7 | cosmetic | learning/PROBLEMS.md | Seven new rows are there, not the eight reported. The one missing is finding-1 above. | Fixing finding-1 settles it; otherwise add the row. |
| finding-8 | safe-but-noted | scripts/approve.py:518 (`OPENING_ALSO`) | A short hand-kept list remains beside the render's own list, for files the render's record does not name (hook gaps, joined lines, spec.py, visuals/v5). A new input added to the render's own list needs no edit here. NVIDIA's opening also draws visuals/refs/huang_63.jpg and visuals/logos/nvidia_wordmark.svg, which neither list names; that film's yes is held anyway. | Later: add visuals/refs and visuals/logos. |
| finding-9 | safe-but-noted | scripts/approve.py:650 (`proceed_angle`) | It does not check that the research boxes above the topic box are done, as `record-topic` does. The engine still offers the first open box, so no work is skipped, but the page can show the topic decided before the research. | Use the same "any box above still open" refusal. |

## 1. Sameness
True. Against origin/ops/his-word-counts (e668c849, the commit named in the kept list) three files differ: ops/kept_branches.txt (one line) and the branch's two session files.

## 2. The fourth review's three REAL
- Opening yes: closed for the cases it named. `opening_inputs` takes `voice_check.input_names(folder, 'opening')`, the same function that render_video.py's record of the opening uses, plus the picture plan and the short list in finding-8. A new name in the render's opening list expires the yes by itself (the test adds one and passes). Findings 1 and 2 are other ways through.
- Answering the three questions: closed. A yes in new words and a no both pass `approve.py check` for all three, with no typed-by-hand STOP.
- The pinned test: closed. It asserts the rule and passes on answered copies of the pages.

## 3. Pre-existing items: 7 rows, all open and accurate
| Fault on main | Row |
|---|---|
| Old no counted on another box (engine.py:192, read by `decision_words` :276) | yes, right |
| Video budget entry with no ledger row (engine.py:503 and :543) | yes, right |
| Thaw older than the freeze (fix_rounds.py:209) | yes, right |
| `facts keep` takes a typed yes (facts.py, `cmd_keep`) | yes, right |
| Spend guard, spend check, body-voice tick (spend_guard.py:159, spend_check.py:39 and 79-83, launch_job.py:143) | yes, three rows, right |
The merged-in plan has no row: finding-1.

## 4. The hunt
- Box and video: each reader passes the real folder and the exact box. The same 55 letters start several contract-check boxes in one page, but none of those is his.
- proceed-angle: right in every case run. The sent time is the later of the recorded ask and its commit; 59 minutes refused, 60 accepted; uncommitted, two asks, a wrong day, held, no topic message, answered or refused before: all refused. After a no it cannot be used again on that box. It ticks the topic box only, the row says it is not his answer, the ask stays open, and the tracker does not count it as answered.
- The three questions: all open, none sent, none marked answered, nothing said for him.
- His standing acceptance of 31 Dec 2026 01:06 ET is not in the change and nothing implies it.
- Merging main now conflicts in three record files only (problem list, fix-round log, kept list): keep both sides. The row numbers do not collide.

## 5. Tests, one at a time
All pass: the eight touched test files, test_scene_events, test_affected, test_docs_quotes, test_test_budget. `state.py check`: current. Fail-first: ok, 6 fix commits. The branch does change scripts that ship.sh, session.sh end and handoff_check.py run (engine.py, approve.py, pm.py), so I repeated the clean-tree test: all good. The repo check without its test files is good. The full suite was not run.

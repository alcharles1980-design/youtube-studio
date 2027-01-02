# Review 1: an approved, unchanged opening film passes the picture checks

Area: pictures
Branch: ops/approved-opening
Commit reviewed: 834edcbb045366c5743a7b11fb9cc6cec748e665 (against main 7e9684a9)
Reviewer: fresh reviewer (reviewer-approved-opening), 2 Jan 2027. All runs were in clones under /tmp/rao; the worktree was not changed except for this file.

## Findings

| id | label | where | what |
|---|---|---|---|
| F1 | REAL | pipeline/qa/opening_ok.py `LAYOUT`, `version()`, `film_of()`; docs/PICTURE_CHECKS.md | The hash misses the files that draw the hook in Oracle and Credo, so the opening can change while the exception stands. This has already happened on Oracle: the hook in the newest pack is not the one in the film he watched. |
| F2 | REAL | opening_ok.py `film_of()`, the `99` fallback and the first-clock regex | When the source of his yes has no "HH:MM ET", his yes is tied to a film made later the same day, which he never saw. |
| F3 | REAL | opening_ok.py `record_version()`, return value of `approve.ledger_add` ignored | Yes, then "not yet", then the same yes again on one day: the tool says the film is recorded, but no row is written and the checks stay strict. |
| F4 | REAL (small) | opening_ok.py `gate()` and `record_version()`, `except Exception` | `HookCountError` is a `SystemExit`, so it is not caught. Four checks stop with no findings where main printed them, and `approve.py record` dies after writing his word. |
| N1 | safe-but-noted | opening_ok.py `gate()` | A film row typed by hand beside a real yes gives the exception for a changed hook, with any film number; `approve.py check` passes it. It needs the hash worked out on purpose. `gate()` could check that the film sha256 is in an audits record. |
| N2 | safe-but-noted | opening_ok.py `film_of()` | It takes the newest PASS record before his answer, not the film his source names ("film v2"). Right for the three real films. Wrong if a newer film passed after the one he was sent but before he answered. |
| N3 | safe-but-noted | tests/test_opening_ok.py | Three guards can be broken with all 21 tests still passing: another video's yes, `all` to `any` in `Gate.hook`, and the "before his answer" limit. The first two work in the code today; the third needs a test with F2. |
| N4 | safe-but-noted | pipeline/qa/pictures_pack.py | The NOTE lines are printed to the log only. map.md, which the pictures reviewer reads, shows a plain PASS. |
| C1 | cosmetic | opening_ok.py docstring; docs/PICTURE_CHECKS.md | Both say the hook's layout files are covered and that only builder code and scene.yaml are not. F1 shows that is untrue for two of the three films. |

## Evidence

### F1: the opening can change with the exception still held
`LAYOUT` names hook_page.py, v5/hook_graphics.yaml and v5/hook_page2.html. Only Marvell has the last two. Oracle and Credo draw the hook from v5/graphics.yaml (push-ins, placement, minimum and maximum times), v5/page2.html, v5/build_scenes.py and, for `design:` or claim graphics, claims.yaml. None of these is hashed, and `film_of()` does not compare them, though the pre_albert record holds the sha256 of each.

1. **Already true on Oracle.** I compared WORK/oracle/hook.html (built 13:59:19, just before film 8e0c29c2, whose bytes match the pre_albert record) with hook.html in pack 2ca0039b. Body commits changed the shared build_scenes.py. In the pack:
   - h02.3 stays 3.64 s, was 2.66 s;
   - h03.0 starts at 26.48 s, was 25.49 s;
   - h03.1 starts at 28.48 s, was 27.77 s;
   - h04.0 starts at 30.48 s, was 29.77 s.

   With the film's own hook page in the same pack, h04.0 is not a finding at all (about 2.5 s to the join). With today's page it is "replaced after 1.82 s", and the change prints it as a NOTE "opening approved by Albert". That fault is not in the film he approved. Rebuilding the hook from today's files gives the pack's page exactly. Credo's and Marvell's hooks are still identical to their films.
2. **Push-in.** Oracle copy, after `opening-version`: graphics.yaml h01.0 `z: 1.9` to `3.5` and h00.0 `1.5` to `2.6`, hook rebuilt with hook_page.py. Result: `NOTE opening approved by Albert ... h01.0 pushes in 3.5 times`, 0 MOTION FAIL.
3. **Words on screen.** Credo copy: claims.yaml c45 value 275496390 to 475496390, hook rebuilt. The card changes from "About $275m" to "About $475m"; the exception stands. (The number checks are separate and were not softened.)

The docs do state the hole for builder code and scene.yaml, in docs/PICTURE_CHECKS.md and the docstring. They do not name graphics.yaml, page2.html or claims.yaml, and they do not say the hook's timing moves.

Suggested fix: compare what the viewer gets, not the sources. Hash the built hook page (its BEATS and drawing code) at the film, and have `gate()` compare it with the hook page being judged. Body work that leaves the hook alone then keeps the exception. Until then, hash graphics.yaml's hook keys, page2.html, build_scenes.py and the hook's claims rows. Oracle needs its hook timing put back to the film's, or a new opening film and a new yes.

### F2: a film he never saw
Scratch repo from the test file. Film A passes at 09:00; his yes is recorded with source "main chat, about the opening film" (the wording the tests themselves use). The hook picture and headline are then changed: strict, correct. Film B passes at 18:00 and `approve.py opening-version` is run:
`film bbbbbbbbbbbb and opening 61c21b503bfdcb46 recorded beside his yes`, 4 NOTEs, 0 hook FAILs.
- Same result with "3:35 PM ET" (the regex does not read it) and with "about the film sent 23:10 ET last night, he answered 10:35 ET" (the first clock is taken).
- With "10:35 ET" it is refused, correctly. The three real rows have "15:35 ET" first, so they are safe.

Suggested fix: with no readable time, take only a record from before that day, or refuse and ask for the time. At `record`, the film on file at that moment can be used.

### F3: "recorded" when it is not
`record` yes, `record --not-yet`, `record` the same yes, all on one day. The last prints "film abababababab and opening 06ad2a8053352de1 recorded beside his yes", but the ledger ends with his yes and no film row after it, and all three hook FAILs are back. Running `opening-version` again prints the same false line. Cause: `ledger_add(..., again=True)` finds the older identical film row and returns False. It fails closed, but the exception cannot be had that day and the tool says it was given.

### F4: a stop instead of a finding
On an approved video, spec.py HOOK_PARAGRAPHS 3 against 2 Hook rows. Main: unique_images, variety_check, shot_kind and contract_check all print their findings. This commit: all four exit 1 with only the HOOK COUNT line, and contract_check --json prints no JSON. `approve.py record` in the same state writes his word, then exits 1 before "recorded on". Fix: catch `(Exception, SystemExit)` in both places.

### What held
- **Body and join.** No body picture was excused in any run. Findings across the join stay FAIL (setting or cut with a body paragraph, last hook picture held into the body, picture reuse with a body use). Ids are matched on the exact scene name.
- **Other checks.** Flashing under 1 s, 3D transforms and depth layers stay FAIL inside an approved opening. The contract_check diffs on the real films show no other line softened.
- **His yes.** Topic-message yes, no, not yet, a line on the page alone, a ledger row alone and another video's row: all strict.
- **Changed parts.** Hook scenes, picture bytes, timings and hook_page.py changed: strict.
- **Missing or broken files.** Ledger, status.md, a hook picture, hook_durs.json, hook_words.json, hook_page.py: strict (F4 is the exception).
- **Gates agree.** contract_check and unique_images, variety_check and shot_kind run alone give the same answer. pictures_pack and pre_albert read the same functions; the check copy zz-<folder>-pics gets the same gate. precheck and plan_gate go through the same code; no missed caller found. I did not run a full cloud pack.
- **Tests.** 21 pass. Seven of ten broken guards were caught (hash compare, later no, topic yes, stay past the end, typed row, body paragraphs, body push-ins); the three not caught are N3.

### The real films (contract_check --stage render, copies, before and after)
| film | FAIL before | FAIL after | turned into NOTE |
|---|---|---|---|
| Marvell, pack 613d44bd | 22 | 13 | MOTION h01.0, h02.1; UNIQUE h00.0, h03.2, h04.0, h04b.1, h04b.2, h05.0, h05c.0, h05c.1 |
| Credo, pack 597df441 | 29 | 22 | MOTION h00.2, h02.2, h03.2; UNIQUE h00.1, h03.0, h03.1; SHOTS cut P1 to P2 |
| Oracle, pack 2ca0039b | 30 | 16 | MOTION h00.0, h00.1, h00.2, h01.0, h04.0; UNIQUE h00.1, h02.0, h02.1, h02.2, h03.0, h03.1, h04.0; SHOTS number style (2 lines) |

contract_check groups long UNIQUE lists on one "and N more" line, so its FAIL count falls by less than the number of NOTEs. The packs' commit mark was rewritten in the copies so the edited checkout would read them.

**Oracle h04.0:** not a fault in the join code. In pack 1e949b9e the first body picture starts 0.18 s after the join, so h04.0 stays 2.00 s, past the end of the hook, and is a FAIL, as designed. In pack 2ca0039b the join is closed (0.0 s) and h04.0 is a NOTE. The builder was most likely reading the older pack. But see F1: the 1.82 s is itself new since the film he approved.

Verdict: FAIL

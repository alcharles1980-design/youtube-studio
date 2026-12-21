# fix3_INT: integration builder notes (15 Dec 2026), work copy /tmp/wt/INT (branch integrate/setup-review, base 9b37594). Nothing committed.

"Before" = `git clone /tmp/wt/INT /tmp/setup_review/int_before` at 9b37594 with the NEW test copied in; deleted at the end.

## Joins
1. Ship test + lib.sh
   - tests/test_machinery_ship.py (end): the old "TRACKED ledger" case replaced by a stub check of the test's own (`echo more >> sessions/ledger/feat-x.csv`) that writes a tracked file; asserts ship.sh stops and names the file AND the command; asserts no "No such file" in the output. real_session_repo() now copies .githooks/secret_patterns.sh and .py beside the list.
   - .claude/hooks/lib.sh lines 8-18: when .githooks/secret_patterns.sh is missing it prints ONE plain line and defines fail-closed stand-ins (scan returns 2, mask hides every long run).
   - tests/test_machinery_secrets.py ("lib.sh with the shared reader MISSING", 2 checks).
   - Failed before: the old ship case FAILED at 9b37594 (raw "lib.sh: line 8 ... No such file"); the 2 new lib.sh checks FAIL on the old lib.sh.
2. Voice launcher reads the ledger through approve.py only
   - pipeline/voice/launch_job.py approval_problem(): it already read rows through `approve.ledger_rows()` (no private parser was left); now only rows marked `yes` count, a `no` row gives "is marked no: Albert said no", zero rows and two-or-more rows refuse in plain words.
   - tests/test_pipeline_launch.py: the ledger is built with `approve.ledger_add()` in a scratch file (never a typed table); new case for a `no` row; the two-row case uses two different words (the writer refuses an identical row).
   - Failed before: the `no`-row case ("a row marked no was accepted") on the old launcher.
3. pre_albert and the evidence rule
   - It already holds: pre_albert runs contract_check, whose REVIEWED-VERSION / SCORECARD / VALUE_REVIEW lines call versions.tool_saved (file sha256 must equal a gate_log report_sha256). One change: scripts/pre_albert.py ~line 185 now lists EVERY contract FAIL (up to 8), not "N FAIL, first: ..." (the tool-saved line was hidden behind a count).
   - tests/test_pre_albert_evidence.py (new): scratch copy of the repo, three stamped reviews; saved with rows -> no "not saved through the tool"; fact review typed by hand, cold review typed by hand, viewer test typed by hand, all three edited after saving, and one saved review changed by one line: each FAILs pre_albert and names the file.
   - Mutation: with tool_saved forced to return True, the test fails. (Before = the old pre_albert would have printed the line only if it was the first FAIL; test fails there on the "first:" format.)
4. Secret list
   - .githooks/secret-patterns.txt: added `Authorization: Bearer <20+>` and a lower/mixed-case `key|token|secret=<24+>` pattern. Already covered: `?token=<24+>` in a URL and an unquoted UPPER_KEY=<24+>. .gitleaks.toml regenerated with gen_gitleaks.py (21 rules).
   - tests/test_machinery_secrets.py: 6 new shapes and 5 new false-alarm cases (the phrase "Bearer token", a header with a variable, token= with a long path, token= with a variable, a sha256). tests/test_state_bundle.py: bearer, token-in-URL, env-key shapes through BOTH `handoff.sh youtube-studio` and `state.py bundle --out`: refused, the file (AGENTS.md) named, nothing written, the key never printed.
   - Failed before: 4 shape checks + the Python-reader agreement check in test_machinery_secrets; "key shape bearer was not refused" in test_state_bundle.
   - Swept every tracked file for false alarms: only tests/test_hooks.sh matched, and it matched at 9b37594 too (it is the file that is allowed to name key shapes).
5. C9 (nothing run by a check, session.sh end or ship.sh writes a tracked file)
   - Finding: none does. session.sh end calls learn.py only with --dry-run; learn.py without --dry-run (writes skill LEARNINGS.md, memory/MEMORY.md) is called only by the session-start and session-end HOOKS (.claude/hooks/session-start.sh:49, session-end.sh:11), which are not part of a check, `session.sh end` or ship.sh. Not changed.
   - tests/test_c9_clean_tree.py (new, about 2 min): scratch repo from the tracked files; runs session.sh end, state.py check, engine.py check, board --check, evals.py run / cards --check / lessons --check, learn.py --check-urgent --dry-run and --verify-corrections, approve.py check, skill_lint, adapter check, ship.sh up to its push, and check_repo.py --fast (env C9_NESTED stops the nested copy of this test); after EACH `git status --short` must be empty. It also fails if session.sh or ship.sh call a script it does not list, or call learn.py without --dry-run (shown by a mutation: removing --dry-run from session.sh makes it fail).
   - There was nothing to fail before, so the proof is the mutation, not a before-failure.
6. Rights guard: pipeline/cf_image.py guard(): only `klein4` (or its full id) passes; anything else exits with a message naming klein4 and --not-for-publication, before the key is read or any request is made. With `--not-for-publication` the file is `<name>_NOTPUB.png` and `<file>.model.txt` records the model. tests/test_pipeline_cf_image.py (stubbed urlopen and key). Failed before: gen() had no such argument.
7. Logos: compliance_review_prompt.md, art-director.md, compliance-officer.md (one dated line each), safety_check.py section 10: a file in visuals/logos/ listed in that video's SOURCES.md = NOTE; an unlisted logo file = WARN; a logo in the notes with no listed file = WARN (as before). Real NVIDIA folder now prints one NOTE. tests/test_pipeline_logos.py. Failed before: 7 assertions.
8. Stage order: dated correction line with the [stage-order: ...] marker after the gate list in .claude/skills/capital-unwrapped-brand/SKILL.md; tests/test_docs_order.py O4 now reads .claude/skills/**/SKILL.md and also a comma list of gates (SEQ3). Failed before: "SKILL.md:22 states an order in its own words".
9. state.py show: scripts/state.py ~line 463 prints EVERY ask that blocks now, asked ones first then not-yet-asked, no "+N more"; the other groups stay a count. Real repo: 43 lines, 7 now-asks shown. tests/test_state_show.py: fixture with 7 now-asks, limit 70 lines. Failed before: asked-first order.
10. Dates (switched to scripts/clock.py): scripts/scoreboard.py (3 default dates + --today), pipeline/facts/facts.py (retrieved: date, study-date comparison), pipeline/research/prevideo.py, ytr.py, structure_study.py (3), pipeline/qa/review_pack.py, tests/test_learn_flow.py (due-date check). Left, with the reason:
    - explicit UTC instants written under a field named utc / Z (retro.py "utc", scoreboard logged_utc, facts retrieved_utc, launch_job costs row, publish_guard ledger, manifest created_utc): unambiguous machine instants; learn.py already converts them to ET for display.
    - scripts/metrics.py:14, check_feeds.py:28/48/55: a query window and ages in hours, not a date shown or filed.
    - pipeline/hf_wan_job.py, kie_client.py, tests/check_repo.py, tests/test_state_generated.py, test_engine_drift.py: elapsed seconds or file-time noise.
    - pipeline/facts/facts.py:234 `date.today().year`: a year span for the BLS request.
    - scripts/worktree.sh:28: already US Eastern.
    - tests/test_clock_use.py (new) fails on any new `date.today()` / zone-less `datetime.now()`; it had 13 hits at 9b37594.
12. (the lead's later join) pipeline/qa/opening_check.py line 98: `max(h[1] for h in holds)`; no other place unpacks a hold as 3 values (grep: the only other reader is hold_problems, which already took h[:3]). tests/test_opening_check.py: a hook page with a 3-field AND a 4-field hold through check_holds and through the command line (--holds-only). Failed before: ValueError (shown at 9b37594).

## Real film, 12 (`python3 pipeline/qa/opening_check.py "/tmp/NVIDIA opening v4.mp4" --holds-only --video-dir content/2026-12-14-nvidia-jensen-huang`, exit 0)
```
NUMBER HOLDS: 2 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
  NOTE 215.9 billion: the counter, then the same number huge (cut at 6.0 s): a cut at 6.00 s (score 0.38) inside the hold 3.8-7.02 s, declared the same figure: the cut at 6.0 s goes from the 215.9 counter to the same 215.9 full screen; this stretch was the same in v3, which Albert said was good (14 Dec 2026)
```
3.8-7.02 s = NOTE with the reason; 7.02-10.3 s = no problem line (PASS).

`python3 scripts/pre_albert.py content/2026-12-14-nvidia-jensen-huang --opening "/tmp/NVIDIA opening v4.mp4" --offline`: PACE PASS (95.2 a minute, longest 2.9 s), LOUDNESS -16.0 PASS, NUMBER HOLDS PASS (+NOTE), scorecard and viewer test accepted. FAILs, and whether each is true:
- FRESH voice/hook_mix.wav is missing, and VOICE hook: no hook narration: TRUE in THIS copy (media files are not in git; the file lives on the machine that made the film / on Hugging Face). Not a fault of the film; this copy cannot run the gate.
- MADE-FROM: no "NVIDIA opening v4.mp4.inputs.json": TRUE. The film at /tmp has no record tying it to its inputs (render_video.py writes one beside the film); the film cannot be proven to be made from today's files until it is rendered again or the record is copied.
- CONTRACT GATE-4: 7 scored cold rounds counted, rule is at most 3, no word of Albert's allows the extra rounds: TRUE. Albert's yes on the rounds box is needed (ask script-gate4-rounds).
- STATE: state files are stale: TRUE in this working copy (uncommitted changes, no session file for this branch); run `python3 scripts/state.py write` after the lead commits.
- (the first pre_albert run wrote audits/2026-12-15_pre_albert_opening.md; I deleted that record so the tree holds no stray file.)
I did not edit hook_page.py (the art director's change is in the tree).

## 11. The finished pilot against the new standard (content/2026-12-12-buffett-real-engine; no check changed)
`--stage voice` 12 FAIL, `--stage upload` 13 FAIL (the same 12 plus PICTURES-REVIEW).
(a) True faults in the pilot (true whenever the tool was written):
- CLAIMS: the ledger covers only ['Hook']; no row for any figure in the body (claims.yaml header says so itself). The body's facts were checked by hand in Sources; nothing says a figure is wrong, but none can be re-opened from a ledger.
- SOURCES c01 to c06: six rows have neither a saved copy nor link plus exact quote: cannot be re-checked.
- VALUE: 0 rows rest on a pull we kept (research/data/ with a manifest), so the "our own data" standard is not met; VALUE: brief.md has no three numbered "After watching, the viewer can explain" questions. (These two are partly (b): VALUE.md is dated 13-14 Dec; I list them here because the film does lack the substance, not just the paper.)
(b) Evidence the pilot cannot have (the tool or rule did not exist when it was approved on 13 Dec 2026):
- REVIEWED-VERSION: fact review draft7 has no "Script sha:" line (stamps came 14 Dec).
- SCORECARD: round3 unstamped (same reason); also a review saved through `review.py save` with a report_sha256 (15 Dec) - none of the pilot's reviews has a gate_log hash of this kind unless B2b filled it ("hash taken 15 Dec 2026").
- VALUE_REVIEW: no viewer test in audits/ (the viewer test is 14 Dec).
- PICTURES-REVIEW (upload stage only): no pictures review (gate 14 Dec).
- SOURCES/CLAIMS saved-copy rule (14 Dec) explains the form of c01-c06's gap, not the gap.
Albert's open question "audit the pilot against the new standard" (ask `audit-pilot-v6`) can use this list as is.

## Other joins found and closed
- tests/test_hooks.sh (CI runs it in validate.yml; check_repo does not) failed at 9b37594 in 8 places, all joins: (1) retro.py now needs a flaw id and --correction-from for a correction; (2) the Stop hook now needs a current generated state and an objective on the session file; (3) the sandbox copied the LIVE gate_log, so a real repeated V13 (no check yet) became an urgent item inside the test; (4) a NEW correction cannot be marked resolved. Fixed in the test only: P26 id + "test fixture, not Albert" source, objective/state written in the sandbox, sandbox gate_log cut to its header, RESOLVED line by id and dated after the simulated task. Now ALL PASSED.

## Not closed
- Real urgent lesson in the live repo: "repeated correction x2: V13 (opening v1 sentences not joined up): no check or golden case names it yet" (learning/QUEUE.md is git-ignored, so it shows only after `python3 scripts/learn.py`). It needs a check or golden case and a learning/RESOLVED.md line; that is the learning builder's area.
- learn.py WITHOUT --dry-run still writes tracked files (hooks only). A hook-run write is not covered by C9 as worded; say so if you want it changed.
- This working copy's own state files are stale until the lead commits and runs `python3 scripts/state.py write`.
- tests/test_c9_clean_tree.py runs the repo check inside the scratch copy, so `check_repo.py` takes about 2 minutes longer; it is not in slow_tests.txt (CI and ship run it; the pre-push --fast run also does). Add it to tests/slow_tests.txt if that is too slow.

## Final runs (see the reply for the check_repo result)
Every tests/test_*.py one by one: all pass. bash tests/test_hooks.sh: ALL PASSED. evals.py run 232/232. skill_lint 0/0. adapter check 0 problems. engine.py check exit 3 (1 STOP, the pilot's approval without his words, listed through pilot-opening-words). approve.py check ok. evals cards/lessons --check current. learn.py --verify-corrections 5 lines 0 problems. py_compile and bash -n one at a time on every changed file: ok.

## Added at the end
- Join 10 side effect: tests/check_repo.py compares pipeline/research/{prevideo,ytr}.py with their copies in .claude/skills/yt-video-research/scripts/. The clock import now searches upward for scripts/clock.py and falls back to the same US Eastern zone outside the repo; both copies were updated and are identical (those two skill-folder files are changed too).
- FINAL: `python3 tests/check_repo.py` (full, 372 s) exit 0 ("repo check: all good", 47 test files, 232 golden cases). It counts only tracked files: the five new test files (tests/test_c9_clean_tree.py, test_clock_use.py, test_pipeline_cf_image.py, test_pipeline_logos.py, test_pre_albert_evidence.py) are untracked until the lead adds them.
- int_before and the scratch copies are deleted.

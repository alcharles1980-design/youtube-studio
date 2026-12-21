# fix4_G: final fixes G1-G21 (builder), work copy /tmp/wt/INT (nothing committed)

Today 15 Dec 2026. Every fix has a test; "before" = the test failed on the old code (copy in /tmp/setup_review/g_before or the old
behaviour restored in a scratch copy); "mutation" = one change that breaks the fix and fails the test (run in a scratch copy).

## G1 / G3 / G4: one rounds rule, Albert's decision, LAUNCHED rows
- scripts/engine.py block "The rounds rule and Albert's decision on it": gate_decision, round_check, decision_text, hand_words, rounds_snapshot ...; video_state loops sections 4, 4b, 6.
  pipeline/qa/versions.py, contract_check.py, scripts/review.py all call it. Words count only when memory/APPROVALS.md has them (approve.py record).
- scripts/approve.py: ask/record accept "Albert decides" boxes; record stores `[rounds when recorded: cold=N viewer=M]`; a NO on a ticked box reopens it; row_problem().
- scripts/review.py log_launch(): appends a LAUNCHED row to evals/gate_log.csv and commits that one file BEFORE the review runs (a refused commit kills the launch).
- Tests: tests/test_gate_decision.py, test_review_gate4.py, test_review_flow.py, test_engine_gate4.py, test_approve_flow.py.
- Mutations: drop the `>= latest round` date check -> test_gate_decision and test_review_gate4 fail (early yes / early no). Replace the log_launch call with `pass` -> test_gate_decision fails.
- Golden cases rv07, rv18, rv23, g4a, g4c, g4e (evals/golden/contract_check.yaml) used a hand-typed word to close a gate-4 box; that no longer counts, so they now expect FAIL with a dated "CHANGED" note in each `about`. The positive case lives in test_gate_decision / test_approve_flow.

## G2: STOP listing only through an ask with `stop:`
- engine.listed_ask; ops/asks.yaml `pilot-opening-words` has `stop: "approval-without-words"`; new STOP `typed-by-hand` is never listed.
- Tests: test_state_check_json.py. Mutation: drop the `a.get('stop') == ...` check -> fails.

## G5-G13 (pages, state, retro, secrets, wake-up)
- G6 scripts/retro.py H_EXACT + albert_place(); learn.py uses it. Mutation (heading changed) -> test_learn_flow fails.
- G7 scripts/state.py regenerates every branch's session file; tests/test_state_sessions.py (NEW check today: the real repo's generated heading must fall within line 27; the 8-line schedules list pushed it to line 34 and made test_hooks.sh fail, so the in-flight section is now one summary line. Reverting that line fails the new check).
- G8 tests/test_template_placeholders.py; G9-G13 tests/test_final_fixes_pages.py (PENDING = {'pair1-fallback'} until the lead adds the ask).
- Pages: dated additions only (see git diff of content/*/status.md, channel/GROWTH.md, LAUNCH.md, continuity/PROTOCOL.md, template README/script).

## G14-G16: money guard
- pipeline/spend_guard.py (NEW; no environment override). launch_job.py and hf_wan_launch.py both go through it.
  G14: a ledger-only row is refused (approve.row_problem must hold). G15: logged video + month spend added; budgets from ops/engine.json; three numbers printed (`MONEY:` line).
  G16: hf_wan_launch needs --timeout, dry run unless --go; tests stop at the refusal, no job started.
- Tests: tests/test_pipeline_launch.py (scratch repo), test_pipeline_voice.py (log_cost now takes path=, no COSTS_CSV; the refusal says "whole voice round").
- Mutations: month-budget check -> `if False`; verify=lambda r: None; timeout check -> `if False and` : each fails test_pipeline_launch.

## G17: pilot exception file pinned to its folder
- pipeline/qa/legacy_exceptions.py load() raises unless "video" == folder name. test_pipeline_pilot.py. Mutation (`False`) fails it.

## G18: scripts/repo_ci.sh fails closed
- scripts/repo_ci.sh: missing .agent-team.yaml, missing adapter, `adapter.py check` failing, adapter failing, empty `test` all print one plain line to stderr and exit 1.
- Test: tests/test_repo_ci_closed.py (scratch copies: good file runs; broken YAML; missing file; empty test line; adapter missing; adapter exits 7). Before (old script restored): 5 of 6 FAIL ("nothing to run", rc 0). After: all pass.
- Side effect: tests/test_hooks.sh fixture for allow_main_push had no test line; it now has `test: "true"`.
- NOT closed (outside the ask): .githooks/pre-push still skips the repo test when .agent-team.yaml is missing (its `if [ -f scripts/repo_ci.sh ] && [ -f .agent-team.yaml ]`).

## G19: append-only baseline
- tests/append_only_baseline.txt: the sessions/costs.csv line removed. tests/test_append_only.py passes without it: no old row of costs.csv changed on this branch.
- check() now reports a baseline line whose hash equals main's AND whose file has no changed old rows as "useless exemption". Two new cases; mutation (report disabled) fails the first.

## G20: four key shapes
- .githooks/secret-patterns.txt: colon form (`SOME_API_KEY: <24+>`), JSON form (`"apiKey"|"token"|"secret"... : "<24+>"`), spaced upper-case assignment (`SOME_TOKEN = <24+>`), quoted `"Bearer <20+>"`. .gitleaks.toml regenerated (29 rules; --check passes).
- tests/test_machinery_secrets.py: 6 shape rows, 8 false-alarm rows (path, sentence, placeholder, `<your key>`, `xxxx`, `<value from app_config>`, variable, `"Bearer $VAR"`), integrations/SECRETS.md and ops/asks.yaml scanned with both readers, and a scan of EVERY tracked file with the Python reader plus a shell grep over all tracked files: the only hits were tests/test_hooks.sh lines 27 and 83 (a fake PK key typed whole); now built at run time (`FAKEPK`). No other hit.
- Before: the new rows fail (7 FAIL with the four patterns removed). Note: ops/asks.yaml cannot go through the pre-commit hook in the test (it has its own commit-message rule), so it is read with secret_scan and the Python reader.

## G21: pre-push trap test
- The old case ran `test: "sleep 30"` + the hook's appended `--fast`, which failed at once, so nothing was interrupted: it passed with the trap removed.
- tests/test_hooks.sh: `sleep 30 #` (swallows --fast) interrupted by `timeout -s INT 6`, and a second case where the test step fails (`false #`); both assert rc != 0, `git worktree list` has 1 entry and no `clean` folder is left in the hook's own TMPDIR.
- Mutation: trap line replaced by `:` -> both new cases FAIL. Restored -> ALL PASSED.

## For the lead
- Command for Albert's gate-4 decision (run ONLY in the real copy; it writes "(asked 15 Dec 2026)" on the box; I ran it only in a scratch copy):
  `python3 scripts/approve.py ask content/2026-12-14-nvidia-jensen-huang --box "at most 3 rounds, then Albert decides" --question "Do you accept NVIDIA's script as it stands (draft 5d: score 87, facts PASS, viewer test PASS)? Say yes to accept it with no more review rounds, or no for one more round."`
  It prints "Send Albert exactly this:" plus the question; send that and record his reply with `approve.py record ... --words ... --source ...`.
- Asks to add to ops/asks.yaml: /tmp/setup_review/asks_from_G.yaml (`wake-up-self-schedule`, `pair1-fallback`); then remove PENDING in tests/test_final_fixes_pages.py.
- After the commit: `python3 scripts/state.py write` (creates the integrate-setup-review session file and STATE.md; I deleted my accidental copy).
- Not closed: G13 list (see asks_from_G.yaml); section 6 / 4b decision boxes use the phrase fallback; a hand-typed ledger row plus a hand-typed page word passes row_problem (inherent).
- `bash scripts/session.sh end` today stops only on: no session file for this branch, state stale (BOARD.md, STATE.md, session file: the lead regenerates), no retro, uncommitted files. The V13 urgent item is closed ("no urgent learning items" is a tick).

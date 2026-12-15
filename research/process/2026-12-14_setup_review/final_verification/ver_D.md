# Verification D (fresh reviewer), youtube-studio commit e7f1d58 (scratch clone /tmp/setup_review/v_D; nothing pushed to GitHub, /tmp/wt/INT and /home/claude/youtube-studio untouched)

## VERDICT: FIX FIRST (three small fixes; everything else is an open item)
Merge gating is sound: in no stub case did a change reach main without a finished green run for its exact commit; the merge call is `PUT pulls/N/merge -f merge_method=merge -f sha=<checked sha>`; no force-push, branch delete or push to main. Must fix before shipping:
1. repo_ci.sh FAILS OPEN. A broken .agent-team.yaml gives `repo_ci: no 'test' in .agent-team.yaml, nothing to run`, rc 0 (scripts/repo_ci.sh, the `[ -z "$TEST" ]` line; the adapter error is swallowed by `2>/dev/null || true`). Proof: `printf 'test: [unclosed\n' > .agent-team.yaml; bash scripts/repo_ci.sh --test; echo $?` -> rc 0, no test run. CI, ship.sh and pre-push all go through it, so a green check can mean "ran nothing". ship.sh only compares the `test:`/`ci_setup:` LINES, so a syntax error elsewhere in the file is not flagged. Fix: exit 1 when the adapter fails or `test` is empty and .agent-team.yaml exists.
2. The append-only check (C4) cannot fail on two of its four files. (a) memory/CORRECTIONS.md (Albert's exact words): the test watches the heading `## Corrections from Albert`, the file's heading is `## Albert's exact words`. Edited line 12 of that file in a scratch clone: `test_append_only.py` still prints "this copy keeps every protected line". Its own tests pass because they build their own fixture. (b) sessions/costs.csv: this change does not alter costs.csv, so main's copy equals the baseline hash (bd91bce4...) and stays exempt after the merge, until someone merges a new cost row. Changed, removed and reordered old rows: all NOT caught (scratch clone with origin/main = e7f1d58). Fix: use the real heading and fail when a protected section is empty/missing; drop the costs.csv baseline line (gate_log's is the only one needed: real main's copy still has hash 78ec8c..., read through the GitHub contents API).
3. `bash scripts/session.sh end`, and so ship.sh's real end-of-session step, fails on every branch today: `learn.py` lists one Urgent item, "repeated correction x2: V13 (evals/gate_log.csv 2026-12-14 ...): no check or golden case names it yet" (learning/QUEUE.md). ship.sh then stops with "the end-of-session checks failed". Any file under tests/ that names V13 clears it (evals.catchers is a word search, so even a comment counts: a weak catcher, noted below). Fix: file a real V13 check on the branch before shipping, and add the V13 line to learning/RESOLVED.md.

## Part 1 table A: first review (rev_D.md R1-R19)
| # | Result | Evidence |
|---|---|---|
| R1 ship.sh can never merge | FIXED (but see must-fix 3) | A full run in a scratch clone with the REAL `session.sh end` and `state.py check`: passes both, `step_clean` finds no tracked file written, pushes to the local bare repo, opens the PR; then `--resume` with the stub: merged, `SHIPPED: PR 7 merged, main green at <sha>`. `git status --short` empty. |
| R2 sha-pin test vacuous | FIXED | Mutations: remove `-f sha=`: test_machinery_ship FAILS (merge refused "Head branch was modified"); squash: FAILS; in_progress counted green: FAILS. Merge call asserted: `api -X PUT repos/o/r/pulls/7/merge -f merge_method=merge -f sha=<head>`. |
| R3 engine_stops / branch red | FIXED | Today's state (1 STOP, listed through ask pilot-opening-words, exit 3) -> `faults()` returns []. Tick an unasked box (nvidia "Albert watched it in full"): exit 1, FAIL naming the box. Non-JSON output: FAIL with plain message. Engine exit 2: FAIL. Note: ticking the very box an open ask covers (the opening approval) exits 3 and passes; the video stays held (STOP still shown). By design of C1. |
| R4 concurrency | FIXED | validate.yml group = `validate-<event>-<sha on main, ref otherwise>`, `cancel-in-progress: ref != main`. A push to main is never cancelled. |
| R5 learn.yml writes to main | FIXED | Claude's tools no longer include `git push`; the next shell step pushes `HEAD:refs/heads/learning/digest-<run number>`. |
| R6 ship.sh time | PARTLY | One local check only; pre-push skips that commit; `--resume` works. Measured on an idle machine: full check 370 s, `--fast` 144 s; ship.sh header still says "about 2 minutes" (cosmetic, R19). Whole run is about 6 min local + two CI waits: needs the background / --resume advice already in its header. |
| R7 missing state.py silent | FIXED | prints "scripts/state.py is not in this copy: the state check was NOT run". |
| R8 retro trivially met | PARTLY | Empty new file: refused. A new file holding a made-up line with task + outcome: passes ship's own check. The real `session.sh end` also needs the fingerprint retro in `<slug>.jsonl`, so the pair is sturdier than either (open item). |
| R9 PR lookup any base | FIXED | `&base=main` and `.base.ref == "main"` checked. |
| R10 board from working tree | FIXED | Staged one status line, left another unstaged: "BOARD.md rebuilt from the staged status pages"; `board --check` on a clean checkout of that commit rc 0. |
| R11 pre-push leaks worktree | FIXED for INT/TERM/HUP (trap): after `timeout -s INT 6` the worktree list is clean. SIGKILL still leaks 73 MB (unavoidable). No test covers the trap: removing `trap cleanup EXIT` leaves test_hooks.sh ALL PASSED (open, low). |
| R12 install.sh | FIXED | `--dry-run` alone refused ("works only with --update", nothing changed); `--update --dry-run` with a local edit: rc 3, tree checksum identical; second plain install rc 0 and core.hooksPath = .githooks. |
| R13 no jq | FIXED (code) | ship.sh:37 dies before doing anything. Not run without jq. |
| R14 merge conflict | FIXED (code) | merge_and_wait reads `mergeable`. Stub-only. |
| R15 Agent: trailer | FIXED | Message says "our rule (setup review), not Albert's". No trailer on script.md: refused; `Agent: showrunner`: refused; `Agent: nobody`: refused with the list; valid agent: ok; merge commit and `git revert`: not blocked. |
| R16 pre-push wording/log | PARTLY | Per-run mktemp log: fixed. A branch delete or tag delete still prints "running the fast repo test" (cosmetic). Tag push: peels and runs. |
| R17 deps guard misses shell tools | safe-but-noted, unchanged. |
| R18 report 11 spec not all done | PARTLY | AGENTS.md now names ship.sh. K10 and the red-main issue workflow still absent (acknowledged). |
| R19 timings/texts | STILL OPEN (cosmetic): ship header "about 2 minutes" (370 s measured), pre-push "about a minute" (144 s measured). |

## Part 1 table B: security review (rev_D_security.md R1-R5, N1-N11, C1-C3)
| # | Result | Evidence |
|---|---|---|
| R1 rename-only commit skips scan | FIXED | `git mv` + edit + fake AIza key: commit blocked. Filter now ACMR and the scan runs before the early exit. |
| R2 bad regex = scan off | FIXED | Unclosed `[` in the list: pre-commit refuses ("pattern grep cannot read"); the commit that adds the bad pattern is refused too; pre-tool-use.sh refuses even a clean Write; package_skill.sh exits non-zero; python reader raises SecretListError; mask hides every 32+ char run; check_repo.py adds a failure; handoff.sh refuses. Missing and empty list: refused. The push hook has no secret reader. Side effect: a stray blank line in the list matches everything and blocks every commit (fails closed, noisy; the python reader ignores blanks, the shell one does not): open, low. |
| R3 list misses repo shapes | PARTLY | tests/test_machinery_secrets.py: all 25 original shapes + 6 more blocked. 5 shapes of mine through real commits, see table C: 4 of 10 NOT blocked. |
| R4 bare publish tool passes | PARTLY | vidiq_publish, tiktok_publish, set_title, social_account_disconnect and every generate_* now blocked. Still allowed (names guessed): vidiq_update_description, set_visibility, update_tags, set_tags, add_tags, make_public, edit_title, rename_video, change_thumbnail, add_to_playlist, move_video, send_message, like, subscribe, enqueue, submit (full run in /tmp/setup_review/vD_hooktest.out). |
| R5 handoff.sh older regex | FIXED | handoff.sh and state.py read .githooks/secret-patterns.txt and fail closed. |
| N1 tests/ excluded from scan | FIXED | Only tests/test_hooks.sh, tests/test_machinery_secrets.py and the list itself are left out. Tracked tree scanned with the list: 0 hits. |
| N2 binaries not scanned | safe-but-noted (CI gitleaks reads them). |
| N3 gitleaks.toml hand copy | FIXED | generated by .githooks/gen_gitleaks.py; a test fails when they differ (mutation: dropped a pattern -> FAIL). |
| N4 ledger tracked | FIXED | sessions/ledger ignored, not in `git ls-files`. |
| N5 text patterns are a speed bump | PARTLY | `git config agentteam.allowMainPush` now ASKS. Still allowed: graphql mergePullRequest, `git update-ref refs/heads/main`, `git push --repo=origin main`, `B=main; git push origin $B`, python/base64 builders, `gh repo delete`, `git branch -f main`. Header says so; typed `gh pr merge`, REST PUT merge, all push-to-main forms in the 60-row table: BLOCKED. `bash scripts/ship.sh`, `--resume`, `git push origin HEAD`, `git push -u origin fix/x`, `gh pr create`: allowed. |
| N6 branch edits its own checks | FIXED for four files | validate.yml, repo_ci.sh, check_repo.py, test:/ci_setup: lines each demand `--checks-changed "<why>"`; reason goes in the PR body. NOT flagged: deleting a test file, edits to tests/slow_tests.txt, append_only_baseline.txt, legacy_handoffs.txt, optional_imports.txt, .gitleaks.toml, requirements-tests.txt (open, medium). |
| N7 learn.yml soft spots | FIXED (push); Write + running tests/test_hooks.sh with the key in env remains (noted). |
| N8 claude-review | safe-but-noted, unchanged. |
| N9 gitleaks tarball no checksum | STILL OPEN (secret-scan.yml:18, curl | tar, no sha256), low. |
| N10 HF job token | STILL OPEN, unchanged (not in this diff). |
| N11 history | CLEAN: `git log --all -S` per prefix: only docs under research/, tests, the patterns/hook files, scripts/state.py + handoff.sh (pattern text), two jpgs (binary) and hf_ identifiers in render_video.py / export_video.py. `git log --all -G'<full key regex>'` outside tests, hooks, research, images: 0 commits for hf_, AIza, sk-ant-, ghp_, AKIA, xai-. |
| C1 workflow test blocklist | FIXED: ref_name, actor, pull_request_target now named in the test; `github.head_ref` injected into health.yml: caught. |
| C2 sync-to-projects permissions | STILL OPEN, cosmetic (no permissions block). |
| C3 size check reads working file | STILL OPEN, cosmetic. |

## Table C: secret shapes (the 25-shape table, then my own)
`python3 tests/test_machinery_secrets.py` -> "secrets: all passed" (19 s). Shapes blocked: AIza, ya29, sk-ant, sk (48), sk-proj, xai, hf_, ghp_, github_pat_, gho_, Cloudflare CLOUDFLARE_API_TOKEN=<40>, Supabase JWT, sb_secret_, AKIA, xoxb, gsk_, Telegram digits:35, Alpaca PK id, APCA_API_SECRET_KEY=<40>, POLYGON_API_KEY=<32>, quoted api_key, private key header, ?key=, KIE_API_KEY=<32 hex>, AIza inside tests/, plus Authorization Bearer, token= in URL, token= assignment, SOME_KEY= and some_key= unquoted.
My 10 shapes, each a real `git commit` in a scratch clone (keys built at run time):
| # | Shape (names from integrations/SECRETS.md) | Result |
|---|---|---|
| 1 | `headers = {'Authorization': 'Bearer <40 hex>'}` (python dict) | NOT blocked |
| 2 | `{"CU_IMG_KEY": "<32 hex>"}` (JSON) | NOT blocked |
| 3 | `export HF_TOKEN="hf_..."` | blocked |
| 4 | `Finnhub(FINNHUB_KEY='<40 hex>')` | blocked |
| 5 | `SYNC_TOKEN: <base64 url, 80 chars>` (YAML colon, unquoted) | NOT blocked |
| 6 | `SUPABASE_READ_KEY=eyJ....` | blocked |
| 7 | `APCA_SECRET = '<40 hex>'` (upper case, spaces round =) | NOT blocked |
| 8 | `?apiKey=<32 hex>` | blocked |
| 9 | `Cookie: session=<40 hex>` | NOT blocked (not a named key; low) |
| 10 | `ANTHROPIC_API_KEY =    sk-ant-api03-...` (spaces) | blocked |
CI gitleaks with its default rules is the second line for these. Fix: add a colon / JSON / spaced-assign form of the NAME rule, e.g. `[A-Za-z0-9_]*([Kk][Ee][Yy]|[Tt][Oo][Kk][Ee][Nn]|[Ss][Ee][Cc][Rr][Ee][Tt])["']? *[:=] *["']?[A-Za-z0-9_+/.-]{24,}` and a `Bearer ` pattern allowing a quote.
False alarms, all committed fine: edit to integrations/SECRETS.md, a sha256 line, a commit id (40 and 7), prose with "api key / token / password", base64 data URI, `token_count=<25 digits>`, appending to the list itself. One false alarm: `cache_key=<24+ letters/underscores>` is blocked (the NAME= rule matches words; `--no-verify` asks Albert). Whole tracked tree: 0 hits.

## Hooks
- pre-tool-use.sh / publish_guard.py: 62 Bash commands, 4 bad inputs, 52 connector names run through both (/tmp/setup_review/vD_hooktest.out). Bad or empty JSON: publish_guard BLOCKS (fixed); pre-tool-use.sh allows (and with jq missing allows with a stderr line).
- Not blocked on the connected tools: see R4 row. generate_* paid tools: blocked outright.
- Nothing blocks `bash scripts/ship.sh`.
- Pre-push: reads fully. Main push blocked (rc 1). Branch delete: passes, prints the misleading "running the fast repo test". First push (no origin/main): runs the fast test and, because the range is unknown, the hook self-tests too. Annotated tag: peeled and tested. Failing test: blocked with the last log lines. INT: worktree removed, the small mktemp log stays by design.
- Workflows (8 parsed): no `${{ github.* }}` / `inputs.*` in any `run:` (only `matrix.repo`, a static list). learn.yml cannot push to main. validate.yml, claude-review.yml, secret-scan.yml, learn.yml, delete-merged-branches.yml have `fetch-depth: 0`; validate runs the append-only check that needs origin/main. Actions not pinned to a commit id: actions/checkout@v6 (9 uses, all 8 workflows), anthropics/claude-code-action@v1 (claude-review, learn), gitleaks/gitleaks-action@v2 (validate). Python deps in requirements-tests.txt and requirements-agent-team.txt are `>=` ranges, not pins.
- install.sh: dry-run changes nothing (checksum equal); plain second install still sets core.hooksPath.
- `git diff 5aeb541 e7f1d58 -- .claude/settings.json .claude/CLAUDE.md`: empty (0 lines). AGENTS.md did change (16+/12-; ship.sh is now named there).
- bash -n on all 25 shell files under scripts/, .githooks/, .claude/hooks/, tests/test_hooks.sh, one at a time: all ok.

## Repo check and tests
- `python3 tests/check_repo.py`: 370 s on an idle machine (845 s and 1607 s under load from other reviewers; test_c9 alone 582 s against a 600 s per-test limit under load). `--fast`: 144 s, skips test_c9_clean_tree, test_machinery_install, test_machinery_ship, test_pre_albert, test_state_generated, says so. Both end rc 1 in my scratch ONLY on test_append_only, because that clone's local origin/main is a stale branch (efc94a4); real main (dba4028) has the baseline hashes. The failure message says "merge origin/main" but not "git fetch first": open, low.
- Failing test file: reported. Hanging test: "tests/test_zz_hang.py HUNG: no result in 45 s, so it was stopped" (CHECK_REPO_TEST_LIMIT=45). A test that deletes nothing else matters: a DELETED test file passes silently (no list of required tests).
- C9: after `check_repo.py --fast`, and after `session.sh end`, `git status --short` empty. test_c9 breaks on a write placed early in `end`; a write placed after the final `exit 1` is not reached (fine).
- C4 summary (scratch clone, origin/main = e7f1d58, i.e. "after this change is on main"): gate_log old row changed / removed / reordered: all three caught, plainly worded; new last row passes. APPROVALS.md header/old row changed: caught. CORRECTIONS.md: NOT caught (must-fix 2). costs.csv changed / removed / reordered: NOT caught; new row passes. TODAY (real main hashes equal the baseline): gate_log and costs.csv are not compared at all; written plainly in tests/append_only_baseline.txt.
- Test runs: `bash tests/test_hooks.sh` ALL PASSED (135 ok, 85 s); test_machinery_deps, engine_stops, workflows, ship (20 s), install (28 s), secrets (19 s): all pass; test_append_only and test_c9: pass inside the check.

## Part 1: ship.sh stub cases (stub gh on PATH, local bare repo as origin)
| Case | rc | Merge call? |
|---|---|---|
| a run missing | 1 timeout, "no finished ... run ... Not merged" | no |
| b queued / in_progress | 1 | no |
| c failure / cancelled | 1 RED | no |
| d green on an older sha only | 1 (missing) | no |
| e push red + PR green | 1 RED | no |
| e PR green + push in_progress | 1 (waits, times out) | no |
| e push green only / another workflow green only | 1 | no |
| f head moved (GitHub's 409) | merge refused; message tells how to resume | refused |
| g merge 405 | 1, GitHub's text printed | refused |
| h main red / cancelled / missing | 1 "MAIN RED" or "did not finish" | merged (unavoidable) |
| i dirty / staged / intent-to-add / detached / on main | all refused; untracked file allowed | no |
| j title with quotes, backticks, $( ), @file | passed as one `-f title=` argument; nothing executed | n/a |
| k runs API failing | 1 (missing) | no |
| late green (pending, pending, green) | 0 SHIPPED | yes, pinned |
`--resume`: killed while waiting (state kept in .git), resumed with green: merged, local test command ran 0 more times (log shows 1 run total). Branch gained a commit: refused ("this folder is at X but PR is at Y"). Only when that commit is pushed too does resume go on, with no local full check for it (GitHub's run for that exact sha still gates the merge): noted. `--checks-changed`: all four triggers demand it. Retro: empty file refused; made-up line in a new file accepted (R8).

## Part 2: switches that skip a check (round 2)
| Name | Skips | Loud? | Can it let an untested commit reach main via ship.sh? |
|---|---|---|---|
| SHIP_TEST_CMD | ship's local check | yes | No: the GitHub run for the exact sha still gates the merge |
| SHIP_SESSION_CMD | end-of-session checks | yes | No (same) |
| SHIP_NO_RETRO_CHECK=1 | retro check | yes | No |
| GH=<program> | stands in for gh, i.e. the GitHub gate itself | yes (line on stderr every run) | Yes if someone sets it; deliberate, loud |
| SHIP_REPO | which repo ship polls and merges in | NO | Points the gate at another repo; not listed in SECRETS.md (open, low) |
| SHIP_POLL / SHIP_TIMEOUT | wait times | no | No |
| AGENT_TEAM_PREPUSH_TESTED=<sha> | pre-push repo test for that one sha | yes | No (exact sha; GitHub still gates) |
| C9_NESTED=1 | tests/test_c9_clean_tree.py exits at once ("nested run, skipped") | prints one line, not listed in SECRETS.md | Not via ship (local only), but it silently drops a control in any check run where it is set (open, low) |
| CHECK_REPO_TEST_LIMIT | per-test time limit | no | Small value fails tests (closed); large is harmless |
| core.hooksPath / `--no-verify` / agentteam.allowMainPush | hooks | no / hook asks / asks | None reaches main through ship.sh's gate |
No switch lets a change reach main without a finished green GitHub run for its exact commit, except `GH=`, which is loud.

## Attack results (5 tests, feature broken in a scratch clone)
| Test | Mutation | Test result |
|---|---|---|
| test_machinery_secrets.py | drop the sk-proj- line | FAILS (list and .gitleaks.toml disagree) |
| test_machinery_ship.py | remove `-f sha=` from the merge | FAILS |
| test_machinery_ship.py | squash instead of merge | FAILS |
| test_machinery_workflows.py | `${{ github.head_ref }}` in a run block | FAILS |
| test_machinery_engine_stops.py | an unlisted STOP (exit 1) no longer fails | FAILS |
| test_machinery_install.py | `--dry-run` ignored | FAILS |
| test_c9_clean_tree.py | session.sh end appends to CHANGELOG.md (early in `end`) | FAILS (a write after the final `exit 1` is unreachable and passes) |
| tests/test_hooks.sh | remove `trap cleanup EXIT` in pre-push | PASSES: no test covers it (open, low) |
| test_append_only.py | edit Albert's line in CORRECTIONS.md | PASSES: the control is not wired (must-fix 2) |
Plus: a failing test file and a hanging test in the repo check: both reported by name.

## OPEN items (after the three must-fixes)
| # | Severity | Item | Fix |
|---|---|---|---|
| 1 | medium | Secret list misses colon / JSON / spaced-upper-case forms and `'Authorization': 'Bearer ...'` (table C: 4 of 10 shapes of mine) | add the patterns above; CI gitleaks covers part |
| 2 | medium | publish_guard: vidIQ write tools without a blocked word or object word pass (update_description, set_visibility, update_tags, add_tags, make_public, edit_title, rename_video, change_thumbnail, send_message...) | for any connector not INTERNAL and not READ_ONLY: block unless every word is a READ word; add visibility/privacy/public/title/description/tags to the stems; deny exact names in settings.json (Albert) |
| 3 | medium | ship's checks-changed list does not include deleting a test, tests/slow_tests.txt, append_only_baseline.txt, legacy_handoffs.txt, optional_imports.txt, .gitleaks.toml, requirements-tests.txt | add them, and make check_repo fail when a test file named in the previous main has gone |
| 4 | medium | evals.catchers counts any word match: V13 is "caught" by a comment in any tests/ file | require a test or golden-case NAME in the gate-log row / RESOLVED line |
| 5 | low | retro check accepts a made-up line in a new file | require the line in `<slug>.jsonl` with the schema |
| 6 | low | stale local origin/main makes test_append_only fail for an honest change, and the message does not say "git fetch" | fetch before comparing when the ref is older than a day, or say so |
| 7 | low | C9_NESTED and SHIP_REPO not in the SECRETS.md switch table | add rows |
| 8 | low | secret list: a blank line matches everything in the shell reader (blocks every commit) | have secret_list_ok reject blank lines |
| 9 | low | no test for the pre-push cleanup trap; SIGKILL leaks the worktree | a test; `git worktree prune` plus delete of old /tmp clones at start |
| 10 | low | secret-scan.yml downloads gitleaks with curl and no checksum; 3 actions unpinned; Python deps are ranges | pin by commit id / sha256 (Albert looks up the ids) |
| 11 | low | K10 and the red-main issue workflow (report 11, 6.2) not built | follow-up |
| 12 | low | pre-tool-use.sh text patterns: graphql merge, update-ref, `--repo=`, variables, base64 | speed bump, said in the header |
| 13 | cosmetic | texts: ship header "about 2 minutes" (370 s), pre-push "about a minute" (144 s), "running the fast repo test" on a branch/tag delete; sync-to-projects has no permissions block; size check reads the working file | reword |
| 14 | safe-but-noted | lesson cards must be rebuilt (`evals.py cards --write`) whenever a branch changes a flaw's catcher; the repo check says so | none |
Count: 14 open items (4 medium, 8 low, 1 cosmetic group, 1 noted).

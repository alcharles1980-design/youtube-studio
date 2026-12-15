# 06 Machinery bug hunt (youtube-studio, branch process/setup-review, 16f6db0)

Run in /tmp/setup_review/clone_06 (plus clean-room copies clone_06ci, mut_a..f). Nothing in the real repo or on GitHub was changed. Date at run: 14 Dec 2026 22:53 ET (= 15 Dec 03:53 UTC).

## Verdict
The machinery is mostly sound when it is run: every .sh passes bash -n, all 105 .py compile, tests/test_hooks.sh passes (ALL PASSED, 65 s), tests/check_repo.py passes in 38.7 s on this container. What is broken is the wiring around it, not the scripts:
(1) the claimed enforcement does not exist (the pre-push hook does not run check_repo; Claude hooks left almost no trace in 20 hours; nothing stops a merge on red; three PRs were merged 1-5 seconds after opening, before CI could finish);
(2) CI was red because the tests need ffmpeg, numpy and soundfile that the runner did not install (main is green again since PR #106, dba4028, 03:59 UTC);
(3) a Google API key (AIza...) passes the pre-commit guard and the pre-push hook and was pushed to a (local bare) remote;
(4) `retro.py --outcome "<sentence>"` dies with a 30-line jsonschema traceback;
(5) several date rules key off a mixture of UTC and ET.

## 1. Run results
| Check | Result |
|---|---|
| bash -n each .sh | PASS, no output |
| py_compile each .py (105) | PASS |
| tests/test_hooks.sh | PASS "ALL PASSED", 65 s |
| tests/check_repo.py (my container, has ffmpeg+numpy) | PASS 38.7 s: 947 files, 54 guard cases, 180 golden |
| same in a clean venv (only pyyaml + jsonschema, no ffmpeg) | FAIL, exactly 3 tests: test_opening_check.py (numpy), test_pre_albert.py (ffmpeg), test_pace_fast.py (ffmpeg) = what CI hit |
| clean venv + ffmpeg + numpy, no soundfile | FAIL test_opening_check (soundfile) |
| clean venv + ffmpeg + numpy + soundfile | PASS |

Where check_repo's time goes (run one by one): evals.py run 11.5 s, test_pre_albert 9.0 s, test_opening_check 4.8 s, test_pace_fast 1.5 s, the rest under 1 s each, so about 27 s is subprocess tests and about 10 s is the doc and file scans. Pre-push test_hooks.sh adds 25-65 s to every push.

Side effects of "--help": `learn.py --help` and `metrics.py --help` and `check_feeds.py --help` ignore the flag and RUN (learn.py rewrote learning/QUEUE.md and REPORT.md; check_feeds made live network calls). engine.py / evals.py / scoreboard.py with an unknown command print the doc tail and exit 1 without saying "unknown command".

## 2. Guardrails dogfooded (local bare remote, hooksPath=.githooks)
| Attempt | Result |
|---|---|
| normal commit, push to a branch | PASS (needed receive.shallowUpdate=true on the bare: the repo is a shallow clone, which a real remote handles) ; push took 25 s |
| push to main (`dogfood1:main`, `HEAD:refs/heads/main`, `:main`) | PASS blocked by pre-push |
| `HF_TOKEN=hf_`+34 letters, in .md, in .py, in a path with a space | PASS blocked |
| JWT-like eyJ..., AKIA..., .env | PASS blocked |
| **`AIza` + 36 chars (Google / YouTube Data API key)** | **FAIL: committed AND pushed (commit 1b3fc46 to bare dogfood2)**. pre-commit regex has no AIza; check_repo's KEY regex has it but nothing runs check_repo before a push |
| 30 MB file | passes by design (limit is 50 MB; 60 MB blocked, also with spaces in the name). 30 MB went into history permanently |
| python / sh / json syntax error, also with a space in the name | PASS blocked |
| key inside tests/ | passes pre-commit and check_repo by design (both exclude tests/); gitleaks in CI is the only net |
| claude pre-tool-use.sh: `git push origin main`, `HEAD:main`, `--force` | blocked |
| pre-tool-use.sh NOT blocked | `git push origin +br`, `git -C /x push origin main`, `git push origin --delete main`, `gh api -X PUT .../pulls/N/merge`, `gh pr merge`, `gh api -X PATCH .../git/refs/heads/main`, `gh api -X PUT .../contents/f -f branch=main`, `git push --no-verify`, `git commit --no-verify`, `git config core.hooksPath /dev/null` |

## 3. CI
Needed to run tests/check_repo.py (all of it, measured): binaries ffmpeg and ffprobe (jq, git, bash already there; gitleaks action separate); Python packages numpy, soundfile (needs libsndfile, wheel bundles it), pyyaml, jsonschema (retro.py; falls back if absent). PR #106 added `requirements-tests.txt` with num2words: tests/test_spoken_text.py needs it (prep_lines), but it is NOT run by check_repo or CI at all. Stdlib only: json csv re subprocess pathlib datetime hashlib tempfile argparse. Imported elsewhere in pipeline/ but not by the tests: PIL, huggingface_hub, playwright, faster_whisper, kokoro_onnx, torch, diffusers, trendspy, chatterbox.
When main went red: first red run 15 Dec 02:48:04 UTC (14 Dec 21:48 ET), commit 0d0f3ec "Process round (14 Dec 2026)" on video/nvidia-jensen-huang (the commit that added test_opening_check / test_pre_albert / test_pace_fast to check_repo). First red run on main 03:36:12 UTC (merge of PR #103, 55f916f); then e84d566 (PR #104) and f3af9a8 (PR #105). Green again at dba4028 03:59:05 UTC (PR #106). Red on main ~23 minutes; red on the branch ~70 minutes with 12 red pushes.
Merges while red: PR #103 merged 03:36:09-ish (its own validate run failed at 03:36:09), #104 merged 03:38:27 (run 03:38:28 failed), #105 merged 03:39:34 (CI started 03:39:35, i.e. merged BEFORE CI had even started). The same pattern 14 Dec 11:40 (#101 PR run failure at 11:40:59, merged 11:45:16).
Other workflows:
| Workflow | Runs? | Secrets | Writes | Notes |
|---|---|---|---|---|
| validate | yes, push AND pull_request, so every PR commit runs twice (398 runs) | none (gitleaks uses GITHUB_TOKEN) | nothing | no concurrency group |
| archive-session | yes, success | none | pushes a commit straight to the PR base (main) as a bot | `${{ github.event.pull_request.head.ref }}` is interpolated into a shell script: a branch name containing `"`, `$(...)`, `;` runs code (branch names may contain these). Needs a PR from a branch you control, so private-repo risk is low; fix = pass via env: |
| claude-review | runs, always "success" | ANTHROPIC_API_KEY | PR comment | skips silently when no key; shows green while reviewing nothing |
| delete-merged-branches | manual only, last run 14 Dec 03:44 UTC OK | none | deletes remote branches merged into main | fine |
| health (feed-health) | **0 runs ever** (total_count 0) although cron is weekdays 13:40 UTC and 14 Dec was a Monday | APCA/POLYGON/FINNHUB/SUPABASE keys | issue | the "feed-health alert reaches Albert's phone" promise has never been exercised |
| learn (learning-loop) | runs but at 22:55, 23:11, 03:46 UTC, not at its cron 07:17 UTC | ANTHROPIC_API_KEY optional | branch learning/digest-<UTC date> + PR, or an issue | cannot push to main; second run on the same UTC day would fail at `git push` of an existing branch; no PR/issue seen |
| secret-scan | weekly, success 14 Dec 01:11 | none | none | downloads gitleaks by curl without checksum (version pinned) |
| sync-to-projects | manual only | SYNC_TOKEN | opens PRs in quant-research-lab (one repo in the matrix) | cannot push to main there; fine |
Branch protection is unavailable (HTTP 403 "Upgrade to GitHub Pro or make this repository public"), so only the process can stop a red merge.

## 4. Smallest safe "ship" script (scripts/ship.sh, spec)
Cannot be enforced server-side (no protection on a free private repo; this session cannot change repo settings), so it must be the only documented way to merge, and `gh api -X PUT .../merge` / `gh pr merge` added to pre-tool-use.sh as BLOCK unless the command comes from ship.sh (env SHIP_OK=1 set only by the script).
1. refuse on a dirty tree or on main; `python3 tests/check_repo.py` (stop on fail); `bash scripts/repo_ci.sh --test` equals it.
2. `git push -u origin HEAD` (the pre-push hook runs test_hooks.sh).
3. open the PR: `gh api repos/R/pulls -f title=... -f head=BR -f base=main` (gh pr create / GraphQL are blocked in this session; REST works).
4. poll `GET /repos/R/actions/runs?head_sha=<sha>` until every run for that SHA has status=completed (timeout 15 min); treat only validate-agent-team conclusion=success as green (a missing run is NOT green; this is what failed on #105 where the merge happened before the run existed).
5. only if green: `PUT /repos/R/pulls/N/merge` with `sha=<sha>` (so a newer push is rejected) ; otherwise print the failing step (`bash scripts/ci_status.sh R BR 3` already does this) and exit 1.
6. fetch the merge commit, poll the validate run on main for it until completed; print "MAIN GREEN <sha>" or "MAIN RED <sha>: fix now" and exit non-zero on red.
Effort S-M (about 60 lines). Without protection Albert should know this is a convention, not a lock.

## 5. Do the Claude Code hooks fire here?
Evidence in /home/claude/youtube-studio: sessions/ledger/video-nvidia-jensen-huang.csv has ONE row, `session_start` at 14 Dec 07:41:59 UTC (02:41 ET). Nothing since, over about 20 hours and 30 commits: no `stop` or `retro_missing` rows, no `correction` rows (Albert corrected the agent many times on 14 Dec), no `compact`, no `blocked`; sessions/logs/ holds only .gitkeep, so post-tool-use.sh (which writes a line per tool call to sessions/logs/<date>.log) has never produced a line, nor have pre-compact (precompact snapshots) or session-end. The hook scripts work when fed input (I ran stop.sh: exit 2 with the retro demand; user-prompt-submit.sh: correction detected and ledgered; pre-tool-use.sh blocks push to main). So the scripts are fine; they are not being invoked by this harness (or only SessionStart once).
False promises here: "The Stop hook enforces this" (.claude/CLAUDE.md, retro after every task); "the PreCompact hook snapshots layer 1" (continuity/PROTOCOL.md); "UserPromptSubmit re-injects the Objective line / captures corrections"; "PostToolUse flags 1000/2000-row caps and syntax-checks edits"; "pre-tool-use blocks pushes to main" (only the git pre-push hook does, if core.hooksPath is set; session-start.sh sets it, which did run once). The 14 Dec retros exist only because the agent ran retro.py by hand.
Replace with: an explicit end-of-turn command the orchestrator runs (`bash scripts/session.sh end`) plus `python3 tests/check_repo.py` before every merge; the ship script above; the git hooks (they work regardless of the harness). The hooks stay as best-effort for local Claude Code. Also: the ledgers and the user's first 160 characters of "correction" prompts are written into a git-tracked CSV (sessions/ledger is tracked), so Albert's words, and anything he pastes, end up in commits.

## 6. Time and dates
Container is America/New_York; GitHub and the hooks log UTC; the repo already dates files "15 Dec 2026" while it is still 14 Dec in Albert's day (since 19:00 ET). Items:
- tests/check_repo.py:handoff_lint and scripts/pre_albert.py (`made >= date(2026,12,15)`): hard cut-offs. A handoff written tonight under the UTC date "15 Dec" is held to the new 6-line rule, one written under "14 Dec" is not: the rule's start depends on which clock the agent wrote. pre_albert made_date uses git's committer date (%cs, in the committer's own zone) for clean files, mtime (local) for others: a modified file on CI (UTC) vs the laptop (ET) can land on different days.
- scripts/engine.py:44 `d > datetime.date.today()` ignores any Albert date after local today; local ET is behind UTC, so the UTC date written by CI-side or hook text can read as "future" for up to 5 hours a day and his box is silently not ticked.
- scripts/engine.py:157-158 audits newer than status.md by mtime + 86400: in a fresh clone or CI every file has the checkout time, so the "drift" warning can never fire there and fires only on the working machine.
- pipeline/qa/contract_check.py:301 and scripts/learn.py:22, scoreboard.py, skill_lint.py (60-day staleness), facts.py: `date.today()` = local ET; manifests, ledgers, workflows use UTC. Branch names in learn.yml/archive filenames use the runner's UTC date, so a PR merged at 21:00 ET gets tomorrow's date.
- scripts/session.sh:20,23 `find -mmin -60 / -30`: the handoff checklist fails if the session file was last saved 61 minutes ago even with no new work; and it is mtime-based, so a fresh clone fails it.
- health.yml cron comment says 08:40 ET "in winter": UTC cron, so 09:40 ET in summer (as the comment notes); learn.yml says ~02:17 ET; both suit.
Convention to write down (suggested): human-facing dates in documents and decisions = Albert's day, America/New_York (that is the date in the "Today's date" line); machine logs, manifests and workflows = UTC with a Z; every hard start date written as an ISO date plus "ET"; scripts take the ET date with `datetime.now(ZoneInfo("America/New_York")).date()` through one helper. Prefer a version flag (e.g. a field in the file) over a calendar cut-off.

## 7. Tests: coverage and strength
No test of any kind (by name search in tests/, evals/golden, check_repo, scripts/evals.py): render_video.py, shoot.py, chunks.py, paths.py (render engine); assemble.py, pick_takes.py, job_full.py, launch_job.py (voice); final_check.py, package_check.py, qa_report.py, review_pack.py, seam_stills.py, stills_prep.py, gemini_review.py, safety_check.py (only via golden yaml, which is indirect); sfx.py is imported by test_opening_check only; anchor_punches.py; scoreboard.py, export_video.py, media_prune.py (deletes files on Hugging Face), session.sh, ci_status.sh, upstream.sh, package_skill.sh, sync_voice.sh, fingerprint.sh (only via other tests); hooks pre-compact, session-end, subagent-stop; thumb_b.py; kokoro tts. The video's final deliverable path (render_video.py) is the least tested thing in the repo.
Weak tests (mutation: I made the tool exit at import in a copy):
- pre_albert.py main -> return: caught. safety_check.py exit 0: caught. contract_check.py exit 0: caught (golden CRASH).
- opening_check.py `__main__` disabled: NOT caught (tests only import it; the CLI path render_video.py --opening uses is untested).
- retro.py and learn.py replaced by exit 0: check_repo and CI step 1 still pass, test_hooks.sh catches them (so they ARE covered, but only by the 65 s hooks suite which is the pre-push test, not by check_repo).
- check_repo's own grep-based checks (docs name existing files, blueprint "Grade ", EVIDENCE rows >= 20) verify strings exist, not behaviour.
Need media: test_opening_check, test_pre_albert, test_pace_fast (ffmpeg synthetic clips); sfx needs numpy+soundfile. Need network: none of check_repo / test_hooks (check_feeds, ytr, facts pull do, and have no tests offline). tests/test_spoken_text.py is run by nothing.

## 8. retro.py failure
Reproduced: `python3 scripts/retro.py --task "Video 2" --outcome "Opening v4 sent; gate 4 closed, next gate 5"` exits 1 with a 30-line jsonschema traceback ending in "'Opening v4 sent; gate 4 closed, next gate 5' is not one of ['success','partial','fail']", then the text again under "On instance['outcome']". Cause: --outcome is a free argparse string validated only by jsonschema's enum (retro.py:29), and the exception is not caught, so the real instruction (outcome must be exactly success, partial or fail; put the sentence in --task or --went-well) is buried. The stop-hook prompt itself prints `--outcome success|partial|fail`, which invites pasting a sentence. Same class: `--json '{bad'` gives a raw JSONDecodeError traceback; `--skill foo:bad` gives a jsonschema traceback about result. Nothing was written to learning/retros (good), but the Stop gate keeps blocking. Fix: `choices=["success","partial","fail"]` on --outcome and `choices` check for skill result; catch ValidationError and print `retro: <path> <message>; outcome must be success|partial|fail`. Effort S.

## Findings table
| # | Finding | Label | Sev | Smallest fix | Eff | Albert decides |
|---|---|---|---|---|---|---|
| 1 | Merges on red/before CI (#103 #104 #105; #105 merged before its run existed) and nothing stops them | REAL | high | scripts/ship.sh (section 4) + block `gh api -X PUT .../merge` and `gh pr merge` in pre-tool-use.sh unless via ship | M | yes (process) |
| 2 | pre-push runs only test_hooks.sh; .agent-team.yaml says test (check_repo) is "run by CI and the pre-push hook": false | REAL | high | make pre-push run `bash scripts/repo_ci.sh --test` (cost 40 s) or fix the comment | S | yes (time cost) |
| 3 | Claude hooks produced no trace for 20 h (1 ledger row; no logs, no stop, no corrections) so Stop-hook retro gate, PreCompact, correction capture are not running | REAL | high | stop claiming them; run session.sh end + check_repo by hand; state it in AGENTS.md | S | no |
| 4 | CI red: runner lacks ffmpeg, numpy, soundfile (+ num2words for test_spoken_text) | REAL (fixed on main by #106) | high | already ci_setup + requirements-tests.txt; also add tests/test_spoken_text.py to check_repo | S | no |
| 5 | AIza (Google/YouTube) key passes pre-commit and pre-push, was pushed | REAL | high | add `AIza[0-9A-Za-z_-]{30,}` (and `ya29.`, `sb_secret_`) to pre-commit regex and package_skill.sh | S | no |
| 6 | retro.py bad --outcome gives traceback, no instruction | REAL | medium | argparse choices + friendly message | S | no |
| 7 | feed-health workflow has never run (0 runs), learning-loop fires at 22:55-03:46 UTC vs cron 07:17 | REAL | medium | trigger by workflow_dispatch once; confirm secrets exist; or drop the promise "alert reaches phone" | S | yes |
| 8 | pre-tool-use.sh misses `+branch` force, `git -C`, `--delete main`, API merges / ref PATCH / contents PUT to main, `--no-verify`, core.hooksPath change | REAL | medium | add patterns; accept that pre-tool-use is best-effort | S | no |
| 9 | Date logic mixes ET (container, date.today) and UTC (CI, hooks, files dated "15 Dec"); hard cut-offs 2026-12-15 in check_repo and pre_albert | REAL | medium | write the convention (section 6), one helper, replace cut-offs by a version field | M | yes (convention) |
| 10 | test coverage: render_video.py, assemble.py, final_check.py, package_check.py, media_prune.py untested; opening_check CLI mutation survives; test_spoken_text.py in no suite | REAL | medium | add smoke tests with ffmpeg clips; register test_spoken_text in check_repo | M-L | no |
| 11 | validate runs twice per PR commit (push + pull_request); no concurrency group | cosmetic | low | `concurrency:` group or on push to main only + pull_request | S | no |
| 12 | archive-session: head.ref interpolated into shell (script injection via branch name) and bot pushes directly to main | safe-but-noted | low | pass via `env:` | S | no |
| 13 | --help runs learn.py / metrics.py / check_feeds.py (writes files, network) | REAL | low | handle -h first (argparse) | S | no |
| 14 | claude-review shows green when it did not review (no key) | cosmetic | low | add `::warning::`, or fail the job | S | no |
| 15 | ledger writes the first 160 chars of Albert's correcting prompts into git-tracked CSV | safe-but-noted | low | gitignore sessions/ledger or drop the text | S | yes |
| 16 | hooks fail open if jq missing (stop, post-tool-use, pre-tool-use print a note and allow) | safe-but-noted | low | fine in cloud (jq present); CI installs it | - | no |
| 17 | SLUG collision: branches `a/b` and `a-b` share one session file, ledger and retro file | cosmetic | low | reject in worktree.sh | S | no |
| 18 | 30 MB binary passes the 50 MB guard and lives in history for ever; no repo size budget (.git 343 MB) | safe-but-noted | low | lower to 10 MB for non-listed paths | S | yes |
| 19 | ci_status.sh with no arguments in this clone builds repo "/home/claude/youtube-studio" from a path origin and fails with a misleading message | cosmetic | low | default to `gh`-less parse only when origin is github | S | no |
| 20 | scripts that exit on unknown command without saying so (engine.py, evals.py, scoreboard.py) | cosmetic | low | print "unknown command X" first | S | no |

## The five machinery faults most likely to bite next week
1. A merge on red or before CI even starts (the next process-heavy PR; there is still no gate; #105 shows it happens within one second).
2. The pre-push hook gives false assurance: it never runs check_repo, so a push can be locally "green" and red in CI as on 14-15 Dec; the yaml says otherwise.
3. Relying on hooks that are not firing: no retro gate, no correction capture, no pre-compact snapshot; a long session loses state at compaction and nobody is forced to write the retro.
4. A key slipping through: AIza (the YouTube Data API key family, which this channel will use) is not in pre-commit; one `git commit -am` publishes it, and only the weekly gitleaks sweep can notice.
5. Date cut-offs (2026-12-15) and `date.today()` flipping: from 19:00 ET each day UTC rolls over, so handoffs and dated files written then are judged by a different rule than ones written an hour earlier; checks that were green at 18:00 ET can go red at 19:00 without any change.

## What is good
Guards that work as promised: push to main blocked in pre-push, hf_/AKIA/JWT/.env/syntax blocked in pre-commit, spaces in filenames handled, test_hooks.sh (74 cases) kills retro.py and learn.py mutations, publish_guard has 54 cases and is wired, check_repo is fast enough (39 s), ci_status.sh gives the failing step and it worked from this session, session-start installs core.hooksPath.

## Not checked
install.sh/upstream.sh/worktree.sh beyond reading (test_hooks covers install); full-content check of check_feeds against live APIs with keys; whether GitHub's "Allow Actions to create PRs" setting is on (cannot read settings or secrets from this session: the secrets endpoint is blocked by the proxy); the claude-review action content; Windows/mac portability; test_hooks.sh in a real linked worktree (the 14 Dec fix #100 is in the suite).

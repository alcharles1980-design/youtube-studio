# Security review: builder D, commit 2eae4d8 vs base 5aeb541 (youtube-studio)
Scratch clone /tmp/setup_review/rc_D2 (nothing changed in /tmp/wt/D or /home/claude/youtube-studio). All fake keys built at run time, deleted after.

## VERDICT: FIX FIRST (small fixes; none is a leaked secret, none breaks shipping)
The secrets list, ledger mask, ship.sh path, workflow injection fix and SECRETS.md are real improvements. Four REAL gaps remain: the pre-commit skips a commit that only holds renamed files; a bad regex in the one list silently turns the scan off; the list misses the key shapes this repo actually uses (Kie.ai, Cloudflare image key: unquoted NAME=value); publish_guard lets a bare "publish" tool through.

## Table 1: secret shapes vs .githooks/pre-commit (staged fake, hook run in the scratch clone)
| Shape | Result |
|---|---|
| Google API key AIza+35 | blocked |
| Google OAuth ya29. | blocked |
| Anthropic sk-ant- | blocked |
| OpenAI sk- 48 chars | blocked |
| OpenAI sk-proj- (realistic, with - and _) | **NOT blocked** (`sk-[A-Za-z0-9]{20,}` needs 20 alnum right after `sk-`) |
| xAI xai- | blocked |
| Hugging Face hf_ | blocked |
| GitHub ghp_ / github_pat_ / gho_ | blocked (3 of 3) |
| Cloudflare `CLOUDFLARE_API_TOKEN=<40>` | **NOT blocked** (unquoted assignment) |
| Supabase service JWT eyJ..x.x | blocked |
| Supabase sb_secret_ | blocked |
| AWS AKIA+16 | blocked |
| Slack xoxb- | blocked |
| Groq gsk_ | blocked |
| Telegram `digits:35` | **NOT blocked** |
| Alpaca key id PK+18 | blocked |
| Alpaca 40-char secret (`APCA_API_SECRET_KEY=<40>`) | **NOT blocked** |
| Polygon `POLYGON_API_KEY=<32>` | **NOT blocked** |
| generic `api_key = "<32>"` (quoted) | blocked |
| private key header | blocked |
| `?key=<32>` in a URL | **NOT blocked** |
| Kie.ai style `KIE_API_KEY=<32 hex>` (how ~/.config/kie/kie.env is written) | **NOT blocked** |
| AIza key inside tests/ | **NOT blocked** (tests/ is excluded from the scan) |
| AIza inside a binary file | not blocked (git diff shows "Binary files differ") |
| a commit that only renames+edits a file and adds AIza | **NOT blocked, the whole hook exits 0** (see R1) |

False alarms (none blocked): integrations/SECRETS.md, tests/test_hooks.sh, tests/check_repo.py, .gitleaks.toml touched; sha256 hex (64), git commit hash x2, base64 picture data URI, "sha256 + 64 hex". Only editing .githooks/secret-patterns.txt blocks (a comment or blank line there becomes a pattern that matches itself or everything; ordinary use never trips).
Fail closed: patterns file missing -> BLOCKED (good). Bad regex (`AIza[0-9` unclosed) with a real-shaped key -> NOT blocked (grep exits 2, treated as no match): fails OPEN. Staged content is scanned (staged fake + clean working file -> blocked; staged clean + dirty working file -> passes). >50MB file blocked (checks the working file, not the staged blob: cosmetic). `--no-verify` is recorded nowhere (only the Claude hook "ask" writes a ledger row, and only when the hook fires); no server-side check except gitleaks in CI.

## Table 2: Claude PreToolUse hooks (JSON on stdin; CLAUDE_PROJECT_DIR=scratch; detached HEAD)
Full 60-row run: /tmp/setup_review/scr/t3.out (kept). Summary:
| Command | pre-tool-use.sh | publish_guard.py |
|---|---|---|
| git push origin main / HEAD:main / +HEAD:refs/heads/main / -C /x push origin main / origin :main / "HEAD:main" / refs/heads/x:refs/heads/main / main:main / HEAD:master / GIT_DIR=.. / --no-pager | BLOCK | allow (not its job) |
| git push --force / --no-verify | BLOCK | allow |
| git -c core.hooksPath=/dev/null commit; git config core.hooksPath x | BLOCK | allow |
| gh api -X PUT .../pulls/1/merge (also --method, -f merge_method, flag after path); gh pr merge 1 (--squash, --auto); gh pr close | BLOCK | allow |
| gh api -X DELETE .../git/refs/heads/main | BLOCK | allow |
| gh api -X DELETE .../git/refs/heads/x (feature branch) | allow (by design) | allow |
| gh api -X PUT .../contents/f.md | BLOCK | allow |
| curl -X POST https://api.alpaca.markets/v2/orders | BLOCK | allow |
| inside bash -c "..." ; heredoc; after && ; after newline; xargs (both forms); eval "git pu""sh ..." | BLOCK | allow |
| `B=main; git push origin $B` | **allow** | allow |
| python3 -c "import subprocess ... push main" | **allow** | allow |
| sh -c "$(echo <base64> \| base64 -d)" | **allow** | allow |
| `git push origin $(git branch --show-current)` | allow (fine on a branch) | allow |
| gh api graphql ... mergePullRequest | **allow** | allow |
| git update-ref refs/heads/main; git push --repo=origin main | **allow** | allow |
| git config agentteam.allowMainPush true (switches off the pre-push main block); git remote set-url | **allow** | allow |
| gh repo delete o/r --yes | **allow** (not matched) | allow |
| git commit --no-verify | ASK | allow |
| git push origin HEAD / feature/x / -u origin fix/x; bash scripts/ship.sh "t"; gh pr create; gh pr view | allow (needed) | allow |
| hf jobs run; wrangler deploy | ASK | allow |
| bad JSON / empty stdin | allow (exit 0) | allow (exit 0): fails OPEN on bad JSON |

Merge workflow: every typed merge is blocked (gh pr merge in all forms, REST PUT .../merge, merges via main's ref and contents PUT). The only merge path left is scripts/ship.sh, which makes its own REST PUT inside a script (the hook cannot see it). So Albert's "Claude merges its own PRs" rule still works through ship.sh, not through typed calls. Typed REST/graphql variants outside the patterns (graphql) still work: documented as a speed bump in the header (honest).

### Publishing: connector tool names (publish_guard.py, 30 tested)
Blocked: vidiq_video_upload, vidiq_update_video, vidiq_social_post_publish, vidiq_instagram_publish_reel, vidiq_social_post_schedule, vidiq_youtube_comment_reply, vidiq_upload_thumbnail, vidiq_cross_post, vidiq_share_post, Nexlev create_video, youtube videos_insert, x tweet.
NOT caught (allowed): **vidiq_publish** (bare), **vidiq_tiktok_publish**, **vidiq_set_title**, **vidiq_social_account_disconnect**, vidiq_video_edit, vidiq_create_clip, mcp__x__send_message ("send" needs an OBJECT word), and every generate_* tool: vidiq_generate_video, vidiq_ai_video_generate, vidiq_generate_image, vidiq_generate_thumbnail, vidiq_thumbnail_generate, Nexlev generate_thumbnail (generate is in the READ set on purpose: paid media is allowed up to the $1 rule, but nothing here checks cost). Cause: block needs WRITE word AND an OBJECT word, or WRITE word AND a server matching youtube/tiktok/instagram/facebook/twitter/threads/bluesky/social; "vidIQ" and "Nexlev" match neither.

## Findings
REAL
- R1 (medium) pre-commit exits 0 on a commit that stages only renamed files: `STAGED=$(git diff --cached --name-only --diff-filter=ACM)` drops R entries, `[ -z "$STAGED" ] && exit 0` skips secrets, syntax, size, forbidden-file checks. Proof: `git mv .claude/CLAUDE.md x.md; append AIza fake; git add; bash .githooks/pre-commit; echo $?` -> 0. Same line existed at base. Fix: `--diff-filter=ACMR` (and run the diff-based secret scan before the early exit).
- R2 (medium) A bad regex in .githooks/secret-patterns.txt turns the scan off silently: pre-commit:14 `grep -Eqf` exits 2, the `if` reads it as no match (same in pre-tool-use.sh:73, check_repo). Proof: pattern `AIza[0-9` + AIza fake -> commit passes. Fix: `grep -Eqf "$PATTERNS" /dev/null; [ $? -eq 2 ] && fail closed` at the top of each reader (and a test).
- R3 (medium) The list misses the shapes actually in this workspace: unquoted `NAME=value` for Kie.ai (KIE_API_KEY), Cloudflare image key (CU_IMG_KEY), Alpaca secret, Polygon, Telegram, `?key=`, and OpenAI sk-proj-. SECRETS.md names Kie.ai and Cloudflare as the live keys, so the list guards Google/HF/GitHub best and these two least. The ledger mask has the same gap (unquoted Cloudflare/Polygon values pass unmasked). Fix: add `sk-proj-[A-Za-z0-9_-]{20,}`, `[A-Za-z0-9_]*(KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*[:=] *[A-Za-z0-9_+/=.-]{24,}` (unquoted), `[?&](api_?)?key=[A-Za-z0-9_-]{20,}`, `[0-9]{8,10}:[A-Za-z0-9_-]{35}`; watch false alarms on hashes (require the NAME= prefix).
- R4 (medium) publish_guard lets a bare publish/upload/schedule tool through (vidiq_publish, vidiq_tiktok_publish, set_title). Fix in judge_connector: for any non-INTERNAL server, block when words & {'publish','upload','schedule','tweet','post'} (no OBJECT needed); and add exact-name deny rules to settings.json (those work even when hooks do not fire).
- R5 (low) scripts/handoff.sh:50 keeps its own older regex (no AIza, ya29, xai, sb_secret...), and scripts/state.py has a third copy; HANDOFF_BUNDLE.md is pasted to other LLMs, so a leak there leaves the repo. Builder listed it for another builder. Fix: `grep -Eqf .githooks/secret-patterns.txt "$OUT"`.

safe-but-noted
- N1 tests/ is excluded from the whole pre-commit scan (builder says "tests build fakes at run time"); .gitleaks.toml only allowlists tests/test_hooks.sh. A real key in any tests/ file passes the local hook (CI gitleaks catches the families it knows). Fix: exclude only tests/test_hooks.sh.
- N2 Binary files are not scanned by the hook (git shows no text). CI gitleaks does read them.
- N3 .gitleaks.toml does NOT read the shared list: it adds two hand-copied rules (xai, AIza) on top of gitleaks defaults. The "one list feeds .gitleaks.toml" claim is wrong; it is a two-rule copy (drift risk). Lib.sh, pre-tool-use.sh, package_skill.sh, check_repo.py, publish_guard.py really read the file (grep, file:line above).
- N4 sessions/ledger is NOT ignored; sessions/ledger/video-nvidia-jensen-huang.csv is tracked (2 lines, no key-shaped text). The ledger is masked before write (test: AIza, `token=`, `Bearer`, xai- masked; sha256 and commit hash untouched). Albert's own words in correction rows are saved (160 chars). sessions/logs/*.log keep command text unmasked but are git-ignored. Fix (Albert's call): ignore sessions/ledger.
- N5 The hook text patterns are a speed bump (header says so, honest). Open: graphql merge, `git update-ref`, `git push --repo=`, variables, python/base64 builders, `git config agentteam.allowMainPush true`, `.agent-team.yaml allow_main_push`, `gh repo delete`. Cheap fix for the config one: block `agentteam.allowMainPush` and `allow_main_push` edits.
- N6 ship.sh trusts the "validate-agent-team" run on the head SHA; that run uses the PR's own validate.yml and tests/check_repo.py, so a branch that edits them can make itself green. ship.sh pins merge to the SHA (good). Fix: refuse (or print a loud line) when the branch changes .github/workflows/validate.yml, .githooks/, tests/check_repo.py or scripts/ship.sh.
- N7 learn.yml: AI gets Read/Write/Edit/Glob/Grep, git add/commit/switch/status/diff, `git push -u origin learning/:*`, `gh pr create:*`, skill_lint, learn.py, `bash tests/test_hooks.sh`; token contents+pull-requests+issues write. It cannot merge. Two soft spots: the push rule is a prefix, so `git push -u origin learning/x HEAD:main` also matches (main has no protection); Write + running tests/test_hooks.sh lets it run edited code with the Anthropic key in env. Input is retro/queue files already on main (not PR text), so steering needs a merged file. Fix: drop issues:write when a key is present, or accept.
- N8 claude-review.yml: pull_request trigger (not _target), contents read, pull-requests write, id-token write (OIDC for the action); no allowed-tools list (action defaults, comment-only); PR title/body/diff can steer the review text (comment only); it loads .claude/agents/reviewer.md from the PR's own head. Warns now when no key. Harmless in effect.
- N9 secret-scan.yml downloads the gitleaks 8.21.2 tarball with curl and no checksum.
- N10 Present HF job risk (pipeline/hf_wan_launch.py:6, pipeline/voice/launch_job.py:34; not changed by this diff): `secrets={'HF_TOKEN': get_token()}` hands the local token (whole account scope) to a remote job that runs a script downloaded at run time from a shared dataset and `pip install -U` unpinned packages; a compromised dependency or dataset write can use the token. A narrower token = fine-grained, read+write on that one dataset repo only, no org or model-write scope; pin packages and the image digest.
- N11 test_hooks.sh d6276c1 history hit on the AWS pattern is a fake in tests (AKIA... test string); history has no real key by prefix search (below).

cosmetic
- C1 tests/test_machinery_workflows.py blocklist misses `github.ref_name`, `github.actor`, `github.event.pull_request.head.repo.*` in run scripts (test caught head.ref, did not catch ref_name) and has no check for pull_request_target / issue_comment (adding pull_request_target to claude-review.yml still printed "all good"). No workflow uses them now. Fix: fail on any `${{` in run: except matrix./env./steps./secrets.
- C2 sync-to-projects.yml has no permissions block (inherits repo default); add `permissions: { contents: read }`. `${{ matrix.repo }}` in its run is a static list (safe).
- C3 pre-commit size check reads the working file not the staged blob.

## Part 4: protections loosened or removed at base?
None removed. Replaced lines: old inline regex -> shared list (superset; old list's ghp_ covered by gh[opusr]_), old force/main-push greps -> stronger normalised versions, ledger writes now masked. settings.json, .claude/CLAUDE.md, AGENTS.md NOT edited (git diff --stat empty for all three). pre-push now also runs the repo test (clean copy). Added: HANDOFF_BUNDLE.md and .env.*/*.pem/*.key/secrets/ to the forbidden list.
Proposed settings.json lines (fix_D.md "Albert decides"):
- ask `Bash(gh api:*)`: right idea; ship.sh's own gh calls run inside a script so it is unaffected; typed read calls would prompt (friction only).
- ask `Bash(gh pr merge:*)`: harmless but redundant (the hook blocks it first, exit 2 beats ask); if hooks do not fire (14 Dec) it stops a typed merge, ship.sh still works.
- ask `Bash(git config:*)`: right (covers core.hooksPath and agentteam.allowMainPush); prompts on every `git config user.*` typed call.
- deny `git push --no-verify:*`, `--mirror`, `--delete`: correct but only matches when the flag comes straight after `push` (`git push origin x --no-verify` slips past), so they back up the hook only partly. Same weakness as the existing `git push --force:*`.
- narrow python/python3/node to scripts/*, pipeline/*, tests/*, pytest: right direction; it would break `python3 -c`, `python3 -m pytest`, `python3 channel/...` and root-level tools, giving prompts instead. Add `Bash(python3 -m pytest:*)` and any other tool folders used; it still cannot stop a script that does harm.
- deny exact vidIQ/YouTube write tools by name: the strongest line (works when hooks do not fire); names must be exact or it silently does nothing: take the names from the live tool list, and include the uncaught ones above.

## Part 5: workflows
- No `${{ github.* }}` or `${{ inputs.* }}` is inside any `run:` (yaml-parsed all 8): only `${{ matrix.repo }}` in sync-to-projects (static). archive-session passes branch and PR number through env; its charset guard skips odd names. delete-merged-branches passes inputs through env.
- No pull_request_target, no issue_comment, no workflow_run anywhere.
- permissions: archive contents write (needed: pushes to main with GITHUB_TOKEN); claude-review contents read, pull-requests write, id-token write (needed); delete-merged contents write (needed, manual only); health contents read, issues write (least); learn contents/pull-requests/issues write (issues only for the no-key path); secret-scan, validate read (least); sync-to-projects none set (see C2).
- Third-party actions, none pinned to a SHA (builder could not pin): actions/checkout@v6 (all 8 workflows), gitleaks/gitleaks-action@v2 (validate.yml), anthropics/claude-code-action@v1 (claude-review.yml, learn.yml). Also a curl'd gitleaks binary (N9) and `pip install -r requirements-agent-team.txt` (pyyaml>=6.0, jsonschema>=4.0: ranges, not pins). For Albert to pin: look up each tag's commit SHA on GitHub.
- health.yml gives six secrets only on schedule, dispatch and push to main (never on PRs).

## Part 7: history and ignores
Branch list (215 remote-tracking refs, 336 commits) searched with `git log --all -G` for each of the 15 patterns plus AIza and sk-proj: only hits are the pattern/test/hook files that name the prefixes (state.py, test_hooks.sh fake AKIA in d6276c1, 2eae4d8 files). No real-key-shaped text found. `git ls-files | grep -iE "env$|token|secret|bundle"` -> .claude/commands/handoff-bundle.md, .githooks/secret-patterns.txt, .github/workflows/secret-scan.yml, integrations/SECRETS.md (names only; .env.example is the allowed file). .gitignore: HANDOFF_BUNDLE.md, .env, .env.*, *.pem, *.key, secrets/, .mcp.json, settings.local.json, media (mp4 mov wav mp3 onnx bin), content/*/voice, render, clips: confirmed. No .env/.pem/.key/bundle ever added in history.

## Part 8: integrations/SECRETS.md
Names and places only, no values. Restore table: HF recorded, Cloudflare/Kie.ai/Gemini marked NO recorded path, vidIQ/NexLev connector sign-in, Actions secrets "Albert checks". Says chat-pasted Kie.ai and Gemini keys must be rotated (Rules table and "Albert decides"). Says no YouTube credential exists in the workspace. Small inaccuracy: rule 1 says handoff.sh blocks key shapes (true only with its older list, R5), and the claim that .gitleaks.toml uses "the one list" is in the diff notes not in this file. The RUNBOOK line citing the HF restore is in RUNBOOK.md:10, OK.

## Part 9: tests, and weakening one guard per test
- `bash tests/test_hooks.sh`: 123 ok, 0 FAIL, "ALL PASSED" (88 s). `python3 tests/test_machinery_workflows.py`: all good.
- Weakened copies (each run through test_hooks.sh): removed main-push block -> 6 FAIL; removed pre-commit fail-closed line -> 1 FAIL; ledger mask removed in lib.sh and publish_guard -> 2 FAIL; gh pr merge pattern broken -> 1 FAIL. All four caught.
- Workflow test: head.ref in run -> caught; pre-push repo-test line removed -> caught; ref_name/actor in run -> NOT caught; pull_request_target -> NOT caught (C1).

## What I ran
pre-commit against 25 built fakes + 5 own-file and 4 hash/base64 false-alarm commits + missing/bad pattern file + staged vs working + rename + 50MB + binary; lib.sh mask_secrets with fake lines; 60 Bash commands and 30 connector names through both hooks via stdin JSON; diffs against base; yaml parse of all workflows; history search; test suites and four weakenings.
## What I did not check
Whether the actions run on GitHub (no network use); the real list of vidIQ/Nexlev tool names (names above are plausible guesses); that the GitHub secrets exist; ship.sh against live GitHub (another reviewer); gitleaks itself (not installed; CI behaviour read from config only); pipeline job code beyond the two launchers; repo_ci.sh/check_repo internals beyond the key scan line.

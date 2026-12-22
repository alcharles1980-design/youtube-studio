# Running several agents without clashes (added 22 Dec 2026)

Albert, 21 Dec 2026 23:58 ET: "ensure that we set up the use of parallel agents in the best way possible for us, and that we do not cause more problems or clashes or errors or continuous loops of problems".

**The rule:** many may read; one writer per worktree and per file area; one ship at a time; one orchestrator. The tool is `python3 scripts/agents.py` (state in `.git/agents/`, never committed).

## The chat (orchestrator)
1. Before starting agents: `python3 scripts/agents.py lead` (again every 30 minutes; a commit also counts).
2. For each writer: `python3 scripts/agents.py register ID --role builder --parent SESSION --worktree DIR --area PATH ...` then tell it "your id is ID; put `AGENT_ID=ID` before every git commit". Readers add `--read-only`.
3. While anything is registered, your own commits and ships say who you are: `AGENT_ID=main git commit ...`, `AGENT_ID=main bash scripts/ship.sh "<title>"`.
4. A report: `agents.py report ID FILE`. A status line may cite only what `agents.py evidence` prints, and it is "reported, not verified" until you have checked it.
5. When an agent ends: `agents.py done ID`. When you end: `agents.py done main`.

## A sub-agent
Commit only in your own worktree, only inside your leased paths (`agents.py lease ID PATH` to take more). Record pages (session files, retros, BOARD, STATE) are always allowed. Refused? Stop and report; do not rename yourself. Never ship. Long job: `agents.py heartbeat ID` at least every 30 minutes.

## Scheduled jobs and wake-ups
A wake inside the chat's own session is `main`. Any other job takes `agents.py lead <its-own-name>` first; exit 3 means someone else is working, so it only reports. It runs `done <name>` at the end.

## Shipping
- A fresh reviewer (not the builder) writes a report that names the commit and has the line `Verdict: PASS`. Record it: `AGENT_ID=main python3 scripts/agents.py reviewed BRANCH REPORT COMMIT`.
- `ship.sh` refuses when code changed after that commit (record pages and main merged in do not count). `--no-review-check "why, in words"` goes into the log and the pull request.
- One ship lock for all worktrees. A ship cut off with its pull request open keeps its turn 90 minutes: `bash scripts/ship.sh --resume`. Stuck: `agents.py ship-release --force "why"`.

## Restarts
After a reboot every agent shows STALE. Resume it (its next commit or `heartbeat` brings it back, unless someone else took its place) or close it with `done`. `agents.py list` and `agents.py check` show the state.

## What this does NOT stop
- A separate clone (a fresh cloud session such as the overnight engine, another machine, a GitHub runner) cannot see the registry or the ship lock. Keep the overnight engine off until that is solved.
- The GitHub job `archive-session` still pushes to main after a merged pull request (Actions may not open pull requests here).
- A worktree on an older branch has the old hook and the old ship.sh until it merges main.
- `git commit --no-verify`, `git merge`, `git cherry-pick`, `git rebase`, or a wrong `AGENT_ID` get past the hook. It catches mistakes, not intent.
- Nothing here limits memory or how many heavy jobs run: that is the heavy-job lock (branch ops/quality-system).

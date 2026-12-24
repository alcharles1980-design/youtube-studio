# Running several agents without clashes (added 22 Dec 2026)

Albert, 21 Dec 2026 23:58 ET: "ensure that we set up the use of parallel agents in the best way possible for us, and that we do not cause more problems or clashes or errors or continuous loops of problems".

**The rule:** many may read; one writer per worktree and per file area; one ship at a time; one orchestrator. The tool is `python3 scripts/agents.py` (state in `.git/agents/`, never committed).

## The chat (orchestrator)
1. Your name is your own: `python3 scripts/agents.py whoami` (`main-<folder>-xxxx`, one per chat folder). Before starting agents: `python3 scripts/agents.py lead` (again every 30 minutes; a commit also counts).
2. For each writer: `python3 scripts/agents.py register ID --role builder --parent YOUR-ID --worktree DIR --area PATH ...` (`--worktree` is required and is never the chat's own folder; with no `--area` it may commit record pages only), then tell it "your id is ID; put `AGENT_ID=ID` before every git commit". Readers add `--read-only`.
3. While agents are live, your own commits and ships say who you are: `AGENT_ID=<your id> git commit ...`, `AGENT_ID=<your id> bash scripts/ship.sh "<title>"`. Use the id `lead` printed, whatever folder you are in.
4. A report: `agents.py report ID FILE`. A status line may cite only what `agents.py evidence` prints, and it is "reported, not verified" until you have checked it.
5. When an agent ends: `agents.py done ID`. When you end: `agents.py done <your id>`. It frees only your own lease. An agent is closed by itself, whoever started it, or the lead; anyone else needs `--force "why"` (logged), and a sub-agent can close only itself. While a builder is open, its folder's chat id is not a chat: it cannot lead, review, ship or commit.

## A sub-agent
Commit only in your own worktree, only inside your leased paths (`agents.py lease ID PATH` to take more). Record pages (session files, retros, BOARD, STATE, the lessons index and cards, `learning/carried/`, CURRENT_RULES, saved reviews in `docs/reviews/`, and lines added at the end of `ops/fix_rounds.csv`) are always allowed. Refused? Stop and report; do not rename yourself. Never ship, never `lead`, never register others. Long job: `agents.py heartbeat ID` at least every 30 minutes.

## Scheduled jobs and wake-ups
A wake inside the chat's own session uses that chat's id. Any other job takes `agents.py lead <its-own-name>` first; exit 3 means someone else leads, so it only reports. It runs `done <name>` at the end. A lead stops a second orchestrator and other named actors' ships; with no agents live it blocks nobody's ordinary commit or ship.

## Shipping
- A fresh reviewer (not the builder, not started by the builder) writes a report that names the commit and has the exact line `Verdict: PASS`, with nothing else on it. A report that also says FIX FIRST anywhere, or `REAL findings:` above 0, is refused. Record it: `AGENT_ID=<your id> python3 scripts/agents.py reviewed BRANCH REPORT COMMIT`.
- `ship.sh` refuses when code changed after that commit. Record pages and a clean merge of main do not count (Albert, 23 Dec 2026: no new review when no code file changed on both sides); APPROVALS, schema files and video status pages do, and so does a DECISIONS line written after the review.
- Merge main with `bash scripts/merge_main.sh` (a builder may; its merge commit needs no lease). What it will not merge is merged by hand with git, then `bash scripts/merge_main.sh --verify`. During such a hand merge of main the lease check lets through only a path that is exactly main's (same content and mode, where main changed it, with MERGE_HEAD on main's first-parent line) and a line file holding main's lines then the branch's own; anything else, a page changed on both sides such as MEMORY.md included, needs its lease. Several reviewed branches: `bash scripts/ship_train.sh` (the orchestrator).
- Small low-risk change: `ship.sh --review-after` ships before its review, one debt at a time, only for the short allow list; records and plain docs need no review; a debt over 24 hours stops every ship (docs/SHIPPING.md). A commit made while it is checking stops it before the push. `--no-review-check "why, in words"` goes into the log and the pull request.
- One ship lock for all worktrees. A ship cut off with its pull request open keeps its turn 90 minutes: `bash scripts/ship.sh --resume`.

## Getting unstuck
- **Ship queue held and nothing is shipping** (cut off, hung, restarted): `python3 scripts/agents.py ship-release --force "why, in words"`. It is logged. A ship that was in fact still running stops before it merges.
- **A chat or job that ended still holds the lead:** wait 30 minutes, or `python3 scripts/agents.py done <its id> --force "why, in words"`.
- **A finished agent still shows:** `agents.py done ID`.
- **"agents_live.json is damaged":** check no agent is running, then delete that file in `.git/agents/`.

## Restarts
After a reboot every agent shows STALE. Resume it (its next commit or `heartbeat` brings it back, unless someone else took its place) or close it with `done`. `agents.py list` and `agents.py check` show the state.

## What this does NOT stop
- A separate clone (a fresh cloud session such as the overnight engine, another machine, a GitHub runner) cannot see the registry or the ship lock. Keep the overnight engine off until that is solved.
- The GitHub job `archive-session` still pushes to main after a merged pull request (Actions may not open pull requests here).
- A worktree on an older branch has the old hook and the old ship.sh until it merges main.
- `git commit --no-verify`, `git merge`, `git cherry-pick`, `git rebase`, a wrong `AGENT_ID`, or a builder that registers a "reviewer" without giving any name get past. It catches mistakes, not intent.
- The orchestrator may commit inside a builder's folder; wait for the builder to finish first.
- Nothing here limits memory or how many heavy jobs run: that is the heavy-job lock (branch ops/quality-system).

# Running several agents without clashes (added 22 Dec 2026)

Albert, 21 Dec 2026 23:58 ET: "ensure that we set up the use of parallel agents in the best way possible for us, and that we do not cause more problems or clashes or errors or continuous loops of problems".

**The rule:** many may read; one writer per worktree and per file area; one ship at a time; one orchestrator. The tool is `python3 scripts/agents.py` (state in `.git/agents/`, never committed).

## The chat (orchestrator)
1. Your name is your own: `python3 scripts/agents.py whoami` (`main-<folder>-xxxx`, one per chat folder). Before starting agents: `python3 scripts/agents.py lead` (again every 30 minutes; a commit also counts).
2. For each writer: `python3 scripts/agents.py register ID --role builder --parent YOUR-ID --worktree DIR --area PATH ...` (`--worktree` is required and is never the chat's own folder; with no `--area` it may commit record pages only), then tell it "your id is ID; put `AGENT_ID=ID` before every git commit". Readers add `--read-only`.
3. While agents are live, your own commits and ships say who you are: `AGENT_ID=<your id> git commit ...`, `AGENT_ID=<your id> bash scripts/ship.sh "<title>"`. Use the id `lead` printed, whatever folder you are in.
4. A report: `agents.py report ID FILE`. A status line may cite only what `agents.py evidence` prints, and it is "reported, not verified" until you have checked it.
5. When an agent ends: `agents.py done ID`. When you end: `agents.py done <your id>`. It frees only your own lease. An agent is closed by itself, whoever started it, or the lead; anyone else needs `--force "why"` (logged), and a sub-agent can close only itself. While a builder is open, its folder's chat id is not a chat: it cannot lead, review, ship or commit.
6. Stop only a process you started, by its process number. Never `pkill` or `killall` by name: it reaches every other agent's work (P119, 30 Dec 2026).

## A sub-agent
Commit only in your own worktree, only inside your leased paths (`agents.py lease ID PATH` to take more). Record pages (session files, retros, BOARD, STATE, the lessons index and cards, CURRENT_RULES, saved reviews in `docs/reviews/`, and lines added at the end of `ops/fix_rounds.csv`) are always allowed. Refused? Stop and report; do not rename yourself. Never ship, never `lead`, never register others. Long job: `agents.py heartbeat ID` at least every 30 minutes.

## Merging main (changed 25 Dec 2026)
A merge of main that you commit yourself (after a conflict, or after `git merge --no-commit`) is checked by its RESULT against main's version, file by file:
- **No lease needed:** a file that ends up exactly as main has it, whoever holds it (except the review-round log, below); and your branch's earlier work in files main did not change.
- **Lease needed:** a file that ends up different from main's version AND that either this commit changes (a conflict resolved by hand, a file both sides changed that git merged, anything you edit, add or delete while merging) or that main changed since your branch left it. So keeping your own version of a file main edited, deleting a file main added, or keeping a file main deleted needs the lease: it undoes main's change.
- **The review-round log `ops/fix_rounds.csv`** (rows are only ever added) needs no lease in a merge when it ends up as main's copy followed by your own rows: main's rows first, every row your branch had still there. Dropping or moving main's rows, losing one of yours, or keeping the file after main deleted it needs the lease. In any other commit: lines added at the end need none.
- **The record pages** (`sessions/`, `learning/retros/`, `content/BOARD.md`, the generated pages, `docs/reviews/`) never need a lease, in a merge too: the hook does not notice main's change to one of them being dropped. So it was before this change.

Before this, such a commit needed every file main had changed, so one builder's lease blocked everyone's merge (problem P1).
- It counts as a merge of main only when it merges ONE commit that is a version main itself had (on the first-parent line of `origin/main`, so `git fetch origin main` first) and that your branch does not have yet. Everything else keeps the full rule, every file the commit changes: a merge of another branch (also one that was shipped and is inside main), of several branches at once, of a local main that was never pushed, of a history with nothing shared with your branch, with no `origin/main` here, or when the merge state cannot be read.
- Every other commit keeps the full rule. A refused lease still refuses the commit: take the lease (`agents.py lease ID PATH`), read its answer, and commit only when it said "holds".
- A merge that git commits by itself (no conflict) runs no hook, as before.
The table of cases: `tests/test_agents_merge_lease.py`.

## Scheduled jobs and wake-ups
A wake inside the chat's own session uses that chat's id. Any other job takes `agents.py lead <its-own-name>` first; exit 3 means someone else leads, so it only reports. It runs `done <name>` at the end. A lead stops a second orchestrator and other named actors' ships; with no agents live it blocks nobody's ordinary commit or ship.

## Shipping
- Before asking for a review, the builder runs `python3 scripts/ready_for_review.py` (it ends "READY FOR REVIEW ...") and the cloud suite on the pushed commit (`docs/SHIPPING.md`, "At a push, and before a review").
- A fresh reviewer (not the builder, not started by the builder) writes a report that names the commit and has the exact line `Verdict: PASS`, with nothing else on it. A report that also says FIX FIRST anywhere, or `REAL findings:` above 0, is refused. Record it: `AGENT_ID=<your id> python3 scripts/agents.py reviewed BRANCH REPORT COMMIT`.
- `ship.sh` refuses when code changed after that commit. Record pages and main merged in do not count; DECISIONS, APPROVALS, schema files and video status pages do. A commit made while it is checking stops it before the push. `--no-review-check "why, in words"` goes into the log and the pull request.
- One ship lock for all worktrees. A ship cut off with its pull request open keeps its turn 90 minutes: `bash scripts/ship.sh --resume`.

## Getting unstuck
- **Ship queue held and nothing is shipping** (cut off, hung, restarted): `python3 scripts/agents.py ship-release --force "why, in words"`. It is logged. A ship that was in fact still running stops before it merges.
- **A chat or job that ended still holds the lead:** wait 30 minutes, or `python3 scripts/agents.py done <its id> --force "why, in words"`.
- **A finished agent still shows:** `agents.py done ID`.
- **"agents_live.json is damaged":** check no agent is running, then delete that file in `.git/agents/`.

## Restarts
- **Commit and push after every step or chapter, not at the end** (31 Dec 2026): eight restarts that day; at 21:37 ET nothing was lost because each helper had pushed its last step. The chat puts this line in every brief.
- At most three helpers at once, and never two long test runs at once (the machine ran out of memory).
- "main-... is not registered" on a commit after a restart: run `python3 scripts/agents.py lead` from the main work copy.
After a reboot every agent shows STALE. Resume it (its next commit or `heartbeat` brings it back, unless someone else took its place) or close it with `done`. `agents.py list` and `agents.py check` show the state.

## What this does NOT stop
- A separate clone (a fresh cloud session such as the overnight engine, another machine, a GitHub runner) cannot see the registry or the ship lock. Keep the overnight engine off until that is solved.
- The GitHub job `archive-session` still pushes to main after a merged pull request (Actions may not open pull requests here).
- A worktree on an older branch has the old hook and the old ship.sh until it merges main.
- `git commit --no-verify`, `git merge`, `git cherry-pick`, `git rebase`, a wrong `AGENT_ID`, or a builder that registers a "reviewer" without giving any name get past. It catches mistakes, not intent.
- The orchestrator may commit inside a builder's folder; wait for the builder to finish first.
- Nothing here limits memory or how many heavy jobs run: that is the heavy-job lock (branch ops/quality-system).

## Who signs a commit (30 Dec 2026, P124, P127)
- A specialist's files (`script.md`, `claims.yaml`, `visuals/*.py`) carry `Agent: <owner>`. A general helper signs
  `Agent: helper`, only on commits with none of those files. Nobody signs with another agent's name.
- An agent without a shell (story-editor): `python3 scripts/commit_for.py <agent> <paths> -m "..."` commits its own files
  under its name, with a `Committed-by:` line. Who owns which file is `ops/file_owners.tsv` (the hook's refusal reads it too).

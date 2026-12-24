# After a review passes: one command (23 Dec 2026)

```
bash scripts/after_pass.sh <report file> --task "<one line>" --agent <specialist in evals/levels.yaml> \
     [--area <area>] [--gotcha "..."]... [--went-well "..."] [--commit <reviewed sha>] [--dry-run]
```

It checks everything first (nothing is written if a check refuses), then: saves and logs the report, records it with
`agents.py reviewed`, writes the retro, runs `learn.py` and the generators listed in `ship.sh`, runs the hand-off check,
pushes, and prints `READY TO SHIP <branch> <commit>`. It never ships or merges. Stopped or killed? Run the same command again.

The push runs whatever pre-push hook this clone uses. With the old hook (the full local test) that is 15 to 40 minutes;
the script waits up to 45.

## What the report needs
- First line `Area: <area>` from `ops/fix_areas.yaml` (or pass `--area`).
- `REAL findings: 0` or a findings table with no REAL row.
- Exactly one verdict line: `Verdict: PASS`.
- It names the reviewed commit. If it names more than one commit of the branch, pass `--commit`.
- No rule id in the text (say it in words). A finding's own name in the first cell of a table, or `<report>:<id>`, is fine.

## Who can run it
Whoever `agents.py reviewed` accepts. A builder that is still registered is refused, under any name. While agents are live
that means the chat that holds the lead (`python3 scripts/agents.py lead`, from its own folder), run inside the builder's work copy:
`AGENT_ID=<that chat's id> bash scripts/after_pass.sh ...`.

## The ready queue (for a ship train)
`$(git rev-parse --git-common-dir)/ready_to_ship`: one line `READY TO SHIP <branch> <full commit>`, only ever appended.
The last line of a branch counts. A reader must check that the branch is still at that commit and that the commit is not
already on main.

## Who still needs main
`bash scripts/main_moved.sh` lists every work copy that lacks main's head, how far behind it is and whether a merge would
conflict. Read-only. Exit 0 all current, 1 some behind, 2 cannot tell (`--offline` trusts the local `origin/main`).

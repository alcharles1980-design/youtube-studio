# After a review passes: one command (23 Dec 2026)

```
bash scripts/after_pass.sh <report file> --task "<one line>" --agent <specialist in evals/levels.yaml> \
     [--area <area>] [--gotcha "..."]... [--went-well "..."] [--commit <reviewed sha>] \
     [--change <id>] [--work-copy <path>] [--dry-run]
```

It checks everything first (nothing is written if a check refuses), then: saves and logs the report, records it with
`agents.py reviewed`, writes the retro, runs `learn.py` and the generators listed in `ship.sh`, runs the hand-off check,
pushes, and prints `READY TO SHIP <branch> <commit>`. It never ships or merges. Stopped or killed? Run the same command again.
Exit 0 ready, 1 refused or failed, 2 a check could not run, 3 only the recording is left (for the main chat).

The push runs whatever pre-push hook this clone uses. With the old hook (the full local test) that is 15 to 40 minutes;
the script waits up to 45.

## What the report needs
- First line `Area: <area>` from `ops/fix_areas.yaml` (or pass `--area`).
- `REAL findings: 0` or a findings table with no REAL row.
- Exactly one verdict line: `Verdict: PASS`.
- It names the reviewed commit. If it names more than one commit of the branch, pass `--commit`.
- No rule id in the text (say it in words). A finding's own name in the first cell of a table, or `<report>:<id>`, is fine.

## Main first
If main added lines to an append-only file (cost rows, the review log) that the branch lacks, the push hook would refuse the
record commits. The script says so before writing anything: `git merge origin/main`, then run it again.

## Proof of green
It refuses without one of the two proofs, for HEAD (before its own commits) or for the reviewed commit: a passed Hugging Face
suite (`WORK/cloud_checks/checks/<sha>/suite/result.json`) on the same tree, or on an ancestor after which only record and generated
files changed (the list in `scripts/green.py`, the same as `reviewable.sh`), or a green GitHub `validate-agent-team` run on the
commit. The rule is `scripts/green.py` (`python3 scripts/green.py <sha>`).

## Who can run it
`agents.py reviewed` decides who may record a review, and a builder may not record its own.
- **The builder** runs it in its own work copy: everything is done except the recording. It exits 3 and prints the exact
  command for the main chat.
- **The main chat** runs that command from its own folder (`--work-copy <path>`). After the builder's run nothing needs
  committing. To do every step from outside, the chat must hold the lead (`python3 scripts/agents.py lead`), or the
  commit check refuses.

`--change <id>` is passed to `review.py save` once that tool takes it (then it is required).

## The ready queue (for a ship train)
`$(git rev-parse --git-common-dir)/ready_to_ship`: one line `READY TO SHIP <branch> <full commit>`, only ever appended.
The last line of a branch counts. A reader must check that the branch is still at that commit and that the commit is not
already on main.

## Who still needs main
`bash scripts/main_moved.sh` lists every work copy that lacks main's head, how far behind it is and whether a merge would
conflict. Read-only. Exit 0 all current, 1 some behind, 2 cannot tell (`--offline` trusts the local `origin/main`).

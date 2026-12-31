# After a review passes: one command (23 Dec 2026)

```
bash scripts/after_pass.sh <report file> --task "<one line>" --agent <a card name in .claude/agents> \
     [--area <area>] [--gotcha "..."]... [--went-well "..."] [--commit <reviewed sha>] \
     [--change <id>] [--work-copy <path>] [--new-area "<name>: [path patterns]"] [--dry-run]
```

It checks everything first (nothing is written if a check refuses), then: saves and logs the report, records it with
`agents.py reviewed`, writes the retro, fills the empty lines of the session page (`state.py fill`), runs `learn.py` and the generators listed in `ship.sh`, runs the hand-off check,
pushes, and prints `READY TO SHIP <branch> <commit>`. It never ships or merges. Stopped or killed? Run the same command again.
A refusal lists every blocking fault it can find in one run, each with the command that fixes it (30 Dec 2026).
A general agent's card (builder, integrator ...) is accepted for tooling work; its retro is filed under coach.
Exit 0 ready, 1 refused or failed, 2 a check could not run, 3 only the recording is left (for the main chat).

The push runs the pre-push hook: static checks, one to two minutes.

## What the report needs
- First line `Area: <area>` from `ops/fix_areas.yaml` (or pass `--area`).
- `REAL findings: 0` or a findings table with no REAL row.
- Exactly one verdict line: `Verdict: PASS`.
- It names the reviewed commit. If it names more than one commit of the branch, pass `--commit`.
- No id of our rules, flaws or lessons in the text (say it in words; the refusal quotes the line). A finding's own name in the first cell of a table, or `<report>:<id>`, is fine.

## A new fix area
When no file of the change is in any area of `ops/fix_areas.yaml`, `--new-area "<name>: [path patterns]"` adds the line in
the same step. The patterns may match only files new on the branch. Such a pure addition needs no new review and does not
make `ship.sh` ask for `--checks-changed`; any other edit of that file still does.

A stale branch on GitHub that is not the one being shipped does not stop it (30 Dec 2026, P128): a `WARNING` line gives the
command that records why the branch waits.

## Main first
If main added lines to an append-only file (cost rows, the review log) that the branch lacks, the push hook would refuse the
record commits. The script says so before writing anything: `bash scripts/merge_main.sh`, then run it again.

**Better: run `bash scripts/merge_main.sh` BEFORE the review** (30 Dec 2026). It joins the logs (main's rows first), rebuilds the
generated pages, and, run after a review, says whether a new look is needed.

If the head commit carries the skip-tests mark, this command adds one plain commit on top (`ship.sh`'s `--prepare` and a real
ship do the same); no older commit is changed.

## The tests
This command does not ask whether the tests passed (29 Dec 2026: the proof it wanted, one Hugging Face suite file, is no longer written by
anything, so it would have refused every review). `ship.sh` merges only when GitHub's run of the exact commit is green.

It notes (in its output and in the commit that saves the review) whether `python3 scripts/ready_for_review.py` had said READY of the reviewed
commit. A no stops nothing: the review stands.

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

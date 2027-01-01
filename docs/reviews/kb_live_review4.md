Area: review-gates
Reviewed: 98131e47ed6d6ab37968f8438677010b847511ab
REAL findings: 1
Verdict: FIX FIRST

Delta `git diff 9634da91..HEAD`, run in a throwaway clone under /tmp/r4 with throwaway repos for the lesson cases.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| r4-1 | REAL | scripts/kb.py `KB.__init__` (lesson pieces) | `find` and `before` still serve a reopened lesson's old closed state. Learn and lock on work/b, commit, branch work/z-later, learn the same words. With a new `--fix`, both rows are served: "OPEN ... bolt the door twice" and "held by: channel/RULES.md ... shut it". Without a new `--fix`, the only row `find` returned said "closed" (held by), while `open` listed the lesson. The index reads each file on its own and never joins by `t`. r3-1 fixed `all_lessons` only. | Before `self.alias` in `KB.__init__`: `cur = {i: pieces('x.jsonl', 'lesson', json.dumps(r))[0][2] for i, (_, r) in all_lessons().items()}; have = {r['body'] for r in self.rows.values()}`, then delete each row with `r['kind'] == 'lesson' and cur.get(r['body'].split()[0]) in have - {r['body']}`. Tried in the clone: one OPEN row from both copies, tests/test_kb.py passes. Test: in the later-branch case, assert `find` shows OPEN and no "held by". |
| r4-2 | safe-but-noted | scripts/kb.py `all_lessons` | Two rows that both lack `t`, for one id in two files, still join by file name (recurrence in a file sorting first reads closed). No lesson id in the current work copies sits in two file names, and new rows carry `t`. | None needed. |
| r4-3 | safe-but-noted | channel/SCRIPT_FLAWS.md:188 | Until this branch reaches origin/main, `find` and the card still serve main's old unmarked line ("5 scored rounds"), and the old "at most 3" AGENT_STANDARDS row. | Merge. With origin/main moved to HEAD in the clone, both are gone. |

## The checks
1. **r3-1:** fixed for `open`, `open --here`, `lock --once` and `handoff_check.check_lessons`, with the later file sorting before and after the first. The `lock --once` row has `by` empty. A lesson filed without `t` and closed with `t` reads closed, then open when it comes back. Legacy closed row plus a newer `t` row reads open in both name orders.
2. **Commands:** `learn`, `lock`, `open`, `open --here` and `check_lessons` work. `find` on lessons: see r4-1. tests/test_kb.py passes on HEAD. The full suite was not run.
3. **r3-2:** with origin/main at HEAD, SCRIPT_FLAWS.md:188 is NOT IN FORCE in `find`, and the scriptwriter card no longer serves it (the only "5 scored rounds" left on the card quotes the round-3 finding). Albert's quote is word for word. Today, before the merge, see r4-3.

Nothing was edited or committed in the work copy.

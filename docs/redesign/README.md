# Redesign specs (rule Q4)
A frozen area needs `<area>.md` (goal, non-goals, invariants, states, failure cases, what is removed) and `<area>.review.md`, written by a fresh reviewer, with these lines:

    Reviewer: <who>
    Spec sha256: <from: python3 scripts/fix_rounds.py spec-sha <area>>
    Redesign verdict: APPROVE

Add `REAL findings: 0`, then `python3 scripts/review.py save code docs/redesign/<area>.review.md --area <area>`, then `python3 scripts/fix_rounds.py redesign <area>`, commit, ship. The only other way out is Albert's recorded word: new words of his that say thaw and name the area, `python3 scripts/approve.py record --thaw <area> --words "..." --source "..."`, then `fix_rounds.py thaw <area>`.

Added 23 Dec 2026 (Albert, 22:09 ET): rounds are counted per change, not per area, and a change freezes after 5 failed fix rounds. `<area>` above is an area the frozen change was reviewed in (the message at the limit names it). Run `fix_rounds.py redesign <area> --change <name>` on the frozen change's own branch, once for each area its open failed rounds named (the message lists them): the row names the change it thaws, and no other change's count moves. At the limit the change takes no commit at all except records and these redesign documents. It never has to wait for Albert.

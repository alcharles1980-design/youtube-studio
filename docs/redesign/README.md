# Redesign specs (rule Q4)
A frozen area needs `<area>.md` (goal, non-goals, invariants, states, failure cases, what is removed) and `<area>.review.md`, written by a fresh reviewer, with these lines:

    Reviewer: <who>
    Spec sha256: <from: python3 scripts/fix_rounds.py spec-sha <area>>
    Redesign verdict: APPROVE

Add `REAL findings: 0`, then `python3 scripts/review.py save code docs/redesign/<area>.review.md --area <area>`, then `python3 scripts/fix_rounds.py redesign <area>`, commit, ship. The only other way out is Albert's recorded word: new words of his that say thaw and name the area, `python3 scripts/approve.py record --thaw <area> --words "..." --source "..."`, then `fix_rounds.py thaw <area>`.

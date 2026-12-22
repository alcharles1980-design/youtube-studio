# Redesign specs (rule Q4)
A frozen area needs `<area>.md` (goal, non-goals, invariants, states, failure cases, what is removed) and `<area>.review.md`, written by a fresh reviewer, with these lines:

    Reviewer: <who>
    Spec sha256: <from: python3 scripts/fix_rounds.py spec-sha <area>>
    Redesign verdict: APPROVE

Then `python3 scripts/fix_rounds.py redesign <area>`, commit, ship.

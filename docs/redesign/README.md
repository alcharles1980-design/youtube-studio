# Redesign specs (rule Q4)
A change frozen at the limit needs, for each area its open failed rounds named, `<area>.md` (goal, non-goals, invariants, states, failure cases, what is removed) and an approval `<change>-<n>.review.md`, written by a fresh reviewer (a new number each time; a kept approval is never overwritten), with these lines:

    Reviewer: <who>
    Spec sha256: <from: python3 scripts/fix_rounds.py spec-sha <area>>
    Redesign verdict: APPROVE

Add `REAL findings: 0`, then `python3 scripts/review.py save code docs/redesign/<change>-<n>.review.md --area <area>`, then `python3 scripts/fix_rounds.py redesign <area> --change <change>`, commit, ship. The only other way out is Albert's recorded word: new words of his that say thaw and name the area, `python3 scripts/approve.py record --thaw <area> --words "..." --source "..."`, then `python3 scripts/fix_rounds.py thaw <area> --change <change>`.

Added 23 Dec 2026 (Albert, 22:09 ET): rounds are counted per change, not per area, and a change freezes after 5 failed fix rounds. At the limit the change takes no commit at all except records and these redesign documents. It never has to wait for Albert.

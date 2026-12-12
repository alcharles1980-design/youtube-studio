---
name: retro
description: Write the end-of-task retro that feeds the learning loop (skills used and how they did, gotchas, repeatable procedures, Albert's corrections, guardrail ideas). Use after EVERY task, when the Stop hook asks for a retro, or when Albert says retro, lessons learned or what did we learn.
version: 1.0.0
last_verified: 2026-12-09
---
# Task retro

## Steps
1. List every skill used. For each one: `ok`, `fail` (it gave a wrong or incomplete result) or `deviated` (you had to step outside it). For fail or deviated, give the lesson and the concrete fix to the skill.
2. Gotchas: anything that cost time and would cost time again (an API quirk, a data trap, a tool limit). One line each, specific.
3. Procedures: any multi-step sequence done by hand that could be repeated. Give it a stable name, so repeats count up.
4. Corrections: anything Albert corrected, in his own words. These are the highest-value lessons.
5. Guardrail ideas: a mistake that a hook or rule could prevent.
6. Scope: `general` if the lesson applies in any repo, so it flows back to the template.
7. Run: `python scripts/retro.py …`, then `python scripts/learn.py`. Fix any urgent items it reports.

## Good vs weak
- Weak: "Data issues." Good: "Alpaca options trades: `start=` is required; without it you get 0 rows and no error."
- Weak: "pattern-scan ok-ish." Good: `--skill pattern-scan:deviated:"no weekly-bar step":"add weekly bars before the trendline pass"`

## Gotchas
- An empty retro ("nothing learned") is allowed only for tiny tasks. Still record the skills used, so usage stats stay true.
- Never put secrets or key values in a retro. The retro is committed.

Area: cloud gate core (attacker B: false green)
REAL findings: 4
Reviewed: 46255c75734f03baca35543ebb7a5eec52740e65

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| B1 | REAL | False green, live code: a changed test file whose tests sit in a class (unittest or pytest style) with no runner, or that only mentions `__main__` in a comment, runs 0 tests, yet gate says PASS "all 1 files green 10 times", exit 0 (body was `assert 0`) | `cd /home/claude/scratch_core_rev_b/w && python3 ../e.py` | pipeline/cloud_gate.py:316 |
| B2 | REAL | Test gap: weakening `unknown else` to `unknown and broken else` keeps all three files green, and gate then says PASS with 4 runs of 10 | `cd /home/claude/scratch_core_rev_b/y46 && python3 ../p46.py` | pipeline/cloud_gate.py:350 |
| B3 | REAL | Test gap: `AMRT` to `AM` stays green, and a renamed test that is red 10 of 10 is then dropped: PASS | `cd /home/claude/scratch_core_rev_b && bash ren.sh y42` | pipeline/cloud_gate.py:57 |
| B4 | REAL | Test gap in outcome(): `if bad` to `if bad and not result.get('ok')` stays green; a cut step is then PASS | `cd /home/claude/scratch_core_rev_b/y3 && python3 ../p46.py` | pipeline/cloud_checks.py:374 |

Preliminary: remaining checks still running.
Verdict: FAIL

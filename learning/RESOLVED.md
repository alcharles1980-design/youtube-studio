# Resolved lessons: corrections and gotchas already turned into a rule, hook or skill step

learn.py stops counting these. Format: `- <the lesson text> :: <where it was fixed> :: <date>`

- V13 :: pipeline/qa/join_check.py (gap and pitch step at every hook join, WARN only until Albert sets the standard; in scripts/pre_albert.py --opening) and tests/test_join_check.py cases join-jump, join-short, join-glide; tests/test_pre_albert.py (the join_check line) :: 2026-12-15
- PL69 :: the setup review of 14-15 Dec 2026 (research/process/2026-12-14_setup_review/): a repeated flaw id blocks the end of a session (tests/test_learn_flow.py), every content agent reads its lesson card first (tests/test_agents_cards.py), reviews and their rounds go through scripts/review.py (tests/test_review_flow.py, tests/test_gate_decision.py), main only through scripts/ship.sh on green (tests/test_machinery_ship.py), generated state (tests/test_state_generated.py) :: 2026-12-15
- PL69 :: tests/test_lessons_inbox.py (every PILOT_LESSONS row from 70 on has an INBOX row, a line in channel/CHECKLIST.md or content/_template/status.md, and a guard; Albert asked on 16 Dec 2026 whether mistakes are filed as we go) with the six full-cut rows 70-75 and their checks (tests/test_pipeline_render_guard.py, tests/test_pipeline_plan_holds.py, tests/test_pipeline_voice_tools.py) :: 2026-12-17
- NEW:18144ef586b2 :: not a repeated mistake: Albert changed the round limit twice on 18 Dec 2026 (5, then 7); the limit is one number in ops/engine.json pinned by tests/test_engine_gate4.py :: 2026-12-18

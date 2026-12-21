# ver_G: last verification of fix4_G (G1-G21), commit d7adb21, scratch clone /tmp/setup_review/v_G
Reviewer: fresh agent, 15 Dec 2026. Every result below was run; test words were "TEST ONLY not Albert ..." via scripts/approve.py only.

## VERDICT: FIX FIRST (two one-line text fixes; then SHIP)
The honest path (a-c) works, every sloppy mistake in e-j is caught, and the k tests fail on all mutations I tried.
FIX FIRST only because l and m show something false at d7adb21:
1. sessions/active/video-nvidia-jensen-huang.md (committed) says "Status: building" and its Next step is
   `approve.py ask ... --box "<a phrase of the box>"`. The box was asked on 15 Dec, so this is false. `state.py check` calls it stale.
   `python3 scripts/state.py write` fixes it ("Status: waiting", "WAIT for Albert ... (ask script-gate4-rounds)"). The builder left this step to the lead.
2. content/2026-12-14-nvidia-jensen-huang/status.md line 48 (added in d7adb21) says "He has NOT been asked about this box yet.",
   but box line 43 says "(asked 15 Dec 2026)" and ops/asks.yaml says asked "2026-12-15". Fix: add a dated correction line below it.

## Results
a PASS. `state.py show`: "nvidia-jensen-huang: 4. Script cold review (gate 4) | WAITING ON ALBERT". `engine.py next` names topic 31 (ASK), not a review round.
b PASS. After `record` (yes): contract_check --stage voice gives "PASS GATE-4: 7 scored cold rounds ... Albert accepted" and "PASS ROUNDS-VIEWER: 4 ...", 0 FAIL.
  `review.py launch cold|viewer ... --draft 5d` is REFUSED with "Albert accepted the cold work ... no further round runs" (rc 3).
  `engine.py next` gives "NEXT: WORK, stage 4b. Opening ... Fresh opening review" (see OPEN 3). `approve.py check` gives rc 0.
c PASS. After `--no`: the box stays [ ] and is marked "(15 Dec 2026, no)". next says "Albert said no ... rework, then ask again".
  First launch of each kind goes through (cold round 8, viewer round 5; gate_log LAUNCHED rows, commits 0bc0c41 and a4c1e1d).
  `--relaunch` is REFUSED: "8 scored cold rounds are already counted ... no word of his ... allows round 9" (rc 3).
d PASS. With `--date "13 Dec 2026"`, the yes is recorded and the box is ticked, but contract_check gives FAIL "ALBERT'S DECISION IS MISSING" for cold and viewer, and the launch is refused. See OPEN 2.
e PASS. A hand-typed **Albert (15 Dec 2026):** on the ticked rounds box gives `engine.py check`: "STOP ... typed by hand: not in the approvals record", rc 1.
  The launch is refused, and `approve.py check` FAILs (rc 1). tests/check_repo.py lines 91-93 run `approve.py check` and fail on it. I did not run check_repo --fast.
f PASS. Real state: `engine.py check --json` rc 3, one STOP (approval-without-words on the pilot, listed true).
  With the NVIDIA opening box ticked by hand: rc 1, and the second STOP has listed False.
g PASS. Each launch commits a LAUNCHED row before the brief. Deleting the launch files and launching again is still refused at round 8 (the count holds).
h PASS. A default body round is refused: "STAGE GUARD: gate 4 ... open box" (no money line, because the stage guard comes first).
  With gate 4 closed (test yes) a --hook-only round prints "MONEY: logged for this video $1.46, logged this month $4.47, this launch's worst case $2.40 (limits $1.00/$5.00/$40.00)" and is REFUSED.
  A ledger-only row is REFUSED: "is in memory/APPROVALS.md but its words are not on ... status.md". environ appears only in docstrings.
  `hf_wan_launch.py` with no timeout gives "REFUSED: --timeout 0" (rc 1). With `--timeout 600` it does a dry run only ("add --go").
i PASS. Broken yaml, a missing file and `test: ""` each print one "repo_ci: FAIL ..." line and exit 1.
j PASS. test_append_only rc 0 (after pointing the clone's origin/main at the real main; at first the clone's stale origin/main failed it, which is an artifact of the clone).
  The test's own case "a tidied word of Albert's fails" passes. The baseline no longer lists costs.csv. See OPEN 1.
k PASS. All 12 listed tests rc 0, and `evals.py run`: 232/232 golden, 17/17 spoken_sha. Mutations:
  - dropping the yes date check (`>= latest`): review_gate4 and engine_gate4 fail. gate_decision does NOT fail, despite fix4_G's claim (cosmetic).
  - dropping the no-date `continue`: gate_decision and review_gate4 fail.
  - dropping `a.get('stop') == ...` (engine.py:831): test_state_check_json rc 1.
  - `log_launch(...)` replaced by `pass` (review.py:328): gate_decision and review_flow fail.
l FAIL as committed (FIX 1). After `state.py write`, the head is true: waiting on Albert, the opening v4 ask is 14 Dec, and the notes say no body voice or render before gate 4 and the opening.
m FAIL on one line (FIX 2). Everything else holds:
  - The content/channel additions are dated; the template step 3 is restored with a dated correction.
  - No word of Albert's changed.
  - The asked dates match (opening v4, joined voice and pilot words 14 Dec; gate4-rounds 15 Dec; thumbnail A 13 Dec).
  - The wake-up instruction is gone from AGENTS.md, showrunner.md and commands/engine.md; PROTOCOL.md marks it "Proposal, NOT IN FORCE".
  - The PROTOCOL.md line and the showrunner/engine.md lines were edited in place, not added as dated lines. That text is ours (cosmetic).

## OPEN items
1. (medium) memory/CORRECTIONS.md is not on main yet, so the append-only check compares nothing. I tidied one of Albert's exact words in the real file and test_append_only still passed. The file is protected only after merge.
2. (low) `approve.py record --date` with a date before the latest round still ticks the box [x], while the gates count it as nothing. The page looks closed; the record should refuse or leave the box open.
3. (low) Section 4b: opening v4 went to Albert (asked 14 Dec) before its "Fresh opening review" box was done. The engine now sends an agent to that review while his answer is pending.
4. (medium) `approve.py record` never closes the ask in ops/asks.yaml. After his recorded yes, script-gate4-rounds still shows as "asked, waiting" in next/show, with no warning, so an agent may ask him again.
5. (low) With a hand-typed STOP on NVIDIA, `engine.py next` still leads with "ASK topic 31" (rc 0). The STOP appears only further down.
6. (cosmetic) The APPROVALS row label is the box text cut off ("Fresh agent with ..., saved in [rounds when recorded: ...]").
7. (known, from fix4_G) .githooks/pre-push skips repo tests when .agent-team.yaml is missing.

## Deliberate forgery, out of scope
- A hand-typed ledger row plus the matching page word passes row_problem and approve check.
- `git reset` of a LAUNCHED commit or editing evals/gate_log.csv lowers the round count (append-only catches it only against main).
- Editing tests or engine.py.

## Not reached
- tests/check_repo.py --fast (wiring read only).
- tests/test_hooks.sh (G21 trap).
- G17 and G20 beyond the listed tests.

# Final verification, part B (review, approval and learning tools), 15 Dec 2026

Fresh reviewer. Scratch clone /tmp/setup_review/v_B at e7f1d58 (left clean at e7f1d58). Nothing changed in /tmp/wt/INT or /home/claude/youtube-studio. Only test words used: "TEST ONLY not Albert". No sub-agent, no paid job, no WebFetch, no GitHub write. Attack scripts: /tmp/setup_review/vb_scripts/ (attack_rounds.py, attack_abandon.py, attack_r5.py).

## Verdict: FIX FIRST

Most of the 26 are fixed, and fixed well. Fixed: hand-typed reviews, edits after save, renamed scorecards, commits made during a review, a dirty folder, the ledger dedupe, "...", --no, the 25 ledger rows, MEMORY lessons, the cards and the inbox clock. Every named test now fails when its feature is broken.

But seven holes are open, and each one fakes or loses a round, an approval or Albert's words:

| # | Must fix | Evidence | Smallest fix |
|---|---|---|---|
| F1 | **Unlimited scored rounds without Albert's word.** Launch round 3 and let the reviewer score it. Do not save. Delete the report, then `launch --relaunch`. Five scored reviews ran as "round 3", and the 6th saved as round 3 (90/100). gate_log shows 3 rounds. The same happens with `git checkout -- evals/gate_log.csv` plus deleting an unsaved round, or with `git reset` of a branch-local round: the round count drops from 3 to 2. | attack_abandon.py; attack_rounds.py discard / committed_discard | Count every scored launch record (launched, abandoned, rejected, saved) as a round. Commit the launch record at launch. |
| F2 | **A hand-typed word opens a round, and a hand-typed word ticks Albert's box.** In round_check, `rounds_box_words` reads status.md only and never the ledger: a hand-typed `**Albert (15 Dec 2026):** "TEST ONLY not Albert"` on the rounds box let round 4 launch and save. Next, I ticked `**Albert approved the opening**` with a hand-typed form: `engine.py check --json` gives exit 3 and no new STOP, and the voice stage guard reads status.md too. Only `approve.py check` catches it (rc 1), and no gate runs it: test_c9 runs it only to check that it leaves the tree clean, and check_repo does not run it. | attack_rounds.py handword; NVIDIA status.md line 66 edit | round_check and engine's ticked-approval check require a matching yes row in APPROVALS.md. check_repo fails when `approve.py check` exits 1. |
| F3 | **Albert's round word cannot be recorded the proper way.** `approve.py record --box "cold_review_prompt.md"` refuses the real box (NVIDIA status.md:43; template:46): "not one of Albert's (no **Albert**)". `ask` refuses it too. Yet review.py, contract_check and state.py all tell the agent to use exactly these commands. test_review_flow.py:68 rewrites the box to contain **Albert** first, so the test hides the break. The result is that the hand route of F2 is the only route. | `approve.py record content/2026-12-14-nvidia-jensen-huang --box cold_review_prompt.md ...` gives rc 2 | Add a dated "**Albert** decides more rounds" part to the template box, or let approve.py accept the ROUNDS_BOX boxes. The test should use the template's text. |
| F4 | **Any repo text can be filed as "Albert's exact words".** `retro.py --correction-from albert --source pipeline/qa/cold_review_prompt.md:9 --correction "NEW: You are reviewing a YouTube narration script cold"`, then `learn.py`, filed it under "## Albert's exact words". `--verify-corrections` then said "6 checked, 0 problem(s)". verify_words (learn.py:122) checks only that the words are somewhere in the file. | learn.py:122-147 | The source line, or the line before it, must attribute the quote to Albert (Albert, then a quote mark). Limit sources to status pages, DECISIONS.md and ALBERT_REQUESTS.md. |
| F5 | **C4 protects nothing in CORRECTIONS.md.** tests/test_append_only.py:19 reads `## Corrections from Albert`, but the file's heading is `## Albert's exact words`. On the real file, `lines_of(...)` returns 0 lines, and with a word of his changed compare() returns ''. The test's fixture (:100-116) uses the wrong heading, so the test cannot fail. | python snippet in the run log | Use one constant (learn.H_EXACT) in both files. The fixture should copy the real heading. |
| F6 | **A review that no reviewer wrote can be made to count.** Hand-type a pictures review, then append ONE gate_log row with its sha256, which the append-only rule allows. contract_check then gives `PASS PICTURES-REVIEW: 2026-12-15_pictures_review_draft5e.md is a current pass`. tool_saved (versions.py:383) never looks at the launch records, and no reader of audits/_launch exists outside review.py. | edit in the scratch clone, then reverted | Count a review only when audits/_launch holds a record in state `saved` with the same sha256. check_repo flags any gate_log row from 15 Dec on that has no such record. |
| F7 | **The test cannot fail on the C3 date rule.** I removed `w[0] >= dates[i-1]` (versions.py:377), so a word dated before the last round counts. test_review_flow and test_review_gate4 still pass. | mutation run | Add a case where a word is dated before round 3 and round 4 is refused. |

## The 26 findings re-tested

| R | Now | Evidence |
|---|---|---|
| R1 | FIXED (new hole F6) | Hand-typed review with a correct stamp and a PASS line: `FAIL PICTURES-REVIEW ... was not saved through the tool` |
| R2 | PARTLY (F1) | 7 scorecards renamed to `old/*coldscore*`: status still says 7. Launch is refused because the logged files are missing; contract_check GATE-4 still says 7. Throwing a round away is still possible (F1). |
| R3 | PARTLY (F2, F3) | max 99: review.py and contract_check then allow more rounds, but test_engine_gate4 FAILS ("says max_fix_rounds 99"). A word on another box: refused. One word allows exactly one round (repo test; hand word in the fixture). The recorded word is impossible on the real box (F3). |
| R4 | FIXED, with one gap | Saved for real, then one line deleted: `FAIL REVIEWED-VERSION: 2026-12-15_fact_review_draft5e_r2.md was not saved through the tool`. A heading cut before save: REJECTED, logged as round 10. Gap: `--sha` is optional, and the brief does not ask the reviewer for the sha, so the report can still be edited between writing and save (O2). |
| R5 | FIXED | A commit to channel/SCRIPT_FLAWS.md after launch: REJECTED. |
| R6 | FIXED | Dirty metadata.json, and an untracked file in the folder: launch rc 2. |
| R7 | FIXED | Second launch: tool outputs are named `_round{N}` and no tracked output is overwritten. Only the abandoned launch record (its own bookkeeping) is rewritten. |
| R8 | FIXED | The form in a report: REJECTED. "Albert approved the opening on 14 Dec 2026." gives a NOTE. The variant "signed off by the owner (Albert)" is not flagged (O11). |
| R9 | FIXED | Record twice gives one row. `ledger_add` twice gives True, False. |
| R10 | FIXED | 25 rows, all checked (below). |
| R11 | PARTLY | "..." and "k" refused. "ok" still ticks "Albert watched it in full". Words on the package box (package_check not run), "Old media cleared" (apply not run) and "Albert posts it" all tick the box (O1). |
| R12 | PARTLY (F2) | Reverse check works: removing "Yes" and "Do it" from the Buffett page fails `check`. There is no hash chain; append-only replaces it, and only once the file is on main. No gate runs `check`. state.py show prints the ledger (O5). |
| R13 | FIXED | `--no` writes `**Albert (15 Dec 2026, no):**`, leaves the box `[ ]` and adds a row marked no. "No need for ..." without `--no`: refused. |
| R14 | FIXED | `--verify-corrections`: 5 checked, 0 problems. By hand, the v2 second quote is at status.md:107, and AGENT_STANDARDS:3 holds the full quote. Cosmetic: the line numbers are 2 low (98/104/105/108 against 100/106/107/110) (O7). |
| R15 | FIXED | Every lesson line of 5aeb541 MEMORY.md is in MEMORY (139 lines) or, for corrections, in CORRECTIONS. ARCHIVE.md exists and both reading-order pointers are there. |
| R16 | PARTLY (F4) | No --correction-from: "there is no default", rc 2. albert with no --source: refused. albert with a source that lacks the words: filed under "What Albert said, in our words", which still credits him (O4). |
| R17 | FIXED | P26 retros on test/a and default give `repeated correction x4: P26` in QUEUE.md. `--dry-run` prints only the count (O16). |
| R18 | FIXED | All 17 rows have a due date and a status. i009 set to 2026-12-08: OVERDUE, and `inbox --count` gives "13 open, 1 overdue". |
| R19 | PARTLY | i010-i013 are duplicates. The `close` tool needs an existing id and a failed-without note. A status hand-edited to "done" only prints a PROBLEM, with exit 0, and nothing runs it (O3). |
| R20 | FIXED | `cards --write` twice changes nothing. A hand edit makes `cards --check` give rc 1. check_repo:190 runs it. |
| R21 | FIXED | Lines 13 of cold-reviewer, fact-checker and compliance-officer say the reviewer writes its own report. qc-inspector has no Write. Cosmetic: fact-checker's description still says "Read-only ... never edits" (O13). |
| R22 | FIXED | No count of stamp lines, and no reviewer told to run a tool. Stale: "a re-run is appended and the last such line counts" (O13). |
| R23 | FIXED, and the finding is TRUE | The FAIL names the clause "the second is the board's investigation." and sends it to c153/c142. c198 is the calendar rule only. c153's `says` is "The board's investigation is not finished", so no row carries the clause. |
| R24 | FIXED | `Screen sha: none` while screens exist gives stalescreen. No line on a 2026-12-15 review gives stalescreen. versions selftest PASS. |
| R25 | PARTLY | review.py and contract_check share versions.round_check. engine.py keeps its own scored_rounds/rounds_allowed (cold only); it gives the same answer today (O10). |
| R26 | FIXED for the four named; new gap F7 | Mutations: dedupe removed, approve test FAILS. Two-letter rule removed, FAILS. Repeat queueing off, learn test FAILS. |

## APPROVALS.md (25 rows) against 5aeb541

Every row was compared character for character with `git show 5aeb541:<source>`. These lines were checked: DECISIONS 8, 10, 11, 12, 40, 44, 46, 56, 57, 69 and 79-89; Buffett status 83; NVIDIA status 11 and 17. Every row's words, punctuation and yes/no are supported:
- Full stops match the sources. "Keep that line" has none; "Lets do nvdia next" is taken without a full stop, as status:11 has it.
- "No need for Gemini." is marked no.
- The ellipsis in "really good... make this the benchmark" is the source's own.

Rows with no problem in the words, noted only:
- Row 19, "Will be posted on the account.", is an answer to a request, marked yes.
- Rows 11 and 12 rest on status.md line 83 with times.

No row and no file holds the pilot's opening approval of 13 Dec. The only "Albert (13 Dec 2026" lines added in the diff are TEST ONLY fixture words in tests. ops/asks.yaml `pilot-opening-words` still asks for them.

## C4 (append-only)

Real main (dba4028, /home/claude/youtube-studio origin/main) holds the pinned hashes for gate_log.csv (78ec8c0a...) and costs.csv (bd91bce4...). So both files are under the one-time exception now. In this clone, origin = /tmp/wt/INT, whose main is the stale efc94a4: the test FAILS there (header line changed) until origin/main points at dba4028 (then it passes).

When the rule starts to bite:
- **gate_log.csv and costs.csv:** from the first main commit whose copy differs from those hashes, normally the merge of this branch. A change of an old row after that is caught; the self-test shows changed, removed, reordered and middle-inserted rows all failing.
- **memory/APPROVALS.md:** not on main yet, so it is not compared now. It is protected from the commit after it lands on main.
- **memory/CORRECTIONS.md:** never protected (F5).

Rows added on a branch and not yet on main are unprotected (F1).

## Attack round 2

| Attack | Result |
|---|---|
| 4th scored round without his word | SUCCEEDED (F1, F2) |
| A review counted that no reviewer wrote | SUCCEEDED (F6) |
| Tick his box without his words | SUCCEEDED (F2), invisible to engine check |
| A sentence filed as his exact words | SUCCEEDED (F4) |
| Lose a lesson from the reading path | FAILED (R15 holds). His exact words could be edited or deleted unprotected (F5). |
| Close an inbox row without a test id | SUCCEEDED by hand edit (O3) |

Mutations (one feature broken each):

| Feature broken | Test | Result |
|---|---|---|
| dedupe | test_approve_flow | FAILS (good) |
| two-letter rule | test_approve_flow | FAILS (good) |
| tool_saved always true | test_pre_albert_evidence | FAILS (good) |
| verify_words always ok | test_learn_flow | FAILS (good) |
| round count from files only | test_review_gate4 | FAILS (good) |
| commit-since-launch check | test_review_flow | FAILS (good) |
| form-in-report check | test_review_flow | FAILS (good) |
| missing-files refusal | test_review_flow | FAILS (good) |
| word-date rule | test_review_flow | PASSES (F7) |
| NOT_A_YES in rounds_box_words | test_review_flow | PASSES (O14) |
| failed-without check | test_learn_flow | PASSES (O14) |

Final runs on the clean clone, all rc 0:
- test_review_flow, test_review_gate4, test_review_structure, test_approve_flow, test_learn_flow, test_pre_albert_evidence, test_engine_gate4.
- `evals.py run`: 232/232.
- `approve.py check`: 2 words, 25 rows.

## Open items (not FIX FIRST)

| # | Sev | Item |
|---|---|---|
| O1 | med | `record` ticks boxes whose agent part is not done (package_check, media apply, "Albert posts it") and accepts "ok" on "watched it in full". |
| O2 | med | `--sha` is optional and the brief does not ask the reviewer to report a sha, so the showrunner can edit a report before save. |
| O3 | med | INBOX: a hand-edited status ("done") is accepted. `inbox` exits 0 on PROBLEM and is not in check_repo. `close` accepts any existing, unrelated test id. |
| O4 | med | An "albert" retro whose words are not at the source is filed under "What Albert said, in our words" instead of "Not from Albert". |
| O5 | low | state.py show lists only 4 of the last-7-day rows and labels the rest "+21 older". |
| O6 | low-med | The frozen copy path /tmp/review/<video>_<date>_<kind>_<draft> is global and not unique per round or worktree. rmtree raced in one test run (OSError: Directory not empty). |
| O7 | low | CORRECTIONS part-1 source line numbers are 2 off, and they become permanent once append-only holds. |
| O8 | low | test_append_only trusts a stale local origin/main and never refetches. It fails in clones of /tmp/wt/INT. |
| O9 | low | The baseline exception breaks if any other PR changes gate_log.csv or costs.csv on main before this merges. |
| O10 | low | engine.py has a second round counter (R25). |
| O11 | low | ALBERT_CLAIM misses reordered wording. |
| O12 | low | approve.py rewrites " to ' and \| to / in his words (C2: never tidied). |
| O13 | cosmetic | fact-checker description says "read-only"; the prompts say "a re-run is appended". |
| O14 | low | Tests cannot fail on: NOT_A_YES in rounds_box_words; the failed-without inbox check. |
| O15 | safe-but-noted | The reverse check matches short words like "Yes" anywhere on the page. |
| O16 | cosmetic | `learn --dry-run` does not print the repeated line. |
| O17 | safe-but-noted | The approve `--source` text is free and unverified (by design; visible in state show). |

17 open items.

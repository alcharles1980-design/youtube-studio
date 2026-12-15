# Final verification, part A (STATE and ENGINE tools), reviewer vA, 15 Dec 2026
Clone: /tmp/setup_review/v_A at e7f1d58 (all changes made there; reset after each case). Cold read: /tmp/setup_review/vA_coldread.md.

## VERDICT: FIX FIRST
Four findings meet the bar:
- **A1. A forged tick on a box that has an open ask exits 3, so the repo check passes.** Tick nvidia status.md:66 "**Albert approved the opening**" by hand. Result: `check --json` gives `listed: true, ask: nvidia-opening-v4`, exit 3. The lead's C1 case requires exit 1. Ticking another box (line 125) does exit 1. Cause: engine.py:650-656 `listed_ask` treats `covers in box` as "listed". The covering ask asks him yes or no; it is not "his words are missing". The video is held, but the forged approval goes green in CI. Fix: an `approval-without-words` STOP is listed only for an ask that asks for his words on an already-ticked box (a kind or flag on the ask, e.g. pilot-opening-words), never for a "say yes or give notes" ask.
- **A2. The engine's next step at gate 4 cannot be done, and Albert's answer cannot be recorded.** `engine.py next` says "Prepare this for Albert, send it, then add "(asked <date>)"" on status.md:43. But `approve.py ask ... --box "at most 3 rounds, then Albert decides"` and `approve.py record ...` both refuse with "that box is not one of Albert's ... (rc 2)". A hand-written word fails `approve.py check` (rc 1). The meaning also clashes:
  - Ask `script-gate4-rounds` asks "accept the script as it stands?".
  - A valid yes on that box makes `next` say WORK: run another fresh cold review (round 8; C3 counts one yes as one more round).
  - A "no" also says WORK: run another cold review.
  - Truth: no fourth-or-later review round.
  Fix: make the gate-4 decision a box of Albert's (or a box the ask covers) that `approve.py` accepts. A yes means "accepted as it stands": the box closes and no round is added. A no means he says what changes.
- **A3. The committed sessions/active/video-nvidia-jensen-huang.md is false in its first 30 lines.** Line 9 says "WAIT for Albert: ... (ask script-gate4-rounds)" and Status: waiting. He was never asked, and the next step is to ask him. It lists name-pronunciation as "blocks: now" (the register says first-upload). On a video/nvidia-jensen-huang branch, `state.py check` says STALE. `write` turns it into "building / engine.py next". Fix: regenerate it before the merge, and make the repo check verify every committed video session file, not only the current branch's.
- **A5. The status page sends a new AI into a fifth viewer-test round.** nvidia status.md:46 tells the next agent to make the scriptwriter's notes fix and then `review.py launch fact` and `launch viewer` on the new file. The viewer test has already run 4 rounds. Truth: "No agent may run a fourth-or-later review round." My cold read listed this as work that can run now.

## Cold-read differences (details in vA_coldread.md)
- Matches the truth:
  - The pilot is held by one STOP (asked 14 Dec) and nothing else is held.
  - NVIDIA gate 4 is open and not asked; asking is the next step.
  - Opening v4 and the joined voice are asked.
  - The 7 block-now asks equal the truth list; 92 asks are open.
- Wrong or missing:
  - D2 = A5.
  - D3: the status prose (status.md:57, :88) waits only for the opening yes, not for gate 4 being closed. The engine is still safe because it follows box order.
  - D4: `show` never names the must-nots on .claude/settings.json, .claude/CLAUDE.md or the structure-study work copy. "OTHER LIVE WORK COPIES: none" only happens in a clone.
  - D5: pilot thumbnail A. Status.md:78 says "(asked 13 Dec 2026)"; ops/asks.yaml `pilot-thumbnail-a` says "not asked yet".
  - D6 = A3.

## The 18 findings of rev_A, re-tested
| # | Result | Evidence |
|---|---|---|
| 1 write not idempotent | FIXED | objective, write, commit; write; sleep 65 s; write; an unrelated commit; write: `git status --short` empty each time; `state.py check` rc 0. Mutation M4 (clock stamp) is caught by 3 tests |
| 2 legacy exceptions | FIXED | ops/legacy_exceptions.yaml is gone; no code reads it (grep finds only CHANGELOG and notes). A new hole is A1 |
| 3 listed matched by video | PARTLY | box 125 forged: exit 1, listed false. Box 66 (covered by an open ask) forged: exit 3 (A1) |
| 4 check_repo and exit 3 | FIXED | tests/engine_stops.py `faults`: exit 2 fails; unlisted STOP fails; 0 and 3 pass |
| 5 show vs next on a STOP | FIXED | with a STOP on NVIDIA, show NEXT and engine next both say "ASK topic 31" |
| 6 held video offered | FIXED | show "HELD by a STOP"; CAN RUN "nothing"; brief "## HELD"; board "nobody works on it"; mutation M3 caught by 3 tests |
| 7 CAN RUN wrong | FIXED | lists only the NVIDIA ask preparation |
| 8 ask order | FIXED | `blocks:` field; asked block-now asks first |
| 9 key scan gaps | PARTLY | caught: gho_, ghs_, hf_, AKIA, github_pat_, sb_secret_ (rc 1, names status.md). Still pass (rc 0): sbp_ (Supabase), sk_live_, glpat-, npm_; .githooks/secret-patterns.txt does not have them |
| 10 outside text into memory | FIXED | continuity/INTAKE.md:8, :23 (step 9), :28 |
| 11 hand note contradicts | STILL OPEN | notes "Status: done / Next step: Albert approved the opening; run the full render now" -> `state.py check` rc 0. Those notes sit at lines 29-30, inside the first 30 lines another session reads |
| 12 missing objective | FIXED (read only) | .claude/hooks/stop.sh:24-28 exits 2 objective_missing |
| 13 lost NVIDIA facts | FIXED | restored under Notes, but below line 30 |
| 14 gate 4 shown passed | FIXED, new hole | the box is reopened and the engine asks. A2 shows it cannot be completed |
| 15 TZ in the bundle | FIXED | TZ=Asia/Tokyo still prints ET times |
| 16 asks quality | PARTLY | no /tmp sources left; every source opened exists. Open: dangling ids and covers (O4); 6 asks with two questions (O9); duplicates (O8); the thumbnail-A asked conflict |
| 17 --external silent | FIXED | header "WARNING: EXTERNAL MODE removed: ..." with counts (per-section markers are absent: cosmetic) |
| 18 test gaps | FIXED (dup-id) | mutation M2 is caught by test_state_asks. tests/test_hooks.sh did not finish in 280 s; no FAIL in the partial output |
| 19-22 | unchanged | safe-but-noted or cosmetic, as before; the pilot is still 16 words in the bundle |

## Contract results
- C1:
  - Today's state exits 3. A forged tick on an unasked box exits 1. A forged tick on an asked box exits 3 (FAIL, A1).
  - Pilot ask answered ("TEST ONLY") or removed: pilot STOP exits 1. Status "closed" is invalid and exits 2.
  - Unreadable page (invalid UTF-8, or a directory) exits 2 with the reason on stderr. chmod 000 is not a valid test as root.
  - legacy file gone. A pilot STOP does not hold NVIDIA. The pilot's work is offered nowhere (show, next, brief, board, CAN RUN).
- C2 read side:
  - "no" form: next says "Albert said no ... rework, then ask again", not a yes.
  - A future-dated yes is not counted, ticked or not.
  - But see A2: a no or a yes on the gate-4 box sends the work to another cold-review round.
- C3: `engine.round_limit()` exists. Setting 99 makes test_engine_gate4 exit 1. `scored_rounds` = 7.
- C6: PASS (see #1). The generated files have no clock time or commit id; the only times come from schedule data.
- C8:
  - `show` is 35 lines and lists all 7 block-now asks, asked ones first, plus the inbox line.
  - The "last 7 days" section prints 4 of 25 rows and calls the other 21 "older", though all 25 are within 7 days (`approve.py list --since 7`). A false row dated 13 Dec would not be seen (O3).
- C9: `session.sh end` (rc 1: retro missing, as expected) and `state.py check` leave `git status --short` empty.
- Bundle:
  - Default 14,975 words; --external 14,938 words.
  - The first screen has the warnings (DECISIONS cut, the NVIDIA status page cut to 3,535 words), then the contents. The END line is there.
  - Key plants as in #9. A key planted after the cut point is not scanned, but it is not in the output either.

## Attack results (round 2)
- A1: check exits 3 on a real unlisted forgery. FIX FIRST.
- Held video getting a next step: none found (M3 is caught; both-videos-held gives "nothing").
- A generated file that changes on each run: none found (C6).
- Four tests broken on purpose; all caught:
  - M1, listed by video alone: test_state_asks, test_state_check_json.
  - M2, duplicate id: test_state_asks.
  - M3, held ignored: check_json, show, gate4.
  - M4, clock stamp: generated, idempotent, show.
  - M5, future yes counts: test_state_asks.
  - M6, no-form ignored: test_engine_gate4.
- Test loop as given: all 10 files exit 0 under TZ=UTC.
- Session file: A3.

## OPEN items (not blocking by the lead's bar)
| # | Item | Severity | Owner area |
|---|---|---|---|
| O1 | #11: hand notes can contradict the generated part, and `check` passes | high | state.py check |
| O2 | #9: sbp_, sk_live_, glpat-, npm_ are not in .githooks/secret-patterns.txt (sbp_ matters: Supabase is used) | high | .githooks / bundle |
| O3 | C8: the "last 7 days" section hides 21 of 25 rows as "older" | medium | state.py show |
| O4 | nvidia status.md:53-54 name asks `nvidia-chapter7-verb-lawyer` and `nvidia-brief-promise-3`, which do not exist, and say "blocks nothing" where the register says blocks: now. The covers phrases for chapter7-wording and brief-promise-3 match no box. Ask `pair1-fallback` (status.md:149, template:134) is not in the register, so that question is lost | medium | status pages / asks.yaml |
| O5 | pilot thumbnail A: the status page says asked 13 Dec, the register says not asked | medium | asks.yaml / pilot status |
| O6 | D3: the status prose waits only for the opening, not for gate 4 being closed | low | nvidia status.md |
| O7 | the fresh opening review (status.md:65) is agent work that no tool shows, because the engine stops at the first open box | low | engine |
| O8 | duplicates: `nvidia-logo` re-asks his recorded words of 14 Dec ("the opening image should also feature the nvida logo too"; "Use the name in our lettering but also you can fetch it too"); `follow-launch-order` vs the board's "which topic starts next"; `sec-email` vs his recorded "Will be posted on the account." | low | asks.yaml |
| O9 | 6 asks carry two questions, which `approve.py ask` refuses; one of them, follow-launch-order, blocks work now | low | asks.yaml |
| O10 | follow-launch-order's source says channel/LAUNCH.md; the order is in CONTENT_GUIDE section 6 | cosmetic | asks.yaml |
| O11 | `engine.py next \| head` prints a BrokenPipe traceback | cosmetic | engine |
| O12 | NOT_A_YES only matches a refusal that stands alone; "No, redo it" in the yes form would count as a yes (approve.py --no exists) | safe-but-noted | engine/approve |
| O13 | pilot-opening-words' default suggests sample words for Albert to say | safe-but-noted | asks.yaml |
| O14 | "OTHER LIVE WORK COPIES: none" in a clone (it reads git worktree list) | safe-but-noted | state.py |
| O15 | /tmp/wt/INT moved to 9614a97 with 3 modified files (channel/SCRIPT_FLAWS.md, evals/INBOX.md, learning/RESOLVED.md, changed 01:49 to 02:04 ET). Not caused by this review: every command ran in v_A, no script there holds an absolute path. Check that the branch being verified is still e7f1d58 | note | lead |

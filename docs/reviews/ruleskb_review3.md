Area: review-gates
Fresh-context review 3 of ops/rules-kb (review-2 fixes b665c227, merge 99e63845). Read-only: nothing in the repo was edited (git status clean before and after). Scratch: `git archive` of HEAD in /tmp/rv3/new and /tmp/rv3/u2, of c278a9b5 in /tmp/rv3/old; probes in /tmp/rv3/tools.
Verdict: PASS
Reviewed commit: 99e638455230c777f2dc423f5b965561475ed089
REAL findings: 0

## Results first
- U1, U2, U3 and U5 are fixed in behaviour, and each has a test. Nothing I found is a REAL defect. Ten notes follow (7 safe-but-noted, 2 cosmetic, 1 a carry-over).
- U1: PL50, KB-90257af5, P8 and P16 now show `approved: ours`. 32 groups show albert (27 live rules, which matches `coverage`). Compared with c278a9b5, 13 groups lost albert and none gained it. None of the 13 has an entry in APPROVALS or in CORRECTIONS part 1 (checked with a quote-match probe and by grep).
- U2: in a scratch copy I ran `confirm CL-0214dbfc stages=publish` (rc 0, check rc 0), then moved the box under "Before the render". `check` now gives rc 1 with "STALE CL-0214dbfc" and `meta-check` gives rc 1. `find` puts the box at stage `pictures`, so the pinned stage was dropped.
- U3: across every indexed page, the new dead-span rule retires exactly 11 lines, all in STYLE.md lines 37-66. It changes no other status in 713 groups. 9 of the 11 are right. 2 (STYLE.md:56-57, the Shorts layout numbers) are lines the heading itself says "still apply" (Z1).
- Commands, run one at a time, all exit 0: test_rules_kb (57 s; fts5 builder 0.939, review-1 set 0.900), test_rules_view, test_brief_rules, test_gate_order, test_clock_use, test_handoff_check, test_append_only, `rules.py check`, `meta-check`, `rules.py eval`, and `handoff_check.py --before-push` (HANDOFF-READY; kb ok, 249 of 427 manual).

## (a) U1 approval
- PL50, KB-90257af5, P8, P16: `show` gives `approved: ours` for all four. Test lines 147-153 cover them.
- R13 points to DECISIONS:30, "- 2026-12-13: Rule R13 (Albert): every video is punchy but flows ...". The row opens with the rule and is marked decided by Albert, and RULES.md:124 is headed "(Albert, 13 Dec 2026)". It is a genuine record that he made the decision, but it is our summary, not his verbatim words. That is the documented policy (a DECISIONS row he decided that opens "Rule Rn"), and the docs say so. The old pointer (DECISIONS:21, the SUPERSEDED Kokoro row) is gone.
- I sampled six of the rules still showing albert and read each source line. All six are his genuine words or decisions:
  - HR-6effa0e0 (AGENTS.md:50, the $3 compute limit) -> APPROVALS:41 "Update the limit to $3 going forward" (exact).
  - V13 -> APPROVALS:40 "let's go ahead and do it, and I'll see how it comes out." (answering "make joined passages the standard").
  - DL-e6911bd2 (7 rounds) -> CORRECTIONS:23 "Change the rule you can do 7 rounds without my go ahead automatically".
  - R14 -> CORRECTIONS:24 "Note an updated rule i also want the content to cover all the ways the businesses make money ...".
  - KB-129a2175 (POLICY:208) -> APPROVALS:19. The unit carries "on trial until he confirms" but ends with his later "Confirmed we can use what I said plus our research lab ...", so the line is confirmed.
  - R1-R9 -> DECISIONS:22 "Video rules R1-R9 ... mandatory" (Albert).
- The 13 rules that lost albert since c278a9b5: DL-81cb07b4 (DEC:118), F14 and F23 (DEC:33, range end-points), KB-233177ce (DEC:55), KB-90257af5, P8, P16, PL50, PL180 and R19 (DEC:119), R17 (DEC:112, a mention), V3 and V10 (DEC:26, the R10 row). None has an entry in APPROVALS or in CORRECTIONS part 1. R17 and R19 do have his exact words, but only in DECISIONS and in CORRECTIONS part 2 (Z2).
- The '?' guard blocks exactly one quote match: KB-90257af5, the intended one (probe /tmp/rv3/tools/q.py).

## (b) U2: fixed (see Results). There are no duplicate headings on any indexed page, so the theoretical gap in Z8 does not arise today.

## (c) U3: every line retired by the SUPERSEDED banner and the end marker (STYLE.md)
| line | text | right to retire? |
|---|---|---|
| 43, 46, 47 (and the short palette rows not indexed) | dark palette hexes | yes, the heading says not to use them |
| 52 | Type: Inter | yes, per the heading. Inter Black stays live in the Thumbnails section below the marker |
| 56 | Shorts 1080x1920, 30 fps. Long videos 1920x1080 | **no**: the heading says "only the Shorts layout numbers (1080x1920 ...) still apply" (Z1) |
| 57 | header strip ... caption box (y about 1650 on Shorts) | **partly no**: the heading keeps "caption box near y 1650" (Z1) |
| 59 | every number on screen sourced or labelled "example" | yes, the heading retires it, and it is live at POLICY:25 and RULES.md:43 |
| 60 | motion easing | yes |
| 61 | end card disclaimer | yes, and it is live at POLICY:24, CHECKLIST:168 and voice.md:36 |
| 64, 65 | music level, licensed music | yes per the heading, and POLICY:29 keeps the licensed-music rule live |
The end marker correctly leaves Thumbnails and the later sections live (a test asserts this). No other page has a dead span.

## (d) U5 exit codes
- Today on the SpaceX folder: scriptwriter rc 5 (held and over budget: 181 lines, 4,083 words), art-director rc 5 (162 lines, 3,806 words), voice-producer rc 1, render-engineer rc 1.
- test_brief_rules asserts the full 0/1/4/5 matrix. No script, hook or ship step calls `engine.py brief` and acts on its exit code. test_review_1217_struct only compares two rc values for equality.

## (e) Clock: fixed
`confirm` now dates records with `clock.today()` (US Eastern). No `datetime` or machine-clock use is left in rules.py or rules_kb.py, and test_clock_use passes.

## (f) U4, honesty only (retrieval quality not graded, as asked)
- `eval` labels each set: "builder set (written and tuned on by the builder)", "review 1 set (read by the builder since: NOT held out)", and "unseen set ... not written yet ... recall >= 0.9 on new questions is unproven". It never claims the target is met on new questions.
- docs/RULES_KB.md, section "How far search is proven", says the 0.9 target is unproven.
- `find` prints "RULESET <hash> | N hits" and makes no claim of being complete or authoritative.

## Findings
| id | label | finding | evidence | fix |
|---|---|---|---|---|
| Z1 | safe-but-noted | The banner rule retires STYLE.md:56-57 as `superseded`, but the heading keeps "the Shorts layout numbers (1080x1920, caption box near y 1650)" in force. No other page states those numbers, so the KB has no live line for them. Why not REAL: reference pages are never in `for` or brief lists; every display quotes the heading whole, exception included (test line 179 asserts it); Shorts are BLOCKED (QUALITY_STANDARD:118). The status field and the `coverage` count are still wrong by 2. | `find "shorts size caption box position"` -> KB-57b5b43a "[SUPERSEDED, not in force ...]"; /tmp/rv3/tools/dead.py | Before any Shorts work: append one live line after the end marker that restates the Shorts numbers, or parse an "only ... still apply" clause. |
| Z2 | safe-but-noted | Under-claim, the safe direction. R15, R16, R17 and R19 show `ours`, though his exact quotes sit in CORRECTIONS part 2 (lines 50-52 and 66, e.g. "Make this a standing rule for all videos") and in DECISIONS:112 and :119. Part 2's header says "his exact words were not saved", yet these lines quote him with times. That is a filing gap in memory, not a code bug. | grep CORRECTIONS 50-66; /tmp/rv3/old_alb.txt vs new_alb.txt | Move the sourced ones into part 1 with `retro.py --correction-from albert --source`, or ask through ops/asks.yaml. |
| Z3 | safe-but-noted | A CORRECTIONS flaw tag (written by the retro tooling, not by Albert) counts as approval of the whole group. V4 becomes albert through PL77, whose row says "our reading, not yet confirmed by ear". PL69 becomes albert through CORRECTIONS:16, a 15 Dec request about reviewing the setup. In each case his words name the flaw he complained about, so this does not claim a rule he never asked for. But review 2's "skip 'Our reading' lines" was not implemented. | `show PL77` -> V4, `approved: albert (memory/CORRECTIONS.md:21)` | Optional: show `albert (flaw reported)` apart from `albert (rule approved)`. |
| Z4 | cosmetic | docs/RULES_KB.md says "1 the video is held", but `brief` also exits 1 for "no video named" and "no step ready". | engine.py brief early returns; `brief nosuch-folder` rc 1 | Say "1 held, or nothing to brief". |
| Z5 | safe-but-noted | (U5 carry-over) Nothing acts on exit 4 or 5, and no agent card mentions them. Both SpaceX maker briefs are 5 today. | grep for brief callers | Let ship and review launch refuse on 4/5, or add `brief --part 2`. |
| Z6 | safe-but-noted | The more honest handoff label for eval ("passes its builder-read sets (not proof ...)") is the pass text of a step that only prints on failure. On success the handoff still prints "rule records and search ok". | handoff_check.py check_kb, the return line; --before-push output | Put "search: builder sets only" in the success line. |
| Z7 | safe-but-noted | The fix added the synonyms publish/upload/post and aloud/spoken/said, which match review 2's two FTS5 misses, so review 2's 12 questions are now seen too. RULES_KB.md cites only review 2's 0.83; it does not cite the coordinator's unseen 0.36 (not in the repo, and I could not verify it). `eval` prints MISS lines for the unseen set, which spends it on whoever runs eval, and when that set scores >= 0.9 it prints "(pass >= 0.9)" with no caveat. | rules_kb.py SYNONYMS diff; eval main loop | Record the latest unseen number in the doc. Print only the unseen set's score, not its misses. |
| Z8 | safe-but-noted | The review-1 set is at exactly 0.900, which is the handoff gate, so any synonym or ranking change can turn the handoff red. line_hash keys on heading text: a page with two same-named headings would hide a move between them (none today), and a move into a #### subsection is not seen, because bullets() tracks only #-### headings. | eval output; rules.line_hash | Accept and document. |
| Z9 | cosmetic | The rules_kb.py docstring still calls retrieval_heldout.json "the reviewer's" held-out set, and the constant is still named HELDOUT. | rules_kb.py lines 15 and 32 | Rename when convenient. |
| Z10 | safe-but-noted | Carry-over: U6 (test_gate_order 3b reads the live SpaceX folder), U7, U8, U9, U10 and U11 from review 2 were not in this round's scope. I did not re-test them. | review 2 | As in review 2. |

## Research grade
- The claim "rule search reaches recall@10 >= 0.9 on new questions": **D, inconclusive**, as the repo itself says.
- If the coordinator's unseen 0.36 is confirmed on a set of 20 or more questions, the claim is **E within scope**.
- It moves to C with an unseen set of 20+ questions by a non-builder that scores >= 0.9 on FTS5. It moves to B if that holds over two fresh rounds.

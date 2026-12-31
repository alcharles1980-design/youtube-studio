Reviewed: 3a9eb2edda142389783d142dd9738244dd0cee9a
Verdict: FIX FIRST
REAL findings: 3
Area: review-gates

Read only; the copy is unchanged. Everything was run in a scratch clone, now deleted. Main moving on to cb8cafaa is not counted.

In short: old words on other boxes (third review, finding-1) is closed. The opening yes (third review, finding-4) is only half closed: the opening's pictures, screen words and timings can change and his yes still stands. And the three new questions cannot be answered cleanly: his natural answer, yes or no, blocks the next commit.

| Name | Label | Where | What is wrong (reproduced) | Exact fix |
|---|---|---|---|---|
| finding-1 | REAL | scripts/approve.py:516 (`OPENING`), used at :519 and :560 | His yes on the opening rounds box survives a change of what the opening shows. The list holds script.md, hook_page.py and three voice files. On a film built from a scene file, hook_page.py only calls the builder; its own first lines say the screen words are in visuals/SCENES.yaml, and older films time the hook from voice/hook_durs.json. Reproduced with the touched test's own fixture: yes on 25 Dec, then a commit on 26 Dec to SCENES.yaml, to visuals/v5/graphics.yaml or to voice/hook_durs.json: `record-topic --box opening` exits 0 and ticks the box each time (hook_page.py alone is refused). It happens in practice: commit 032bcd74 on video/anthropic-pics changed a line of on-screen text in the hook through SCENES.yaml only, after the last hook_page.py commit. That box lets the paid body voice start. On main it is wider, but this branch claims this reader is routed. | Build the list from the picture plan too: `his_word.plan_paths(folder)` plus visuals/spec.py, visuals/scene.yaml, voice/hook_durs.json, voice/hook_punch.json and voice/hook_gaps.json, beside the five there now. Test: each of these changed after his yes is refused. The present test survives cutting the list to hook_page.py alone, so loop it over every path. |
| finding-2 | REAL | scripts/engine.py:227 (`held_elsewhere`), read by `hand_words` :209 and approve.py:338 | Answering the three new questions breaks the repo. `held_elsewhere` excuses an old word only while the box is ticked and carries no counted word. (a) He answers yes in new words: `approve.py record ... --words "Yes it did" --ask nvidia-opening-box-word` succeeds, then `approve.py check` FAILS ("Continue to Produce..." is not in the ledger) and the engine shows a typed-by-hand STOP, which no ask can list. (b) He answers no with `--no`: the same two failures, although the ask's own default says the box is then opened again. The pre-commit hook runs that check on every status page change, so the commit is refused. The same yes on main's code passes the check. Only repeating the old words with the old date and `--again` works (tried for all three: fine). | An old yes that is in the ledger for this video, but for another box, was not typed by hand. In `hand_words` and `approve.check` treat it as held whatever the box's mark and whatever else is on it; keep "typed by hand" for words in no row of this video. It still counts for nothing, because `ledger_row_for` refuses it. An unticked box that carries only such a word needs no STOP. Test: record a new-worded yes and a `--no` on the NVIDIA opening box in a copy; check passes and no typed-by-hand STOP appears. |
| finding-3 | REAL | tests/test_his_word.py:398 | The test pins the live pages: exactly one Buffett and two NVIDIA words must be held. Any answer to any of the three questions, even with the exact command the STOP prints, turns it red (reproduced). scripts/affected.py now runs this file on every status page or ledger change, so his answer cannot merge without editing a test. | Assert that the held set is a subset of those three (or that each held word is matched by an approval-without-words STOP), not equality. |
| finding-4 | pre-existing | scripts/engine.py:192 (`d >= NO_BOX_FROM`) and the comment at :172 | "An older no still reads anywhere" can wrongly PASS. The comment says such a no "approves nothing", but a no on a rounds box grants one more round. Reproduced: a no of 19 Dec recorded for a spend box, typed on the pictures rounds box, lifts 7 allowed rounds to 8, and the eighth reads ok; recorded for its own box in the same case it is refused. Main has no box match here at all, so this branch narrows it. No effect today: every video's rounds, allowance and blocks are the same with the exemption removed. Needs a problem row (none now). | Require the box for every no in `decision_words`; keep the exemption only in `hand_words` and `approve.check`. Correct the comment. |
| finding-5 | pre-existing | scripts/engine.py:550 (`video_budget`) with :501 `budget_entry` | The table's reason "same box and figure" holds only for the ticked-box half: same video, words, date and figure, in force. The other half takes a figure from ops/engine.json with any non-empty source text and no ledger row: a made-up entry gave Anthropic $39. One video's figure never reaches another, and the month budget caps it. The one real entry (SpaceX, $16) quotes his words. Needs a problem row, or a line in the spend change. | In the spend change, require a ledger row or a DECISIONS line that holds the quoted words; correct the table. |
| finding-6 | pre-existing | scripts/fix_rounds.py:209 (`thaw`) | A word typed by hand does nothing here: it needs a ledger row on the area's own thaw box, written through the DECISIONS line, naming the area, used once. What stays open is time: a thaw recorded before a freeze ends a later one. It affects code review rounds only, never a video or money. Needs a problem row (none now). | As the third review says: refuse a row older than the review that froze the area. |
| finding-7 | pre-existing | pipeline/facts/facts.py:305 | A reader not in the table: `facts keep` accepts "not graded (Albert yes 2026-12-31)" typed into `--source` as his yes; no ledger is read. Needs a problem row. | Require a ledger row for this video on a box naming that result. |
| finding-8 | safe-but-noted | pipeline/qa/monotony_gate.py:202 | Also missing from the table, and safe: same video, a box that names the voice file's own hash, a later no takes it back, so any change of the audio ends it. | Add it to the table. |
| finding-9 | safe-but-noted | pipeline/qa/his_word.py:23 (`changed_at`) | Still open from the second review and in no problem row: a plan committed on another branch before his yes and merged in after it keeps the old commit time, so his yes covers a plan he never saw. Reproduced. Several video branches do merge content from other branches. No recorded yes is affected that I found. | Also require that the paths are unchanged between the commit that added his ledger row and now. That is safer than first-parent, which would expire every yes when a video merges to main. Until then, a problem row. |
| finding-10 | cosmetic | scripts/approve.py:351; ops/asks.yaml (nvidia-opening-box-word) | The check prints "36 words ... all in memory/APPROVALS.md" under three HELD lines. The question quotes his 16 Dec words without the ending "ill review" and without a mark that they are cut. | Say "all but N held"; quote the words whole. |

## The third review's findings 1 and 4
- Finding 1: closed. A yes of any date needs a row recorded for that box. "Approved" (19 Dec) typed on a publish box reads as nothing; on its own box it reads.
- Finding 4: not closed, see finding-1. The script, hook page and report parts work.

## The table against the code
| Row | Result |
|---|---|
| contract_check: review, pictures, scene, script | True: `_accepted_after`, `pictures_accepted` and `box_yes` pass the video, the exact box and the report or plan |
| shot_kind, precheck, pictures_pack | True: all through `shot_kind.accepted` and `box_yes`, on the real folder |
| current-accepted (versions.py), pre_albert | True |
| record-topic's opening shortcut | Calls `yes_for`, but with an incomplete list: finding-1 |
| engine albert_word and hand_words, the fourth gate, approve check and close | Box match true for a yes; for an old no, finding-4 |
| Rounds count | True: counts only |
| proceed-angle and record-topic fixed boxes | True: their rows count on their own box only |
| engine video_budget | Half true: finding-5 |
| spend_guard, spend_check, launch_job | True: untouched by this branch, each has its row |
| fix_rounds thaw | True that no row exists; it needs one: finding-6 |
| pm.py, state.py, rules_kb | True: reports only |
| Not listed | monotony_gate (safe, finding-8), facts.py (finding-7) |

## The three problem rows
Accurate and open. File and line are right in each: spend_guard.py:159 and its call near 236, spend_check.py:39 and 79-83, launch_job.py:143. Pre-existing, not counted.

## The three questions in ops/asks.yaml
None is marked answered, none puts words in his mouth, all three ask openly. They were needed because the stricter rule makes three new STOPs, and an unlisted STOP makes `engine.py check` exit 1, which the handoff check refuses; listed, it exits 3. That is the normal use of the register and no video is freed by it: each box stays stopped. The fault is what happens when he answers (findings 2 and 3).

## Newly stopped boxes
`engine.py check` here against main's copy: three new STOP lines, the Buffett media box and the NVIDIA topic and opening boxes; nothing else moved. The same comparison on the five newer branches (their own pages and ledger, main's checks and then this branch's) adds no STOP for SpaceX version seven, Anthropic, Marvell, Credo or Oracle. The voice-stage contract check is identical for SpaceX, Marvell and Credo; for Oracle it printed no result lines under either version. For Anthropic one line changes, as intended: the viewer test he accepted now passes at exactly the round limit.

## Guards broken on purpose
| Guard broken | Result |
|---|---|
| Box match for an old yes | caught: test_an_old_yes_never_counts_on_a_box_it_was_not_recorded_for |
| Box match in `yes_for` | caught: test_shots_nothing_else_opens (recorded for another box) |
| Time comparison | caught: the same test (older than the picture plan) |
| Uncommitted change counts as now | caught: the same test |
| Opening shortcut made unconditional | caught: test_topic_yes.py |
| The 60 minutes | caught: test_after_an_hour_from_the_recorded_ask_the_topic_box_is_ticked_and_nothing_else |
| Opening path list cut to the hook page | NOT caught: part of finding-1 |

## Tests run, one at a time
All pass: test_his_word, test_accepted_at_limit, test_approve_flow, test_engine_drift, test_page_commands, test_proceed_angle, test_scorecard_accepted, test_topic_yes, test_scene_events, test_docs_quotes, and the clean-tree test (4 minutes). The repo check without its test files is also good. The full suite was not run.

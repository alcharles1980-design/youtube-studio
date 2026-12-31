Reviewed: ad0cfb228795a6192a16f81314788f0d44c22c59
Verdict: FIX FIRST
REAL findings: 5
Area: review-gates

HEAD contains the local origin/main, e55ef6c339ccbb58fad960908137ff30ba025a11. Read only; the copy is unchanged. Everything was run in a scratch clone, now deleted.

In short: all five findings of the second review are closed. What the branch itself routes through `yes_for` holds. The five REAL findings are readers left outside it. Findings 2, 3 and 5 are in files this branch does not touch, and are the same on main; findings 1 and 4 sit in files it does touch (on main finding 1 is wider: no box matching at all).

| Name | Label | Where | What is wrong (reproduced) | Exact fix |
|---|---|---|---|---|
| finding-1 | REAL | scripts/engine.py:173 (`BOX_FROM`) and :190 | A word dated before 20 Dec 2026 still counts on a box it was not recorded for. On the SpaceX video, "Approved" (19 Dec, the opening), "Accept" (19 Dec, the script) and "Yes" (18 Dec, the script), typed on "Albert's final yes to publish this video" or on a $30 spend box, are each read back as his word. The same trick with "1. Accept and yes" of 29 Dec is refused. `approve.py check`, the engine's typed-by-hand stop and the voice gate's section-4 boxes all use this reader. One real case stands today: line 72 of the NVIDIA page, "Albert approved the opening", rests only on the row recorded for the cold-review box. The later readers (`yes_for`, the ticked spend figure) refuse old words correctly. | Drop the date. Require `row_names_box` always, except for a closed list of the four existing placements named below (video, box start, date, words). Test: each old word copied to a publish box gives None; the repo's own pages still read. |
| finding-2 | REAL | pipeline/spend_guard.py:158-184 (`approval_problem`) and :236 | A recorded yes lets spend pass caps it did not name. (a) The box says "on this video, up to $8.50"; $8.00 is logged, a $3.00 job GOES AHEAD, to $11.00. Only the single job is compared with $8.50, so it can be repeated today and tomorrow. (b) The same yes with $39.50 of the $40 month spent also goes ahead: it never named the month. (c) Any dollar sign counts as a spend: "Albert approved the thumbnail words: the $5 trillion company" clears a $4.00 job past the video budget. No row dated today or yesterday names a dollar amount, so no money is open to this now. | Pass `vs`, `ms` and the reasons to `approval_problem`. Require the box to say "spend". When it says "on this video, up to $X", require logged + worst case <= X. Let it pass the month budget only when the box names the month. Test all three. |
| finding-3 | REAL | pipeline/qa/spend_check.py:39-55 and :79-83 | The spend check reads the page only, never the ledger, and takes a dollar amount from any box. "I like the $400 billion one" on a title box sets this video's cap to $400: a $25 total and a $25 run both pass. A word typed by hand on a $90 spend box, in no ledger, also passes. A costs row whose approver text merely contains "Albert" skips the run limit, and depth_motion.py:96 writes "agent within the $3 run limit (Albert 19 Dec...". This check runs after the money is spent, so it hides an overspend rather than starting one. | Delete `albert_spend_cap` as a source of the cap. Take the video figure from `engine.video_budget` (ledger, box and figure already matched). For a run over the limit, require a ledger row on a spend box naming at least that amount. Test: title box, hand-typed word, and the depth_motion approver text all fail. |
| finding-4 | REAL | scripts/approve.py:544 (`topic_problem`) | A reader missing from the builder's open list, and it breaks the one rule. His yes on the opening rounds box stands in for the fresh opening review through `gate_decision(...)['accepted']`, with no look at later changes. Reproduced on the template page: his yes 29 Dec at 7 rounds, then the hook page and the script replaced and committed 30 Dec: `record-topic --box opening` is still allowed. Without his yes it is refused. The opening box then lets the body voice be paid for. | Keep the shortcut only when `his_word.yes_for(folder, box, [the opening report, 'script.md', 'visuals/hook_page.py', the hook voice files])` also holds. Test: accepted before the change, refused after. |
| finding-5 | REAL | pipeline/voice/launch_job.py:143-144 (`stage_problem`) | The paid body-voice launcher reads only the tick on "Albert approved the opening", never his word. The box ticked with no word at all returns no problem. The engine reports such a tick as a stop, but the launcher does not ask the engine, and the contract check at the voice stage reads section 4, not 4b. | Also require `engine.albert_word(op[0]['text'], sp.parent.name)`. After finding-1 this needs the box's own row, so the NVIDIA page needs its correcting row first. Test: ticked without a word, and with another box's word, both refused. |
| finding-6 | safe-but-noted | scripts/fix_rounds.py:209-213 (`thaw`) | A thaw recorded before an area froze ends a later freeze. Reproduced: recorded 31 Dec, six failed rounds afterwards, frozen, thawed. Area, exact words, own box and one use are all checked. All three recorded thaws are used, so none can be spent now. | Refuse a row dated before the review that froze the area, and refuse `record --thaw` for an area that is not frozen. |
| finding-7 | safe-but-noted | scripts/pm.py:218 | The guard that keeps pm.py from calling an angle-rule tick "answered" can be removed with every touched test green: the test rewrites the expression instead of calling pm.py. The shipped code is right. | Call `pm.gather` in the test. |
| finding-8 | safe-but-noted | scripts/approve.py `proceed_angle` (`waited`) | The hour is wall-clock time. On 14 Mar 2027, 01:40 to 03:00 reads as 1:20 but is 20 real minutes. One night a year, angle and title only. | Convert both times to UTC before subtracting. |
| finding-9 | safe-but-noted | pipeline/qa/his_word.py:42 | A same-day source with two times passes on the later one: "00:30 ET, recorded 03:00 ET" passes a change made at 01:00. No recorded row has this. | Use the first dated time only. |

## The second review's five, run again
| Finding | Result at this commit |
|---|---|
| Yes recorded for another box, pictures review, later day | Closed: PICTURES-REVIEW and ROUNDS-PICTURES both FAIL |
| Cold-only yes accepts the script | Closed: refused at viewer rounds 0, 1, 6, 7 and 8 |
| Yes given before the report was saved | Closed: launched 29 Dec, yes 30 Dec 00:10, saved 01:00: FAIL |
| spec.py change does not expire his yes | Closed: refused at once, even uncommitted |
| pm.py forces a false "answered" | Closed: no warning, `close` refused, his real answer still recordable |

## Every approval dated before 20 Dec 2026
- Fifteen project-level rows (video column "youtube-studio", 11 to 14 Dec): no status page has that name, so none can satisfy a video's check.
- Buffett, 13 Dec: "Yes go ahead", "really good...", "Yes", "Do it". Only "Yes" is on a page in his form (line 88, media clearing): its label is worded differently from the row, same subject. **Placement 1.**
- NVIDIA, 14 Dec: "Angle A / Title A" is on the topic box (line 17), label worded differently, same subject. **Placement 2.** The other five rows are on no box in his form.
- NVIDIA, 16 Dec: "Continue to Produce full video version" is on its own box (line 43) and also on the opening box (line 72), which has no row. **Placement 3, the wrong box.** "The approval covers spend upto $5" is on its own box.
- SpaceX, 18 Dec: all five on their own boxes.
- SpaceX, 19 Dec: all on their own boxes, except "Go ahead and make a new better version" (a no), also written on the pictures rounds box (line 98). **Placement 4.** It opens nothing now: 15 rounds, 15 allowed, blocked for his decision.
- Can one be reused? Every yes above that is on a page or in the ledger can be typed on another box of the same video and be read by `albert_word` (finding-1). None passes `yes_for` for another box.
- For a thing changed since: the SpaceX script yes is 28 Dec and stands only through the current fact review, his own exception. The NVIDIA script reviews are current passes. No old word passes a pictures or shot-kind check.

## Every reader of his word
| Reader | Through `yes_for` | Safe, and why |
|---|---|---|
| contract_check `_accepted_after`, `pictures_accepted`, `check_scene_events`; shot_kind `accepted`; versions `current-accepted` | yes | Yes |
| pre_albert.py, precheck.py, pictures_pack.py | yes, through the above | Yes |
| contract_check `script_accepted`, `check_cold_viewer` | yes, through `_accepted_after` | Yes |
| contract_check `check_rounds`, review.py launch and standing, engine `gate_decision` and `round_check` (the rounds allowance) | no | Yes: they count rounds only, on the box's own row, per kind; whether the content is still what he saw is judged by the lines above. Old words: finding-1 |
| contract_check `check_gate4`; engine `video_state`, `hand_words`; approve.py `check` and `close` | no (`albert_word`) | Box matched from 20 Dec; not before: finding-1 |
| approve.py `topic_problem` | no | No: finding-4 |
| approve.py `record-topic`, `proceed-angle` | no | Yes: fixed boxes; their rows count on their own box only |
| launch_job.py `stage_problem` | no | Rounds part yes; opening box no: finding-5 |
| engine `_ticked` and `video_budget` (used by spend_guard, cloud_render, pm.py) | no | Yes: same video, ticked, the same figure in the ledger row's own box, not taken back |
| spend_guard `approval_problem` (voice, clips, depth, pictures launchers) | no | No: finding-2. Same video and a two-day age limit are checked |
| spend_check.py | no | No: finding-3 |
| fix_rounds.py `thaw` | no | Area, words and one use checked; time not: finding-6 |
| pm.py, engine `ask_box_warns`, state.py, rules_kb.py | no | Yes: reports only |

## proceed-angle
Right in every case tried by its tests, which I ran: sent time comes only from the recorded ask and its commit, whichever is later; 59 minutes refused, 60 accepted; uncommitted, backdated, repeated or double asks refused; a no, a not-yet or an answer already in the ledger stops it; held videos refused. It ticks the topic box only. Its row copied to the opening box counts for nothing. The ask stays open and pm.py does not call it answered. His standing acceptance of 31 Dec 01:06 ET is not in the change and nothing implies it.

## Guards broken on purpose
Nine of eleven were caught. Date and time comparison, and the box match in `yes_for`: test_shots_nothing_else_opens. Which review kind he decided, in `_accepted_after`: test_his_yes_on_the_cold_review_alone_never_accepts_the_script. The same in the rounds rule: test_his_yes_on_the_cold_rounds_never_passes_the_viewer_test. The hour: test_after_an_hour_from_the_recorded_ask_the_topic_box_is_ticked_and_nothing_else. The commit time: test_the_time_is_the_record_not_what_was_typed. Open ask after the angle rule: test_the_angle_rule_never_counts_as_his_answer_to_the_ask. Box match in the ledger reader: test_a_yes_recorded_for_another_box_passes_nothing_on_any_day. Sentence timing for a coded film: test_a_film_drawn_in_code_loses_his_yes_when_the_code_changes. Not caught: the pm.py guard (finding-7), and moving the 20 Dec date to 30 Dec (goes away with finding-1).

## Can the branch go green on GitHub
Nothing I found would stop it. tests/test_scorecard_accepted.py passes here and on main; it was red only at 1e4739f6, made red by this branch and since repaired, so the builder's open item is out of date. The six touched test files pass, run one at a time, as do test_not_yet, test_video_budget, test_r18_spend_check and test_fix_rounds. The approvals and rules checks pass. The full suite and the fail-first run were not run.

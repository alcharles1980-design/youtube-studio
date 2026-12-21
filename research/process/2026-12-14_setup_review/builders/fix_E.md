# Builder E: fix notes (14 Dec 2026 ET). Work copy /tmp/wt/E, branch fix/docs-agents. Nothing committed.

## Findings closed (review id -> change -> test)
- 07 #1, #2, table 4 (stage order): dated "Stage order" line + marker `[stage-order: 4 > 4b > 5 > 6 > 7 > 9]` in QUALITY_STANDARD, PRODUCTION_PROCESS (also: 7c inside gate 4, before Phase 2b; "step 4s" for the structure step = finding 16), TEAM (8 Opening test = 4b), FIRST_CUT (also: previews dead ref, opening box correction), PILOT_LESSONS (section 8 dead ref), CHECKLIST, ENGINE, AGENT_STANDARDS. Test: tests/test_docs_order.py (fails on /tmp/old_E: 9 problems; passes here).
- 07 #13, #9 (Albert's words): full v3 note added beside every cut copy (AGENT_STANDARDS, RULES, BENCHMARK, SCRIPT_FLAWS P27, CHECKLIST, PILOT_LESSONS); "our reading" on the 2.5 s hold (CHECKLIST:66); CHECKLIST 67 and 95 corrected (our fix / our trial V13); GROWTH:54 merged quote corrected; "11-17" marked as no saved word (CHANNEL, CONTENT_GUIDE, STRUCTURE, CHECKLIST, BENCHMARK); 4 quotes not in the saved record marked (CHANNEL:9, PILOT_LESSONS:88, SCRIPT_FLAWS F12, GROWTH:54). Test: tests/test_docs_quotes.py (old tree: 16 problems; here: 0, 4 listed as marked).
- 07 #5, #14, #20, #24, #25, N12 (numbers): one table "AGENT_STANDARDS section 5" (pass mark, rounds, pace, holds, 2.5 s, loudness, speed-up, ai_tells lists, six handoff lines, stamp lines = those printed by review.py launch, length open). Handoff "five/six" corrected in TEAM, template README, _note.md. Pace rule: "25+ in the first 45 s" is a rate (QUALITY_STANDARD 7, BENCHMARK, template); the pilot fails the 4 s gap rule (pace_check header: 6.2 s); BENCHMARK "not measured" corrected. Rounds: QS, ENGINE section 5, CHECKLIST, SCRIPT_FLAWS say review.py enforces from the fourth round.
- 06 #3 (false hook promises): dated lines under ENGINE publish-guard row, TEAM line 42, PILOT_LESSONS row 69.
- 07 table 2 dead refs: FIRST_CUT previews, RULES watchrun, PILOT_LESSONS section 8, TEAM 8, template "step 4" rival box, PP viewer_test name. DECISIONS "gate 2a" and .claude pages are not mine.
- 07 #10, #12: IDs reserved, RF-n (SCRIPT_FLAWS); one-clock rule in QUALITY_STANDARD; "15 Dec" notes in CHECKLIST, TEAM, README, _note, template.
- 07 #26 (malformed tables): noted in SCRIPT_FLAWS, columns not rewritten.
- 07 #20 (five approvals): notes in PRODUCTION_PROCESS and ENGINE 4.
- 08 G2 a-d, S4 etc.: LAUNCH section 7 (fallback if no Advanced features, pair 1, file route, analytics, triggers), LAUNCH section 1 gets financial-promotion check, trade mark box, second owner; UPLOAD template "Before upload"; PP step 19 correction; GROWTH proposal for dates; ops/FALLBACKS.md (never-tested marked).
- 10 F1-F11 (register): channel/RIGHTS.md (16 rows, lookups, voice statement proposal, 11 questions); research/licences/2026-12-14_lookups.md (copied again after the coordinator's addition); POLICY.md dated section; template boxes (platform rules, upload sheet, after-publishing re-read by the analyst agent, upload-day re-read).
- 07 matrix: channel/COVERAGE.md with the ten checks in order.
- Video 2 status: gate 4 box reopened with the seven rounds and "(asked 14 Dec 2026)"; the notes-only script fix recorded as OPEN for the scriptwriter (script.md NOT touched, sha 8a4a9d404dff unchanged); section 8 old box now a note, one approval box (4b); opening review box added; sections 5-7 stale notes; open questions for Albert: chapter 7 wording + legal read, and the reworded brief promise 3 (old/new side by side); stale lines (:39, :48, :153) marked. Pilot status: one dated line under the approval box (box unchanged).
- ENGINE section 9: what may run while Albert is away (post-mortem 7.1) in our name.
- QUALITY_STANDARD section 5 exception marked OURS, awaiting Albert's confirm-or-strike.

## Not closed, and why
- 07 #3 (GATE-4 accepts `[~]`): code (contract_check, builder). Pages say review.py enforces it; not true until it lands.
- 07 #4, #6, #15, #17, #23, finding 11 (gate_log rows): prompts, engine, evals are others' files. Matrix top ten not built.
- 07 #7 (P27 check), 08 G3/G9/G10, 10 F2 F9 F15: code.
- Length range 12-16 vs 11-17: needs Albert. Pages only mark that no saved word gives 11-17.
- The 7 older template/status mismatches (engine "lacks 6" on video 2, "lacks 26" on the pilot, was 23): the pilot's status was not synced (not asked; my new template boxes added 3).
- No test for the hook-promise lines (only dated notes).
- tests/check_repo.py now lists: missing file named in my pages: scripts/review.py, memory/APPROVALS.md (the other builders' new files; goes away when they land), and content/BOARD.md stale (not my file: run `python3 scripts/engine.py board --write`).

## For another builder
- A/B (scripts/, check_repo): make check_repo run every tests/test_*.py (the two new ones); GATE-4 must refuse a `[~]` with an agent-written reason after 3 scored rounds; `engine.py board --write` to refresh content/BOARD.md after merge. Engine: a status line "Albert decides" box (video 2 section 4) is listed as waiting; the engine may want a "needs" field.
- pipeline/publish/publish_prep.py:130-131: replace "the narrator is a synthetic voice that copies no real person" with the proposed wording in channel/RIGHTS.md ("The narration is a synthetic (AI-made) voice. We did not clone or imitate any real person's voice."), only after Albert accepts. compliance_review_prompt.md:43-44 asks a reviewer to confirm the same line.
- Four pages still say "no logos": pipeline/qa/compliance_review_prompt.md:38, .claude/agents/art-director.md:14, .claude/agents/compliance-officer.md:20, pipeline/qa/safety_check.py:182: add "unless the video's logos SOURCES.md records Albert's yes (channel/POLICY.md section E)".
- builder F: .claude/CLAUDE.md:39 and the brand skill SKILL.md:20-22 put the opening after the voice: use "4 (with viewer test) > 4b opening (hook only), Albert's yes > 5 lines > 6 pictures > 7 voice > 9 render"; the brand skill's "11 non-negotiables" vs QS's 12.
- data/sources.yaml:5, pipeline/facts/facts.py:70, data/feeds.yaml:9: placeholder contact@example.com; refuse sec.gov calls with it.
- ops/SCHEDULES.md (A): three one-off reminders after each upload (48 h, 7 d, 28 d); evals/gate_log.csv correction rows for rows 3, 5, 6, 8, 13 and "4b. Opening" label (07 finding 11); pipeline prompts: dated line "five stamp lines"/"you have no shell" (07 #4).
- memory/DECISIONS.md: record Albert's decisions that are still ours (opening-first, joined voice, pre_albert, the one form for his word); it has no row for them (N15).
- pipeline/qa/opening_check.py + visuals/hook_page.py (C): NUMBER_HOLDS; pages name it.
- pace_check.py header says opening gap rule 4 s; pilot fails it: Albert sets the band.

## Albert decides (exact questions)
1. Video 2, gate 4: accept draft 5d (87, facts PASS) after seven scored rounds, or something else? (status.md section 4, asked)
2. Chapter 7: should line 91 use the filing's own verb ("resulted in any violation")? Do you want a media lawyer's read before chapter 7 is published?
3. The brief's third promise, reworded 14 Dec: old "which two dated things will show what happens next" -> new "which two things ... (one has a date, the year-end; the other, the board's investigation, has none in any filing)". Accept?
4. One video length range: 12-16 (your saved 12 Dec decision) or 11-17 (our pages, no saved word)? May a blueprint range go outside it?
5. The pace band: the approved pilot's opening fails the new "no gap over 4 s" rule (6.2 s). Keep 4 s, or set another?
6. Confirm or strike our exception in QUALITY_STANDARD section 5 ("binding the day it is added") and the opening-first order, joined voice, pre_albert, the form for your word.
7. The pilot's v5 opening approval of 13 Dec: confirm in one line (words were never recorded; engine STOP).
8. RIGHTS.md questions 1-11 (voice statement and a clip you own, name trade mark search, NVIDIA wordmark rules, drawn likenesses and YouTube's answer, the Kie.ai picture, SEC contact address, financial-promotion country, music source, publisher).
9. LAUNCH section 7 proposals: pair that goes live first; device for the 388 MB file; reminders at 48 h, 7 d, 28 d; read-only analytics; dates proposal in GROWTH.md; second owner of the channel; a standing yes to clear stored work folders.

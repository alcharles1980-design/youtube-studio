# Builder E, round 2 (15 Dec 2026 ET). Work copy /tmp/wt/E2, branch fix2/E. Nothing committed.

Rule used: text in the repo at 5aeb541 keeps its words; a wrong old line gets a dated line under it. Text added by round 1 was rewritten or cut.

## Findings (rev_E.md numbers)
1. Commands: every command on the pages was checked with `--help` in this copy (`review.py launch|save|status`, `approve.py record|ask|check|list`, `state.py show|write|check`, `ship.sh "<title>" [--body-file F] [--no-merge]`, `NUMBER_HOLDS` in pipeline/qa/opening_check.py, pre_albert's media.json + Hugging Face refusal). Pages now say `review.py launch <cold|fact|viewer|pictures|opening> content/<folder>` and `save`; `approve.py record ... --box ... --words ...` is written once (content/_template/status.md:10; one pointer in channel/ENGINE.md §4). COVERAGE.md ends with a "Tools added since" table.
2. Voice guard: channel/RIGHTS.md "The voice statement" and row 1 text; template status.md §10 box; template UPLOAD.md "Before upload"; NVIDIA status §10 box; pilot status §10 box. All tie it to Albert answering RIGHTS question 1 (where am_fenrir came from, row 2), not to the engine licence row.
3. tests/test_docs_quotes.py rebuilt (one idea, four saved records, character for character, "..." pieces, OLD_QUOTES list with exact words). Runs as a script with no arguments and under pytest. Scratch-copy failures shown: RULES.md re-punctuated note -> Q1 FAIL (RULES.md:24); GROWTH.md "we will change those as we go." (line 54 and line 55) -> Q1 FAIL. Also: a changed AGENT_STANDARDS order and a FIRST_CUT line "Voice (8), then the opening test (9)" fail the order test.
4. Date rule: channel/QUALITY_STANDARD.md:109 (ours, awaiting Albert; US Eastern; says nothing about where he lives). Old texts restored: content/_template/handoff/_note.md, content/_template/README.md (handoff line), content/_template/status.md header; each has a dated line beside it. Ask `date-clock-us-eastern`.
5. Template: "thumbnail A" and "at most 3 rounds" restored; dated lines under each (template status.md, near §4 and §12). NVIDIA §12 says it once, under the old box.
6. Proposals marked "(ours, proposed 15 Dec 2026, awaiting Albert)": pair-1 fallback, 48 h/7 d/28 d reminders, 30/60/90 re-reads, trade mark search and second owner (LAUNCH §1, now not blocking), "this table wins" (AGENT_STANDARDS §5 heading, RULES.md line 5 stands), the klein4-only rule (RIGHTS row 4), the date proposal (GROWTH.md). The reminder line points at the proposal, not at scoreboard.py. In the template the proposals are plain lines, not boxes. Questions: /tmp/setup_review/asks_from_E.yaml (15).
7. CHECKLIST.md: v2 note quoted in full.
8. RIGHTS row 15: "GRADED results only; ungraded need his yes for each use".
9. RIGHTS: "the cleared model" replaced by "`klein4`, the model recorded as Apache 2.0 (model card read 14 Dec 2026)"; row 5 carries the F5 measurement (correlation 0.99 with the Kie.ai panel, 0.38 or less with the other five).
10. Dead pointers: no /tmp path in any repo page; "COVERAGE open questions" and "LAUNCH section 5" fixed.
11. QUALITY_STANDARD.md:106 one dated line: three SCORED rounds (DECISIONS 13 Dec); same rule as "three fix rounds".
12. NVIDIA "(asked 14 Dec 2026)" removed from the Now line and the gate-4 box; box open; points at ask `script-gate4-rounds`. Kept: opening v4 (really sent), the pilot's words line. Engine: see below.
13. "chapter 6 in DECISIONS, chapter 7 in the draft's numbering" added to the chapter 7 box.
14. Order test now also scans every page for "voice ... then ... opening test" without a correction or marker beside it.
15. AGENT_STANDARDS §2a: "ours, in force, awaiting Albert's confirmation".
16. Pilot status.md: dated line at the top; one new box (platform rules, §10, an unfinished stage). Nothing added to finished sections.
17. COVERAGE.md top says it describes 16f6db0 plus the 32c48c3 work copy; P27 row and a new table updated.
18. One source: stage order only in AGENT_STANDARDS §2a; the other 7 pages carry a one-line pointer with the marker. v3 note in full only in SCRIPT_FLAWS P27 (and memory/CORRECTIONS.md); AGENT_STANDARDS, RULES, BENCHMARK, CHECKLIST, PILOT_LESSONS point to it. 11-17 note once in CONTENT_GUIDE §5; CHANNEL, STRUCTURE, CHECKLIST point to it. tests/test_docs_order.py rebuilt (a)(b)(c).
19. AGENT_STANDARDS §5: "nothing measures it yet".
20. SCRIPT_FLAWS F12 note rewritten; NVIDIA chapter 7 box quotes the 10-Q's own words without brackets.

From other builders: TEAM.md scout correction; hook_mix copy corrected in template README/status, NVIDIA README/status, Buffett README, PRODUCTION_PROCESS and QUALITY_STANDARD (dated lines under the old rows); content/_template/script.md end-card placeholder now splits into 3 sentences (checked with prep_lines.SPLIT) = 3 steps in visuals/spec.py (spec.py unchanged); ENGINE.md §7 dated line agrees with continuity/PROTOCOL.md's wake-up rule; COVERAGE.md updated.

## Not closed
- Length range 11-17 vs 12-16 and the voice statement in publish_prep.py need Albert / another builder.
- The old quotes with no saved source stay in OLD_QUOTES (8 entries, tests/test_docs_quotes.py); each should be copied into memory/CORRECTIONS.md by whoever owns it, then the list can shrink.

## Engine, before and after
- check: NVIDIA drift 6 -> 7 (I restored the old [x] box text of the opening render, which no longer matches the template's wording); pilot drift 26 -> 23; pilot-v5 legacy WARN 0 -> 1 day (clock). 0 STOP both times.
- next: before `NEXT: ASK` (topic 31); after `NEXT: WORK` NVIDIA gate 4 (cold-reviewer). Cause: removing "(asked 14 Dec 2026)" from the gate-4 box. `review.py launch` refuses a fourth scored round without his word, so no harm; the lead's `approve.py ask ... --box "Fresh agent with"` will put the engine back to waiting. content/BOARD.md was rewritten by `engine.py board --write`.

## For another builder
- pipeline/publish/publish_prep.py:130-131 and pipeline/qa/compliance_review_prompt.md:43-44: the voice sentence (after Albert answers `voice-reference-origin`).
- "no logos" in compliance_review_prompt.md:38, .claude/agents/art-director.md:14, compliance-officer.md:20, safety_check.py:182.
- .claude/CLAUDE.md:39 and the brand skill SKILL.md:20-22 still put the opening after the voice (the order test prints nothing for them; they are outside channel/).
- memory/CORRECTIONS.md: add the 8 OLD_QUOTES lines (sources in the test).
- cf_image.py guard so only klein4 publishes; data/sources.yaml contact placeholder; ops/SCHEDULES.md reminders; evals/gate_log.csv correction rows.
- tests/check_repo.py already runs every tests/test_*.py.

## Words per page (round 2 start -> end; the start is the first builder's state)
Total 70,002 -> 69,958 for channel/ (excluding the two new pages RIGHTS and COVERAGE the net is lower). Biggest changes: CHECKLIST -153, PILOT_LESSONS -120, QUALITY_STANDARD -92, RULES -74, template status.md -72, FIRST_CUT -61, PRODUCTION_PROCESS -46, BENCHMARK -34, TEAM -34; up: COVERAGE +279 (new table), RIGHTS +190 (F5 row, voice section), pilot status.md +141 (dated line + one box), NVIDIA status +65. Full table: /tmp/E2work/words_after.txt vs words_before.txt.

## check_repo (run once, 154 s, rc 1) and what still fails
- Mine, fixed afterwards: tests/test_review_gate4.py failed because NVIDIA §4 held two open "Albert decides" boxes; they are now plain question lines (asks `nvidia-chapter7-verb-lawyer`, `nvidia-brief-promise-3`), and the test passes.
- Not mine: tests/test_machinery_deps.py (requirements-tests.txt lacks huggingface_hub, librosa, playwright); tests/test_state_bundle.py (default bundle 15,205 words, limit 15,000); tests/test_state_generated.py and test_state_show.py (content/BOARD.md differs from what state.py writes until the lead runs `python3 scripts/state.py write` and commits; show does not warn about the unstored file: scripts/state.py); "missing file named in pipeline/voice/README.md: voice/pronounce.json" (pipeline/voice/README.md names the file without its folder).
- test_docs_order.py and test_docs_quotes.py pass in check_repo.

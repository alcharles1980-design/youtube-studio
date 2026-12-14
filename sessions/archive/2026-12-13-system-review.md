Objective: build a faceless YouTube channel business
Current task: system review: one start-to-end system that agents can run (the engine), with safety checks
Project: youtube-studio
Branch: system-review
Started: 2026-12-13
Status: done

## Plan
1. Read the whole repo against the goal (in-demand, high-quality videos; views, ad income, subscribers; run by agents) — owner: router/researcher — done when: every stage from idea to after-publishing has an owner, a tool or a gap written down
2. Re-check YouTube's rules on the web (earning bar, AI content, labels, made-for-kids, features) — owner: researcher — done when: each fact has a source in channel/POLICY.md
3. Build what is missing, adding to the process and changing no gate — owner: builder — done when: every new tool has run on the pilot or the template
4. Test it — owner: verifier — done when: tests/check_repo.py, test_hooks.sh, skill_lint and adapter check pass; the template builds; `engine.py start` runs in a scratch copy
5. Fresh-agent reviews — owner: reviewer — done when: the compliance review of the pilot and the cold-start test of the engine are in and their REAL findings fixed
6. Hand over — owner: archivist — done when: STATE, ROADMAP, DECISIONS, CHANGELOG, the report and the retro are written and merged

## Done
- Report: research/2026-12-13_system-review.md (findings, what was built, sources, what is with Albert).
- New: channel/ENGINE.md, GROWTH.md, LAUNCH.md; POLICY.md re-check; scripts/engine.py, scoreboard.py; pipeline/publish/publish_prep.py; pipeline/qa/safety_check.py, compliance_review_prompt.md, fact_review_prompt.md; ops/engine.json; content/BOARD.md; .claude/hooks/publish_guard.py; .agent-team.yaml.
- Pilot: gate 11b run for the first time; three package and document fixes; captions.srt; no re-render.
- Two fresh-agent reviews in scratch copies (a cold start, then a review of the fixes): 15 real faults found and fixed (report section 8). GitHub CI passes and now runs tests/check_repo.py.

## Next step
- `python3 scripts/engine.py next`. It says WAIT: Albert was asked on 13 Dec 2026 which topic starts next (the launch order says 11, NVIDIA; he may choose 33). On his word: `python3 scripts/engine.py start <#>` on the branch `video/<slug>`.

## Blockers / needs Albert
- The wording of the pilot's thumbnail A (compliance review, finding 1).
- channel/LAUNCH.md sections 1-4: the channel does not exist yet, so nothing can be uploaded.
- Decisions listed in projects/youtube-studio/STATE.md, "Next step" and "Open questions".

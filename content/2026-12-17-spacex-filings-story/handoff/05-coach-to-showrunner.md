# Handoff: coach to showrunner (18 Dec 2026, pre-flight of lessons before the script)

1. **Done:**
   - Pre-flight of all 206 ids (13 rules, 112 flaws, 81 lessons) against this video: `audits/2026-12-18_preflight_lessons.md` (table, totals, residual risk). Before: 4 lessons caught by nothing on this video (PL39, PL41, PL44, PL47); after: 0.
   - Four boxes added to `status.md` and `content/_template/status.md`, dated "added 18 Dec 2026, pre-flight": section 4 **fact-checker** PL21; section 6 **art-director** PL39; section 7 **voice-producer** PL41; section 9 **qc-inspector** PL47. No box of Albert's touched. PL44 declined: it was fixed inside chunks.py and leaves nothing to do on a video.
   - `scripts/engine.py brief <agent> <folder>` now ends with "## Rules for this stage": the agent's own section of `channel/CURRENT_RULES.md` (at most 40 lines, the rest listed by id, plus `rules.py stage N --full` and the agent's other sections). Test: `tests/test_brief_rules.py`.
   - `content/BOARD.md` regenerated (`engine.py board --write`). It was stale because of the main chat's status.md edits, not because of this change.
2. **Checks run:** `rules.py lint` 0 new, 0 wrong pointers; `test_one_record.py` all good; `test_card_ownership.py` ok; `test_brief_rules.py` passes, and with HEAD's engine.py it fails 3 ways (scratch revert, then restored); `test_gate_order.py` all good; `rules.py check` current; `evals.py run` 232/232; `evals.py lessons --check` current; `engine.py check` gives 2 STOP and 5 WARN, none of them template drift on this video; `tests/check_repo.py --fast` exit 0.
3. **Open doubts:** The rules block is outside the brief's 800-word limit, which still applies to the part above the block. 25 ids rely on a tool that runs here but does not name them (V1-V12, PL24-PL28 and others), so the tool running does not prove it catches them. Video 2's template-drift WARN rose from 5 to 9 boxes (the four new ones). The engine WARN "Now line says outline but the first open box is section 1" was already there.
4. **For the next stage:** Tick boxes for the boxes-done list below. Before each specialist starts, give it `python3 scripts/engine.py brief <agent> content/2026-12-17-spacex-filings-story`. The residual-risk table in the audit names the box where a person looks for each risk.
5. **Definition of done met:** yes, for the pre-flight. Nothing is committed (the main chat commits).
6. **Suggestion:** NEW. Give each "tool not proven" voice flaw (V4, V10-V12, PL25-PL28) a golden case in `evals/golden/` with a misread-number take, so listen_check is shown to catch it. Evidence: the audit's "tool (not proven)" rows.

Boxes done, for the showrunner to tick: none of the existing boxes. This pre-flight is evidence for no single box. It adds four open boxes.

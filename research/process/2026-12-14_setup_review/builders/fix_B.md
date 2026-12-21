# Fix B: review launching and saving, Albert's approvals, the learning loop (14 Dec 2026)

Worktree /tmp/wt/B (branch fix/review-learn), nothing committed. Check results: evals.py run 228/228; versions selftest PASS; fact_diff selftest PASS;
tests/check_repo.py all good; test_pre_albert, test_spoken_text, test_hooks.sh pass; new tests below pass.

## Closed (review id -> change -> test)
- Reviews launched and saved by hand (audit rows 4, 5; i002) -> scripts/review.py launch|save|status (tools run, six stamp lines + Scope (+ Brief sha), frozen copy of the commit in /tmp/review/<id>, refuses missing inputs / uncommitted script, claims, visuals; save checks stamp, anchored verdict, no other file changed, MISSING INPUTS rejected, logs gate_log row, Suggestion to INBOX). -> tests/test_review_flow.py
- N9 limit from ops/engine.json max_fix_rounds; 4th scored round refused without Albert's word -> review.py; contract_check GATE-4 -> tests/test_review_gate4.py
- N10 scope, N14 Brief sha (stalebrief), N11 pictures (hook / break stills required as attachments; fresh saved report needed), N21 frozen copy -> versions.py, review.py, contract_check; versions selftest.
- Screen sha (spec.py + hook_page.py) in stamp; fact_diff lists on-screen text holding deleted phrases (i006, i007).
- Voice stage needs a current passing cold review and viewer test (contract_check).
- Albert's word: scripts/approve.py record|ask|check|list, memory/APPROVALS.md (35 rows backfilled from quoted words only) -> tests/test_approve_flow.py
- Learning loop: learn.py (--help does nothing else; INBOX collection with dedup; meaning-level repeats; Albert's corrections verbatim in memory/CORRECTIONS.md, outside ones tagged unverified; MEMORY rolled to ARCHIVE.md, now 110 lines; his three 14 Dec notes restored verbatim); retro.py friendly errors, apostrophes, --json-file, --correction-from -> tests/test_learn_flow.py
- evals.py: inbox (age, OVERDUE, exit 0), log for every agent, scorecard --by-video, lessons (no-check list, oldest first), cards --write (learning/agents/*.md). LOOP.md section 7 rule. INBOX i001, i002, i006, i007 locked.
- gate_log.csv backfilled for 14 Dec (old -> new in evals/GATE_LOG_CORRECTIONS.md).
- ai_tells: F29 widened (golden a10-a20, no new alarms on the two real scripts); rhythm counts spoken text only.
- safety_check (addition 1): accusation sentences need a row with saved source, sensitive: true, neutral attribution, no stronger word (WARN); sensitive sentences listed with source; golden safety_accusations.yaml (the reviewer's 20 sentences + chapter 7); original 32 cases still pass. contract_check upload prints the date and re-check rows.
- Prompts: same stamp-line count everywhere, MISSING INPUTS, no-shell wording, verdict lines for pictures/compliance, N20 step, "N1-N16" replaced, six lines / 250 words. Agent files: Write added, WebFetch removed from fact-checker, one report-file line; check_repo lint allows Write for reviewers, still bans Edit.
- Old code fails the new tests (review.py, approve.py absent; learn/gate-4 assertions fail; checked in /tmp/old_B).

## Honest effects
- Video 2 gate 4 now FAILs: 7 scored rounds, no Albert word in the one form. launch cold refuses (exit 3). Albert must say whether rounds 4-7 stand.
- safety_check now FAILs video 2: row c198 (board investigation) lacks sensitive: true; WARN "broke U.S. law" vs the filing's "violation".

## NOT closed
- Pictures stills (hook every 0.5 s, chapter breaks) are only enforced as attachments named hook / break; no media here to generate them.
- launch opening (needs --cut mp4 + ffmpeg), viewer, pictures, compliance: written, not run on real data. launch fact and cold dry-run on video 2 done (cold refused; fact printed the brief, round 10).
- Backfilled opening v2-v4 rows rest on status.md only. Review 03 finding 13 (split escaped-from / missed-by columns) not done. approve.py record accepts any box; only his own boxes tick.
- MEMORY.md was edited (N18) though outside the first file list.

## For another builder
- A: state.py print `python3 scripts/evals.py inbox --count`; engine.albert_word uses datetime.date.today(): use clock.today().
- E: status template box "re-read after publishing" (30/60/90 days); add `sensitive: true` to claims row c198 (NVIDIA); each agent file one line "Read learning/agents/<agent>.md first, every run" (cards exist; I added it to my four); remove WebFetch from source-researcher, researcher, integrator; video 2 section 4 still has an agent-written [~] reason.
## Albert decides
- Do video 2's rounds 4-7 stand (approve.py ask)? The pilot opening approval: no words exist in the repo, left out of the ledger. Opening v4 yes/no. The reworded promise 3 (N14).
## Run
python3 scripts/review.py launch|save|status; python3 scripts/approve.py ask|record|check; python3 scripts/evals.py inbox|lessons|cards --write|scorecard --by-video; tests: python3 tests/test_review_flow.py, test_approve_flow.py, test_learn_flow.py, test_review_gate4.py

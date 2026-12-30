Reviewed: 0726a106056cd8e8ef20bcae8ea01224e5a8ad6d
Verdict: FIX FIRST
REAL findings: 1

Branch ops/coach-dec30 against origin/main 6764f0cb. Area: review-learning.
The code is sound. The one REAL finding is a false reason on a closed inbox row; it needs one row changed in evals/INBOX.md (and the cards rebuilt), no code.

| id | label | where | finding |
|---|---|---|---|
| finding-1 | REAL | evals/INBOX.md, i071 (dropped) | The reason is false: "an inbox change makes the lesson cards stale and cards --check stops the ship, so it cannot go in unseen". Proof: in a scratch copy I dropped an open row (i504). scripts/fingerprint.sh gave a47b61b0382e8ee8 before and after, so the retro check sees nothing. A real ship runs prepare() first (scripts/ship.sh line 308), which itself runs "evals.py lessons --write" and "evals.py cards --write" and commits the result; after those two commands both --check calls exit 0. scripts/agents.py review_problem() treats evals/*.md as a record, so no new review is asked for either. The harm i071 describes is still there. Fix: reopen the row (or drop it with a true reason, for example that the change is still readable in git and the harm is judged small). |
| finding-2 | safe-but-noted | evals/INBOX.md, i592 (duplicate: i593) | i593 asks for headlines beside labels and for "biggest", "first", "no" or a bare date; it does not ask for i592's point (a line that starts from a pronoun with no subject on screen). Same kind of early close as i132 to i026. Not REAL only because i593's own note says "to be built together with i088 and i592". Better: carry the pronoun point into i593's note. |
| finding-3 | cosmetic | pipeline/qa/contract_check.py, typed-figure look (i197) | float(x) runs before the guarded calc(): a malformed figure such as "5__000" or "1_" raises ValueError in that expression (tried on the expression alone). Neither real ledger has one. A crash fails closed. |
| finding-4 | cosmetic | pipeline/paidjob.py, refusal text | For the repo test line only, the list may name an earlier month's job that the sum left out: `mine` has "not test or this_month(r)", the list does not. Read from the code, not run. Text only; the decision is unaffected. |
| finding-5 | safe-but-noted | this review request | It did not carry the "READY FOR REVIEW" line that this branch's new reviewer card asks for. The record in the git folder does hold this exact commit (30 Dec 18:46Z), and the card is not on main yet, so I reviewed it. |

## Checks asked for
1. Saved passes on the real films: no PASS line lost, no new FAIL, on both films.
   Method: copies of both content folders (large media linked), with each work copy's own gate log and approvals, the same input for both code versions.
   - contract_check: SpaceX script 75 FAIL on both, render 94 on both; Anthropic script 182 on both, render 206 on both. Those counts are high partly because scratch copies lack WORK files; only the comparison counts. The full outputs differ only by new WARN lines and the WARN total.
   - New WARNs are right: SpaceX c184-c187 (split used_in), c194 and c195 (typed figures); Anthropic c343 (three typed figures; no row of its own holds 1,435 or 1,702 million).
   - scene_check plan --video: PASS, 0 FAIL, 0 WARN on both films and both versions (tail_s is 8).
   - versions.py check: identical output. Both newest fact reviews stay CURRENT and PASS. No file in the screen stamp's shared list changed.
2. Money and safety: paidjob.guard changes only the refusal text, inside the branch that already refuses; sums, limits and the raise are untouched. step_done.sh still exits 1 when the push did not arrive. No check was loosened.
3. Closed rows. I broke the guarded code and ran the named test for i057, i159, i180, i609, i646, i653 and i678: each passes clean and fails broken. Dropped: i071 false (finding-1); i645 honest (builder card line 12); i661 honest (the showrunner card does say one change request per batch, and i683 holds the danger). Duplicates: i654 and i660 fair; i592 see finding-2.
4. ready_for_review.py: its test passes for dirty, unpushed, failing and later commits; it writes only in the git common folder. Nothing in ship.sh reads it; after_pass.py only notes its absence, also when the record is unreadable.
5. INBOX: 519 rows on both sides, same ids in the same order, no duplicate id; i688 is identical to main's.
6. Logs: no cost, gate or fix-round log is changed; the PROBLEMS row is added at the end. Against main's code the new cases in test_contract_says, test_scene_check and test_after_pass fail.

Passed on the branch: test_contract_says, test_scene_check, test_ready_for_review, test_after_pass, test_scene_shared, test_ship_lock, test_lessons_inbox, test_paid_jobs, test_machinery_ship, test_check_tracked_only, test_not_yet, test_ci_reuse, test_cloud_listen, versions.py selftest.
Not done: the full suite; the mutations of the other closed rows.

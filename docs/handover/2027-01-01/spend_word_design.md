# ops/spend-word: a yes lifts only the cap it names (design; not built)

Problems: PROBLEMS.md P132, P133, P134. Source: third review of ops/his-word-counts, findings 2, 3, 5.
Direction: tightening only. No path may allow a spend that main refuses today.

## One rule
A yes lifts a cap only when all hold:
1. recorded through `approve.py record` (a ledger row; never read from free page text);
2. the same video;
3. on a box that says "spend" and names the cap it lifts: "this run", "this video" or "this month";
4. states the amount, "up to $X"; the lift is to X and no further (video and month: logged + worst case <= X);
5. still standing (no later "no" / "not yet") and, as today, dated today or yesterday for a run.
One function beside `his_word.yes_for` (same box match, `engine.row_names_box`):
`his_word.spend_cap(video, scope) -> X or None`. `scope` is run | video | month. No scope in the box means "this run" only.
"Saved after / expires on change" does not fit money: the amount and the two-day limit take its place.

## Readers to change
| Reader | Today | After |
|---|---|---|
| spend_guard.py `approval_problem` | one job <= largest $ in any matched box | takes the video and month totals and the caps being passed; each one needs its own `spend_cap` |
| qa/spend_check.py `albert_spend_cap` | any $ on any box, typed included | deleted; video cap = `engine.video_budget`; a run over the limit needs `spend_cap(video, 'run')` >= its cost |
| qa/spend_check.py approver text | "Albert" anywhere skips the run limit | ignored |
| voice/launch_job.py `stage_problem` (body) | tick on the opening box | also `his_word.yes_for` on that box for the opening (same paths as `approve.OPENING`) |
| engine `_ticked` / `video_budget` | box + figure matched to the ledger | unchanged; call the same box match |

Open question for the build: a month cap has no video page. Keep it refused unless a box names "this month".
Another: spend_check judges money already spent, so it must accept a yes that was current on the day of the row.

## Tests (each fails on main)
- $8.00 logged, box "video up to $8.50", $3.00 job: refused.
- Same yes with the month nearly full: refused.
- "$5 trillion" thumbnail words: clears nothing.
- Title box with $400, and a hand-typed spend word: cap unchanged.
- depth_motion approver text over the run limit: fails.
- Body voice: tick with no word, and with another box's word: refused; hook-only unchanged.

## Check before landing
NVIDIA's opening has no row for its own box (held until approve.py record). Run the new check over the existing
costs.csv and list any past video it turns red before merging; do not add exceptions for them without asking.

## Added 31 Dec 2026 (fourth review of ops/his-word-counts, pre-existing; PROBLEMS.md P135-P138)
- P136 (finding 5, in this change): `engine.budget_entry` takes an `ops/engine.json` figure on any source text. Require a ledger row or a DECISIONS line that holds the quoted words; correct the table of readers.
- P135 (finding 4): `engine.ledger_row_for` exempts an old no from the box match, and `decision_words` grants a round on it. Require the box for every no there; keep the exemption only in `hand_words` and `approve.check`.
- P137 (finding 6): `fix_rounds.thaw` takes a thaw row older than the freeze. Refuse a row older than the review that froze the area.
- P138 (finding 7): `facts.cmd_keep` takes a typed "Albert yes". Require a ledger row for the video on a box naming that result.

# Cold review, round 1: script draft 1 (14 Dec 2026)

Fresh cold-reviewer; read only script.md, channel/RULES.md, channel/SCRIPT_FLAWS.md and pipeline/qa/cold_review_prompt.md.
Saved by the showrunner from the reviewer's report (the reviewer has no write tool). Line numbers are draft 1's
(commit 565eeb1).

**Score: 80/100. Fact integrity: PASS, provisional on finding 1. Below 85: back to the scriptwriter. Round 1 of 3.**
Not run by the reviewer (no shell): ai_tells.py (the showrunner ran it on draft 1: all lists empty), fact_diff, the value review.

## Scorecard
| # | Criterion | Score | Line that decided it |
|---|---|---|---|
| 1 | Hook and promise | 82 | "Yet the company behind those sales nearly went under after its very first chip." Strong twist and question; L6 clunky; the comparison is relative, not felt. |
| 2 | Story engine | 72 | "NVIDIA also wrote off the money it had paid toward buying Arm…" The biggest setback is never set up; CUDA never meets its payoff; Ch6 splits Ch5's question from its answer. |
| 3 | Ear fit | 78 | "On 9 December 2026, NVIDIA signed that 10-Q…" Seven lines open "On [date]"; four chapters open "But"; heavy on "fiscal". |
| 4 | AI-pattern load | 86 | No fake suspense or false agency; the tics are about attribution. |
| 5 | Specificity | 85 | "Divide one by the other, and NVIDIA spent about 2 dollars and 50 cents…" Arithmetic said aloud. But −55% profit, $1.35bn, 24¢, 12%→90% are screen only; no product named for 2023. |
| 6 | Ending | 80 | "In 1993, three friends sat in a Denny's…" A real planted callback; L95's last sentence and "by our arithmetic" blunt it. |
| 7 | Fact integrity | PASS | Every spoken number matches its Sources line; two wording gaps (1, 13). |

## REAL findings (worst first)
1. **L82** "It said it was satisfied with his ability to lead NVIDIA." No Sources line backs it, in the most sensitive chapter. N15. Fix: the release's exact words (c148), or cut and end on "voted unanimously to reinstate him."
2. **L79** "the board's investigation" never introduced; "10-Q" never explained. M12. Fix: introduce it with its date (c142); explain 10-Q here, not in L83.
3. **Ch6 placement.** L68 asks "where is the money going, and who is it coming from"; Ch6 interrupts before Ch7 answers the second. M13/M19. Fix: Ch6 after Ch7, before the payoff, still one removable block.
4. **L53** Arm appears only as a write-off; the attempt to buy it is never told; the money and "profit −55%" are screen only. M12, NEW (setback under-told). Fix: one sourced sentence on the Arm deal, then the write-off and "profit fell by more than half" (c240, c133).
5. **L38-42** Bet two is CUDA, but the payoff never says CUDA. NEW (story engine). Fix: say the Toronto code used CUDA if a source says so; else speak c174's "big bang of AI" line.
6. **L21-22** The near-failure is told secondhand; the mistake and the help asked for are never said, so the quote lands vague. F12, NEW. Fix: the Sega exchange in two sentences from the 2023 speech, then the quote.
7. **L57-58** The boom has no named trigger or product; the twist (sales down 21%) is screen only. F20. Fix: say the 21% with the quote (c238); name the product from the 22 Feb 2023 release; any outside product only with a source (N13).
8. **NEW, attribution tic:** "by our arithmetic" six times (L13, 28, 45, 50, 71, 96); "NVIDIA says / calls / the annual report says" about ten times. F5/F12. Fix: spoken attribution for NVIDIA's own boasts and for quotes; the on-screen source line carries the rest.
9. **L94** "So NVIDIA grew 31 times because, three times…": the 31 times is measured from fiscal 2017, so bets one and two cannot explain it. N13/M4. Fix: "from a failed first chip to 215.9 billion dollars a year because, three times, it paid first for a buyer who had not arrived yet."
10. **L87-88** "as it did in 1997" then at once "nowhere near that extreme". M7/M6. Fix: one sentence that carries both.
11. **L63→L65** jumps to fiscal 2026 racks, then back to "The quarter". M14. Fix: L63 after L65 or into Ch5.
12. **L35-36** "That bet came with a bill", but the ratio covers all research. M4. Fix: "While NVIDIA was building CUDA, its research bill ran far ahead of its profit…"; call back at L72 (21.2% to 8.6% of sales).
13. **L27** "a licence to its technology": "its" sounds like Microsoft's. M2. Fix: "NVIDIA's technology" if c209 says so.

## Cosmetic
L24 "built for" twice (F5) · L31 says less than it means (M1) · L36 "some of those years" → "two" (F20) · L38 "network" alone (M18) · L42 repeats "two NVIDIA graphics cards" (F22) · L46 double appositive (M6) · L48 bookkeeping line (F24) · L57 "But" after a positive line (M7) · L59-60 say 53% and 23% · L71 "By the same arithmetic" is a different sum · L72 "The chart also shows" (F24) · L74 buyback definition arrives cold (F9) · L94 "the data centre" as a buyer (M18) · L95 last sentence is outlook (F21).

## Safe-but-noted
- The hook's question ends about 0:36-0:39; R2 wants 0:30. A felt comparison would help (our sum per day).
- L50 compares an enterprise value with cash; the "sales fell" year was known only afterwards.
- L63: does c180 support "usually"? L54: "first time" rests on the yearly pull. Ch6 goes stale after 28 Dec.
- Possible callbacks, only if sourced: Huang's own Denny's job; the first DGX-1's buyer; the named cloud buyers (never implied to be the 22% or 14% customers).

## The owner's direction
Covered: the beginning, the milestones, the achievements. Under-told: the setbacks (Sega, Arm, the 2023 profit fall).
Huang is a name, not a character. The numbers are excellent; the human detail is thin.

**Strongest lines:** L27 "Then the company whose standard had won became a customer." · L65 "The quarter looked like an overnight success, but it rested on…" · L78 "…the man who made the three bets left the company and came back."
**Weakest lines:** L48 · L83 · L34.
**Click-away point:** L69-L73: Ch5 opens with bookkeeping straight after the climax.

## Handoff lines
1. Done: round 1, 80/100, 13 REAL findings, no file changed.
2. Checks run: every spoken figure matched to its Sources line. Not run: ai_tells, fact_diff, value review.
3. Open doubts: L82 (c148?); L27 (whose licence?); L63 "usually"; can the CUDA link for 2012 be sourced.
4. For the next stage: findings 4, 5 and 7 need claims rows before the rewrite; moving Ch6 keeps it one removable block; fact_diff after the rewrite (N16).
5. Definition of done met: partly (the ai_tells evidence step was not run by the reviewer).

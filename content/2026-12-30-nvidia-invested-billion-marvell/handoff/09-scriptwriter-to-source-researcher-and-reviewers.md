# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (30 Dec 2026, draft 4)
1. **Done:** draft 4 of `script.md` (= `drafts/script_draft4.md`), 2,850 spoken words, about 16:45 at 170 words a minute. Sources rebuilt. `drafts/says_proposed_draft4.yaml` (61 rows), `drafts/rows_wanted_draft4.md` (5 rows, ready lines), `drafts/changes_log.md` (94 changed sentences, each with its source line). `claims.yaml` untouched.
   **Changed since draft 3:**
   - **Murphy in the answer:** new Payoff paragraph (his bet is what gave Nvidia something to buy into, called ours; what he handed over); the last story line is his (c286).
   - **Chapter 6 turns:** his old bet again, the market's doubt, his answer, then Nvidia on both sides, then our sum. Three full dates spoken. The fall names its start, 28 October 2026.
   - **Dates that were the announcement:** Cavium "announced" 20 November 2017; Murphy "announced" 20 June 2016; the board committee's end is what Marvell said that day.
   - **Causes and claims with no source, cut:** "partly because" (sales), "states no cause", "we found nothing that says how it will use them", the buying "showed up in the accounts for years", data centres' fortunes.
   - **Rights planted before the Close:** chapter 5 now names Amazon and the unnamed customer; the Close says the rights must be earned.
   - **Scale:** Marvell's 8.2 billion of sales beside the 2 billion in the hook; 878 million ordinary shares beside the 34.7 million.
   - **Moved to cards:** Hurlston's reply (says he does not name the company), Cavium's 25 percent, the vote percentages, the lead director's words, Tom's Hardware in the Payoff, "multi-billion purchase commitment", "inference" for the accelerators.
   - Podcast named once in the voice; Taipei cut from seven to four; "sat him down", "introduced", "going by its captions" gone.
2. **Checks run:** with the proposed says: `contract_check.py --stage script` 0 FAIL, 21 WARN; `fix_quotes` PASS; `ai_tells` must-be-empty lists empty; `story_check` PASS (9 moments, longest stretch 703); `quote_ground` 0 FAIL; `safety_check` 0 FAIL, 13 WARN; `fact_diff` saved in audits/, only the changes above. Outline revision 2's seven boxes: all met.
   **claims_sweep, on a copy with the says applied, 6 lines, all hold:** "customers" (chapter 4) is Tom's Hardware's point, c27 names them; c25 CUT, the sentence says "worked on the partnership"; "doesn't name", c84 gives no name; "unnamed", c230 and c231 give only "Customer A" and "Distributor A"; "customers" (Close), c63, c81 and c84 are customers' warrants; card "100 DOLLARS" is a unit, from c75.
3. **Open doubts:** cold finding-5, 6 and 10 and fact finding-2 are answered with rows we hold; the reviewers' own wording waits for `rows_wanted_draft4.md`. The podcast rows are still unheard.
4. **For the next stage:** source-researcher: apply the says, correct c144's `fact`, then precheck, then both reviews. `visuals/` is still the template.
5. **Definition of done met:** all but one: precheck waits for the says.
6. **Suggestion:** NEW: `contract_check.py` could WARN when "agreed to buy" carries the date of a press release row; the Cavium date passed every check (fact finding-1).

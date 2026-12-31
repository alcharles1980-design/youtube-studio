Script sha: 7b8df0051901
Claims sha: 6d0707d6d874
Revision: ec166400
Claims blob: 19a16e5a0ac7c35c498929c507727cc4c12925fd
Spoken sha: 7ae87a54a1b6
Screen sha: 10752746bd91
Scope: full

# Cold review, draft 5: Nvidia Invested $2 Billion in Marvell. Why?

Score: 84/100
Fact integrity: PASS

Read: the frozen script (all spoken lines and Sources), the ai_tells and fact_diff outputs, and the saved source excerpts for the CNBC interview, the Taipei talk, the podcast, the UBS talk, the 1 December call, Tom's Hardware and the prospectus. No tool was run and nothing was checked on the web.

## Findings

**The story (R27).**
Told through the person: yes. Murphy's own dated words sit at most turning points (the toy, the whole-future bet, Cavium, the UBS stage, "you never know"), with stakes, job cuts, losses and the shares given up.
Would I retell it: yes. The moment is the new boss being shown a Barbie house as the company's big win; second is Nvidia having paid both sides of the Lumentum deal.

Ranked worst first. The full sweep of classes A, B and C is included here, not a sample.

1. finding-1. REAL, flaw classes F28 and F20 (key number left on screen).
   - Lines: "That's about a quarter of everything Marvell sold in its last full year." / "Meanwhile sales had grown far beyond where he began" / "more than 14 times everything Marvell sold in the year to January 2026" / "That would be far more than it sold in the year to January 2026."
   - Problem: four comparisons rest on one figure, sales of about 8.2 billion dollars, and the voice never says it. We hear 2.3 billion when he starts and never hear what it became, so the payoff of his ten-year bet is "far beyond".
   - Rewrite, hook: "That's about a quarter of the 8.2 billion dollars' worth Marvell sold in its last full year."
   - Rewrite, chapter 3: "Meanwhile yearly sales had grown to about three and a half times what they were in his first year, helped by companies he bought."
   - Rewrite, chapter 7: "That would be more than two and a half times what it sold in the year to January 2026." (22 / 8.19 = 2.69; it needs its own ledger sum.)

2. finding-2. REAL, flaw class M15 (heard as a slip).
   - Line: "So the more Google orders, the more of Marvell Murphy has to offer it."
   - Problem: the ear hears a person called "Marvell Murphy" and the sentence falls apart. The fact_diff tool also read it as one name.
   - Rewrite: "So the more Google orders, the bigger the piece of Marvell that Murphy has to offer."

3. finding-3. REAL, flaw classes M12 and F9 (pointer with nothing behind it; a seam).
   - Line: "Marvell's board later said Murphy had worked on the partnership personally, with "his counterpart at Nvidia"."
   - Problem: no partnership has been mentioned in the narration yet; it arrives a paragraph later as "the partnership they announced". The line also has no link to the share terms that follow it.
   - Rewrite: move it to the next paragraph, after "ties it all together": "Marvell's board later said Murphy had worked on that partnership personally, with "his counterpart at Nvidia"." Open the share paragraph with "So what did Nvidia get for its 2 billion dollars? It got a special kind of share, called preferred shares, which can turn into at most about 22 million ordinary Marvell shares." If that counts as one self-answered question too many, use "For its 2 billion dollars, Nvidia got...", as now.

4. finding-4. REAL, flaw classes N17 and M13 (a quote without its question; a seam).
   - Lines: ""The market's been down." But Marvell's valuation, he said, had come down about twice as much. Murphy didn't back away. "I don't think there's any sense in waiting", he said."
   - Problem: two short quotes starting "The market" sound like one repeated point, then the narrator finishes the analyst's thought. Murphy's reply answers a question we never hear: the analyst asked "why now?". Without it, "waiting" has no meaning.
   - Rewrite: ""The market reacted fairly negatively to the deal", the analyst told him. The whole market had been down, he said, but Marvell's valuation had come down about twice as much. So why do the deal now? Customers were making their decisions now, Murphy said. "I don't think there's any sense in waiting.""

5. finding-5. REAL, flaw class F12 (dated statements read aloud).
   - Lines, examples: "On 10 February 1995, he started Marvell" / "On 20 November 2017, Marvell announced" / "Three weeks later, on 18 August 2026, Marvell gave Google a warrant" / "In the three months to 31 October 2026" (twice) / "as of 31 October 2026" (twice).
   - Problem: 17 exact day dates are spoken, and 31 October 2026 comes four times. Many do no work for the listener, and in chapters 1, 3, 5 and 6 the story turns into a dated log.
   - Rewrite: keep the day for the two investments, the CNBC morning, the share-price window and the vote. Elsewhere say "In February 1995", "In June 2016", "In November 2017". Say "Three weeks later, Marvell gave Google a warrant", "by the end of October none of the right had been earned", and in chapter 7 "In that same record quarter, one unnamed customer...". Full dates stay on screen.

6. finding-6. REAL, flaw class M14 (time runs backwards).
   - Lines: "Marvell settled in 2019, and neither admitted nor denied it." then "On 1 April 2016, the board ended the employment of both founders who ran the company".
   - Problem: the listener is taken to 2019 and dropped back to 2016 with no signal. It also puts the founders' exit straight after a regulator's charge, a link no source makes.
   - Rewrite: "Back in the spring of 2016, on 1 April, the board ended the employment of both founders who ran the company, Sehat Sutardja and Weili Dai. The filing gave no cause."

7. finding-7. REAL, flaw class N7 (overclaim a sharp viewer can attack).
   - Line: "He took over a company whose big win was a toy, and he bet its future on the data centre."
   - Problem: chapter 2 says this is his account and "we found no document for the house". The payoff then states it as our fact, about a company selling 2.3 billion dollars' worth of chips.
   - Rewrite: "He took over a company that was still boasting, by his account, about a toy, and he bet its future on the data centre."

8. finding-8. Cosmetic, flaw class M7. "That deal closed in July 2018, and he kept going. In 2019 Marvell sold its Wi-Fi business." He "kept going" with buying, then the next act is a sale. Rewrite: "That deal closed in July 2018. The next year Marvell sold its Wi-Fi business, and in October 2020 it agreed to buy Inphi..."

9. finding-9. Cosmetic, flaw class M15. "Murphy took on investors' worry that the spending on AI won't last." Can be heard as Murphy starting to share the worry. Rewrite: "Murphy spoke to investors' worry that the spending on AI won't last."

10. finding-10. Cosmetic, flaw class M11. "But by early 2016, trouble was arriving from two directions. A jury had found against it..." The verdict was in December 2012; only the card says so. Rewrite: "A jury had found against it back in 2012, in a patent case brought by Carnegie Mellon University."

11. finding-11. Cosmetic, flaw class F27. "he says" as an aside comes four times across chapters 2 to 4 (first week, under 10 percent, the board slide, 2017 or 2018). Rewrite one: "By his count, data centres brought in less than 10 percent of sales when he started, so there was very little to build on."

12. finding-12. Cosmetic, flaw class M2. "in the same month it paid Marvell, Nvidia bought its stake in a laser maker" and then "expects to make money on it". The "it" comes before its name, then the second "it" could be Lumentum. Rewrite: "Nvidia bought its stake in a laser maker in the same month it paid Marvell. The third is the plain one, that Nvidia expects to make money on its Marvell stake."

13. finding-13. Cosmetic, flaw class M2. "three customers, Google and Amazon among them, had been given the right to earn some." Flat and unclear in the last thirty seconds. Rewrite: "and three customers, Google and Amazon among them, had been given rights to buy Marvell shares, most of which they still had to earn." Check "most" against the ledger, or stop at "shares".

14. finding-14. Cosmetic, flaw class M2. "The next big name would be offered a right to buy one, earned mostly by shopping." "One" is slow to resolve and "shopping" is too light. Rewrite: "Google would be offered something different: a right to buy Marvell shares, earned mostly by ordering its chips."

15. finding-15. Safe-but-noted, flaw class M10. "The cash, though, gets one line in the announcement and no reason. But Huang did give one, on CNBC that same morning." This repeats the hook almost word for word. It works as a re-hook. Option: "The announcement, as we saw, gives no reason for the cash. Huang did, on CNBC."

16. finding-16. Safe-but-noted, flaw class M21. "So Marvell bet on custom". The voice names no act between 2017 or 2018 and the Amazon agreement of December 2024. The saved Taipei talk supplies one: "we acquired Avera to establish our custom silicon business". Option: add "and it bought a company called Avera to build that business", with its own ledger row.

17. finding-17. Safe-but-noted, flaw class N13. "Then came the doubts. From 28 October 2026 ... Marvell's share price fell by about 51 percent." It leans on the deal as the cause. The analyst's words and "the market's been down" keep it fair, so keep the whole-market point in any rewrite.

18. finding-18. Safe-but-noted, flaw class N13. "Marvell calls it an "expanded partnership", so Google was already a customer." An inference from one word. Option: "so the two were already working together."

19. finding-19. Safe-but-noted, NEW. The payoff offers making money as our third reading, but Huang said it himself in the same CNBC answer that chapter 4 reports. Chapter 4 leaves out that part. Option: in the payoff, "The third is the plain one, and Huang said it out loud".

Tool lists: SAME FACT TWICE, FRAGMENTS, TIME RUNS BACKWARDS, FAKE SUSPENSE and KNOWN-WRONG are empty. The time check missed finding-6. Sentence-length variation is 0.46 and no paragraph is over 120 words, but 29 spoken sentences run past 25 words. The fact_diff changes look intended and match their Sources lines; dropping "Asked why now" caused part of finding-4. The number_meaning output was not in the brief.

Findings: 19
REAL: 7
REAL findings: 7

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 89 | "Nvidia paid 2 billion dollars in cash for a stake in another chip company, Marvell": concrete, confirms the click, and the question is plain. |
| 2 | Story engine | 85 | "But one investor was on both sides of this deal: Nvidia." A real late turn; the terms in chapters 4 and 5 slow the middle. |
| 3 | Ear fit | 77 | "the more of Marvell Murphy has to offer it", plus the 17 day dates. |
| 4 | AI-pattern load | 87 | "it was a toy": plain speech; only small tics such as "he says". |
| 5 | Specificity | 84 | "sales had grown far beyond where he began": named sources and sums said aloud, but the central figure is missing. |
| 6 | Ending | 82 | "Do you think Marvell can still be the Switzerland of its industry?" A planted callback, weakened by "the right to earn some". |
| 7 | Fact integrity | PASS | Every spoken figure and quote I compared matches its Sources line; the quotes checked against the saved excerpts match. |

Mean of 1 to 6: 504 / 6 = 84.0.

Verdict: a well-sourced story with a memorable lead and a real reveal, one point short of the pass mark because of what the ear hears and one missing number. All seven REAL findings go back to line edit, not to outline or a new draft.

Handoff note
1. Done: cold review of draft 5, this file only.
2. Checks run: none by me; read the attached ai_tells and fact_diff outputs.
3. Open: 7 REAL findings, 7 cosmetic, 5 safe-but-noted.
4. Watch: the new "two and a half times" sum and any Avera line need ledger rows before they are spoken.
5. Next: scriptwriter makes the line edits, then fact_diff and a fresh cold review.
Suggestion: have ai_tells flag two things: a comparison ("a quarter of", "times", "more than it sold") whose base figure is never spoken, and a company name directly followed by a person's surname ("Marvell Murphy").

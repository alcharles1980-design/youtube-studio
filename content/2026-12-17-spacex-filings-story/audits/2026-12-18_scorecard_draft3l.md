Script sha: d8f5ce90cd25
Claims sha: 8f188545466d
Revision: b964300
Claims blob: fa5d8cd452ab3974683adf3a05462297ee13b577
Spoken sha: dd1dd4bdffa0
Screen sha: 4ab36934f413
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 3l, round 6 (18 Dec 2026)

Reviewer: cold-reviewer, fresh context. I read the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-18_cold_3l/), my lesson card (learning/agents/cold-reviewer.md), pipeline/qa/cold_review_prompt.md, channel/SCRIPT_FLAWS.md A-C and "How to review a script", RULES R2, R10, R11 and R13, and the two tool outputs the launcher attached (audits/2026-12-18_ai_tells_cold_draft3l_round6.txt, audits/2026-12-18_fact_diff_cold_draft3l_round6.txt). I did not open any earlier scorecard, review, the outline, the drafts or the writer's handoff. The frozen script.md still carries its "## Changes" section, which names earlier review files; I did not open them (see finding 24). To check two facts I read the FAA 2Q 2007 report (Falcon 1 flight 2), the Q3 2026 release (the 800 MHz spectrum deal) and claims.yaml rows c47, c144 and c146.

Part 1, the sweep (every instance, one class at a time):
- A (spoken style): no fragments, no filler, no channel-context phrase, no fake suspense, AI-word density 0.0. One self-answered question, in the Payoff (allowed: it is the hook's question coming back). SAME FACT TWICE (F29) is empty, and reading line by line I found no line that says one date twice. Open A items: F4 "That year / That business" (finding 5); F12 stacked backlog lines (6); F14 distinct openers 0.59, under the 0.6 flag (15); F5 "though" five times (16); 8 spoken sentences over 25 words. The rhythm CV of 0.38 is just above the 0.35 flag. The five participial tails ("using", "handing", "carrying", "keeping", "shipping") are each natural in place. The triplets listed are real lists, not flourishes.
- B (meaning slips): two REAL pointer problems (1, 2); M10 repeats (4, 9); M2 unclear "it" (12, 13); M7/M19 at the chapter 6 seam (7); M14 time jumps, all marked (21).
- C (facts): every spoken number checked against its Sources line and its arithmetic recomputed: 19.6 > 14.6; 1,767/14,575 = 12% ("one dollar in every eight"); 454 of 850 = 53% ("over half"); 3.9 to 11.4; 4.42 > 4.09; (18,674/10,387)^0.5 = 1.341 ("about 34 percent a year"); 6.355 > 4.423; 85.675 to "85.7"; 5,211 - 1,211 - 3,295 = 705; 19.593 - 9.631 = 9.96 ("about 10 billion"); cash fell 10.15 ("about as much"); 16,444/7,560 = 2.175; 13.7 to 27.1 (+97.5%, "almost doubled"); 28.4 to 63.0; 35 against 44. Every fact_diff "New" item (AI, Anthropic, August 2002, Cursor, EchoStar, Grok, November, SpaceX, T-Mobile) matches its Sources line and its claims row. The 800 MHz deal (first half of 2027) and the EchoStar purchase are two separate deals in the Q3 release, so "a second airwaves purchase" is not a fact error (25). The FAA puts the roll anomaly after the climb to about 300 km, about five minutes in, so "Soon its second stage..." matches the source. One N9/N13 reading is left (3). I found no contradiction inside the script.

## Findings

1. "So SpaceX went into the summer with that cash in hand. Later that month, it also sold bonds." (ch. 5, line 55). Problem: "that month" has no month to point to. The sentence before it names a season, and the last month the voice said ("15 June 2026") sits two sentences back, across a chapter break. A listener cannot tell which month is meant. Flaw M12 (also N10 if "late June" comes back without its year). **REAL.** Rewrite (c38 and c45 give 15 and 26 Jun 2026): "So SpaceX went into the summer with that cash in hand, and eleven days after the share sale closed, it also sold bonds."

2. "By 2017, according to its prospectus, SpaceX was routinely recovering and reusing the first stage of its Falcon 9." (ch. 2, line 33). Problem: "prospectus" is spoken here for the first time, unexplained, in a 2017 context. To the ear it suggests a 2017 document. Chapter 4 then introduces the prospectus as news ("Then, in June 2026, SpaceX published its prospectus, the document a company files...") and defines it there. The term is used before it is set up, and it can be heard as a wrong date. Flaw M12, with an M5 risk. **REAL.** Rewrite: "By 2017, by SpaceX's own account, it was routinely recovering and reusing the first stage of its Falcon 9." (The 424B4 stays on the screen source line.)

3. "With building now running ahead of the cash the business itself produces, it is the share sale's cash that is being spent." (Payoff, line 81; set up by line 61, "the pile built up by the share sale was shrinking"). Problem: the sentence states a money flow as fact. The Sources show it is our reading: one quarter's gap (c122) and the fall in cash plus securities (c82), with the IPO money (c38) inside a pile that also held other cash and the bond money. "now" also rests on one quarter. Flaws N9 and N13 (N14 for "now"). **safe-but-noted.** It is defensible, because about 86 of the 100 billion came from the share sale, but it is the video's last claim. Rewrite: "With building now running ahead of the cash the business itself produces, on our reading it is the share sale's cash that is paying the difference."

4. "Further out, SpaceX wants to put AI computers on satellites. In the words of its prospectus, "We expect to begin deploying our orbital AI compute satellites as early as 2028"." (ch. 6, line 69). Problem: the quote says again what the sentence before it has just said. Flaw M10. **cosmetic.** Rewrite: "Further out, it wants AI computers in orbit, and in the words of its prospectus, "We expect to begin deploying our orbital AI compute satellites as early as 2028"."

5. "That year, its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models. That business lost 6.4 billion dollars on its operations in 2025, more than Starlink's whole profit." (ch. 4, line 50). Problem: two openers running ("That year / That business"; ai_tells SAME OPENER), and the year is said twice in adjacent sentences. Flaws F4 and F5. **cosmetic.** Rewrite: "In 2025 its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models, and it lost 6.4 billion dollars on its operations, more than Starlink's whole profit."

6. "SpaceX's filings also show work lined up ahead. That is work customers have signed up for, some of it already paid for, that SpaceX has not yet done. SpaceX calls this its backlog. This backlog grew from..." (ch. 6, line 66). Problem: four stacked statements; "SpaceX" three times, then "this / This". Flaws F12 and F4. **cosmetic.** Rewrite: "SpaceX's filings also show work lined up ahead, which it calls its backlog: work customers have signed up for, some of it already paid for, that it has not yet done. That backlog grew from 28.4 billion dollars at the end of 2025 to 63 billion nine months later."

7. "The spending was racing ahead, but so were sales. ... Spending on building, though, grew much faster than that." (ch. 6 opener, line 65). Problem: the turn goes one way and then straight back. It repeats chapter 5's point that building outran the money coming in, and it does not lead into the chapter's subject (what is being built). Flaws M7, M10 and M19. **cosmetic.** Rewrite of the last sentence, as a bridge: "Spending on building grew much faster than that, so what is all of it buying?"

8. "Starship made its first orbital flight in the same three months in which the cash pile shrank, carrying a new generation of Starlink satellites." (ch. 6, line 67). Problem: it ties the flight to the shrinking cash as if they were linked. The phrase is also a long way to say "that quarter". Flaw N13 (by juxtaposition). **cosmetic.** Rewrite: "That same quarter, Starship made its first orbital flight, carrying a new generation of Starlink satellites."

9. "Raising that money was hard, and the same history says SpaceX went through financial struggles. ... Her answer was finding investors..." (ch. 1, line 22). Problem: the narrator gives away Shotwell's answer before she gives it. Flaw M10. **cosmetic.** Rewrite of the first sentence: "The same history says SpaceX went through financial struggles."

10. "The banks running the sale bought every extra share they had the right to buy." (ch. 4, line 51). Problem: the listener is not told why this matters; the line leans on the card. Flaws F12 and F24. **cosmetic.** Rewrite: "The banks running the sale also took up every extra share they had the right to buy, so when it closed on 15 June 2026, about 85.7 billion dollars of new cash reached SpaceX after costs."

11. "Four things come next. SpaceX's next quarterly results come first, though it has not yet announced their date." (Payoff, line 82). Problem: a four-item calendar sits between the answer and the planted closing quotes and slows the ending. Its first item has no date and will go stale. Flaws F21 (outlook block) and N10. **cosmetic.** Rewrite: "Three dates are already set." Drop the results line, or put it on screen only, and recheck before upload.

12. "...a subscription brings money in every month. Besides homes, it sells to airlines, shipping firms, other businesses and governments..." (ch. 3, line 38). Problem: the nearest noun to "it" is "a subscription", not Starlink. Flaw M2. **cosmetic.** Rewrite: "Besides homes, Starlink sells to airlines, ..."

13. "Building was a different matter, and the third quarter on its own shows how different. By our arithmetic, its spending on building ran..." (ch. 5, line 60). Problem: the nearest noun to "its" is "the third quarter". Flaw M2. **cosmetic.** Rewrite: "By our arithmetic, SpaceX's spending on building ran..."

14. "Because the companies were under common control, as the filing puts it, ... From here on, every figure we give is for the whole group." (ch. 4, line 48). Problem: "common control" is jargon left unexplained. Also, many later figures are for single businesses (Starlink, AI), not "the whole group". **cosmetic.** Rewrite of the last sentence: "From here on, every figure we give includes xAI and X."

15. ai_tells RHYTHM: distinct first words 0.59 (flag < 0.6). Consecutive paragraphs open "A rocket that lands..." (line 33) and "A rocket that can fly that often..." (line 36), and many sentences open "SpaceX". Flaw F14. **cosmetic.** Rewrite line 36: "Something that flies that often still needs something to carry."

16. "though" five times (lines 20, 28, 32, 65, 82). Flaw F5 (a tic by ear). **cosmetic.** Rewrite: keep it at line 28; cut it at 20 and 65 ("The money came in steps: ...").

17. "All of that research money went into a rocket that had not yet flown a mission that brought in revenue." (ch. 3, line 42). Problem: the first half says nothing new (Starship research went into Starship), and "that ... that" is clumsy. **cosmetic.** Rewrite: "And Starship had not yet flown a single mission that brought in revenue."

18. "NASA later added more to the deal, but NASA's money did not cover the whole cost..." / "...says that besides his own resources, Musk turned to colleagues..." (ch. 1, line 21). Problem: "NASA" twice in one sentence, and "his" comes before "Musk" is named. Flaw M2 (mild). **cosmetic.** Rewrite: "NASA later added more to the deal, but even then its money did not cover the whole cost..." / "...says Musk put in his own resources and turned to colleagues in Silicon Valley to lead later rounds of funding."

19. "There is good news in the same filings, too. Starlink's profit in the third quarter was well above a year earlier." (ch. 7, line 72). Problem: "well above" is vague when the figure is about double ($2.4bn against $1.2bn, on the card). Flaw F20 (mild). **cosmetic.** Rewrite: "Starlink's profit in the third quarter was about double what it was a year earlier."

20. "...SpaceX reported 1.7 gigawatts of nameplate computing capacity." (ch. 6, line 69). Problem: "nameplate" and "gigawatts" are not made concrete for the ear (R2 spirit). **cosmetic.** Keep the filing's scope word as the source-researcher asked, and let the card give a sense of the scale.

21. Time jumps: "Meanwhile the rockets kept failing. Falcon 1's next attempt, in March 2007..." comes after funding "eventually" (to 2012) and Shotwell's 2013 interview (line 23). "Before that, though, came a different kind of success. In December 2015..." comes after "Later, Dragon carried people as well" (line 32). Flaw M14. **safe-but-noted:** both jumps are marked, as M14 allows. Dropping "Later, Dragon carried people as well" from line 31 (the crew figure stays on screen) would remove the second jump.

22. Month or "today" without a year: "it bought in August" (line 57), "SpaceX today runs three businesses" (line 12), "though it has not yet announced their date" (line 82). Flaw N10. **safe-but-noted:** the context gives 2026 for August; recheck "today" and "not yet announced" against the upload date.

23. Sources notes only (not spoken). The chapter 5 Sources line says "a maker of AI coding software" "is not yet in a row: c47's note to be widened". c47's note in claims.yaml already holds the 424B4's "AI-native" description, so the Sources line is out of date. The chapter 3 Sources line cites "R14", which is not on channel/RULES.md in this branch. Flaws N6 and N15. **safe-but-noted.**

24. Inputs. The fact_diff's two "SOURCES QUOTES NOT IN THE SCRIPT" WARNs both quote old wording from the "## Changes" section, not from Sources, so they are noise. The frozen script.md still carries "## Changes", which names earlier scorecards and the writer's reasons; this is the i087 row, still open. **safe-but-noted.** I did not let it steer the read.

25. "Last, SpaceX assumes that by the end of November that year it will close a second airwaves purchase, from EchoStar..." (Payoff, line 84). Problem: "second" means second in the order told. EchoStar was agreed in September 2025, before the 800 MHz deal of 8 October 2026, so the ear may take it for a newer deal. **safe-but-noted** (the facts are right; the deals are distinct). Rewrite: "...it will close another airwaves purchase, from EchoStar, ..."

Findings: 25

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 86 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." (a concrete number with its own comparison; the question is said in line 4) |
| 2 | Story engine | 84 | "It's easy to think of SpaceX as a rocket company. By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets." (a real midpoint flip, and Starship's revenue is planted in ch. 3 and paid off in ch. 6; findings 1, 2 and 7 weaken two seams) |
| 3 | Ear fit | 80 | "SpaceX's filings also show work lined up ahead. That is work customers have signed up for, ... SpaceX calls this its backlog. This backlog grew..." (CV 0.38, openers 0.59, 8 sentences over 25 words) |
| 4 | AI-pattern load | 87 | AI-word density 0.0, no fake suspense, one self-answered question (the planted one); "That year ... That business ..." is the only opener run |
| 5 | Specificity | 92 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." (arithmetic said aloud, named sources, dated figures) |
| 6 | Ending | 80 | "In 2026, SpaceX's prospectus said the money from its share sale was "to fund our growth strategy"." (a planted callback to the 2006 milestone words, but the four-item calendar before it slows the landing) |
| 7 | Fact integrity | PASS | every spoken figure matches its Sources line and its recomputed sum; every fact_diff change is intended and sourced |

Overall = mean of 1-6 = 509 / 6 = 84.8, rounded to 85.

Score: 85/100
Fact integrity: PASS

Verdict: the script reads as one joined-up storyteller with planted callbacks and its sums said aloud, and the facts hold. It still has two REAL pointer slips, "Later that month" with no month (finding 1) and "according to its prospectus" before the prospectus exists for the listener (finding 2). Both are one-line edits, and with them fixed and findings 4-10 taken it should clear 85 comfortably.

Passages to send back: findings 1 and 2 to the line edit (scriptwriter); findings 3-10 are recommended in the same pass. No outline or draft-stage problem was found.

**Done:** the cold review of draft 3l, round 6; full report at content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft3l.md; no other file changed.
**Checks run:** read the launcher's ai_tells (CV 0.38, openers 0.59, SAME FACT TWICE empty, KNOWN-WRONG empty) and fact_diff (0 gone, 10 new, all sourced; 2 WARNs from the Changes section); recomputed 15 sums by hand; checked the FAA 2Q 2007 roll anomaly, the Q3 release spectrum deals and claims rows c47, c144 and c146.
**Open doubts:** finding 3 (the "share sale's cash" reading) is a judgement call for the fact-checker. This is round 6, past the 5-round standing limit in R11; the launcher accepted it, so I assume Albert's word was recorded, and the showrunner should confirm.
**For the next stage:** the scriptwriter fixes findings 1 and 2 (REAL) with the smallest edits; the source-researcher refreshes the out-of-date Cursor Sources line (finding 23).
**Definition of done met:** yes (scorecard filled, score given, every REAL finding has a rewrite); hand to the scriptwriter because of the 2 REAL findings.
Suggestion: NEW (i087 follow-up): have `review.py launch` strip "## Changes" from the frozen script.md and stop fact_diff's SOURCES-QUOTES check from reading it; both fact_diff WARNs this round came from Changes text, and the section exposes earlier scorecard paths to the cold reviewer.

Script sha: adb0e92ee9c6
Claims sha: dcdf789a4b7d
Revision: 5959196
Claims blob: 8f662afd2da42f6cb774b5944388b69237428954
Spoken sha: 991e6a47c6df
Screen sha: 5cffaba6051d
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 3w, round 8 (19 Dec 2026)

Reviewer: fresh context (cold-reviewer). Read: the frozen script.md (spoken text; Sources only for the fact line), channel/RULES.md R2, R10, R11, R13, R15, R16, channel/SCRIPT_FLAWS.md A-C and "How to review a script", pipeline/qa/cold_review_prompt.md, learning/agents/cold-reviewer.md, and the launcher's ai_tells and fact_diff outputs (round 8). No earlier scorecard or review was read. claims.yaml was opened only to check whether the new spoken lines have ledger rows (c153-c165).
Note: the script.md file contains a "## Changes" section of writer's notes after Sources; I skimmed past it while paging and did not use it to score (i087: the frozen copy still carries it).
Disclosure: this reviewer is an Anthropic model and the script names Anthropic (chapter 5). That line was judged only against the filing's words, like every other line.

## Findings

### Part 1: the sweep, one class at a time (each instance points to a numbered finding below)
- A (spoken style): F1 fragment "First, the money coming in." (6). F3 filler "in other words" (p40), "Put plainly" (p45) (5). F6 list after a colon, p42 (11). F10/F26 long or nested lines, p33, p40, p41, p47 (10). F29 "Later that same year, on 18 August 2006" (12). F5/M10 restated summaries and the ", then," summary tic: "Even with NASA's help, then", "Growing sales, then", "Much of next year's sales is already signed, then", "Rockets, satellites and computers, then" (4). F27 attribution count (21). F15: one self-answered question, the Payoff's callback; allowed. F16-F25: none (ai_tells lists empty). R10 fragment flag "August 2008 brought a third failure." is a real sentence (22).
- B (meaning): N1/M9 "paying its own way" with two meanings and two periods (1). M12 "Set against that" with the figure 11 minutes back (2). M2/M19 chapter 5 opens on "it" (7). M2 "60 of them" (17); "Musk, its chief executive" (18). M15 "the millions paying for Starlink" (19). M14 time order: no break found; "Meanwhile" after the 2013 interview returns to 2007 cleanly.
- C (facts): every spoken figure matches a ledger row; N6/N15 the script's own Sources section was not brought up to date for the 3v/3w lines (14). N10 "Right now" (13), "next year's sales" (20); "in August" and "the end of November that year" are anchored (23). N19 "any vote" (18). R15/R16 context and plain-words gaps (3, 8, 9).
- fact_diff: every "Gone" item is a cut sentence; every "New" figure (0.6 GW, 1.25bn a month, 100bn, 9.6bn, 29 and 91 cents, March 2006) has a ledger row or a Sources line of the same value. The three "SOURCES QUOTES NOT IN THE SCRIPT" warnings are part of finding 14. The five on-screen cards holding deleted words (spec.py 85, 129, 295, 302, 433) belong to the pictures review, not this one.

### Numbered findings, worst first

1. "Starlink's profit was bigger than the losses of the rockets and AI put together. What was left over was a small operating profit of 705 million dollars. Only Starlink, of the three businesses, was paying its own way." (p41), then chapter 7: "in that quarter on its own, the AI business made an operating profit for the first time" (p51); and p43 "over the same three months" right after p41's nine months.
   Problem: chapter 5 is about the third quarter, so the ear hears "only Starlink was paying its own way" as a third-quarter fact; chapter 7 then says AI made a profit in that quarter. The nine-month truth is said as a rule and the script sounds as if it contradicts itself. "Pay its own way" also means two things in the chapter: operating profit here, covering the building spend in p38 and p43. And "the same three months" in p43 now points back past a nine-month figure. This is the incoherence Albert heard in this chapter ("a lot of different numbers... didn't feel coherent").
   Flaw: N1, N14, M9, M12. REAL.
   Rewrite: "Over those nine months, Starlink's profit was bigger than the losses of the rockets and AI put together, and what was left over was a small operating profit of 705 million dollars. So far that year, Starlink was the only one of the three making money from its running." And p43: "In the third quarter alone, SpaceX spent 19.6 billion dollars on building, while its operations brought in 9.6 billion dollars of cash." (keeps "pay its own way" for the building question only).

2. "Set against that, over the same three months, its operations brought in 9.6 billion dollars of cash. By our arithmetic, its spending on building ran about 10 billion dollars ahead of the cash its operations produced that quarter." (p43)
   Problem: the building figure (19.6 billion) was last spoken in the hook, about eleven minutes earlier. "That" points at the word "building", not at a number, so the viewer gets a 10 billion gap without hearing what it is the gap between. This is the chapter's climax number, and it is the hook's own number, which makes this the natural callback.
   Flaw: R15 (compared with what), F28, M12. REAL.
   Rewrite: "In those same three months, SpaceX spent 19.6 billion dollars on building, the figure we started with, while its operations brought in 9.6 billion dollars of cash. That left building about 10 billion dollars ahead of the cash the business produced." (one "by our arithmetic" can stay on screen).

3. "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." (hook, p1)
   Problem: R15 says "building" must say what is built. The hook leaves it vague, and the plain list only arrives in chapter 5 (c153, c154 support it).
   Flaw: R15. REAL.
   Rewrite: "In the three months to September 2026, SpaceX spent 19.6 billion dollars building data centres, rockets and satellites, more than the 14.6 billion it took in from customers."

4. R16 summaries that restate the line before instead of saying why it matters, plus a summary tic:
   - "Spending was running ahead of what its customers paid it." (p1, a restatement of "more than the 14.6 billion it took in");
   - "NASA later added more to the deal, but eventually SpaceX itself put in over half of the total. Even with NASA's help, then, SpaceX carried most of the cost itself..." (p12: "over half" and "most", "itself" twice; ai_tells flags 'itself');
   - "Because of it, the whole group ended up with a loss." (p35, repeating p34's "the group as a whole lost money on its operations");
   - ", then," used as the summary marker four times (p12, p34, p47, p50).
   Problem: R16 asks what it means AND why it matters. Several summaries only say the number again in words, which slows the pace Albert called slow, and ", then," becomes an audible tic.
   Flaw: R16, M10, F5. REAL.
   Rewrites: p1 "So SpaceX was paying for its future faster than its customers were paying it, and the difference had to come from somewhere else." p12 "NASA later added more to the deal, but in the end SpaceX put in over half of the total itself, which is why raising money mattered so much." p35 end: "That one loss was enough to pull the whole group into the red." Vary or drop ", then," in at least two of the four.

5. "Part of what SpaceX builds for AI, in other words, it rents straight out to other companies." (p40) and "Put plainly, the AI business was spending on building more than twice what it sold, while the other two spent less than they sold." (p45)
   Problem: filler labels. R10 names both kinds; ai_tells flags "in other words".
   Flaw: F3. REAL.
   Rewrite: "So part of what SpaceX builds for AI, it rents straight out to other companies." / "So the AI business was spending more than twice what it sold on building, while the other two spent less than they sold."

6. "First, the money coming in." (p39)
   Problem: a headline fragment with no verb, read as an announcer cue. ai_tells missed it.
   Flaw: F1, F2. REAL.
   Rewrite: "Start with the money coming in."

7. "Eleven days after the share sale closed, it also sold bonds, borrowing from investors who will be paid back later, with interest." (chapter 5's first line, p38)
   Problem: the chapter opens on "it". The last thing named before it is the prospectus's list, so the "it" has nothing clear to point back to.
   Flaw: M2, M19. REAL.
   Rewrite: "Eleven days after the share sale closed, SpaceX also sold bonds, borrowing from investors who will be paid back later, with interest. It used that money to pay off in full a short-term loan taken out earlier that year."

8. Terms left in finance or legal words for a viewer with no background:
   - "a bridge loan" (p38);
   - "Because the companies were under common control" (p33);
   - "an entity managed by an Apollo affiliate" (p50: who Apollo is is never said);
   - "We expect to begin deploying our orbital AI compute satellites" (p50: the plain lead-in was cut, so the quote stands alone);
   - "investments it could quickly sell" (p38: what they are is not said until p44, six sentences later; Albert asked "investments into what?");
   - "Third-quarter sales" (p39: "third quarter" is never said as July to September);
   - "the SEC", "the FAA" (p8, p9: never expanded).
   Flaw: R15 (plain words for every term). REAL.
   Rewrites: "a short-term loan"; "Because both companies were controlled by the same person" (needs a row: the 424B4's common-control passage); "a company run by part of the investment firm Apollo Global Management" (c147's wording); "Further out, SpaceX wants to put AI computers on satellites in orbit, and in the words of its prospectus, ..." (the Sources already cover this line under c90); "about 100 billion dollars in cash and in government bonds it could sell within days" (then drop p44's third sentence); "Sales in the third quarter, July to September, were far higher than a year earlier"; "the SEC, the US markets regulator".

9. Figures with no comparison, or with a vague one:
   - "In 2025 it spent 3 billion dollars on research for Starship" (p42; nothing to measure it against; the rocket sales of 4.1 billion are on screen only);
   - "Suddenly SpaceX had far more cash than its businesses brought in" (p51; brought in over what period?);
   - "Anthropic agreed to pay 1.25 billion dollars a month" (p40; nothing says how big that is);
   - "Starlink's profit in the third quarter was well above a year earlier" (p51; it about doubled).
   Flaw: R15 (compared with what), F20. REAL.
   Rewrites: "...3 billion dollars on research for Starship, close to three quarters of what all its rocket business sold that year" (new own row: 3,004 / 4,086 = 74%); "more than four years' worth of what the whole group sold in 2025" (own row: 85.7 / 18.7 = 4.6); "about 15 billion dollars a year if it runs its course" (own row: 1.25 x 12); "Starlink's profit in the third quarter was about double a year earlier" (2,367 / 1,190, c56).

10. Long and nested lines:
   - "New contracts renting computing power to other companies, such as the AI firm Anthropic, had started, more people were using Grok, and it now owned Cursor, an AI coding company it bought in August." (36 words, three items, the first carrying its own aside);
   - "To see how the whole group was doing, we added up ... for the first nine months of 2026." (37 words);
   - "The filings also show sales already lined up: SpaceX's backlog, the work customers have signed up for, some of it already paid for, that SpaceX has not yet done." (32 words, two asides);
   - "Because the companies were under common control, SpaceX redrew every past year ... includes them." (30 words).
   ai_tells counts 14 spoken sentences over 25 words.
   Flaw: F10, F26. REAL.
   Rewrite (p40): "SpaceX gives three main reasons for the AI business's growth. It had started renting computing power to other companies, such as the AI firm Anthropic, more people were using Grok, and it now owned Cursor, an AI coding company it bought in August." (p47): "The filings also show sales already lined up. SpaceX calls this its backlog, meaning work customers have signed up for, and sometimes already paid for, that it has not yet done."

11. "By building, we mean things that last for years: data centres full of AI computers, rockets and launch sites, and Starlink satellites." (p42)
   Problem: a list read out after a colon, which R10 forbids.
   Flaw: F6. REAL.
   Rewrite: "By building, we mean things that last for years, like data centres full of AI computers, rockets and launch sites, and Starlink satellites."

12. "Later that same year, on 18 August 2006, NASA signed an agreement with SpaceX worth 278 million dollars." (p10)
   Problem: the year is said twice in one line ("that same year" and "2006"). The SAME FACT TWICE check missed it (i086).
   Flaw: F29. REAL.
   Rewrite: "Later that year, on 18 August, NASA signed an agreement with SpaceX worth 278 million dollars." (The anchor to the March 2006 failure that Albert asked for stays.)

13. "Right now, building is pulling further ahead of sales, not falling back." (p46)
   Problem: "Right now" goes stale in a video watched in 2027, and it turns a nine-month figure into a present trend.
   Flaw: N10, N14. REAL.
   Rewrite: "So far in 2026, building has been pulling further ahead of sales, not falling back."

14. The script's own Sources section, against the 3v/3w spoken lines:
   - it says "no figure spoken" for the 100 billion pile (chapter 5), and "on screen only" for Anthropic's 1.25 billion a month and for the 29 and 91 cents, all of which are now spoken;
   - it still quotes cut lines as "said": Silicon Valley, "financial struggles", Falcon 9's first flight, "Later, Dragon carried people", "a feat the company itself describes", "went into the summer", "Among the launch orders", "nameplate", "At the share sale, Musk was...", "Afterwards its board dissolved", the hook's "NASA's and the FAA's records";
   - it has no line for "things that last for years", the government-bond gloss, "about four quarters of sales", the five-year rent, the ground stations or "he alone could decide any vote".
   The ledger does hold these lines (c153-c165), and every value agrees, so fact integrity holds. But the Sources section is what the fact review and this line read, and it now disagrees with the script in about 25 places.
   Flaw: N6, N15. REAL.
   Fix: rewrite each "said" phrase from the spoken text, cite c153-c165, and drop the cut lines.

15. "Rather than paying for that equipment all at once, SpaceX pays rent on it over about five years, so less comes out of the cash pile straight away." (p50)
   Problem: true as far as it goes (c163), but a viewer with no finance background hears "rent" as cheaper, with no debt. The commitment, and the interest built into it (8.28% on screen), are not said, so the meaning is one-sided.
   Flaw: R5, R16. cosmetic.
   Rewrite: "...so less comes out of the cash pile straight away, though SpaceX is still committed to those payments, interest included."

16. "From then on, NASA's money would help pay for SpaceX's next rockets, but only one step at a time." then "NASA would pay as each agreed milestone was completed, ..." (p10-p11)
   Problem: the same point twice in a row, and "rockets" is used for a pair that includes a capsule.
   Flaw: M10. cosmetic.
   Rewrite: drop "but only one step at a time"; p11 opens "NASA paid as each agreed milestone was completed..."

17. "...the ground stations that talk to them, and SpaceX expects each Starship launch to carry up to 60 of them." (p49)
   Problem: "them" could mean the ground stations.
   Flaw: M2. cosmetic.
   Rewrite: "...up to 60 of those satellites."

18. "The prospectus said that once the shares were sold, Musk, its chief executive, would hold about 82.3 percent of the votes. With that many, he alone could decide any vote of the shareholders." (p53)
   Problem: "its" is heard as the prospectus's. "Any vote" is a little wider than c164's quote, "matters requiring shareholder approval".
   Flaw: M2, N19. cosmetic.
   Rewrite: "Musk, SpaceX's chief executive" / "he alone could decide the outcome of shareholder votes".

19. "After that came the millions paying for Starlink." (Payoff)
   Problem: "millions" can be heard as millions of dollars.
   Flaw: M15. cosmetic.
   Rewrite: "After that came the millions of people paying for Starlink."

20. "By our arithmetic, that is about four quarters of sales at the rate of the third quarter, though SpaceX expects only about two thirds of it to turn into sales within a year. Much of next year's sales is already signed, then." (p47)
   Problem: "four quarters" is a year, which sits badly against "two thirds within a year". "Next year's" is a relative date (N10).
   Flaw: R15, N10. cosmetic.
   Rewrite: "...about a year's worth of sales at the third quarter's pace, and SpaceX expects about two thirds of it to arrive within twelve months. So much of the coming year's sales is already signed."

21. The attribution count: "by our arithmetic" (3), "on our reading of the figures" (2), "we added up", "by SpaceX's own count/account" (2), "SpaceX says", "According to SpaceX", "According to the FAA".
   Flaw: F27. cosmetic.
   Fix: keep one spoken "by our arithmetic" for the main sum (the gap); let the screen carry the rest.

22. "August 2008 brought a third failure." (p15)
   Problem: ai_tells flags it as a fragment, but it has a verb and is a real sentence.
   Flaw: F1 (flag). safe-but-noted.

23. "...Cursor, an AI coding company it bought in August." / "by the end of November that year"
   Problem: ai_tells flags these months as having no year. Both are anchored, by the chapter's 2026 and by "that year" (2027).
   Flaw: N10 (flag). safe-but-noted.

24. "According to SpaceX, that was also Starship's first mission to bring in revenue." (p48)
   Problem: a sharp viewer may ask how carrying SpaceX's own satellites brings in revenue. It is attributed to SpaceX, which is enough.
   Flaw: N7. safe-but-noted.

25. "The milestone money helped pay for the Falcon 9 rocket and the Dragon capsule, and both came good." (p20)
   Problem: with the 2010 and 2012 dates cut, the story runs from 2008 to 2015 with no time word, and "came good" is idiom.
   Flaw: R15. cosmetic.
   Rewrite: "...and within a few years both were flying."

26. "Then, on 20 October 2026, SpaceX said its board had set up a special committee to look at combining with Tesla." (p55)
   Problem: the viewer is never told that Musk also runs Tesla, which is why the idea is plausible. That needs a row first.
   Flaw: R15. safe-but-noted.

27. "That cash is not profit: it includes money customers paid up front, and leaves out costs that use no cash, like equipment wearing out. Either way, ..." (p43)
   Problem: two accounting ideas brought in and then set aside with "Either way". It slows the chapter's key passage.
   Flaw: R15. safe-but-noted.
   Rewrite if kept: "That cash is not the same as profit, but either way, the business could not yet cover its building on its own."

Findings: 27
REAL: 14

## Scorecard

| 1 | Hook and promise | 80 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." Concrete in line 1 and the question said by about 0:25, but "building things" is vague and the summary line restates (3, 4). |
| 2 | Story engine | 80 | "Here was the part of SpaceX that could pay for the rest." Real turns and re-hooks through chapters 1-4; chapters 5-6 still switch between a quarter and nine months and contradict chapter 7 (1, 2). |
| 3 | Ear fit | 74 | "New contracts renting computing power to other companies, such as the AI firm Anthropic, had started, more people were using Grok, and it now owned Cursor, an AI coding company it bought in August." CV 0.41, but 14 sentences run over 25 words (10). |
| 4 | AI-pattern load | 76 | "Put plainly, the AI business was spending on building more than twice what it sold..." Two filler labels, a fragment, a colon list and the ", then," summary tic (4, 5, 6, 11). |
| 5 | Specificity | 88 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." Named sources, sums said aloud; a few figures still lack a comparison (9). |
| 6 | Ending | 78 | "...on our reading of the figures, it is the share sale's cash that is paying the difference." A planted callback lands, then the calendar list and the Close take over from it. |
| 7 | Fact integrity | PASS | Every spoken value matches its ledger row; the Sources section is out of date (14), and the fact-checker should re-read it. |

Overall (mean of 1-6): 79.3

Score: 79/100
Fact integrity: PASS

Send back to the scriptwriter, line edit: findings 1-14, with chapter 5 (p38-p45) first. 15-21 are cheap to take while those lines are open. This is round 8, so after it Albert decides.

Verdict: draft 3w is a clear, sourced story whose first four chapters carry a no-finance viewer well, and R16's summaries are now almost everywhere. Chapter 5 still mixes a quarter with nine months, so it contradicts chapter 7 and parks the hook's 19.6 billion out of reach just when it matters; with the plain-word and filler fixes, that keeps it below 85.

Done: cold review of draft 3w, round 8, with 27 findings (14 REAL), written to content/2026-12-17-spacex-filings-story/audits/2026-12-19_scorecard_draft3w.md; no other file changed.
Checks run: none run by me (as the brief says); read the launcher's ai_tells and fact_diff outputs for round 8; claims.yaml c40, c41 and c153-c165 opened read-only to confirm the new spoken lines have rows.
Open doubts: finding 1's rewrite needs the nine-month wording checked against c59-c61 and c66; finding 9's rewrites need three new own-sum rows; finding 8's "controlled by the same person" needs the 424B4's common-control wording before it is spoken.
For the next stage: the scriptwriter fixes 1-14 (line edit, chapter 5 first), then brings the Sources section into line with the spoken text (14). The spec.py cards holding deleted words (fact_diff) go to the art-director.
Definition of done met: yes for this review (the scorecard is filled, the score given, and every REAL finding has a fix); the script is not passed, at 79 with 14 REAL.
Suggestion: NEW. Add to ai_tells.py a "PERIOD SWITCH" flag: within one chapter, a "three months"/"quarter" sentence after a "nine months"/"first three quarters" sentence, or "the same three months" with a different period in between. Evidence: finding 1 (p41-p43), which none of the current checks saw. And SAME FACT TWICE should also catch "that same year, on DD Month YYYY" (finding 12, i086).

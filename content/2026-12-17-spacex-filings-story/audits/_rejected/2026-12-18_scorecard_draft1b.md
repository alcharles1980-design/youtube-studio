Script sha: 131c40c23dab
Claims sha: ba924a1f69b6
Revision: dfc95c9
Claims blob: 65908a53d968b90017d03d0d2b51c63a6654a594
Spoken sha: 88366ff95f34
Screen sha: 4ab36934f413
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 1b, round 1 (18 Dec 2026)

Reviewer: cold-reviewer, fresh context. Read: the frozen script.md (spoken text only for the scored read; Sources read for fact integrity), `pipeline/qa/cold_review_prompt.md`, `channel/SCRIPT_FLAWS.md` A-C and "How to review a script", `channel/RULES.md` R2, R10, R11, R13, `channel/AGENT_STANDARDS.md` section 2, `learning/agents/cold-reviewer.md`, and the two tool outputs the brief attached (ai_tells, fact_diff). No outline, draft, writer's note or earlier scorecard was read. No web checks.

Tool evidence: ai_tells: mean 16.1 words, CV 0.39 (just above the 0.35 flag), 11 spoken sentences over 25 words, **distinct first words 0.48 (flag < 0.6)**, 5 participial tails, 1 self-answered question (allowed), 0 AI words; the must-be-empty lists (FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, KNOWN-WRONG, MONTH WITHOUT A YEAR, SAME FACT TWICE) are all empty. fact_diff: first review, nothing to compare. Note: ai_tells' SAME FACT TWICE only catches two date forms side by side; it cannot see the same fact repeated across paragraphs (findings 7, 8, 10).

## Findings

Part 1 sweep (A, B, C), ranked worst first.

1. **"Since June 2026, shareholders and lenders have paid for the building, ahead of plans that the filings themselves call expectations."** (Payoff)
   Problem: unsupported link. The script's own chapter 5 and its Sources line (c45) say the June bonds were sold "to repay the outstanding borrowings under its bridge loan facility in full", i.e. a refinancing, not money for building. The Q3 gap was covered by the falling cash pile (c82), which was IPO money. Nothing sourced says lenders paid for the building since June. Same tilt in chapter 5: "It had borrowed as well" sits right after "with that cash in hand", so the ear hears extra cash.
   ID: N13 (C). Label: **REAL** (fact; see Fact integrity).
   Rewrite: "Since June 2026, the money from the share sale has paid for the building, for plans that, in the filings' own words, are still only expectations."

2. **"According to the FAA, it was the first successful orbital flight of a privately developed liquid-fuelled rocket."** (Ch1)
   Problem: the FAA's words (Sources c07) are "privately-developed **and operated** liquid-fueled rocket". Dropping "and operated" widens a "first" claim. Also Sources says it is said as "the FAA called it", which the voice does not say.
   ID: N19, N20 (C). Label: **REAL** (fact).
   Rewrite: "According to the FAA, it was the first successful orbital flight of a liquid-fuelled rocket developed and operated privately."

3. **"So who has paid for SpaceX? First it was NASA, which paid only when each step worked."** (Payoff)
   Problem: contradicts chapter 1. Musk founded the company in 2002, four years before NASA's agreement, and Shotwell's own quote says her hardest job was "finding investors". "First it was NASA" erases the investors the script itself named. It also skips the 2008 delivery contract (chapter 2's "paying customer").
   ID: N1, N7 (C). Label: **REAL**.
   Rewrite: "So who has paid for SpaceX? Early on, besides its investors, it was NASA, first for each step that worked and then for every delivery."

4. **"So SpaceX sold shares to the public, handing part of the company to outside investors in return for their cash."** (Ch4)
   Problem: "So" makes the AI losses and spending the reason for the IPO. No Sources line says that; the prospectus gives "to fund our growth strategy".
   ID: N18, N13 (C). Label: **REAL**.
   Rewrite: "That June, SpaceX sold shares to the public, handing part of the company to outside investors in return for their cash."

5. **"Starlink made a profit, while the rockets and AI both made losses."** with **"So across those nine months, running the business made a small profit. Building was a different matter. Cash did come in from the business in the third quarter, but nowhere near enough."** (Ch5) and **"that same quarter, the AI business made an operating profit for the first time"** (Ch7)
   Problem: the chapter is called "The third quarter of 2026" and opens on Q3, then switches to nine months for the operating sum, then back to Q3 for cash. The contrast "small profit... Building was a different matter" sets a nine-month profit against one quarter's cash gap. A listener who keeps "AI made losses" from chapter 5 then hears in chapter 7 that AI made a profit that quarter, which sounds like a contradiction.
   ID: NEW (B: two periods in one comparison), with N1 risk. Label: **REAL**.
   Rewrite: keep the comparison in one period. For example: "Over the first nine months of 2026, Starlink's profit was bigger than the losses of the rockets and AI put together, and 705 million dollars was left over, which matches the total SpaceX itself reported. So running the business made a small profit. Building was a different matter, and the third quarter shows how different." Then in chapter 7: "...and in the third quarter on its own, the AI business made an operating profit for the first time..."

6. **"SpaceX's filings say what all that spending is meant to buy. Part of it is work that customers have already signed up for."** (Ch6)
   Problem: backlog is sales promised for work not yet done. It is not something capital spending buys, and no Sources line links the backlog to the building spend. The "Part of it... Part of it... Most of it" frame makes the backlog one use of the spending.
   ID: M4, N13. Label: **REAL**.
   Rewrite: "SpaceX's filings also say what lies ahead. Customers have already signed up for a lot of work, which SpaceX calls its backlog, the jobs it has been paid or promised for but has not yet done." (Then "Its spending goes partly to Starship..." for the next paragraph.)

7. **"That document held a third business, and it cost more than Starlink earned."** and then **"That business lost 6.4 billion dollars on its operations in 2025, more than Starlink's whole profit."** (Ch4)
   Problem: the same fact is said twice, three paragraphs apart. Also "it" can be heard as the document, and a document doesn't "hold" a business.
   ID: F29, M10 (and M2). Label: **REAL** (a fact said twice).
   Rewrite of the first: "That document showed a third business, one SpaceX had only just bought." Keep the second line as the one place for the comparison.

8. **"Most of it goes to AI, and there the plan reaches all the way to orbit."** (Ch6), after **"Most of that building was for AI."** (Ch5) and **"It also took most of the building money."** (Ch4)
   Problem: "most of the building money goes to AI" is said three times. The chapter 6 line adds nothing new.
   ID: F29, M10, F5. Label: **REAL**.
   Rewrite (Ch6): "For AI, the plan reaches all the way to orbit. SpaceX wants to put AI computers on satellites, and in the words of its prospectus, ..."

9. **"In 2026, the money from the share sale was raised 'to fund our growth strategy'."** (Payoff, last spoken line before the Close)
   Problem: a synthetic voice can't speak quotation marks. With no "in SpaceX's words" marker, "our growth strategy" is heard as the channel's own. Ch1 ("As she put it") and Ch6 ("in the words of its prospectus") do mark their quotes; this one doesn't. NASA's line just before has the same problem, but it carries no "our".
   ID: F11, M15. Label: **REAL**.
   Rewrite: "In 2026, SpaceX's prospectus said the money from the share sale was 'to fund our growth strategy'."

10. **"First it was NASA, which paid only when each step worked. Then it was Starlink's customers, and in the nine months to September 2026, Starlink's profit covered the running losses of the rockets and AI together."** (Payoff)
    Problem: the payoff re-tells chapters 1 and 5 (a recap), and then the planted NASA quote says the milestone fact again two paragraphs later. NASA's pay-per-milestone is spoken three times in all (Ch1 paraphrase, Payoff paraphrase, Payoff quote), and Starlink covering the losses is said twice (Ch5 and Payoff).
    ID: F29, M10; criterion 6 (recap). Label: **REAL**.
    Rewrite: keep the question and one new step, and let the two quotes carry the callback: "So who has paid for SpaceX? For most of its life, its own customers, NASA first and then Starlink's subscribers. Since June 2026, it has been the shareholders who bought into the share sale." Then the calendar lines, then the two quotes.

11. **"In December 2015, SpaceX landed a rocket that had been launched to space back on Earth."** (Ch2)
    Problem: garden path. "launched to space back on Earth" is heard as one phrase until the listener re-parses it.
    ID: M15, F24. Label: **REAL**.
    Rewrite: "In December 2015, SpaceX launched a rocket to space and then landed it back on Earth."

12. **"Its next rocket, Falcon 9, flew for the first time on 4 June 2010."** (Ch2)
    Problem: the last subject heard was NASA ("NASA was buying deliveries... the money depended on flying"), so "Its" points to NASA.
    ID: M2. Label: **REAL**.
    Rewrite: "SpaceX's next rocket, Falcon 9, the one that would fly those deliveries, first flew on 4 June 2010." (Check the "would fly those deliveries" link with the fact-checker, or drop it.)

13. **"Its next rocket, Falcon 9, flew for the first time on 4 June 2010. / On 25 May 2012, a Dragon capsule berthed... / Later, Dragon carried people as well. / In December 2015, SpaceX landed... / ...by 2017... / By March 2026, one Falcon 9 first stage had flown 34 times."** (Ch2, second half)
    Problem: a run of dated milestones, one per paragraph, with little to say why each one matters. This is the "dated statements read aloud" pattern (F12) that Albert flagged, not one storyteller.
    ID: F12, V13. Label: **REAL**.
    Rewrite (shape): "To make those deliveries, SpaceX built a bigger rocket, Falcon 9, which first flew on 4 June 2010, and on 25 May 2012 one of its Dragon capsules berthed at the space station, the first commercial spacecraft, SpaceX says, to deliver cargo there and bring cargo back. Dragon later carried people too. But the change that mattered most for the money came in December 2015..." Then join reuse and the 34 flights as cause and consequence.

14. **"So SpaceX went into the summer with that cash in hand. It had borrowed as well. Later that month it sold bonds and used the money to repay a bridge loan in full."** (Ch5)
    Problem: "that month" has no month to point to (the last thing heard is "the summer"; the card says JULY, the bonds were 26 June). "It had borrowed as well" plus "with that cash in hand" suggests more cash, when the bonds only replaced a loan (see finding 1). Three short stacked sentences.
    ID: M12, F4, N13. Label: **REAL**.
    Rewrite: "So SpaceX went into the summer with that cash in hand. In late June it also sold bonds, and used that money to pay off a bridge loan in full."

15. **"Starlink's profit kept growing, and that same quarter, the AI business made an operating profit for the first time in the figures SpaceX has published."** (Ch7)
    Problem: "that same quarter" points back over three paragraphs (Louisiana 2029, orbital AI 2028) to chapter 6's Starship line. The listener has lost which quarter.
    ID: M12. Label: **REAL**.
    Rewrite: "...and in the third quarter of 2026, the AI business made an operating profit for the first time in the figures SpaceX has published." (Check F29 against the next lines.)

16. **"SpaceX flew 35 launches in the third quarter of 2026, against 44 a year before. Starlink's consumer subscribers kept growing, but the average each one paid fell."** (Ch7)
    Problem: two unrelated facts pasted together. Neither is framed as a risk, although the chapter promises "What could go wrong, in the filings' own words". "flew 35 launches" is also an odd pair of words.
    ID: V13, F12 (and F24). Label: **REAL**.
    Rewrite: "The latest results show two softer spots. SpaceX launched 35 rockets in the third quarter of 2026, against 44 a year before, and while Starlink kept adding consumer subscribers, each one paid less on average."

17. **"After the share sale, the prospectus put Musk's share of the votes at about 82.3 percent..."** (Ch7)
    Problem: the ear hears the prospectus coming after the sale. It came before, and gave an estimate for after. "about" with a decimal is also odd.
    ID: M11. Label: **REAL**.
    Rewrite: "The prospectus expected Musk to hold about 82.3 percent of the votes once the shares were sold, and it lists the company's dependence on him as a risk."

18. **Opener monotony across the script** (ai_tells: distinct first words 0.48, flag < 0.6). Many sentences open "SpaceX", "It/Its", "Starlink", "The".
    ID: F14. Label: **REAL** (flagged metric).
    Fix: when re-joining findings 13 and 16, start sentences with the time, the cause or the person; check that ai_tells reaches 0.6 or more.

19. **"It lost money in 2025, a year in which it spent 3.0 billion dollars on research for Starship..."** (Ch3)
    Problem: the voice will say "three point zero billion".
    ID: NEW (ear). Label: cosmetic.
    Rewrite: "...a year in which it spent 3 billion dollars on research for Starship..."

20. **"Within three years of that first launch, SpaceX says, it had solved the technical and production challenges of the satellites and had the largest constellation of its kind in low orbit."** (Ch3, 29 words) and **"In the same quarter that the cash pile shrank, it made its first orbital flight, carrying a new generation of Starlink satellites, and SpaceX says that was also Starship's first paying mission."** (Ch6, 32 words)
    Problem: too long for one breath.
    ID: F10. Label: cosmetic.
    Rewrite: split each at "and": "...SpaceX says. By then it had the largest constellation of its kind in low orbit."

21. **"Because the companies were under common control, as the filing puts it, SpaceX redrew every past year to include xAI and X."** (Ch4)
    Problem: "common control" is not explained (who controlled both?). A viewer can't tell why the past was redrawn.
    ID: NEW (unexplained term). Label: safe-but-noted (any added gloss needs a sourced row).

22. **"Counted that way, the group's sales grew every year."** (Ch4)
    Problem: the growth figures (10.4 to 18.7 billion, about 34% a year) are on screen only, and the brief's topic asks for revenue and growth. This is a candidate for the chapter's spoken figure if one of the others moves to screen.
    ID: F28. Label: cosmetic.

23. **"Money was tight as well. NASA's own history of the programme says plainly that SpaceX went through financial struggles."** (Ch1)
    Problem: placed after the 2008 failure, so it implies 2008. Sources says the book gives no year. "plainly" adds tone.
    ID: N13. Label: safe-but-noted.

24. **"...so from then on the money depended on flying again and again."** (Ch2)
    Problem: payments under the 2006 agreement continued after 2008 ($396m in all, on screen). "from then on" can be heard as "all of it".
    ID: N7. Label: safe-but-noted. Possible: "so from then on, the big money depended on flying again and again."

25. **"By March 2026, one Falcon 9 first stage had flown 34 times."** (Ch2)
    Problem: the source (c16 note) says "the ability to refly a first-stage 34 times". The fact-checker should confirm whether that means 34 flights or 34 re-flights.
    ID: N19. Label: safe-but-noted.

26. **"...the AI business made an operating profit for the first time in the figures SpaceX has published."** (Ch7)
    Problem: the Sources note (c57) lists Q1 2026 and 2023-2025 as losses but does not name Q2 2026. N20 asks that every reported level be checked.
    ID: N20. Label: safe-but-noted (fact-checker).

27. **"...carrying a new generation of Starlink satellites, and SpaceX says that was also Starship's first paying mission."** (Ch6)
    Problem: c87 holds both the quote "our first orbital Starship flight" and the fact "first revenue-generating mission". The fact-checker should confirm the source says they were the same flight. A listener may also ask who paid to carry SpaceX's own satellites.
    ID: N13. Label: safe-but-noted.

28. **"Coming first are SpaceX's next quarterly results, whose date it has not yet announced. Then, in the first half of 2027, SpaceX expects to close a deal to buy airwaves for its Starlink Mobile service."** (Payoff)
    Problem: "not yet announced" goes stale (Sources already says re-check before upload). "Starlink Mobile" is a new name first heard in the ending.
    ID: N10. Label: safe-but-noted.

29. **"On 12 June 2027, the lock-up that has kept all of Musk's own shares from being sold comes to an end."** (Payoff)
    Problem: the source says "Up to 6.4 billion shares"; the 8 Dec 2026 release (screen) may have touched some of his shares. "lock-up" is not explained to the ear.
    ID: N19. Label: safe-but-noted. Possible: "...the lock-up on Musk's own shares, the promise not to sell them, comes to an end."

30. **Sources wording that no longer matches the spoken line** (the facts match; the "said as" phrases are stale): Ch1 "said as 'the FAA called it'" (voice: "According to the FAA"), "the FAA thought that first failure had been caused..." (voice order differs); Ch4 "that business cost more than Starlink earned" and "The difference was the AI business" (voice: "it cost more...", "What made the difference..."); Ch5 "fell short ... by about 10 billion dollars" (voice: "ran about 10 billion dollars ahead of that cash"), "was already shrinking" (voice: "Already, ... was shrinking"); Ch6 "most of the building money goes to AI", "where SpaceX wants to put AI computers"; Ch7 "while Starlink's consumer subscribers kept growing"; Changes, ch 2-3 bridge, quoted as one sentence that the voice says as two.
    ID: N6. Label: cosmetic.

31. **"...and by 2017, SpaceX says, it was routinely recovering and reusing the first stage of its Falcon 9."** (Ch2)
    Problem: Sources says this quote is still "for the source-researcher to add to c16's quote". The spoken claim has no row of its own yet.
    ID: N15. Label: safe-but-noted (the fact-checker confirms the row exists before PASS).

32. **"...and what is all this money building now?"** (Hook) and **"Of that quarter's sales..."** (Promise)
    Problem: money doesn't build (M17). "that quarter" points back to "the three months to September 2026", which the voice never called a quarter.
    ID: M17, M12. Label: cosmetic.

33. **"Meanwhile, Starlink was turning into a big business."** (Ch3), **"But in June 2026, SpaceX published its prospectus..."** (Ch4), **"Its sales were growing fast as well."** (Ch6)
    Problem: the joining words don't match what came before. "Meanwhile" has no parallel event, "But" turns nothing, and "as well" has nothing to be "as well as".
    ID: M13, M19. Label: cosmetic.

34. **"...ahead of plans that the filings themselves call expectations."** (Payoff)
    Problem: hard to follow by ear.
    ID: F24. Label: cosmetic (covered by the rewrite in finding 1).

Findings: 34

## Scored read

Read as one passage, this is a joined-up story with a clear spine (who paid at each step), honest attribution and arithmetic said aloud ("about 2 dollars and 18 cents", "705 million dollars was left over, which matches the total SpaceX itself reported"). Chapter 3's turn ("By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets") is a real midpoint flip. What holds it below the bar:
- a few links the sources don't make (lenders paying for building, "So" before the IPO, backlog as something the spending buys);
- one dropped scope word in a "first";
- a payoff that recaps and contradicts chapter 1 ("First it was NASA");
- the same fact said twice in three places;
- chapter 5 setting a nine-month profit against one quarter's cash;
- chapter 2's run of dated milestones.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 80 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." (concrete number and comparison in line 1; the question is spoken by line 4; line 3 "let us follow the money" is meta, and "building things" is vague) |
| 2 | Story engine | 75 | "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets" (real midpoint flip; offset by chapter 2's milestone list and chapter 5's period switch) |
| 3 | Ear fit | 72 | "In December 2015, SpaceX landed a rocket that had been launched to space back on Earth." (garden path; CV 0.39, 11 sentences over 25 words, distinct openers 0.48) |
| 4 | AI-pattern load | 82 | ai_tells: 0 phrase hits, 0 AI words, 1 self-answered question, 5 participial tails; opener monotony 0.48 is the one flagged tell |
| 5 | Specificity | 86 | "For every dollar the AI business brought in that quarter, SpaceX spent about 2 dollars and 18 cents building for it." (named sources, our arithmetic said aloud; group growth left on screen) |
| 6 | Ending | 70 | "First it was NASA, which paid only when each step worked." (recap that contradicts chapter 1; the planted NASA / prospectus quote pair is a good callback, but "our growth strategy" is heard as the narrator) |
| 7 | Fact integrity | FAIL | "Since June 2026, shareholders and lenders have paid for the building" (Sources c45: the bonds repaid a bridge loan) and "a privately developed liquid-fuelled rocket" (c07: "privately-developed and operated") |

Overall = (80 + 75 + 72 + 82 + 86 + 70) / 6 = 77.5, rounded to 78.

Score: 78/100
Fact integrity: FAIL

Verdict: a well-built, honestly sourced story that a viewer can follow, held back by three unsupported links, one widened "first", a recap ending that contradicts chapter 1, and facts said twice. All of them are line edits and need no new research.

Send back (stage: **line edit**, to the scriptwriter): findings 1-18 (every REAL), with 19 and 20 if convenient. Stage **draft**: finding 5 (choose one period for chapter 5's comparison) and finding 13 (re-tell chapter 2's second half as one story). The fact-checker should check findings 25-27 and 31 against their rows before round 2. The viewer test (value_review_prompt.md) runs separately in its own fresh context and is not part of this score.

## Handoff note

1. **Done:** cold review of draft 1b, round 1 (Script sha 131c40c23dab): 34 findings (18 REAL), scorecard, report at content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft1b.md; no other file touched.
2. **Checks run:** none run by me (per brief); read the attached ai_tells output (must-be-empty lists empty; distinct first words 0.48 flagged) and fact_diff (first review, nothing to compare).
3. **Open doubts:** findings 25 (34 flights or 34 re-flights), 26 (AI's Q2 2026 result not in c57's note), 27 (Starship's first orbital flight = its first paying mission?), 31 (the 2017 reuse quote has no row yet): the fact-checker should confirm. My FAIL rests on findings 1 and 2; if the fact-checker reads c07's wording as acceptable, finding 1 alone still fails it.
4. **For the next stage:** the scriptwriter fixes REAL 1-18; keep the NASA/prospectus quote pair as the ending callback but mark the speaker; re-run ai_tells (target distinct openers >= 0.6) and fact_diff; round 2 is a fresh reviewer.
5. **Definition of done met:** yes (scorecard filled, score given, every REAL finding has a rewrite); the script does not pass (78, fact integrity FAIL): goes to the scriptwriter.
Suggestion: NEW: add a check to contract_check or fact_diff that every `said "..."` / `said as "..."` phrase in Sources appears word for word in the spoken text (finding 30 found about ten stale ones), and an ai_tells flag for "our"/"we" inside quotation marks with no speaker named in the same sentence (finding 9).

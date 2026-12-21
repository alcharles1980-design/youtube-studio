Script sha: 58a35350e8c7
Claims sha: 0113118c9da1
Revision: aadeec1
Claims blob: cb6682fbbf97f2ccb6096977d7cfad86bb61746f
Spoken sha: c0fddd11b678
Screen sha: 4ab36934f413
Scope: full

# Cold review, 2026-12-17-spacex-filings-story, draft 3a, round 3 (18 Dec 2026)

Reviewer: cold-reviewer, fresh context. Read: the frozen script.md (spoken text only), channel/RULES.md R2, R10, R11, R13, channel/SCRIPT_FLAWS.md A-C and "How to review a script", pipeline/qa/cold_review_prompt.md, learning/agents/cold-reviewer.md, my row in channel/AGENT_STANDARDS.md, and the two attached tool outputs (ai_tells, fact_diff). I did not read the outline, the drafts, the handoff notes or any earlier scorecard. The script's own "Changes" section sits inside script.md and describes earlier review findings; I skipped it and scored the spoken text only (see Suggestion). Spot checks against the frozen sources: 424B4 line 10363 ("boosters 34 times as of March 31, 2026"), line 808 (Dragon, "first commercial spacecraft"), Q3 release lines 362 (Starbase, Louisiana) and 661 (1.7 GW nameplate). All four match the script.

Tool evidence: 139 sentences, 2,195 words, mean 15.8 words; CV 0.38 (just above the 0.35 flag); 5 spoken sentences over 25 words; distinct first words 0.60 (right at the line); 0 AI words; 0 fake suspense; 4 participial tails; SAME FACT TWICE and KNOWN-WRONG are empty; one MONTH WITHOUT A YEAR ("In late June"). fact_diff: the two changes since draft 3 (1.7 GW "nameplate computing capacity", rockets "grew slowly") are intended and match Sources (Q3 release line 661; c27/c28 +7.6%). Its two WARN lines quote the Changes log, not the Sources section.

## Findings

Part 1 sweep, by class (every instance; the numbers point to the findings below):
- A (spoken style): F2/F26 18; F4 15; F5 20; F12 22; F14 rhythm at the line (CV 0.38, openers 0.60), no single fix; F18 participial tails ("using Dragon", "handing part of the company", "carrying a new generation", "keeping people paid" inside a quote): a few, not a habit, no finding; F27 14; F1, F3, F6, F7, F8, F10, F11, F13, F15 (one self-answered question, the Payoff callback, allowed), F16, F17, F19-F25, F28, F29: none found.
- B (meaning slips): M2 (pointer) 3, 10; M6b 2; M9 1; M10 (same point twice, "a fact said twice is REAL" for this stage) 4, 5, 6, 7, 8; M13 10; M14 12, 13; M17 17; M12, M15, M18 (the rockets "brought in" for the rocket business is clear enough by ear), M19 (every chapter has a bridge line), M20-M22: none found.
- C (facts): N3/N10 9, 18, 24; N17-lite 16; N13 none (both "a year in which" and "In the same three months in which" juxtapose without a cause word); N1 none outright (see 6 on the Payoff's order); N2, N4-N9, N11, N12, N14-N16, N18-N20: none found. Every spoken number I traced has a Sources line.

1. "By our arithmetic, its spending on building ran about 10 billion dollars ahead of the cash the business brought in during that quarter." (Chapter 5; again in the Payoff: "With building now running ahead of what the business brings in")
   - Problem: "brought in" means sales everywhere else (Promise: "the rockets brought in about one dollar in every eight"; Chapter 3: "brought in from all of its sales"), and the Hook says the same quarter's 19.6 billion was "more than the 14.6 billion it took in". A listener who did the Hook's sum hears a 5 billion gap, then a 10 billion gap for "the cash the business brought in" in the same three months. Here the words mean operating cash (c76), not sales.
   - ID: M9 (one phrase used for two different measures nearby).
   - Label: REAL.
   - Rewrite: "By our arithmetic, its spending on building ran about 10 billion dollars ahead of the cash left over from running the business that quarter, after its day-to-day costs." Payoff: "With building now running ahead of the cash the business itself produces, it is the share sale's cash that is being spent."

2. "Almost two years on, a Dragon capsule berthed at the space station, which SpaceX counts as the first commercial spacecraft to deliver cargo there and bring cargo back." (Chapter 2)
   - Problem: "which" follows "the space station", so the ear hears the station called the first commercial spacecraft.
   - ID: M6b.
   - Label: REAL.
   - Rewrite: "Almost two years on, a Dragon capsule berthed at the space station. SpaceX counts Dragon as the first commercial spacecraft to deliver cargo there and bring cargo back."

3. "To see how SpaceX itself was doing, we added up what each of its three businesses made or lost from its operations." and "...which matches the total SpaceX itself reported." (Chapter 5)
   - Problem: Chapter 4 has just set "SpaceX's own" sales against "the whole group", so "SpaceX itself" now sounds like the old SpaceX without xAI, the opposite of what is meant. "its operations" also hangs between "SpaceX" and "each of its businesses".
   - ID: M16 (one firm, two names), M2.
   - Label: REAL.
   - Rewrite: "To see how the whole group was doing, we added up what each of its three businesses made or lost from running it, using SpaceX's own figures for the first nine months of 2026." Then: "...which matches the total SpaceX reported."

4. "It lost money in 2025, a year in which it spent 3 billion dollars on research for Starship..." then two sentences later "The rocket business it is famous for was losing money." (Chapter 3)
   - Problem: the same fact twice within four sentences.
   - ID: M10.
   - Label: REAL.
   - Rewrite: end the flip on the new point: "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets, and the rockets it is famous for were the part losing money." Then cut the last sentence, or keep it and cut "It lost money in 2025" by starting "In 2025 it spent 3 billion dollars on research for Starship...".

5. "Some questions the filings leave open. They don't say who that one customer is, or how the money from the share sale will be split between its uses. Nor do they say anything more about why the Tesla talks ended." (Chapter 7)
   - Problem: all three "open questions" have already been told. The customer "which the filing does not name" was five sentences earlier; "gave no amount for any of them" is in Chapter 4; the Tesla quote is the line before. The opener is also a fronted fragment-like cue.
   - ID: M10, F2.
   - Label: REAL.
   - Rewrite: keep one place for each. Drop "which the filing does not name" from the customer line and the proceeds clause from Chapter 4's last line, or cut this paragraph to: "And the filings leave some questions open: who that one customer is, how the share sale's money will be split, and what lay behind 'price and other terms'." (Check that F6 is read aloud as one sentence.)

6. "In the first nine months of 2026, Starlink's profit more than covered the running losses of the other two businesses." (Payoff)
   - Problem: it repeats Chapter 5's "Over those nine months, Starlink's profit was bigger than the losses of the rockets and AI put together". Placed between "After that came the millions paying for Starlink" and "Since June 2026, it has been the shareholders", it also blurs the time order: June sits inside those nine months, so a listener can hear two different payers for the same months.
   - ID: M10, M14.
   - Label: REAL.
   - Rewrite: "After that came the millions paying for Starlink, whose profit still covers the running losses of the other two. But the building is paid for differently: since June 2026, it has been the shareholders who bought into the share sale, along with the buyers of its bonds."

7. "What was left over came to 705 million dollars, which matches the total SpaceX itself reported. Running the business made a small profit." (Chapter 5)
   - Problem: the last sentence restates the 705 million result.
   - ID: M10.
   - Label: REAL.
   - Rewrite: "What was left over, a small operating profit of 705 million dollars, matches the total SpaceX reported."

8. "Further out, the plan reaches all the way to orbit. SpaceX wants to put AI computers on satellites. In the words of its prospectus, 'We expect to begin deploying our orbital AI compute satellites as early as 2028'." (Chapter 6)
   - Problem: three sentences carry one fact, and the quote says it a third time.
   - ID: M10.
   - Label: REAL.
   - Rewrite: "Further out, SpaceX wants to put AI computers on satellites. In the words of its prospectus, 'We expect to begin deploying our orbital AI compute satellites as early as 2028'."

9. "Today Musk is SpaceX's chief executive, its chief technical officer and the chairman of its board." (Chapter 7)
   - Problem: the Sources line is the 424B4 cover of 11 Jun 2026 (c02), but the voice says "Today" in a video for December 2026 and later. It says more than the source dates and goes stale.
   - ID: N3, N10.
   - Label: REAL (fact-checker to confirm whether a later filing carries the titles; until then scope it).
   - Rewrite: "At the share sale, Musk was SpaceX's chief executive, its chief technical officer and the chairman of its board."

10. "None of this means the business was standing still." (Chapter 6 opener)
    - Problem: Chapter 5 never suggested the business was standing still; it showed heavy spending. The turn doesn't match, so it reads as a seam.
    - ID: M13.
    - Label: cosmetic.
    - Rewrite: "The spending was racing ahead, but so were sales."

11. "Customers have signed up for jobs SpaceX has been paid or promised for but has not yet done, which it calls its backlog." (Chapter 6)
    - Problem: "paid or promised for" is hard to follow by ear.
    - ID: F10 (ear), NEW wording.
    - Label: cosmetic.
    - Rewrite: "That is work customers have signed up for, some of it already paid for, that SpaceX has not yet done. It calls this its backlog."

12. "Meanwhile the rockets kept failing. Falcon 1's next attempt, in March 2007..." (Chapter 1)
    - Problem: the paragraph before runs forward to "later", "eventually" and a 2013 interview, then this jumps back to 2007. "Meanwhile" just about carries it.
    - ID: M14.
    - Label: safe-but-noted.
    - Rewrite (optional): "Back in 2007, the rockets were still failing."

13. "Within three years of that first launch, SpaceX says, it had solved the satellites' technical and production problems... Service for customers was switched on in 2020." (Chapter 3)
    - Problem: time runs from about 2022 back to 2020.
    - ID: M14.
    - Label: cosmetic.
    - Rewrite: put "Service for customers was switched on in 2020" before the "within three years" sentence.

14. "SpaceX says ... By its own account ... by SpaceX's own count" (Chapter 3, three in five sentences)
    - Problem: an attribution tic. These are the company's boasts, so one spoken attribution is right, but three is too many.
    - ID: F27.
    - Label: cosmetic.
    - Rewrite: "Within three years of that first launch, SpaceX says, it had solved the satellites' technical and production problems and built the largest constellation of its kind in low orbit." Keep "by SpaceX's own count" on the mass line.

15. "By 2017, according to its prospectus, ... By March 2026, one first stage had been reflown 34 times." (Chapter 2)
    - Problem: two sentences in a row open with "By".
    - ID: F4, F14.
    - Label: cosmetic.
    - Rewrite: "...and as of March 2026, one first stage had been reflown 34 times."

16. "As she put it, 'I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it'." (Chapter 1)
    - Problem: "As she put it" makes the quote sound like her wording of the previous sentence (finding investors, pre-selling launches), but the quote is about keeping the company alive.
    - ID: N17 (mild).
    - Label: cosmetic.
    - Rewrite: "In her words, 'I was focused on keeping the company alive...'".

17. "One customer, which the filing does not name, brought in 20.9 percent of SpaceX's revenue in 2025." (Chapter 7)
    - Problem: a customer doesn't "bring in" revenue; the company does. This is also a third sense of "brought in" (see 1).
    - ID: M17.
    - Label: cosmetic.
    - Rewrite: "One customer accounted for 20.9 percent of SpaceX's revenue in 2025."

18. "Three things come next. The first is SpaceX's next quarterly results, whose date it has not yet announced. Later, in the first half of 2027..." (Payoff)
    - Problem: an announcer cue, a list that says "the first" but never "the second" or "the third", and a clause that goes stale once the date is set. "Starlink Mobile" is heard here for the first time.
    - ID: F2, F26, N10.
    - Label: cosmetic.
    - Rewrite: "Next come SpaceX's quarterly results, then, in the first half of 2027, a deal to buy airwaves for a Starlink mobile phone service, and on 12 June 2027 the end of the lock-up on Musk's own shares..." (re-check the results date before upload).

19. "...SpaceX reported 1.7 gigawatts of nameplate computing capacity." (Chapter 6)
    - Problem: "nameplate" is jargon to the ear, and the number gets no scale.
    - ID: F24-lite.
    - Label: cosmetic.
    - Rewrite: "...SpaceX reported 1.7 gigawatts of installed computing capacity." The 10-Q defines nameplate as installed GPUs times their power (10-Q line 1484), so "installed" keeps the scope.

20. Repeated words close together: "Dragon capsule" three times in Chapter 2's first three paragraphs; "programme" twice in a row; "private money ... private share sale"; "A rocket that lands..." then "A rocket that can fly that often...".
    - ID: F5.
    - Label: cosmetic.
    - Rewrite: "the capsule" on the second mention; "for that programme" -> "for it".

21. "Sales in the third quarter had grown fast against a year earlier, with the AI business growing fastest." (Chapter 5)
    - Problem: the past perfect has nothing to anchor it, and "grown ... growing" sit side by side.
    - ID: F5, NEW tense.
    - Label: cosmetic.
    - Rewrite: "In the third quarter, sales were far higher than a year earlier, and the AI business grew fastest."

22. "The money came in steps, though. NASA would pay as each agreed milestone was completed. The first steps were financial: ... Others were design reviews and tests on the way to demonstration flights." (Chapter 1)
    - Problem: four flat explaining sentences in a row, a little pasted.
    - ID: F12, V13.
    - Label: cosmetic.
    - Rewrite: "The money came in steps, though: NASA would pay only as each agreed milestone was completed. The first steps were financial, with SpaceX showing it could raise its own part of the cost, and later ones were design reviews and tests on the way to demonstration flights."

23. "Because the companies were under common control, as the filing puts it, ..." (Chapter 4)
    - Problem: "common control" is not explained, so the listener isn't told why.
    - ID: NEW.
    - Label: safe-but-noted (a gloss needs a sourced row).

24. "In late June it also sold bonds." (Chapter 5)
    - Problem: ai_tells flags a month without a year. Summer 2026 has just been set, so it is clear in context.
    - ID: N10.
    - Label: safe-but-noted.

25. AI's first operating profit (Q3 2026) is told in Chapter 7, two chapters after the Q3 story that says "most of that building was for AI".
    - Problem: the quarter's biggest AI turn sits away from the quarter's own chapter and reads as an afterthought under "good news".
    - ID: NEW (story order).
    - Label: safe-but-noted (an outline-level choice).

Findings: 25

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." It has a concrete number with a felt comparison, then the 2006 failure as the twist and the question by line 4; "Its own filings ... let us follow the money" is a little throat-clearing. |
| 2 | Story engine | 80 | "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets." It has a real midpoint flip and every chapter has a bridge, but Chapter 6's turn ("None of this means...") is a seam and Chapter 7 becomes a list. |
| 3 | Ear fit | 78 | "Customers have signed up for jobs SpaceX has been paid or promised for but has not yet done, which it calls its backlog." CV 0.38, openers 0.60 and five 25+ word sentences; the "which" slip (2) and "SpaceX itself" (3) both trip the ear. |
| 4 | AI-pattern load | 85 | "SpaceX says ... By its own account ... by SpaceX's own count." There are no AI words, no fake suspense and no mic-drops, but an attribution cluster, "Three things come next" and several same-point restatements. |
| 5 | Specificity | 92 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." It names its sources, says the sums aloud and gives dated figures throughout. |
| 6 | Ending | 78 | "In 2026, SpaceX's prospectus said the money from its share sale was 'to fund our growth strategy'." It lands on a planted callback (Chapter 1's milestone words), but the Payoff before it is largely a recap and repeats Chapter 5 (6). |
| 7 | Fact integrity | PASS | Every spoken number traced has a Sources line, and four spot checks against the frozen sources match. "Today" for Musk's titles (9) goes beyond its June 2026 source; that is a scope fix, not a wrong fact. |

Overall = (88 + 80 + 78 + 85 + 92 + 78) / 6 = 83.5, given as 84.

Score: 84/100
Fact integrity: PASS

Verdict: the script tells a clear, well-sourced money story with a real midpoint flip and a planted ending, but nine REAL findings remain. The worst are "brought in" meaning two different measures across the Hook and Chapter 5 (a 5 billion against a 10 billion gap for the same quarter), a "which" that calls the space station a spacecraft, and five places that say the same fact twice. Send findings 1-9 back to the line-edit stage (scriptwriter). None needs the outline. Finding 25 is an outline-level note for the story-editor only if the line edit opens Chapter 5. This was round 3: by the prompt and review.py, a fourth scored round needs Albert's word, so the open findings go to him with the fixes.

Handoff note (cold-reviewer -> scriptwriter, via the showrunner):
1. Done: cold review of draft 3a, round 3, written to content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft3a.md; 25 findings (9 REAL, 12 cosmetic, 4 safe-but-noted). Score 84/100, fact integrity PASS.
2. Checks run: read the attached ai_tells (CV 0.38, openers 0.60, SAME FACT TWICE empty, KNOWN-WRONG empty, one month without a year) and fact_diff (2 intended changes, 2 WARNs on Changes-log text only); spot-checked 4 facts against the frozen sources (424B4 lines 808 and 10363; Q3 release lines 362 and 661), all match. No tool run by me.
3. Open doubts: finding 9 ("Today Musk is...") needs the fact-checker to say whether any filing after 11 Jun 2026 carries his titles; finding 1's rewrite needs a wording the c76 row supports ("cash from operations").
4. For the next stage: fix 1-9 as line edits (no outline change). This was the third scored round, so a fourth needs Albert's word (review.py launch refuses it otherwise); send him the open findings with the fixed draft.
5. Definition of done met: yes for this review (scorecard filled, score given, every REAL finding has a rewrite); the script does not pass (84 < 85, 9 REAL).
6. Suggestion: NEW. ai_tells.py's SAME FACT TWICE only catches two date forms side by side, and it missed five same-point repeats here (findings 4-8). Add a check that flags two sentences within 6 of each other that share a number, or share a subject plus a profit/loss verb ("lost money" / "losing money"). Also move a script's "Changes" log out of script.md (into drafts/ or audits/): it quotes earlier scorecards' findings inside the file the cold reviewer must read, which is the anchoring i027 forbids.

Suggestion: NEW. Extend ai_tells.py's SAME FACT TWICE to flag nearby sentences that repeat a number or a profit/loss claim about the same subject (it missed findings 4-8), and keep the script's Changes log out of script.md so the cold reviewer is not shown earlier findings (i027).

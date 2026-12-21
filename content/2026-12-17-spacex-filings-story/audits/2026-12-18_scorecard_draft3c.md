Script sha: d96928729f1a
Claims sha: f3785428cc98
Revision: 755600c
Claims blob: aedcce78bcd238fe8eef86d02b76a114a54d4425
Spoken sha: 1c43c8ddf998
Screen sha: 4ab36934f413
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 3c, round 4 (18 Dec 2026)

Reviewer: cold-reviewer, fresh context. Read: the frozen script.md, `pipeline/qa/cold_review_prompt.md`, `channel/SCRIPT_FLAWS.md` sections A to C and "How to review a script", `channel/RULES.md` R2, R10, R11 and R13, `channel/AGENT_STANDARDS.md`, `learning/agents/cold-reviewer.md`, and the attached ai_tells and fact_diff outputs. I also looked up claims.yaml rows c08, c16, c57, c87 and c91 to check wording. I did not read the outline, the drafts, the writer's handoffs or any earlier scorecard. Note: script.md's own "## Changes" section quotes the earlier rounds' finding numbers. I could not avoid reading it, so I report it here (see the Suggestion).

Score: 86/100
Fact integrity: PASS

## Findings

Ranked worst first. Part 1's sweep, class by class, follows the numbered list.

1. **"Later, Dragon carried people as well." then "Next came a different kind of first. In December 2015, SpaceX launched a rocket to space and then landed it back on Earth..."** (chapter 2)
   - Problem: time runs backwards. Crew flights began in 2020 (c17), and "Next came" then takes the story back to 2015. ai_tells cannot see this because the year 2020 is not spoken. A viewer who knows Crew Dragon flew in 2020 hears the story go back five years.
   - Flaw: M14. Label: **REAL**.
   - Rewrite: "Meanwhile, SpaceX was chasing a different kind of first. In December 2015, it launched a rocket to space and then landed it back on Earth, a feat the company itself describes as 'what many deemed impossible'." Or move "Later, Dragon carried people as well" to the end of the reuse paragraph.
2. **"The filings leave three questions open. They don't say who that one customer is, how the money from the share sale will be split, or what lay behind the end of the Tesla talks."** (chapter 7)
   - Problem: one paragraph earlier the voice quoted the filing's reason, "unable to reach agreement on price and other terms". Saying the filings don't say "what lay behind" the end reopens a point the script has just settled, and it can be heard as a contradiction.
   - Flaw: M13 (N1 to the ear). Label: **REAL**.
   - Rewrite: "...how the money from the share sale will be split, or which terms, beyond price, the two sides could not agree on." (Sources already scope this to "reasons beyond 'price and other terms'", c49.)
3. **"In late June it also sold bonds."** (chapter 5)
   - Problem: ai_tells lists it under MONTH WITHOUT A YEAR. AGENT_STANDARDS section 5 says that list must be empty. The Changes section keeps it on purpose, but nobody has waived the gate.
   - Flaw: N10. Label: **REAL** (against the gate; the context does make the year clear).
   - Rewrite: "Later that month, it also sold bonds." The sale closed on 15 June and the bonds were issued on 26 June (c45 note), so no new row is needed and no month is named.
4. **Visual note, chapter 7: "Name card ELON MUSK, TODAY: CEO, CHIEF TECHNICAL OFFICER, CHAIRMAN"**
   - Problem: the voice now says "At the share sale, Musk was...". The card still says TODAY, a claim the source does not date. This is not scored; it is for the scriptwriter or art-director before the pictures stage.
   - Flaw: P6b. Label: **REAL**.
   - Fix: "ELON MUSK, AT THE SHARE SALE (JUNE 2026): CEO, CHIEF TECHNICAL OFFICER, CHAIRMAN".
5. **"SpaceX's filings also show work lined up ahead. That is work customers have signed up for, some of it already paid for, that SpaceX has not yet done. SpaceX calls this its backlog. This backlog grew from 28.4 billion dollars..."** (chapter 6)
   - Problem: four stacked sentences. "work" appears twice and "SpaceX" three times, and "backlog. This backlog" chains them. It reads like definitions pasted in a row.
   - Flaw: F12, F4. Label: cosmetic.
   - Rewrite: "SpaceX's filings also show work lined up ahead, which it calls its backlog: jobs customers have signed up for, some already paid for, that it has not yet done. That backlog grew from 28.4 billion dollars at the end of 2025 to 63 billion nine months later."
6. **"Third-quarter sales were far higher than a year earlier, and the AI business grew fastest."** (chapter 5) and **"The spending was racing ahead, but so were sales. Over the first three quarters of 2026, they almost doubled..."** (chapter 6)
   - Problem: the same point (sales up a lot on a year earlier) is made twice within six paragraphs, for two different periods.
   - Flaw: M10. Label: cosmetic.
   - Fix: keep chapter 6's figure, and cut chapter 5's sentence or reduce it to the AI clause: "In the third quarter, the AI business was the fastest-growing of the three."
7. **"Starlink's profit in the third quarter was well above a year earlier. And in that quarter on its own..."** (chapter 7)
   - Problem: echoes chapter 5's "far higher than a year earlier" and "the third quarter on its own". ai_tells lists "a year earlier and" and "quarter on its own".
   - Flaw: F22, F5. Label: cosmetic.
   - Rewrite: "Starlink's third-quarter profit was about twice what it had been a year before" (if a row allows it), or "And in that same quarter, the AI business..."
8. **"NASA later added more to the deal, but SpaceX still had to find the rest. Eventually SpaceX itself put in over half of the total."** (chapter 1)
   - Problem: "the total" points at a sum that was never named (the programme's cost). "SpaceX" appears twice running.
   - Flaw: M12, F5. Label: cosmetic.
   - Rewrite: "NASA later added more to the deal, but SpaceX still had to find the rest, and in the end it put in over half of the programme's total cost."
9. **"Raising that money was hard, and the same history says SpaceX went through financial struggles."** (chapter 1)
   - Problem: the same point twice in one sentence ("hard", "struggles").
   - Flaw: M10. Label: cosmetic.
   - Rewrite: "Raising that money was hard: the same history says SpaceX went through financial struggles." Or keep only the attributed half.
10. **"In her words, 'I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it'."** (chapter 1)
    - Problem: "In her words" promises the same idea again, but the quote is about survival, not about investors and customers.
    - Flaw: NEW (a quote's lead-in claims it restates the line before). Label: cosmetic.
    - Rewrite: "Looking back, she said, 'I was focused on keeping the company alive...'"
11. **"From here on, every figure we give is for the whole group."** (chapter 4)
    - Problem: later chapters give figures for single businesses (Starlink profit, AI's $2.18), so "whole group" can be heard too literally.
    - Flaw: NEW (scope sentence wider than meant). Label: cosmetic.
    - Rewrite: "From here on, every figure we give includes xAI and X."
12. **"By our arithmetic, its spending on building ran about 10 billion dollars ahead..."** (chapter 5)
    - Problem: attribution load. "by our arithmetic" is said twice, plus "on our reading" and "we added up". The company attributions (says, counts, describes, own count, according to) come about a dozen times. Most are earned boasts; this one is not needed one paragraph after "we added up".
    - Flaw: F27. Label: cosmetic.
    - Rewrite: "Its spending on building ran about 10 billion dollars ahead of the cash its operations produced that quarter."
13. **"Almost two years on, the capsule berthed at the space station..."** (chapter 2)
    - Problem: "berthed" is jargon to the ear.
    - Flaw: NEW (unglossed jargon). Label: cosmetic.
    - Rewrite: "...the capsule was attached to the space station..." (if c15 allows it).
14. **"There is good news in the same filings, too."** (chapter 7 opening)
    - Problem: a weak bridge. "too" has nothing good to lean on, because chapter 6 ended on plans, not news. The chapter is titled "What could go wrong" and opens on good news.
    - Flaw: M19. Label: cosmetic.
    - Rewrite: "Before the risks, the same filings carry some good news."
15. **Sources "said" wordings that no longer match the voice**
    - Chapter 3: "In 2025 it spent it spent 3 billion" (typo).
    - Chapter 4: "It named AI computing first ... but gave no amount for any of them" (spoken now: "AI computing came first in its list, then launch and satellites").
    - Chapter 5: "Running the business made a small profit" (not spoken).
    - Chapter 6: the backlog gloss "jobs SpaceX has been paid or promised for", "In the same three months ... it made its first orbital flight", and "Further out, the plan reaches all the way to orbit" (cut, but still listed as our reading).
    - Payoff: "The first is SpaceX's next quarterly results, whose date..."
    - The facts behind each line are unchanged, so fact integrity stands. But "said" is defined as the spoken words.
    - Flaw: N6, N15. Label: cosmetic.
    - Fix: update each "said" to the spoken wording.
16. **fact_diff WARNs**: "SpaceX counted 1.7 ..." and "In late June it also sold bonds, and used the money ...". Both are in old Changes entries (drafts 2 and 3), not in Sources lines. The current chapter 5 and 6 Sources lines match the voice. The 9 gone and 3 new mentions are the rewordings the Changes section names. The two 3c edits match their Sources ("Of those two, the rockets were the part losing money", c27 -$657m; "Others were design reviews and tests", c127). Label: safe-but-noted.
17. **"With building now running ahead of the cash the business itself produces, it is the share sale's cash that is being spent."** (Payoff)
    - Problem: the answer rests on one quarter (Q3 2026) and on our reading that money can be traced to its source. Chapter 5 marked it as our reading; the Payoff states it as fact.
    - Flaw: N13, N14. Label: safe-but-noted.
    - Rewrite: "...on our reading, it is the share sale's cash that is being spent."
18. **"Starship made its first orbital flight in the same three months in which the cash pile shrank..."** (chapter 6)
    - Problem: putting the two side by side hints at a link (spending on Starship drained the cash) that no source makes.
    - Flaw: N13. Label: safe-but-noted.
    - Rewrite: "In the third quarter, Starship made its first orbital flight..."
19. **"According to SpaceX, that was also Starship's first paying mission."** c87's saved quote does not contain the words "revenue-generating"; Sources hands this to the fact-checker. Flaw: N15. Label: safe-but-noted (fact-checker).
20. **Payoff and Promise**
    - The Promise asks "which of the three pays for the others?". The Payoff never calls that question back (chapter 5 answers it), and it leaves out the AI business's customers, who bring in about half of sales.
    - Flaw: NEW (a promise question answered mid-video but not at the payoff). Label: safe-but-noted.
    - Rewrite: "After that came the millions paying for Starlink, whose profit carried the other two businesses through the first nine months of 2026." The Changes section says a line like this was cut as a repeat, so this is the writer's choice.
21. **"SpaceX's next quarterly results come first, though it has not yet announced their date."** This can go stale before upload; Sources already ask for a re-check. Flaw: N10, N3. Label: safe-but-noted.
22. **Words the listener may not follow:**
    - "common control" (chapter 4);
    - "nameplate computing capacity" (chapter 6; kept as the filing's scope word, N19);
    - "bridge loan" (chapter 5).
    - Flaw: NEW (jargon). Label: safe-but-noted.
23. **"Meanwhile the rockets kept failing. Falcon 1's next attempt, in March 2007..."** It follows Shotwell's interview ("later", 2013) and NASA's later top-up. "Meanwhile" covers the jump back to 2007, but the listener does jump. Flaw: M11. Label: safe-but-noted.

Findings: 23

### Part 1 sweep, class by class (every instance, by finding number)

**A, spoken style**
| Flaw | Result |
|---|---|
| F1, F2, F3 | none |
| F4 | 5 |
| F5 | 7, 8. "brought in" twice in the Promise is a deliberate parallel; fine. |
| F6 | none |
| F7 | Same-length runs: the NASA agreement passage, and the end of chapter 4 into chapter 5. Both read acceptably aloud. |
| F8 | Triplets: all are real lists (three titles, three vehicles); fine. |
| F10, F13 | 7 spoken sentences over 25 words. None is unfollowable; the longest is the Payoff's shareholders line. |
| F12 | 5 |
| F14 | CV 0.38 and distinct openers 0.61: both just pass. |
| F15 | One self-answered question (Payoff), which is allowed. |
| F16, F17, F21, F23, F25 | none |
| F18 | 4 participial tails; "handing" is a gloss, fine. |
| F19 | Mild only: "the filings point to", "The filings leave". Acceptable for documents. |
| F20 | none |
| F22 | 7 |
| F24 | none |
| F26 | Shotwell's two-item answer joins; fine. |
| F27 | 12 |
| F29 | none; one date per line throughout. |

**B, meaning**
| Flaw | Result |
|---|---|
| M10 | 6, 9 |
| M11 | 23 |
| M12 | 8. Also "that first launch" (chapter 3) one sentence after "Service ... 2020": it is clear enough, so not counted. |
| M13 | 2 |
| M14 | 1 |
| M15, M16, M17, M18, M20, M21, M22 | none |
| M19 | 14 |
| New | 10, 11, 13 |

**C, facts**
| Flaw | Result |
|---|---|
| N1 | none in the facts (2 is to the ear) |
| N3, N10 | 3, 21 |
| N6, N15 | 15, 19 |
| N13, N14 | 17, 18 |
| N20 | The AI "first" is checked at every level (Sources, c57). |

Every spoken number was checked against its Sources line:
- 1 in 8 (12.1%);
- 34% ((18,674 / 10,387)^0.5 - 1);
- 705 (5,211 - 1,211 - 3,295);
- 2.18 (16,444 / 7,560 = 2.175);
- about 10bn against about 10.15bn;
- almost double (+97.5%);
- 28.4 to 63;
- almost two years (4 Jun 2010 to 25 May 2012).

All match.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." Concrete in line 1, a failed-rocket twist, and the question said by 0:30. "Its own filings ... let us follow the money" is slightly roadmap. |
| 2 | Story engine | 86 | "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets." A real midpoint flip and bridged chapters. Costs: the backwards jump in chapter 2 (1) and the reopened Tesla point (2). |
| 3 | Ear fit | 80 | "SpaceX calls this its backlog. This backlog grew..." Mostly one-breath sentences, but CV 0.38, openers 0.61 and a few stacked passages. |
| 4 | AI-pattern load | 87 | 0 AI words, no fake suspense, no mic-drops, one allowed self-answered question. Attribution load (F27) and echoes (F22) keep it from 90+. |
| 5 | Specificity | 92 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." Named sources, sums said aloud. |
| 6 | Ending | 84 | "In 2026, SpaceX's prospectus said the money from its share sale was 'to fund our growth strategy'." A planted callback against NASA's milestone words. The Payoff's answer is partly a recap, and the Promise question is not called back. |
| 7 | Fact integrity | PASS | No spoken fact, number, name, date or quote differs from Sources. Stale "said" wordings (15) are notes, not fact changes. |

Overall = mean of 1-6 = 517 / 6 = **86**.

Verdict: the script reaches the pass mark, with facts PASS. It now sounds like one narrator telling a joined-up story, with a clear spine and an ending that pays off. Three small REAL line edits remain in the spoken text (1, 2, 3), plus a visual-note fix (4). All are single-line changes for the scriptwriter (line edit stage, not draft or outline). None changes a fact, and none should need a new scored round: a fact_diff and the fact review on the new sha cover them.

Done: cold review of draft 3c (round 4), written to content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft3c.md; Score 86/100, Fact integrity PASS, 23 findings (4 REAL, 12 cosmetic, 7 safe-but-noted).
Checks run: read the launcher's ai_tells (draft 3c, round 4) and fact_diff (against the draft 3a review's copy) outputs; ran no tool myself. MONTH WITHOUT A YEAR is not empty (finding 3); SAME FACT TWICE and KNOWN-WRONG are empty; both fact_diff WARNs are old Changes entries (finding 16).
Open doubts: c87's saved quote lacks "revenue-generating" (finding 19, fact-checker). This is round 4, past AGENT_STANDARDS' three-round limit. The launcher ran it, so I take it that Albert's word is recorded; the showrunner should confirm.
For the next stage: scriptwriter line edits 1-3 in the voice and 4 in the visual note, then fact_diff and the fact review on the new sha. The cosmetic items 5-15 are optional. The Spoken sha will change, so the showrunner decides whether this score still counts or a confirmation read is needed.
Definition of done met: yes. The scorecard is filled, the score is given, and every REAL finding has a suggested fix.
Suggestion: have `review.py launch` strip the "## Changes" section (which quotes earlier rounds' finding numbers) from the frozen script.md given to the cold reviewer, and teach ai_tells' TIME RUNS BACKWARDS to read "Later"/"Next came" against years given only in Sources (finding 1, M14; INBOX i027 anchoring).

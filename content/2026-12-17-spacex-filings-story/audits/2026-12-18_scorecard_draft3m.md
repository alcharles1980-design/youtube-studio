Script sha: 5510e0816d86
Claims sha: 842eba7c1edf
Revision: 735419c
Claims blob: bcca9bf98e4baac46f1cfa9d6f6a4840a312d429
Spoken sha: 90ce51431449
Screen sha: 4ab36934f413
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 3m, round 7 (18 Dec 2026)

Reviewer: cold-reviewer, fresh context. Read: `learning/agents/cold-reviewer.md`, `channel/AGENT_STANDARDS.md`, `pipeline/qa/cold_review_prompt.md`, `channel/SCRIPT_FLAWS.md` (A-C and "How to review a script"), `channel/RULES.md` R2, R10, R11, R13, the frozen `script.md`, and the two tool outputs the launcher made (ai_tells and fact_diff, round 7). I did not open any earlier scorecard, the outline, the drafts or the writer's notes. The frozen script.md still holds its "## Changes" section, which quotes earlier review findings; I could not avoid seeing it (finding 17).

Score: 86/100
Fact integrity: PASS

## Findings

Part 1 sweep, by class. Every instance is listed; the numbered findings below hold the ones that need a label.
- A (spoken style): no fragments, filler, channel-context, fake suspense or AI words (ai_tells lists empty; AI-word density 0.0). CV 0.38 (just over the 0.35 flag); distinct first words 0.60 (on the line); 9 spoken sentences over 25 words (findings 5, 11 and the Shotwell, Dragon-berthing, Starlink-constellation and 1.7 GW lines, which read in one breath with a comma pause and are left as they are). Triplets: all 9 are real lists; only the Starlink-customers list joins badly (11). Same opener: "That year ... / That business ..." (8). Participial tails 5 in 2,271 words, no habit. F27 attribution load (13). Self-answered question: 1, in the Payoff, allowed. Repeated 4-word phrases: "on our reading of the figures" x2 (13), "so who has paid for SpaceX" (planted callback, deliberate), the rest are content words.
- B (meaning): M5 "every figure we give is for the whole group" (2); M5 "each one paid less on average" (3); M14 the "Meanwhile" jump back to 2007 (4); M12 "that scale" (18); M7-style double turn in chapter 6's opener (9); "Before that, though" in chapter 2 is marked and works; "Afterwards" in chapter 7 fine. MONTH WITHOUT A YEAR: "in August" (Cursor, inside the chapter on the third quarter of 2026) and "the end of November that year" (the line before says 12 June 2027): both anchored, no finding. TIME RUNS BACKWARDS and SAME FACT TWICE lists empty; one soft repeat of the year in chapter 4 (8).
- C (facts): every spoken number re-worked against Sources: 19.6/14.6; 12%/36%/52% (1,767 + 5,248 + 7,560 = 14,575); 278 + 118 = 396 and 454 = 53% of 850; 4 Jun 2010 to 25 May 2012 "almost two years"; 3.9 to 11.4 (2.9x); 4.4 > 4.1; 34.1% a year; 6.4 > 4.4; 85.7; 15 to 26 June = 11 days; 5,211 - 1,211 - 3,295 = 705; 19.593 - 9.631 = 9.96; 100.0 to 89.9; 16,444 / 7,560 = 2.18; 13.7 to 27.1 (+98%); 28.4 to 63.0; 20.9%; 82.3%; 35 vs 44. All match. One paraphrase narrows its source (1); two spoken items lean on rows still to be written (16). fact_diff: 0 fact mentions gone or new; the Sources edits match the three Changes items; its two WARNs quote old wordings from the Changes history, not from Sources (17).

1. "SpaceX puts that mainly down to renting computing power to AI firms such as Anthropic, and to more use of Grok. It also points to Cursor, a maker of AI coding software it bought in August with its own shares."
   Problem: the release (c140) names three primary drivers on an equal footing ("primarily driven by the activation of new cloud services agreements, the acquisition of Cursor, and increased Grok adoption"); the script keeps two as "mainly" and demotes Cursor to "It also points to". A paraphrase that changes the weight the source gives.
   Flaw: N19 (N2). Label: REAL.
   Rewrite: "SpaceX gives three main reasons. New contracts renting computing power to AI firms such as Anthropic had started, more people were using Grok, and it now owned Cursor, a maker of AI coding software it bought in August with its own shares."

2. "From here on, every figure we give is for the whole group."
   Problem: literally untrue. The very next lines give the AI business's own sales and loss, and chapters 5 and 7 give Starlink, rocket and AI segment figures, launches and subscriber pay. What is meant is that any figure for the company as a whole now includes xAI and X.
   Flaw: M5. Label: REAL.
   Rewrite: "From here on, every figure for SpaceX as a whole includes them."

3. "And while Starlink kept adding consumer subscribers, each one paid less on average than a year before."
   Problem: "each one paid less" can be heard as every subscriber's bill going down; the source (c131) is an average a month ($69 against $83), which can fall through the mix of new customers.
   Flaw: M5. Label: cosmetic.
   Rewrite: "And while Starlink kept adding consumer subscribers, the average one paid less a month than a year before."

4. "Meanwhile the rockets kept failing. Falcon 1's next attempt, in March 2007, climbed to about 300 kilometres."
   Problem: the lines before have already run forward ("Eventually", "later rounds", Shotwell "later told a NASA interviewer", 2013); "Meanwhile" then jumps back to 2007. It is marked, but the listener is pulled back six years.
   Flaw: M14. Label: cosmetic.
   Rewrite: "While SpaceX was still looking for that money, its rockets kept failing. Falcon 1's next attempt, in March 2007, climbed to about 300 kilometres."

5. "With building now running ahead of the cash the business itself produces, on our reading of the figures, it is the share sale's cash that is paying the difference."
   Problem: the answer to the video's question arrives as a 28-word sentence with two qualifiers in front of it; the ear loses the point.
   Flaw: F10. Label: cosmetic.
   Rewrite: "Building now runs ahead of the cash the business itself produces. On our reading of the figures, the share sale's cash is paying the difference."

6. "SpaceX used that money to pay off in full a bridge loan taken out earlier that year, with anything left over for general purposes."
   Problem: "pay off in full a bridge loan" puts the object late; heard as a stumble.
   Flaw: NEW (ear word order; nearest F10). Label: cosmetic.
   Rewrite: "SpaceX used that money to pay off a bridge loan from earlier that year in full, with anything left over for general purposes."

7. "Starship made its first orbital flight in the same three months in which the cash pile shrank, carrying a new generation of Starlink satellites."
   Problem: a roundabout way of saying "the third quarter", and putting the flight beside the shrinking cash invites a link no source makes.
   Flaw: N13 (ear: F10). Label: cosmetic.
   Rewrite: "In that same third quarter, Starship made its first orbital flight, carrying a new generation of Starlink satellites."

8. "That year, its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models. That business lost 6.4 billion dollars on its operations in 2025, more than Starlink's whole profit."
   Problem: two openers running with "That", and the year said twice in neighbouring sentences ("That year" ... "in 2025").
   Flaw: F4, F29 (soft). Label: cosmetic.
   Rewrite: "In 2025, its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models. Yet it lost 6.4 billion dollars on its operations, more than Starlink's whole profit."

9. "The spending was racing ahead, but so were sales. ... Spending on building, though, grew much faster than that."
   Problem: turns one way and straight back across three sentences; "ahead" also comes three times in a minute ("racing ahead", "work lined up ahead", "ran about 10 billion dollars ahead").
   Flaw: M7, F5. Label: cosmetic.
   Rewrite: "Sales were growing fast too. Over the first three quarters of 2026, they almost doubled against the same months a year before, from 13.7 billion dollars to 27.1 billion, but spending on building grew much faster than that."

10. "Because the companies were under common control, as the filing puts it, ..." and "SpaceX reported 1.7 gigawatts of nameplate computing capacity."
   Problem: "common control" and "nameplate" are filing words a viewer won't know; both are kept for scope reasons and are attributed.
   Flaw: NEW (unexplained term). Label: safe-but-noted.
   Rewrite: none needed; a gloss would need a row.

11. "Besides homes, it sells to airlines, shipping firms, other businesses and governments, and reaches ordinary phones through carriers such as T-Mobile."
   Problem: "and governments, and reaches" runs two "and"s together; the last item is heard as a new sentence.
   Flaw: F26. Label: cosmetic.
   Rewrite: "Besides homes, it sells to businesses such as airlines and shipping firms, and to governments. Through carriers such as T-Mobile, it even reaches ordinary phones."

12. "By 2017, by SpaceX's own account, it was routinely recovering and reusing the first stage of its Falcon 9."
   Problem: "By 2017, by ..." reads as a slip.
   Flaw: M15. Label: cosmetic.
   Rewrite: "SpaceX says that by 2017 it was routinely recovering and reusing the first stage of its Falcon 9."

13. "Counted that way, by our arithmetic, the group's sales grew by about 34 percent a year from 2023 to 2025." (and the run "by SpaceX's own account", "SpaceX says", "by SpaceX's own count", "on our reading of the figures" x2, "by our arithmetic" x2, "as the filing puts it", "According to SpaceX", "According to the FAA")
   Problem: about a dozen attributions in 2,270 words; "Counted that way, by our arithmetic" stacks two in one line.
   Flaw: F27. Label: cosmetic.
   Rewrite: "Counted that way, the group's sales grew by about 34 percent a year from 2023 to 2025." (OUR ARITHMETIC stays on the card.)

14. "... it is the share sale's cash that is paying the difference."
   Problem: the cash pile also held earlier cash; the line is hedged as our reading and the 10-billion gap against the 10-billion fall supports it.
   Flaw: N9. Label: safe-but-noted.
   Rewrite: none needed.

15. "SpaceX's next quarterly results come first, though it has not yet announced their date."
   Problem: goes stale on the day the date is announced.
   Flaw: N10. Label: safe-but-noted (Sources already says re-check before upload).
   Rewrite: none now; re-check on upload day.

16. "eleven days after the share sale closed" and "Cursor, a maker of AI coding software"
   Problem: the spoken count 11 has no `kind: own` row yet (its says sit in drafts/says_proposed_draft3m.yaml), and the Cursor description rests on 424B4 lines that Sources says are "not yet in a row". Both are right on the numbers given; the ledger is behind.
   Flaw: N15. Label: safe-but-noted (for the fact-checker).
   Rewrite: none; add the rows.

17. (process) The frozen script.md carries its "## Changes" section, which quotes earlier review rounds' findings and file names, and the fact_diff header names the last scorecard; fact_diff's two WARNs come from that Changes history, not from Sources.
   Problem: a cold reviewer is shown earlier rounds' findings (the anchoring INBOX i027 forbids), and the tool raises false warnings.
   Flaw: NEW (open lesson i087). Label: safe-but-noted.
   Rewrite: strip "## Changes" from the frozen copy; have fact_diff skip it.

18. "To see how a company with a failed rocket came to spend on that scale, go back to 14 March 2002."
   Problem: "that scale" points back four paragraphs, past the Promise's sales shares, to the hook's 19.6 billion.
   Flaw: M12. Label: cosmetic.
   Rewrite: "To see how a company whose first rocket failed came to spend billions every quarter, go back to 14 March 2002."

19. "All of that research money went into a rocket that had not yet flown a mission that brought in revenue."
   Problem: two "that" clauses stacked; "All of that research money went into a rocket" repeats the line before.
   Flaw: F10, M10. Label: cosmetic.
   Rewrite: "And Starship had not yet flown a single mission that brought in revenue."

20. "Gwynne Shotwell, SpaceX's president, later told a NASA interviewer what her hardest job had been."
   Problem: the source says "her biggest challenge"; "hardest job" is a fair plain gloss, slightly wider.
   Flaw: N19. Label: safe-but-noted.
   Rewrite: "... later told a NASA interviewer what her biggest challenge had been."

Findings: 20

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 86 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." (concrete, compared, question said by line 4; line 3 "let us follow the money" is a small roadmap) |
| 2 | Story engine | 87 | "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets." (a real midpoint flip; every chapter opens with a bridge; ch. 1 jumps back once, finding 4) |
| 3 | Ear fit | 80 | "With building now running ahead of the cash the business itself produces, on our reading of the figures, it is the share sale's cash that is paying the difference." (CV 0.38, 9 sentences over 25 words) |
| 4 | AI-pattern load | 85 | "Counted that way, by our arithmetic, the group's sales grew ..." (no fake suspense or AI words; attribution load and one double turn) |
| 5 | Specificity | 92 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." (named people, dated filings, arithmetic said aloud) |
| 6 | Ending | 88 | "NASA's own history describes the 2006 deal as money 'to be paid in increments upon successful milestone completion'. In 2026, SpaceX's prospectus said the money from its share sale was 'to fund our growth strategy'." (planted in ch. 1, lands without comment) |
| 7 | Fact integrity | PASS | Every spoken figure matches its Sources line; finding 1 is a weighting slip, not a wrong fact |

Overall = (86 + 87 + 80 + 85 + 92 + 88) / 6 = 86.3, so 86.

Verdict: a joined-up, well-sourced story with a real flip and a planted ending; it clears 85 with facts PASS. Two REAL line edits remain (findings 1 and 2, line edit stage, to the scriptwriter); the cosmetic ear fixes (3-9, 11-13, 18-19) are worth taking in the same pass.

Send back (line edit): chapter 5 drivers line (1); chapter 4 "every figure" line (2).

## Handoff note
1. Done: cold review of draft 3m, round 7, written to content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft3m.md; Score 86/100, Fact integrity PASS, 20 findings (2 REAL, 12 cosmetic, 6 safe-but-noted).
2. Checks run: none run by me (the launcher's ai_tells and fact_diff round-7 outputs read; ai_tells must-be-empty lists empty; fact_diff 0 fact changes, 2 WARNs traced to the Changes history); every spoken number re-worked by hand against Sources.
3. Open doubts: finding 1 (Cursor's weight) rests on c140's wording as quoted in Sources; the fact-checker should confirm the release's exact sentence. Finding 16: c45 says and the Cursor row note are still pending.
4. For the next stage: scriptwriter, line edit only, findings 1 and 2 (smallest edits; rewrites given); cosmetic 3-9, 11-13, 18-19 optional; this is round 7 of the 7 Albert allowed without his word, so any further scored round needs his go-ahead.
5. Definition of done met: yes for this review (scorecard filled, score given, every REAL has a fix); the gate is not passed while 2 REAL findings stand.
6. Suggestion: have `review.py launch` strip "## Changes" from the frozen script.md and have fact_diff skip it (i087, NEW evidence: both round-7 WARNs and the earlier-findings text the cold reviewer saw came from that section).

Suggestion: have `review.py launch` strip "## Changes" from the frozen script.md and have fact_diff skip that section (i087; evidence: both of round 7's fact_diff WARNs and the earlier rounds' findings that this cold reviewer could not avoid seeing came from it).

   Script sha: d1334e1da33d
   Claims sha: 369c825ee570
   Revision: 51f4440d
   Claims blob: f5ec9473f13e47f70db843a052bd6bb1726bd29b
   Spoken sha: c3d6e5237d68
   Screen sha: 10752746bd91
   Scope: full

# Cold review, script draft 14

Score: 83/100
Fact integrity: PASS

Verdict: below 85, so it does not pass. The research, the honesty about sources and the story spine are strong; what holds it back is a hook that can be heard as being about the wrong customer, and seams where dated facts are placed side by side instead of told.

What I read: the frozen script and its Sources, SCRIPT_FLAWS, RULES (R2, R10, R11, R13, R16, R27), STORY_STANDARD, both tool outputs, and 13 of the source excerpts. What I did not do: `rules.py` was not run (I have no shell), and `channel/STYLE_V7_CHECKLISTS.md`, named on my card, is not in this work copy. No earlier review was opened.

## Findings

Story (R27), told through the person? Yes. Brennan is there at each turn: xAI's request, the failed first cable, the bet people laughed at, the 2023 call, the light company he bought.
Story (R27), would I retell it? Yes. The moment is a frustrated customer folding 18 racks into 6 so that a seven-metre copper cable could reach across them; second, the copper man buying a light company.

1. "In 2023 Credo's chief, Bill Brennan, saw his largest customer cut its forecast, and sales fell by about two fifths in a quarter."
   - Problem: the line before says the big customer is xAI, so a first-time listener hears that xAI cut its orders in 2023. Chapter 1 says xAI only came in 2024, and chapter 3 says Credo never named the 2023 buyer. The jump back in time also has no bridge.
   - Flaw: M5, F9. Label: REAL
   - Rewrite: "Leaning on one buyer has hurt Credo before. In 2023, the year before xAI came asking, its chief, Bill Brennan, saw his largest customer of the time cut its forecast, and sales fell by about two fifths in a quarter."

2. "On 13 April 2026, months before that day on stage, Credo announced..." / "Less than six weeks later, the other side of this story bought into light as well... On 6 July 2026 it took over Mesh Optical"
   - Problem: each event gets two time expressions. Chapter 6 then marches by date: 13 April, 28 May, 6 July, 1 September, December. It sounds like a dated list read aloud.
   - Flaw: F29, F12. Label: REAL
   - Rewrite: "Back in April 2026, Credo had announced it was buying DustPhotonics, which develops chips for links made of light." and "Then, in July 2026, the other side of this story bought into light as well. SpaceX, which already owned xAI, took over Mesh Optical, a maker of links of light for data centres, for 249 million dollars in its own shares." Keep the exact days on screen.

3. "put it this way: the cables..." / "Brennan put it in his own words, for the full financial year:" / "Brennan wrote:" / "In his words:" / "puts it this way:" / "Brennan wrote about Credo:"
   - Problem: six quotes arrive through the same announcer set-up, a formal introduction and a colon. By the third it is a tic, and it stops the story each time. "Put it in his own words" also has no clear "it".
   - Flaw: F27, F2. Label: REAL
   - Rewrite, keeping one or two and folding in the rest: "In November 2022 he was still telling investors that 'we continue to expect we will achieve at least $200 million in revenue' for the full financial year." / "By December 2024, he wrote, 'we are experiencing even greater demand than initially projected', and he put that down to AI and to deeper ties with customers." / "'We generally do not obtain long-term commitments with our customers', says its annual report from June 2026."

4. "His copper couldn't reach that far. But in xAI's new row of just six racks, seven metres would reach every link. The trouble was that the cable Credo was offering reached only three." then "Credo had reached seven metres before, but only at half the speed."
   - Problem: the listener is told it couldn't go past seven, that it reached only three, and that it had already done seven. The key (speed) comes last, so the last line seems to undo the trouble just set up.
   - Flaw: M13. Label: REAL
   - Rewrite: "In xAI's new row of just six racks, seven metres would reach every link. Credo had made a seven-metre cable before, but it ran at only half the speed of the one it would now have to build, and what it was offering xAI reached three." Drop "His copper couldn't reach that far".

5. "Not everyone insists on copper between racks, either. Broadcom is on Credo's own list of rivals. In March 2026 its chief, Hock Tan, said..."
   - Problem: "either" has nothing negative to lean on, nobody has been said to insist on copper, and Broadcom arrives with no reason given. Three statements stand side by side.
   - Flaw: M12, F4. Label: REAL
   - Rewrite: "Oracle had no choice, but some of Credo's rivals are happy to use light. In March 2026 Hock Tan, the chief of Broadcom, which Credo lists as a competitor, said it was fine with light for linking one rack to another, and that's the very job Credo's cable does, up to seven metres." (Only Tan is sourced, so "one of Credo's rivals is" is the safer wording.)

6. "The next day, Brennan was back on stage at the Barclays conference. Part of his pay rides on Credo's sales and its share price. On that stage he gave his rule."
   - Problem: the pay line drops in with no reason, and the next line has to restart the scene ("on stage", "on that stage"). It breaks the best scene in chapter 5.
   - Flaw: F4, F12. Label: REAL
   - Rewrite: "The next day, on stage at a Barclays conference, Brennan gave his rule. If you can use copper, he said, you will use copper. Never in history, he claimed, has light replaced copper where copper could do the job. He has a stake in that being true, because part of his pay rides on Credo's sales and its share price."

7. "Back at xAI, the row itself was about to change. It was moving into a data centre of its own."
   - Problem: "it" is the row, so the row gets its own data centre.
   - Flaw: M2. Label: REAL
   - Rewrite: "Back at xAI, the row itself was about to change, because the company was moving into a data centre of its own."

8. "The year Brennan had expected to bring in at least 200 million dollars ended at 184 million." / "...for 249 million dollars in its own shares."
   - Problem: neither figure is followed by what it means. The first is the payoff of the 2023 setback, and its meaning is only on a card.
   - Flaw: R16. Label: REAL
   - Rewrite: "...ended at 184 million, so one buyer's cut, in a weaker economy, had been enough to spoil the whole year." and "...for 249 million dollars in its own shares, about a fifth of what DustPhotonics was worth to Credo." (249 / 1,300 = about 19 percent; this needs its own sum row.)

9. "It's the big buyer whose purchases fell in the comparison just now."
   - Problem: the script talks about itself, and asks the listener to recall an unnamed buyer from two paragraphs back.
   - Flaw: F24. Label: REAL
   - Rewrite: "And that same customer has since pulled back: in the latest quarter it bought less than it had a year before."

10. "Brennan wrote in December 2024 that the turning point had arrived."
    - Problem: "the turning point" has not been mentioned before. In the source it is "this turning point", pointing back to earlier text we never hear.
    - Flaw: M12. Label: REAL
    - Rewrite: "In December 2024 Brennan wrote that a turning point had arrived." It can be joined to the quote as in finding 3.

11. "When Credo's largest customer cut its forecast in 2023, in a weaker economy too, sales fell by about two fifths in a quarter." and "Credo says its customers generally make no long-term commitments..."
    - Problem: the first is the hook's sentence again, on its third telling; the second repeats the end of chapter 4. With "One engineer praised the cables", much of the payoff is recap, which delays its good last line.
    - Flaw: M10, F22. Label: REAL
    - Rewrite: "Those buyers can leave, too. In some cases they can cancel orders at relatively short notice, without penalty, and 2023 showed how much one buyer's cut can hurt." Then go straight to "More large buyers would make Credo safer..."

12. "What Brennan did have to talk about, that first year on the stock market, was a big number."
    - Problem: a contorted bridge, and "Brennan" returns as the subject in the next sentence.
    - Flaw: F12. Label: cosmetic
    - Rewrite: "What he did talk about, in that first year on the stock market, was a big sales target."

13. "AI would later help to change those numbers. Yet when Credo listed its shares, Brennan said in December 2024, they were hardly talking about it."
    - Problem: "they" and "it" are loose, and the point is split in two.
    - Flaw: F4, M2. Label: cosmetic
    - Rewrite: "AI would later help to change those numbers, yet Brennan has said the company was hardly talking about AI when it listed its shares."

14. "the customer that had come to him very frustrated was now losing almost no time"
    - Problem: "came to Credo very frustrated" is repeated almost word for word from the Promise.
    - Flaw: F5. Label: cosmetic
    - Rewrite: "On that figure, a customer that had been losing up to 30 hours in every 100 was now losing almost none."

15. "In plain words, he was after links that don't drop, on less power."
    - Problem: a filler label before a good explanation.
    - Flaw: F3. Label: cosmetic
    - Rewrite: "He was after links that don't drop, and that use less power."

16. "On the December 2026 call, Brennan told investors..."
    - Problem: "the" call has not been introduced, and the same opening phrase returns twice more.
    - Flaw: M12, F22. Label: cosmetic
    - Rewrite: "When Credo reported that quarter, in December 2026, Brennan told investors on a call..." and later "On that same call".

17. "Links of light can drop for many reasons." / "a steadier link of light" / "makes links of light" / "its own dropping links cured"
    - Problem: a coined phrase nobody says, used throughout. "Optics" was taught in chapter 1 and then dropped.
    - Flaw: NEW (a coined term where a taught one exists). Label: cosmetic
    - Rewrite: "Optical links can drop for many reasons."

18. "Never in history, he claimed, has light replaced copper where copper could do the job."
    - Problem: in the source, his next sentence says AI customers replaced light with copper "based on the unit economics". The payoff gives only dropped links and the shorter row. He gives reliability as xAI's reason elsewhere, so the answer stands, but cost is a reason he also gave for customers in general.
    - Flaw: N8. Label: safe-but-noted
    - Rewrite, if wanted: add "He has also said AI customers made the switch because the sums work out better."

19. "On 10 October 2024, Credo launched its new family of seven-metre cables."
    - Problem: the script sets up a hard task ("fast and long at once") and then jumps to the launch. We never hear how it was done. The sources I read do not tell it.
    - Flaw: NEW (a challenge set up, its struggle missing). Label: safe-but-noted
    - Rewrite: if no source has it, say so in half a line: "Credo hasn't said much about how it got there, but on 10 October 2024 it launched..." Confirm by search first.

20. Chapter 5 as a whole, for example "If you can use copper, he said, you will use copper."
    - Problem: no direct Brennan quote is spoken between December 2024 (chapter 4) and April 2026 (chapter 6). The reported speech is a deliberate choice, because only transcripts were read, but this is the driest stretch.
    - Flaw: R27. Label: safe-but-noted
    - Rewrite: none needed; findings 5 and 6 help most here.

21. "brought in over 90 percent of that growth" and, soon after, "About 85 percent of that rise came from this buyer alone."
    - Problem: two shares of the same growth, one by product and one by buyer, which a listener may try to add up.
    - Flaw: M9. Label: safe-but-noted
    - Rewrite: "Looked at by buyer instead, about 85 percent of that rise came from this one alone."

22. "Less than six weeks later, the other side of this story bought into light as well."
    - Problem: this compares the two closing dates. SpaceX's filing says it had agreed the Mesh deal in May 2026, so "later" is true of the closing only.
    - Flaw: N19. Label: safe-but-noted
    - Rewrite: finding 2's version, with "completed its takeover of Mesh Optical".

Findings: 22
REAL: 11

Tool outputs, read as evidence:
- ai_tells: FRAGMENTS, FILLER, SAME FACT TWICE, TIME RUNS BACKWARDS, MONTH WITHOUT A YEAR and KNOWN-WRONG are all empty. SAME FACT TWICE misses finding 2. CV is 0.37, just above the 0.35 flag; distinct first words are 0.39, under the 0.6 flag. There is one self-answered question (allowed), no fake suspense and no participial tails.
- fact_diff (against the text of draft 12): 4 mentions gone, 7 new. The new ones (2017 or 2018, 2023, August 2023, the "only praise" line) match their Sources lines. The 233 million is no longer spoken, and 85 percent carries the point. No unintended change found.
- Fact integrity: the quotes and figures I set against the excerpts matched. This is not a full fact check; that belongs to the fact-checker.

Passages to send back, all to line edit: the hook's third paragraph (1); chapter 1, the row and the reach (4, 7); the quote set-ups in chapters 1, 3, 4 and 6 (3, 10); the end of the 2023 numbers (8); the 63 percent paragraph (9); chapter 5, Broadcom and Barclays (5, 6); chapter 6 dates and Mesh (2, 8); payoff paragraphs 2 and 3 (11). Nothing needs a new outline.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 82 | "about 275 million dollars of sales to one customer. That's about half its total." A concrete number and a clear question; held back by "In 2023 Credo's chief, Bill Brennan, saw his largest customer cut its forecast", which sounds like xAI. |
| 2 | Story engine | 83 | "Yet the man who gave that rule had already made a second bet, and this one was on light." A real flip and good chapter bridges; chapter 5 is weaker: "Not everyone insists on copper between racks, either." |
| 3 | Ear fit | 78 | "It was moving into a data centre of its own." Mostly one-breath sentences, but loose pointers, the tangled reach passage and flat openers (0.39 distinct first words). |
| 4 | AI-pattern load | 82 | "In his words: 'we are experiencing even greater demand than initially projected'." Very few stock tells; the repeated colon set-up is the habit. |
| 5 | Specificity | 92 | "That's why we take Customer A to be xAI. If a filing ever puts another name there, we're wrong." Named people, dates, sums and limits said aloud. |
| 6 | Ending | 80 | "But if that day comes, the man with the copper cable already has a light company." An excellent planted landing, reached through too much recap. |
| 7 | Fact integrity | PASS | "They've achieved 99.9% uptime" (source) against "he passed on a number that he said came from xAI: 99.9 percent uptime". |

Total: (82 + 83 + 78 + 82 + 92 + 80) / 6 = 82.8, rounded to 83.

Two-sentence verdict: This is a well-sourced and honest story with a central character and a strong last turn, but it is not ready to voice at 83. The 11 REAL findings are all line edits, with the hook's 2023 line first because it can mislead a viewer in the first 30 seconds.

Handoff note (cold-reviewer to scriptwriter):
- Done: full cold review of draft 14; this file only.
- Checks run: none by me; the launcher's ai_tells and fact_diff outputs were read.
- Open doubts: findings 5 and 8 need the fact-checker to confirm the new wording (one rival only; the "about a fifth" sum).
- For the next stage: fix finding 1 first, and re-run fact_diff after the line edits. This was round 5, so check the round limit in RULES R11 before launching another.
- Definition of done met: yes for the review; the script itself is below 85.
Suggestion: have ai_tells.py count quote set-ups ending in a colon ("put it this way:", "in his words:", "wrote:") and warn above two, and widen SAME FACT TWICE to catch a relative time and an exact date for one event within three sentences (F27, F29; findings 2 and 3).

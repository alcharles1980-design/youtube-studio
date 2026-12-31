Script sha: bfd0fe02789b
Claims sha: dfc13cd356bc
Revision: 59e8b8a8
Claims blob: 036b0150524a7be0024d93646f6ec5a0d07d8c03
Spoken sha: 2c173f3a3603
Screen sha: 10752746bd91
Scope: full

# Cold review, draft 6: "Nvidia Invested $2 Billion in Marvell. Why?"

Score: 84/100
Fact integrity: PASS

Flaw codes below are rows of channel/SCRIPT_FLAWS.md or rules in channel/RULES.md. Findings carry their own names (finding-1 and so on).

## Findings

Is the story told through the person? Yes. Murphy speaks in his own dated words at the Barbie briefing, the "bet the whole future" decision, the UBS stage and the "you never know" call, and the stakes, losses and outcomes are told, not only the wins.
Would I retell it? Yes: the new boss whose team proudly showed him a Barbie house, and who then bet the company on data centres until Nvidia, a competitor, bought in.

Ranked worst first.

1. finding-1. REAL. NEW (nearest: SCRIPT_FLAWS M22, a comparison across unlike pairs). Chapter 5.
   - Line: "To fill the whole card, Google would have to buy 120 billion dollars' worth, more than 14 times everything Marvell sold in the year to January 2026."
   - Problem: it sets purchases spread over about six and a half years against one year of sales, and never says so. The filing's measuring period runs from 1 August 2026 to 29 January 2033 (saved warrant file, line 153; row c67 also says "through the end of the Company's fiscal year 2033"). The listener hears 14 times and pictures one impossible order. This is the chapter's biggest number, and neither the voice nor the picture note gives the period.
   - Rewrite: "To fill the whole card, Google would have to buy 120 billion dollars' worth by the end of January 2033. Spread evenly, that's about 18 billion dollars a year, more than twice what Marvell sold to everyone in its last full year." (Our sum: 120 / 6.5 = 18.5, and 18.5 / 8.19 = 2.25; it needs its own ledger row. The smallest fix is to add only the end date and keep the 14 times.)

2. finding-2. REAL. SCRIPT_FLAWS M4 and M12; RULES R16. Chapter 5.
   - Line: "Nearly four months in, its fixed price was above the market price. To us it works as a discount, paid in rights to shares..."
   - Problem: the price fact has no meaning beside it. A viewer with no finance background isn't told that using the right would then have cost Google more than buying in the market. The next "it" seems to point at the price, so the passage sounds as if a price above the market is a discount. "Nearly four months in" also has no date to count from.
   - Rewrite: "In mid-December 2026, Google's fixed price was higher than the market price, so there was no point in using the right yet. It only pays off if Marvell's shares rise. Even so, we think the right works as a discount, paid in shares instead of cash, and the accounts treat it much like one, because its value is taken off Marvell's sales as Google buys."

3. finding-3. REAL. RULES R16; SCRIPT_FLAWS M19. End of chapter 6 into chapter 7.
   - Line: "That'd be only about 2.6 percent of the joined company's ordinary shares." then "The day before that UBS stage, Murphy had brought better news."
   - Problem: our own sum is the video's original contribution. It takes seven figures to build, then stops on a bare percentage with no "so what". Chapter 7 then opens on "better news" when the last thing said was a share count, and the UBS stage is two paragraphs back.
   - Rewrite: "That'd be only about 2.6 percent of the joined company's ordinary shares. So if Murphy gets his deal, Nvidia ends up with more of Marvell, but still a long way from running it." Then: "That deal is what had worried the market. But the day before he faced that UBS analyst, Murphy had brought better news about the business itself."

4. finding-4. REAL. SCRIPT_FLAWS M12. Chapter 4, the passage that carries the title's answer.
   - Line: "But the announcement gives no reason for the cash. Huang did, on CNBC that same morning. The interviewer was curious why he made an investment along with every one of these announcements."
   - Problem: three pointers miss. "Huang did" follows "gives no reason", so the ear has to rebuild "gave one". "That same morning" has no day to hold on to: the date was last spoken in the hook, and the sentence before is about something the board said "later". "Every one of these announcements" points at nothing, because the script has mentioned only one.
   - Rewrite: "But the announcement gives no reason for the cash. Huang gave one himself, on CNBC, the morning the deal was announced. The interviewer had noticed that he kept putting money in alongside announcements like this one, and wanted to know why."

5. finding-5. REAL. SCRIPT_FLAWS M11. Chapter 5.
   - Line: "And Murphy says work like this now reaches all four of the biggest US cloud companies." then "Three weeks later, Marvell gave Google a warrant..."
   - Problem: three weeks after what? The last thing said is a "now" (from December 2026), and the July agreement is six sentences back. The warrant's own month is never spoken, although chapter 6 also hangs a date on it ("A week before Google got its warrant").
   - Rewrite: "In August 2026, three weeks after that agreement, Marvell gave Google a warrant, a right to buy up to a set number of Marvell shares at a fixed price."

6. finding-6. REAL. NEW (a question the hook asks and the script never answers). Hook and Close.
   - Line: "But how neutral can Marvell be, once a competitor holds a piece of it?" and, at the end, "Do you think Marvell can still be the Switzerland of its industry?"
   - Problem: the title question gets an honest answer. The hook's second question is handed back to the viewer with nothing weighed, though the script holds the evidence: no vote on the board, about 2.4 percent, and a new Google agreement four months after Nvidia paid. A viewer who stayed for it feels the answer was dodged.
   - Rewrite, before the Switzerland quote returns: "Nvidia's stake hasn't stopped Marvell working with others so far. Four months after taking the money, it made a new agreement with Google. But Nvidia is now an owner, a partner and a competitor all at once." Then the quote and the question.

7. finding-7. cosmetic. SCRIPT_FLAWS F24 and F4. Chapter 4.
   - Line: "They do count in other votes."
   - Problem: a stub left at the end of the paragraph; its purpose only appears two chapters later.
   - Rewrite: "Nor does it bring control. These shares do count in some votes, but not in the one that picks Marvell's board."

8. finding-8. cosmetic. SCRIPT_FLAWS F27 and F22. Whole script.
   - Line: "that same audience", "that Taipei crowd ten years later", "in that same talk", "on that stage in Taipei" (twice), "on Murphy's stage".
   - Problem: one talk is pointed at again and again, each time with a different "that". By chapter 2 it is a tic, and a listener who joined late can't place it.
   - Rewrite: in chapter 2, end the paragraph on "So we decided to bet the whole future of Marvell on it", with "he said, looking back" in place of "he said in that same talk". In the Close: "In Taipei, Murphy had said, 'we work with everybody'."

9. finding-9. cosmetic. SCRIPT_FLAWS M12. End of chapter 1.
   - Line: "So who would want to sit in that chair next?"
   - Problem: the voice has mentioned no chair; only the picture shows one.
   - Rewrite: "So who would want to run the company next?"

10. finding-10. cosmetic. SCRIPT_FLAWS M7. Chapter 2.
    - Line: "But those data centre chips were where he was heading."
    - Problem: it turns with "but" against job cuts, and the two aren't opposites as told.
    - Rewrite: "Even while he was cutting, he'd made up his mind about those data centre chips."

11. finding-11. cosmetic. SCRIPT_FLAWS F12. Chapter 3.
    - Line: "That deal closed in July 2018. The next year Marvell sold its Wi-Fi business, and in October 2020 it agreed to buy Inphi..."
    - Problem: three dated events in a row with no reason given for any. It is the one place where the storyteller goes missing.
    - Rewrite: "Once that deal had closed, in July 2018, he kept reshaping the company. The next year Marvell sold its Wi-Fi business, the side that had made the Barbie chip..." only if the ledger can support that link; if not, stop at "sold its Wi-Fi business".

12. finding-12. cosmetic. SCRIPT_FLAWS M13. Close.
    - Line: "This video is for education only, not investment advice."
    - Problem: it lands between the callback quote and the question that depends on it, and breaks the last beat.
    - Rewrite: move it ahead of "In Taipei, Murphy had said..."

13. finding-13. safe-but-noted. SCRIPT_FLAWS N8. Payoff.
    - Line: "the reading we think fits best is that Nvidia keeps a place in the data centre even when a customer designs its own chip."
    - Problem: the row behind it (c28) is the Tom's Hardware article's own reading, and only small print on screen says so. The voice claims it as ours.
    - Rewrite: "the reading we think fits best, and Tom's Hardware saw it much the same way, is that..."

14. finding-14. safe-but-noted. SCRIPT_FLAWS N14. Chapter 6.
    - Line: "to 20 November 2026, Marvell's share price fell by about 51 percent."
    - Problem: true and dated, but the voice stops near the low. Row c199 has it down 41 percent by 15 December, and that is on screen only.
    - Rewrite: add "By the middle of December it had won some of that back."

15. finding-15. safe-but-noted. SCRIPT_FLAWS N19. Chapter 5.
    - Line: "chips that attach to the TPU system, such as storage and memory controllers."
    - Problem: the filing's list begins with "AI inference accelerators". Leaving it out makes Marvell's part sound smaller than it is, in a story about customers replacing Nvidia's AI chips. The picture does list it.
    - Rewrite: "...chips that work alongside the TPU, including some that run AI and others that handle storage and memory."

16. finding-16. safe-but-noted. SCRIPT_FLAWS N13. Payoff.
    - Line: "And to keep that bet going, he's handed over one piece of Marvell after another."
    - Problem: the purpose is our reading and is stamped so on screen, but the voice states it as fact.
    - Rewrite: "And as we see it, to keep that bet going he's handed over one piece of Marvell after another."

17. finding-17. safe-but-noted. SCRIPT_FLAWS N15. Sources, Payoff.
    - Line: "Amazon and Google got rights they mostly earn by buying."
    - Problem: the quote on the Amazon row (c81) gives only the size of the warrant. The saved filing does support the line (about 3.9 million of 4,180,683 shares vest on purchases), so this is a thin note, not a wrong fact.
    - Rewrite: keep the sentence; add the vesting words to the row.

Findings: 17
REAL: 6

### Sweep by class (Part 1)
- Spoken style: no fragments, labels, clipped pairs or suspense phrases found. Attribution tic: finding-8. Stub: finding-7. Dated list: finding-11. The only self-answered question is the title question in the Payoff, which is allowed. The one participial tail and the "in many ways" hit are harmless (the second is a real quote). Sentence variation is 0.45 with no flat run of five.
- Long sentences: 27 spoken sentences run over 25 words. The hardest to say in one breath are the Avera, Inphi, Google "discount" and "At the end of October 2026" lines. The rest are joined well enough to follow.
- Same fact twice: none within a line. "The announcement gives no reason" returns in chapter 4 on purpose.
- Meaning: pointers and time anchors in findings 2, 4, 5 and 9; bridges in finding-3. The jump back to 1 April 2016 is marked and clear. Chapters 2, 3, 4, 5 and 6 all open with a working link.
- Self-contradiction: none found. The 22 million, 2.4 percent, 12.9 million, 34.7 million and 4 billion figures agree wherever they return.
- Facts: every spoken number, date and quote matches its Sources line. I also read the saved files for the UBS stage, the CNBC interview, both warrants, the raised forecast, the "last trading day" wording and the December 2016 board slide; all hold.
- Changes since the earlier version: the 36 removed mentions are mostly days taken out of dates and shortened lines. The new 2.4 percent, 8.2 billion, Avera, Seagate and "about three years earlier" all match their rows. No unintended change found. One removed line, "Nvidia would end up with more of Marvell", did a job that is now missing (finding-3).
- Numbers a listener would stop at: the 14 times (finding-1), the fixed price (finding-2) and the 2.6 percent (finding-3).

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 89 | "So why would Nvidia put that much money into a company its own report calls a competitor?" The click is confirmed in the first sentence. |
| 2 | Story engine | 83 | "Nvidia had just put 2 billion dollars into a company that helps Nvidia's customers buy less from Nvidia" is a real midpoint flip; chapter 6 then ends on "only about 2.6 percent" and the drive drops. |
| 3 | Ear fit | 80 | "Huang did, on CNBC that same morning." The title's answer opens on three loose pointers. |
| 4 | AI-pattern load | 90 | "In his first week, he says, the team briefed him on their big success, and it was a toy." It sounds like a person. |
| 5 | Specificity | 86 | "We multiplied that out." Good open arithmetic, but the 120 billion loses its six and a half years. |
| 6 | Ending | 78 | "Do you think Marvell can still be the Switzerland of its industry?" A planted callback, left unanswered and cut in two by the disclaimer. |
| 7 | Fact integrity | PASS | Every spoken fact matches its Sources line. |

The mean of criteria 1 to 6 is 84.3, given as 84 (the pass mark is 85).

Send back to line edit: chapter 5 from "Three weeks later" to "as Google buys", the CNBC opening in chapter 4, the end of chapter 6 into chapter 7, and the Close. No outline change is needed.

Verdict: this is a well-sourced, human-sounding script with a strong hook, a real person at its centre and an honest answer to its title. It falls just short because its biggest number has no time period, its original sum has no meaning line, and a few key passages lose the listener on what "that" or "later" refers to.

Handoff note (to scriptwriter):
- Done: cold review of draft 6, full scope, this file.
- Checks run: read the attached ai_tells and fact_diff outputs; ran no tool myself.
- Open doubts: finding-11's link between the Wi-Fi sale and the Barbie chip needs a source; the script's own picture note says no such link is drawn.
- For the next stage: finding-1's yearly figure needs a new own-sum row in the ledger, and the chapter 5 picture card needs the end date too.
- Definition of done met: yes; each REAL finding has a rewrite.

Suggestion: have contract_check warn when an own-sum ratio divides a multi-year total by a one-year figure (here row c73 over row c140) and the spoken sentence gives no end date or number of years (NEW, finding-1).

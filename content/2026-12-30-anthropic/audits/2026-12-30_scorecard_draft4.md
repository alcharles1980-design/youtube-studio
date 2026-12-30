Script sha: 59b09d2583ef
Claims sha: 0983cffc3e02
Revision: 1bef7183
Claims blob: b9ce4e0e45471b97a2cfc771beb8abe84b5994fb
Spoken sha: 3585d265f8c9
Screen sha: 7cd75fa53645
Scope: full

# Cold review: 2026-12-30-anthropic, draft 4, round 4

Score: 86/100
Fact integrity: PASS

It reaches the pass mark, but 8 REAL findings are open. All are line edits; none needs a new outline.

**What was read:** the frozen script with its Sources, the two attached tool outputs, the rule pages, and, for the fact line only, rows of `claims.yaml` and some of the saved source files. No earlier review, outline, draft or change log was opened. **Not done:** `scripts/rules.py` was not run, because this reviewer has no shell; the rule pages were read directly. Not every ledger row was re-traced; that is the fact review's job.

**The story (R27).**
- Told through the person? Yes. Amodei speaks, dated, at the turning points: under oath in 2023, the staff note of 2025, the February 2026 bet, the answer to Hegseth, and the talk with Dimon before the listing.
- Would I retell it? Yes: the Senate answer that Google's money "came with a commitment to spend on the cloud", which the ending picks up again.

## Findings

Ranked worst first. Line numbers are those of the frozen script.md.

1. **"Amodei had "to decide now, literally now", he told the DealBook audience, how much compute to buy. The choice became real in 2026."** (line 40)
   - Problem: this is the decision scene of the film, and the quote is cut into the middle of a reported sentence, so it is hard to follow by ear. The line before it is from February 2026, and this one goes back to December 2025 with no date.
   - Flaw: M14, F12. Label: REAL.
   - Rewrite: "Back in December 2025, he had told the DealBook audience, "I have to decide now, literally now," how much compute to buy. In 2026, he had to live with that choice."
   - The fuller words are in the saved DealBook captions ("So, I have to decide now, literally now").

2. **"...gave him three days to accept "all lawful uses" of it."** and **"The department named Anthropic a supply-chain risk, and in March 2026 it ordered Claude off its systems within 180 days."** (lines 56-57)
   - Problem: two official terms are said and never explained, in the strongest scene. A listener does not learn what he was asked to accept, or what the label did to the company.
   - Flaw: R15 (plain words for every term). Label: REAL.
   - Rewrite: "...gave him three days to accept that the military could put it to "all lawful uses"." Then: "The department named Anthropic a supply-chain risk. In March 2026 it ordered Claude off its systems within 180 days, and barred its contractors from using Anthropic's products in their work for it."
   - The contractor ban is in the saved D.C. Circuit opinion, beside the 180 days. It needs its own ledger row.

3. **"It comes from the side door, which Anthropic opened to everyone in November 2026. Six days before its shares began trading, Jamie Dimon..."** then **"On 19 November 2026, its shares began trading on the Nasdaq."** (lines 48-49)
   - Problem: one event is told three times in five sentences, with the month twice and "began trading" twice.
   - Flaw: F29, F5. Label: REAL.
   - Rewrite: "It comes from the side door, which Anthropic was about to open to everyone. On 13 November 2026, Jamie Dimon, the head of JPMorgan, asked Amodei why now." Then: "Six days later, its shares began trading on the Nasdaq."

4. **"The customer pays for today's Claude, then, while most of the computers are busy with something else. But in the whole of 2023, Anthropic sold only 41 million dollars of AI. So who was paying then?"** (line 20)
   - Problem: the first sentence repeats line 18, two paragraphs later. Its "then" points back past the SEC letter, and "then" returns at once with another meaning. This is the hinge into chapter 2.
   - Flaw: M10, M13. Label: REAL.
   - Rewrite: "So that's where a customer's dollar goes in 2026. But in the whole of 2023, Anthropic sold only 41 million dollars of AI. Who was paying for the computers back then?"

5. **"That's about six times what Amazon put in, although Amazon has to supply the computing."** then **"That's roughly 13 times what it paid, although it's an estimate on paper, not cash."** (lines 32-33)
   - Problem: two neighbouring paragraphs end on the same sentence with new numbers ("That's about N times..., although..."). It sounds like a template, and the two multiples blur.
   - Flaw: F7, F5. Label: REAL.
   - Rewrite of line 33: "On paper, Amazon has done very well. By 30 September 2026, its own books valued that investment at about 239 billion, roughly 13 times what it paid. But that's an estimate, not cash."

6. **"Claude's own behaviour could cost it customers too."** and **"There are lawsuits too, from music publishers, Reddit, four US states and some of its own subscribers."** (line 60)
   - Problem: the paragraph is a list joined by "too". The lawsuits arrive with no link to the chapter's question, which is whether customers leave.
   - Flaw: F12, F5. Label: REAL.
   - Rewrite: "Claude's own behaviour is another risk. The prospectus says its models have misbehaved in the past, including by "taking harmful actions that no user or third party directed". And some of its own subscribers are suing it, as are music publishers, Reddit and four US states. Anthropic disputes the claims, and they remain unproven."

7. **"Sales were 4.7 billion dollars that quarter and 11.6 billion the next."** (line 58)
   - Problem: two money figures with no word on what they mean. The listener has to work out that sales more than doubled.
   - Flaw: R16. Label: REAL.
   - Rewrite: "Sales more than doubled after that, from 4.7 billion dollars that quarter to 11.6 billion the next."

8. **"They sold again in April 2026, to outside buyers."** (line 50)
   - Problem: the prospectus says the buyers were "a syndicate of stockholders", so people who already owned shares. "Outside" is fair only as "not the company", and a listener will hear "newcomers".
   - Flaw: N19. Label: REAL (wording). It does not fail the fact line, because the sentence is set against "Anthropic itself was the buyer".
   - Rewrite: "They sold again in April 2026, this time to a group of shareholders."

9. **"So let's read the receipt. Google is promised at least about 121 billion. Broadcom gets rent on equipment... SpaceX, the rocket company, gets paid for computing too."** (line 42)
   - Problem: the voice promises to read the receipt, then gives one figure. Broadcom's rent, about 161 billion on screen, is larger than the one spoken. "At least about" is also clumsy, and returns at line 66.
   - Flaw: F28. Label: cosmetic, as the chapter already carries many figures.
   - Rewrite: "So who is on the receipt? Google is promised about 121 billion or more. Broadcom gets even more than that in rent on equipment, and has agreed to lend Anthropic money to pay it."

10. **"By our sum"** is spoken five times (lines 9, 17, 18, 34, 44), beside "on our reading", "in our view" and "Here is our reading".
    - Flaw: F27. Label: cosmetic.
    - Rewrite of line 44, where the sum is already said aloud: "That makes about 68 billion."

11. **"Even before the listing, at the end of September 2026, the company had about 132 billion dollars on hand."** (line 52)
    - Problem: it follows the founders' charity pledge with no bridge.
    - Flaw: F9. Label: cosmetic.
    - Rewrite: "The company's own till was already full before the listing. At the end of September 2026, it had about 132 billion dollars on hand."

12. **"Let's split up"**, **"Let's follow Amazon"**, **"So let's read the receipt"** (lines 17, 32, 42)
    - Problem: the same presenter's cue three times.
    - Flaw: F5. Label: cosmetic.
    - Rewrite of line 17: "Here's how that 17 billion splits up."

13. **"...so we worked it out from how much its fees to partners grew."** (line 34)
    - Problem: a rise in fees is not the whole fee, and a sharp viewer may say so. The on-screen steps answer it (33 to 35 cents with last year's fees added).
    - Flaw: M4. Label: safe-but-noted.
    - Rewrite, if touched: "...so we estimated it from the rise in its fees to partners."

14. **"...the companies "are essentially passing the same money back and forth"."** (line 62)
    - Problem: Scherer's sentence goes on "to help mask the deteriorating state of their finances". The cut makes him milder, not harsher, and the meaning of the quoted part holds.
    - Flaw: N17. Label: safe-but-noted.
    - Rewrite: none needed.

15. **On-screen lines in SCENES.yaml** still hold words the script dropped: c3e.3, c3e.6, c3f.5, c5a.6, p4.1, z1.2 (attached fact_diff).
    - Flaw: P6. Label: safe-but-noted; it belongs to the pictures stage.
    - Fix: update the six cards before the stills. "The stores kept about a third" matters most, because the voice now says some may have gone to other partners.

Findings: 15
REAL: 8

**Sweep by class.**
- A (style): findings 1, 3, 5, 6, 9 to 12. The tool's fragment, fake-suspense and same-fact lists are empty. One self-answered question (line 25), which is within the limit. 18 sentences run over 25 words.
- B (meaning): findings 1, 4, 13. Every chapter opens with a bridge from the last.
- C (facts): findings 8, 14. No self-contradiction found.
- fact_diff: the changed quotes are in the saved sources: "to decide now, literally now", "the more cash we have on hand, the more buffer we have" (stammers removed) and "are essentially passing the same money back and forth". The "900 billion", "Daniela" and "first" it lists as gone are changes in count or wording, not lost facts.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 90 | "So when money goes into Anthropic, who ends up with it?" |
| 2 | Story engine | 84 | "But who could write cheques big enough?" pulls forward; chapter 6 falls back to a list at "There are lawsuits too" |
| 3 | Ear fit | 80 | "Amodei had "to decide now, literally now", he told the DealBook audience, how much compute to buy." |
| 4 | AI-pattern load | 82 | "That's roughly 13 times what it paid, although it's an estimate on paper, not cash." |
| 5 | Specificity | 92 | "Suppose Anthropic sells the 17 billion we started with every quarter for a year." |
| 6 | Ending | 87 | "the string on Google's money led to the back door, and it still does." |
| 7 | Fact integrity | PASS | No figure, date, name or quote checked differs from its source; finding 8 is loose wording |

Overall: (90 + 84 + 80 + 82 + 92 + 87) / 6 = 85.8, rounded to 86.

Send back for a line edit: lines 20, 32-33, 40, 48-50, 56-58 and 60. Nothing goes back to the outline or draft stage.

Verdict: the script passes at 86 with facts PASS, and the Senate string gives it a real story and a planted ending. Eight line-level faults should still be fixed first, above all the garbled decision quote and the two unexplained terms in the Hegseth scene.

## Handoff note

1. Done: cold review of draft 4, written to this file only.
2. Checks run: none by me; the launcher's ai_tells and fact_diff outputs were read.
3. Open doubts: the SpaceX fixed periods start ending in January 2027 (c92), so re-check that line before upload.
4. For the next stage: finding 2 needs a new ledger row for the contractor ban; run fact_diff after the edits.
5. Definition of done met: yes. Next: scriptwriter, because REAL findings are open.

Suggestion: add a check to `ai_tells.py` that flags neighbouring paragraphs whose last sentences share an opener and a joining word ("That's about... although"), which would have caught finding 5.

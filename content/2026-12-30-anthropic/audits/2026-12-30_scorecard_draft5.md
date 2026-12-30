Script sha: 68e79f2f34c2
Claims sha: c87f236253c2
Revision: c895b0ab
Claims blob: c7a543577a5b297a438150d59d1e2c9fbd70d650
Spoken sha: 4b64f48b9b4d
Screen sha: 7cd75fa53645
Scope: full

# Cold review: 2026-12-30-anthropic, draft 5, round 5

Score: 86/100
Fact integrity: PASS

The score passes, but 5 REAL findings are open. All five are line edits; none needs a new source.

**About this reviewer.** I am a Claude model made by Anthropic, the company this film is about. I judged the text only by the channel's rules and the saved sources. Albert's own reading should carry more weight than usual here.

**Not done.** I had no command line, so `scripts/rules.py for cold-reviewer cold-review` was not run; I read RULES R2, R4-R14, SCRIPT_FLAWS and STORY_STANDARD directly. No `number_meaning.py` output was in the brief, so R16 was judged by ear only.

## Findings

**The story (R27).**
- Told through the person? Yes. Amodei's dated words sit at the turning points: the Senate, the Gulf money note, DealBook, the listing and the Pentagon refusal. Each shows what was at stake and what was decided.
- Would I retell it? Yes: under oath in 2023 he says Google's money "came with a commitment to spend on the cloud", and the film ends on the same string.

### REAL

1. "Senator Josh Hawley said the press had put that investment at 300 million dollars, far more than Anthropic would sell that year, and Amodei agreed it sounded broadly right."
   - Problem: our own comparison sits inside Hawley's reported words, so the listener hears Hawley say it and Amodei agree to it. In the record Amodei agreed only to the 300 million and the stake of at least 10 percent.
   - Flaw: M6. Label: REAL.
   - Rewrite: "Senator Josh Hawley said the press had put that investment at 300 million dollars, and Amodei agreed that sounded broadly right. It was far more than Anthropic would sell in that whole year."

2. "Selling took about 14, including fees to partners, staff about 10, and everything else about 21."
   - Problem: heard aloud, "including fees to partners, staff" is one list, so staff seems to be part of selling. "About 10" then has no owner. This is the film's main sum.
   - Flaw: F26, M15. Label: REAL.
   - Rewrite: "Selling took about 14, and that includes fees to partners. Staff took about 10, and everything else about 21."

3. "Back in December 2025, Amodei told the DealBook audience about choosing how much compute to buy. 'I have to decide now, literally now.' The choice became real in 2026."
   - Problem: Chapter 4 goes from December 2025 to February 2026, back to December 2025, then on to 2026. The same stage is introduced twice in three paragraphs. The set-up line is flat, and "the choice became real" undercuts a man who has just said he must decide now.
   - Flaw: M14, M10. Label: REAL.
   - Rewrite: move the quote up to its own event. "But the computers have to be bought a year or more ahead. 'I have to decide now, literally now,' he told the same audience. If he orders too few, customers go without. If he orders too many, the bills arrive without them. By February 2026 he was blunter. 'If you're off by a couple years, that can be ruinous.'" The next paragraph then opens: "In 2026, those decisions turned into contracts. Sales were climbing every quarter, and Anthropic couldn't meet the demand, so it signed lease after lease, mostly for computing."
   - Check before using "so": c268 gives demand above supply, but no row read here says that is why the leases were signed. If none does, use "and it signed" (N13).

4. "The critic Matt Scherer looks at who is left with the bill." and "Of Anthropic and its biggest suppliers, Scherer says that they 'are essentially passing the same money back and forth'."
   - Problem: Chapter 6 asks what happens if the customers leave. After the lawsuits it becomes a row of named opinions with no link to that question. Neither paragraph says why it is here, and the second begins with an inverted sentence nobody would say.
   - Flaw: M19, F12. Label: REAL.
   - Rewrite, first: "If the customers did leave, somebody would be left with the bill, and the critic Matt Scherer has a view on who. Before the listing, he wrote that if Anthropic went public, ..."
   - Rewrite, second: "He also doubts how much of the money is new. He says Anthropic and its biggest suppliers 'are essentially passing the same money back and forth'." If "doubts how much of the money is new" is judged to go past his words, use only the second sentence, opening "He also says".

5. "SpaceX, the rocket company, gets paid for computing too." (Chapter 4), then "By the end of March 2027, the fixed periods of its SpaceX deals will be over, and either side can then walk away on 90 days' notice." (Close)
   - Problem: the close asks the viewer to watch this deal, but the voice never gives its size. A listener cannot tell why it matters. The figure is on screen only, one chapter earlier.
   - Flaw: F28. Label: REAL.
   - Rewrite, in the close: "By the end of March 2027, the fixed periods of its SpaceX deals, worth up to about 120 billion dollars, will be over, and either side can then walk away on 90 days' notice." (c91: "up to $120.5 billion"; c92.) Keep "up to", and do not say how much of it is inside the 900 billion, because the filing does not state that.

### Cosmetic

6. "It would be great to have an organization like top to bottom was just focused on this bet."
   - Problem: the quote is exact, but in a synthetic voice its broken grammar will sound like a voice error. Flaw: M15. Label: cosmetic.
   - Rewrite: "He wanted, he said, an organization 'just focused on this bet'." The card can keep the full line.

7. "Day-to-day running even made a profit in the second quarter of 2026."
   - Problem: the shop makes a profit, not its running. Flaw: M17. Label: cosmetic.
   - Rewrite: "In the second quarter of 2026, the shop even made a profit on its day-to-day running."

8. "It comes from the side door, which Anthropic was about to open to everyone."
   - Problem: the tense jumps from present to past inside one answer. Flaw: NEW (tense seam). Label: cosmetic.
   - Rewrite: "In November 2026 it came from the side door, which Anthropic was about to open to everyone." Then "On the 13th, Jamie Dimon..." so the month is not said twice.

9. "MGX, which WIRED describes as owned by the Emirati state, was among the leaders of another round in February 2026."
   - Problem: no first round was named, and "round" is not explained. Flaw: M12. Label: cosmetic.
   - Rewrite: "In February 2026, when Anthropic raised money again, MGX was among the lead investors. WIRED describes it as owned by the Emirati state."

10. "Nine months later, they came to about 451 billion, about nine times as much, and about half of everything on the receipt."
    - Problem: "about" three times and three measures in one breath. Flaw: F5, F10. Label: cosmetic.
    - Rewrite: "Nine months later, they came to about 451 billion, roughly nine times as much. That's half of everything on the receipt."

11. "Here is our reading. Whoever puts the money in, most of it is on its way to the companies that own the computers."
    - Problem: an announcer label in front of the film's main answer. Flaw: F2. Label: cosmetic.
    - Rewrite: "Our reading is that whoever puts the money in, most of it is on its way to the companies that own the computers."

12. "Google is promised at least about 121 billion." and "...has been promised at least about 121 billion."
    - Problem: "at least about" sounds like a hedge on a hedge, and it is said twice. Flaw: F22. Label: cosmetic.
    - Rewrite: "Google is promised a minimum of about 121 billion." In the payoff: "and that promise now stands at about 121 billion or more."

13. "In the first nine months of 2026, by our sum, ..." (hook), "over the first nine months of 2026, by our sum, ..." (Chapter 1), "By our sum, ... in the first nine months of 2026" (Chapter 3).
    - Problem: near-identical wording three times, plus "by our sum" for the 103 cents. Flaw: F27, F22. Label: cosmetic.
    - Rewrite: in Chapter 1, "But from January to September 2026, no more than about a quarter of the computer bill went on serving the ones who pay." OUR SUM stays on screen.

14. "Claude's own behaviour is another risk. ... And some of its own subscribers are suing it, as are music publishers, Reddit and four US states."
    - Problem: "And" joins two separate risks, as if the lawsuits came from Claude misbehaving. Flaw: N13. Label: cosmetic.
    - Rewrite: "Then there are the courts. Some of its own subscribers are suing it, as are music publishers, Reddit and four US states."

### Safe but noted

15. "An investor's dollar goes into a till that, even after the listing, covered only a bit over a quarter of what's been promised."
    - Problem: c239 is the filing's estimate, as if the listing had happened on 30 September; the voice says it as a plain fact. Flaw: N7. Label: safe-but-noted (the screen says so).
    - Rewrite: "...into a till that, even counting the listing money, covered only a bit over a quarter of what's been promised."

16. "On 13 November 2026, Jamie Dimon, the head of JPMorgan, asked Amodei why now."
    - Problem: JPMorgan was one of the banks selling the shares, and only small print says so. Flaw: R5. Label: safe-but-noted.
    - Rewrite: "...Jamie Dimon, whose bank JPMorgan was helping to sell the shares, asked Amodei why now."

17. The script header says the spoken line about how the film is made was removed on Albert's word, and that no line may claim there is no link to Anthropic.
    - Problem: the narration indeed makes no such claim. But the end card says only AI ILLUSTRATIONS and SYNTHETIC VOICE, so a viewer who learns that the film was made with Claude may ask why it was not said. Flaw: NEW (trust). Label: safe-but-noted; the decision is Albert's and it is made.
    - Suggested fix, only if he wants one: name the tool in the description.

**Sweep, by class.**
- A: F2 (11), F5 (10), F12 (4), F22 (12, 13), F26 (2), F27 (13), F28 (5). The one self-answered question, "Why did he need money like that?", is within the limit. No fake suspense and no mic-drop habit. The fragments, filler and same-fact-twice lists are clean; the three filler hits are inside quotes.
- B: M6 (1), M10 and M14 (3), M12 (9), M15 (2, 6), M17 (7), M19 (4). The Chapter 2 step back to 2020 and the return to the week of the Hegseth meeting are both marked, so they hold.
- C: N7 (15), N13 (14). No self-contradiction found. The 104 billion loss beside 6.6 billion of real cash is explained.
- Fact check: I compared the Senate, both Dwarkesh, DealBook, CBS, JPMorgan, WIRED, Scherer (3 December) and TechCrunch quotes with the saved excerpts, and the settlement, third-quarter loss, supplier promises, 71 billion and SpaceX terms with the prospectus. All match. Other figures were checked against the Sources lines only.
- fact_diff: every listed change reads as intended and matches its Sources line. The new Scherer wording ("Of Anthropic and its biggest suppliers") fits the saved text better than the old "whole AI sector".

Findings: 17
REAL: 5

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 89 | "So when money goes into Anthropic, who ends up with it?" |
| 2 | Story engine | 82 | "So its money came in at the side door with a string tied to it, leading to the back." Lost points: the Chapter 4 zigzag and the opinion run in Chapter 6 |
| 3 | Ear fit | 81 | "Selling took about 14, including fees to partners, staff about 10, and everything else about 21." (CV 0.46; 18 sentences over 25 words; 43% distinct first words) |
| 4 | AI-pattern load | 88 | "Amodei had named the downside, and the company had taken the money." |
| 5 | Specificity | 93 | "For every dollar Anthropic sold that quarter, by our sum, it had costs of about 103 cents." |
| 6 | Ending | 85 | "In that Senate room in 2023, the string on Google's money led to the back door, and it still does." Lost points: the SpaceX item has no size |
| 7 | Fact integrity | PASS | "This investment came with a commitment to spend on the cloud." (exact in the Senate record) |

Overall: (89 + 82 + 81 + 88 + 93 + 85) / 6 = 86.3, so 86.

Passages to send back, all to line edit: Chapter 1 (the cents split), Chapter 2 (Hawley), Chapter 4 (the second and third paragraphs), Chapter 6 (the two Scherer paragraphs), Close (SpaceX).

The shop picture and the Senate string carry a hard subject from first line to last, and the facts I checked hold. Fix the five REAL lines before voicing, because the voice will make each of them more noticeable, not less.

## Handoff: cold-reviewer to scriptwriter (30 Dec 2026)

1. **Done:** cold review of draft 5, round 5; this file only.
2. **Checks run:** none by me; read the launcher's ai_tells and fact_diff outputs (must-be-empty lists clean apart from three filler hits inside quotes).
3. **Open doubts:** finding 3 needs a source for "so it signed", or plain "and"; finding 17 is Albert's decision.
4. **For the next stage:** the rewrites use only facts already in claims.yaml; after the edits, check that the picture steps for the moved DealBook quote and the close still match (P6, P7).
5. **Definition of done met:** yes; the score is given and every REAL finding has a fix.
6. **Suggestion:** see the last line.

Suggestion: have ai_tells list any sentence with "said" or "says" that also holds a comparison not found in the quoted source row (it would have caught finding 1), and attach the number_meaning output to the cold review brief.

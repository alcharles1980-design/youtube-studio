Script sha: 8dc5bf70b71a
Claims sha: 3fb17291c312
Revision: 2ffc9223
Claims blob: 06b81da43a828d9bdb51ad301e8413c9659a3053
Spoken sha: 51e235c541eb
Screen sha: 7cd75fa53645
Scope: full

Score: 88/100
Fact integrity: PASS

Limits of this review: I have no shell, so `scripts/rules.py` was not run; I read RULES, SCRIPT_FLAWS, STORY_STANDARD, AGENT_STANDARDS and the lesson card directly. I compared the quotes and the figures most open to doubt with the frozen ledger rows and saved source excerpts. I did not re-check every row; that is the fact-checker's half. Nothing was checked on the web.

## Findings

**The story (R27).** Is it told through the person? Yes. Amodei speaks at each turn: under oath in 2023, choosing to "find a way", the Gulf money, "literally now", the talk with Dimon, and the refusal to Hegseth. Stake, decision and result are clear in most of these.
**Would I retell it?** Yes, two moments: "This investment came with a commitment to spend on the cloud", said under oath, and the three days Hegseth gave him.

Ranked worst first. None meets the bar for REAL: no line states something false, contradicts the script or loses the listener. Items 1 to 3 are the ones most worth fixing if the script is opened again.

1. "The department named Anthropic a supply-chain risk. In March 2026 it ordered Claude off its systems..." then "The week he met Hegseth, Amodei told the American network CBS that the 'impact of this designation is fairly small'."
   - Problem: the naming has no date, so it sounds like March. The next paragraph then has him commenting on it in February. "Designation" was never used before, so the ear must match it to "named". The ledger dates the naming 27 February (c246).
   - Flaw: M11, M12. Label: cosmetic.
   - Rewrite: "The day after his refusal, the department named Anthropic a supply-chain risk. In March 2026 it ordered..." and "Within days of being named, Amodei told the American network CBS that the 'impact of this designation is fairly small'."

2. "Anthropic's letter to the regulator covers one part of that, the clouds as customers. Up to June 2026, its two main computer suppliers bought too little from it to matter, though another cloud company was a meaningful customer."
   - Problem: the hardest passage to follow by ear. "The clouds as customers" is shorthand. The letter was last heard of in chapter 1. It has no spoken date, so it sounds like a reply to Scherer, although it is from August and he spoke in December.
   - Flaw: F24, M11. Label: cosmetic.
   - Rewrite: "Months earlier, in August 2026, Anthropic had answered one part of that in its letter to the regulator. It said its two main computer suppliers had bought very little Claude themselves, up to June, though another cloud company was a meaningful customer."

3. "SpaceX's computing deals could be worth up to about 120 billion dollars, running into 2029. By the end of March 2027, their fixed periods will be over, and either side can then walk away on 90 days' notice."
   - Problem: a new number, about the size of Google's, first appears in the close. In the receipt chapter SpaceX only "gets paid for computing too". The viewer is told what to watch but must work out why.
   - Flaw: R16, partly met by "walk away". Label: cosmetic.
   - Rewrite: add "So that's the first date when a big promise could shrink."

4. "Some of its own subscribers are suing it, as are music publishers, Reddit and four US states."
   - Problem: true, but the states sued nine AI companies together (c163), and only the screen says so. By ear it sounds aimed at Anthropic alone. No reason is given for any of the suits.
   - Flaw: N19, R5. Label: safe-but-noted.
   - Rewrite: "Some of its own subscribers are suing it, as are music publishers and Reddit. Four US states are suing it too, along with eight other AI companies."

5. "But who could write cheques big enough?" / "Amazon could..."; "where does the rest come from?" / "It comes from the side door..."; also "Who was paying for the computers back then?", "So how did the promises get this big?", "What happens if they leave?", "So who does end up with the money?"
   - Problem: all six chapters end on a question, and some are answered in the next breath. By the fourth it is a pattern. The tool counts only one self-answered question because the others cross a chapter break.
   - Flaw: F15. Label: cosmetic.
   - Rewrite: turn one or two into statements, for example end chapter 3 on "The ones who bring money in are also waiting to be paid, and the promises to them were about to get much bigger."

6. "Picture Anthropic as a shop."
   - Problem: chapter 1 starts cold after "We're buying a hell of a lot."
   - Flaw: M19. Label: cosmetic.
   - Rewrite: "To see where all that money goes, picture Anthropic as a shop."

7. "Claude's own behaviour is another risk." ... "Then there are the courts."
   - Problem: after the strong Hegseth scene, the middle of chapter 6 becomes a list of risks joined by "and then". The question in the chapter title fades until Luria.
   - Flaw: F12. Label: cosmetic.
   - Rewrite: "Customers could also be put off by Claude itself." and "And some of them have already gone to court."

8. "Day-to-day running even made a profit in the second quarter of 2026."
   - Problem: "running" is not what makes a profit.
   - Flaw: M17. Label: cosmetic.
   - Rewrite: "The day-to-day business even made a profit in the second quarter of 2026."

9. "Nine months later, they came to about 451 billion, about nine times as much, and about half of everything on the receipt."
   - Problem: "about" three times in one breath.
   - Flaw: F5. Label: cosmetic.
   - Rewrite: "Nine months later, they came to about 451 billion, nine times as much, and roughly half of everything on the receipt."

10. "In the first nine months of 2026, by our sum, most of its computer bill..." (hook) and "But over the first nine months of 2026, by our sum, no more than about a quarter..." (chapter 1)
    - Problem: "by our sum" is spoken four times, and these two lines nearly match. The return of the fact is deliberate; the wording need not be.
    - Flaw: F27, F22. Label: cosmetic.
    - Rewrite, chapter 1: "But over those same nine months, we work it out at no more than about a quarter of the computer bill for serving the ones who pay."

11. "He leaned towards the other, 'you just find a way. You just accept the trade offs.'"
    - Problem: the quote hangs off "the other" with no verb.
    - Flaw: F4. Label: cosmetic.
    - Rewrite: "He leaned towards the other. 'You just find a way,' he said. 'You just accept the trade offs.'"

12. "In that Senate room in 2023, the string on Google's money led to the back door."
    - Problem: the third telling (chapter 2, payoff, close), about a minute after the second and with nothing new in it. It works as a callback, but the education-only line sits just before it.
    - Flaw: M10. Label: cosmetic.
    - Rewrite: put the education-only line first, then "Back in that Senate room, the questions about Google moved on. If you'd been the senator, what would you have asked Amodei next?" (The transcript shows Hawley going on to Google Search.)

13. "In Washington, an appeals court ruled 2 to 1 against Anthropic, which has asked for the case to be heard again."
    - Problem: this can go stale. The row expires on 5 January 2027 (c222).
    - Flaw: N10. Label: safe-but-noted.
    - Rewrite: none needed now; re-check on upload day.

14. "It was far more than Anthropic would sell in that whole year."
    - Problem: a checkable comparison marked "narration" in Sources. It is true: 300 million against 41 million (c15, c43).
    - Flaw: N15. Label: safe-but-noted.
    - Rewrite: keep the line; add c15 and c43 to its Sources note.

15. On screen, from the fact_diff output: SCENES.yaml c2b.3 "it sounded broadly right" and c4c.0 "2026: the choice became real".
    - Problem: both keep wording the voice no longer says. The first still matches in meaning; the second matches a deleted line.
    - Flaw: P6. Label: safe-but-noted, for the art-director.
    - Rewrite, c4c.0: "2026: the decisions became contracts".

Findings: 15
REAL: 0

**Sweep, class by class**
- A (spoken style): no headline fragments, announcer cues, fake suspense, mic-drop habit or stock AI words. F4, F5, F12, F15, F22, F24 and F27 are above. The SAME FACT TWICE list is empty. The FILLER hits are all inside quotations. The flagged triplets are real lists. Two same-length runs (the cents, the WIRED note) still read as joined-up speech.
- B (meaning): M10, M11, M12, M17 and M19 are above. The jumps back to 2020, June 2025 and February 2026 are marked by their dates.
- C (facts): no contradiction found. The supposed case is said as supposed, paper gains are kept apart from cash, and readings are labelled as ours.
- fact_diff: the listed changes read as intended rewrites. "2025" is listed as gone, but the hook still says it. The new SpaceX figure and end year match the filing (up to 120.5 billion, into 2029). "Some of the rent" matches the filing better than the old "the rent". The two quotes that were joined or re-cut match their transcripts.
- Numbers (R16): the ones a listener may stop at are SpaceX's 120 billion (finding 3) and Google's 121 billion in the receipt, which the Amazon passage and the payoff help explain.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 91 | "So when money goes into Anthropic, who ends up with it?" |
| 2 | Story engine | 86 | "So its money came in at the side door with a string tied to it, leading to the back." The list in chapter 6 holds it back. |
| 3 | Ear fit | 84 | "Anthropic's letter to the regulator covers one part of that, the clouds as customers." Rhythm is good (CV 0.45), but 17 sentences run over 25 words. |
| 4 | AI-pattern load | 86 | "But who could write cheques big enough?" One of six chapter endings built the same way; few other tells. |
| 5 | Specificity | 94 | "Computers took 58 of them, more than everything else put together." |
| 6 | Ending | 87 | "Amodei half answered that in the Senate in July 2023..." It answers the opening question from a planted scene; the close repeats it once more. |
| 7 | Fact integrity | PASS | No spoken figure, date, name or quote I compared differs from its source. |

Overall: the mean of 1 to 6 is 528 / 6 = 88.

Verdict: The script passes, with a clear question, a founder who speaks at the turning points and an ending that pays off the Senate scene. The remaining points are line edits, and the dating of the supply-chain naming (finding 1) is the first one to make.

Handoff: cold-reviewer to showrunner (30 Dec 2026)
1. Done: cold review of draft 6, round 6; this file only.
2. Checks run: none by me; read the launcher's ai_tells and fact_diff outputs.
3. Open doubts: the Washington rehearing (finding 13) needs a re-check on upload day.
4. For the next stage: any spoken edit changes the Spoken sha, so this review would no longer be current; the stale card c4c.0 (finding 15) can be fixed without touching the voice.
5. Definition of done met: yes, except that `scripts/rules.py` could not be run without a shell.
Suggestion: have `ai_tells.py` count questions that end a chapter and are answered in the first sentence of the next one (F15), because it reported one self-answered question here and missed those across chapter breaks.

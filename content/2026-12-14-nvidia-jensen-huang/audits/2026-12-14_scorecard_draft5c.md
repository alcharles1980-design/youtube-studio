Script sha: 32c4a52213df
Claims sha: 626d76cbc2e8
Revision: 3918b16
Claims blob: 71035b0094c3a74549915b69fbf46af03b6b85f8
**Score: 86/100, fact integrity PASS**

# Cold review, draft 5c (fresh cold-reviewer, gate 4, 14 Dec 2026; saved by the showrunner, Part 1 condensed)

Both tool outputs attached and read (audits/2026-12-14_ai_tells_draft5c.txt, audits/2026-12-14_fact_diff_draft5c.txt). Read only the spoken text, channel/RULES.md, channel/SCRIPT_FLAWS.md and the prompt. Passes on score; 3 REAL findings, back to the scriptwriter for line edits.

Caveat on the tool numbers: ai_tells also counted the header note above the Hook (125 sentences, 2,240 words), so rhythm figures are approximate: CV 0.38, distinct first words 0.42, 14 spoken sentences over 25 words.

## Part 1 (condensed by the showrunner; the full sweep covered sections A, B and C line by line)
- A: no F1-F3, F6, F11, F16-F19, F23, F25, F29. Cosmetic: F4 (L18, L77), F5 ("industry" x3 L22-24; "ten years" L75/79/80; "come from" L103; "investigation" L91), F7 template frame "They were [three names]" (L18, L41), F9 Ch6 has no spoken bridge (L83), F10 long sentences (L57, L29; L100 deliberate), F12 Ch5 L77-80 ratios with no "so what", F14 Payoff openers "In <date>" (L98-100). REAL: F10 at L59 and L91.
- B: cosmetic M2 (L94), M3 (L83 "bought ... of all its sales"), M9 ("keeps" for net then gross margin, L76-77), M12 (L95 lawsuits; L57 "old business"), M14 (L43 paper before the L44 contest win). M15 at L59 ("that same year ... first full year") is part of REAL 1. M20, M22 pass; M21 acceptable.
- C: N1 nine vs ten years, safe-but-noted. N6 Sources/Changes wording no longer matches L98 and L94: REAL 3. N11/N12: fact_diff's new "2023" shown against L25 is most likely the Payoff's "In 2023"; confirm L25 unchanged. N13 L85 names after L84, safe-but-noted. N18 passes. N19: L71, L94 safe-but-noted; L87 drops "competitive", cosmetic. N20 passes (unit said, quarter exception in Sources). L23 order loose but kept in the prospectus's order; L27 check c13 supports the end of the run. Every other spoken number, date, name and quote matches its Sources line.

## Part 2: findings, worst first

**1. L59, REAL (F10, M15).** "Yet that same year, data centres outsold gaming for the first full year in NVIDIA's sales by market, which in its annual reports start with the year to January 2014." ~32 words closing the midpoint flip; "year" four times; "that same year ... the first full year" sounds contradictory; the "which" clause is hard to attach by ear. Rewrite: "Yet that same year, data centres outsold gaming. NVIDIA's annual reports give its sales by market back to the year to January 2014, and this was the first full year in those figures that data centres came out on top."

**2. L91, second sentence, REAL (F10).** 36 words of legal wording in one breath. Rewrite: "NVIDIA's later quarterly report to the US regulator says it concerns Huang's relationship with a former executive of a customer. The question is whether that relationship broke U.S. law or NVIDIA's own policies."

**3. Payoff and Ch7 Sources/Changes vs L98 and L94, REAL (N6).** Sources and Changes quote "In 2023, NVIDIA's sales beat even its own forecast" and "That quarterly report, signed…"; the script says "In 2023, one quarter's sales beat even NVIDIA's own forecast" and "In that quarterly report, signed…". Fix the Sources and Changes lines; keep the script's wording (one quarter, c218).

**4. L98-L100, cosmetic (F14).** Rewrite: "One quarter in 2023 beat even NVIDIA's own forecast, and over nine years its yearly sales grew 31 times."

Other cosmetic rewrites: L57 "when its gaming business was sagging too"; L83 "bought 22 and 14 percent of everything it sold"; L77 one sentence ("..., and that its research spending has grown more slowly than its sales"); L95 "...and shareholders have filed lawsuits, which are claims, not findings."; L87 "...harmed its position against competitors"; L24 "But the market was changing fast"; L80 "Over that same stretch"; L43/L44 contest win before the paper quote.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "In the year to January 2026, NVIDIA's sales came to 215.9 billion dollars." |
| 2 | Story engine | 84 | "Yet that same year, data centres outsold gaming…" Ch5 and Ch6 flatter; Ch6 has no spoken bridge. |
| 3 | Ear fit | 78 | L91's 36-word investigation sentence. |
| 4 | AI-pattern load | 88 | "They were Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton…" (repeated frame). |
| 5 | Specificity | 92 | "Divide one by the other, and NVIDIA spent about 2 dollars and 50 cents on research for every dollar of profit." |
| 6 | Ending | 85 | Planted Denny's callback; L98 partly a recap. |
| 7 | Fact integrity | PASS | Every spoken fact matches its Sources row; the N6 mismatch is wording only. |

Overall: (88 + 84 + 78 + 88 + 92 + 85) / 6 = 85.8 → **86**.

**Verdict:** one joined-up story with sourced numbers and a planted ending; clears 85, three REAL items remain (L59, L91, Sources wording). Fix before voicing.

1. **Done:** gate-4 cold review of draft 5c; 86/100, fact integrity PASS, 3 REAL.
2. **Checks run:** attached ai_tells (KNOWN-WRONG, SAME FACT TWICE, R10, FILLER, TIME RUNS BACKWARDS empty) and fact_diff (0 gone, 1 new "2023"); sweep of A, B, C; changed number sentences against Sources.
3. **Open doubts:** fact_diff's "2023" at L25 (confirm L25 unchanged); L27 c13 end of run; L94 c156 wording.
4. **For the next stage:** line edits on L59, L91 and the Payoff, Ch7 and Changes Sources lines; keep "one quarter's sales"; re-run ai_tells and fact_diff. If it fails again, the open items go to Albert.
5. **Definition of done met:** yes.
6. **Suggestion:** ai_tells.py should skip everything above the first "## " heading and the Sources and Changes sections (the header note distorted the rhythm and opener numbers).

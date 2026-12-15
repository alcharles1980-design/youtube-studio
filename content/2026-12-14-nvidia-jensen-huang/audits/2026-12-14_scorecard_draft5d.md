Script sha: 09ab7d363d14
Claims sha: 6c3641b27336
Revision: e4242ae
Claims blob: f14153d97c779d15b29302e3e9a172ada8498a91
**Score: 87/100, fact integrity PASS**

# Cold review of draft 5d (gate 4, confirmation round, 14 Dec 2026, fresh cold-reviewer; saved by the showrunner, Part 1 condensed)

Read both attached tool outputs (audits/2026-12-14_ai_tells_draft5d.txt, audits/2026-12-14_fact_diff_draft5d.txt) and the 5c scorecard; otherwise only the spoken text, channel/RULES.md, channel/SCRIPT_FLAWS.md and the prompt, plus a grep of claims.yaml for c142, c253, c272.

**Result:** 87, fact integrity PASS. **1 REAL finding, in the notes only**: the Chapter 3 Sources line still quotes the 5c wording of L59. No spoken line needs to change.

## The three REAL findings from 5c: all fixed
- L59 fixed word for word as suggested; "first full year" scope (N20) kept; c253, c272 match.
- L91 fixed word for word; c142 says match the 10-Q quote (N19).
- Payoff and Chapter 7 Sources/Changes wording fixed.
- What the fix added: one new mismatch (finding 1).

## Part 1 (condensed): sweep of L6-L103, sections A, B, C
- A clean on F1, F2, F3, F6, F8, F11, F15-F19, F23 (0.0), F25, F29; tool lists SAME FACT TWICE, KNOWN-WRONG, TIME RUNS BACKWARDS empty. Cosmetic: F4/F14 openers (L91, L18-21, L98-100; distinct first words 0.41, approximate), F5 repeats (industry L22-24; Microsoft x3 L30; games L13; relationship L91; year x3 L59; come from L103; "the first full year" L48/L59), F7 frame L18/L41, F10 long sentences (L29, L57, L59 second sentence, L98, L100 deliberate; none hard by ear any more), F9 Ch6 bridge, F12 L77-80. F24 L94 passes.
- B: M2/M12 L24, L57 cosmetic; M3 L83; M9 "keeps" L76/77; M14 L43/44; M15 L59 resolved; M16-M18, M20-M22 pass.
- C: fact_diff 0 gone, 0 new; N6 REAL (finding 1); N1, N19 (L71, L94, L87), N13 (L85) safe-but-noted; N18, N20 pass; ledger c142, c253, c272 match L59 and L91.
- New, safe-but-noted: "US regulator" (L91) and "US Securities…" (L75) against "U.S. law" (L91): check the voice reads undotted "US" correctly.

## Findings, worst first
1. **Sources, Chapter 3 line, REAL (N6).** Still quotes "Yet that same year, data centres outsold gaming for the first full year in NVIDIA's sales by market" … "which in its annual reports start with the year to January 2014". Script L59 now: "Yet that same year, data centres outsold gaming. NVIDIA's annual reports give its sales by market back to the year to January 2014, and this was the first full year in those figures that data centres came out on top." Fix the Sources line (keep c253, c272); script unchanged.
2. **Header and Changes, safe-but-noted.** Header still "script draft 5c"; no 5d Changes entry. Rename to 5d; add an entry for L59, L91 and the three Sources lines.
3. L59 cosmetic: "NVIDIA's annual reports split its sales by market from the year to January 2014 on, and this was the first full year in which data centres came out on top." Not required.
4. L91 cosmetic: "The company's later quarterly report…".
5. Carried cosmetic: L24 "But the market was changing fast"; L57 "when its gaming business was sagging too"; L83 "bought 22 and 14 percent of everything it sold"; L80 "Over that same stretch"; L98 "One quarter in 2023 beat even NVIDIA's own forecast, and over nine years its yearly sales grew 31 times."

## Scorecard
| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "In the year to January 2026, NVIDIA's sales came to 215.9 billion dollars." |
| 2 | Story engine | 85 | "Yet that same year, data centres outsold gaming." |
| 3 | Ear fit | 83 | L91 now three one-breath sentences; L29, L57, L98 still long. |
| 4 | AI-pattern load | 88 | "They were Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton…" |
| 5 | Specificity | 92 | "Divide one by the other, and NVIDIA spent about 2 dollars and 50 cents on research for every dollar of profit." |
| 6 | Ending | 85 | Denny's callback planted; L98 partly a recap. |
| 7 | Fact integrity | PASS | fact_diff 0 gone, 0 new; ledger says match; finding 1 is notes only. |

Overall: (88 + 85 + 83 + 88 + 92 + 85) / 6 = 86.8 → **87**.

**Verdict:** all three 5c REAL findings fixed in the spoken text; one REAL item left, notes only (Chapter 3 Sources line).

1. **Done:** confirmation cold review of draft 5d: 87/100, fact integrity PASS, 1 REAL (notes only). No files changed.
2. **Checks run:** attached ai_tells (lists empty; CV 0.39; 13 long sentences, approximate) and fact_diff (0/0); sweep A-C over L6-L103; grep of c142, c253, c272.
3. **Open doubts:** undotted "US" read by the voice (L75, L91); header still says 5c; no 5d Changes entry.
4. **For the next stage:** scriptwriter fixes only the Chapter 3 Sources line and the header/Changes note; spoken text and claims unchanged. A notes-only fix can be confirmed by fact_diff (spoken facts 0/0) without a new scored round; if counted as a fourth round, the remaining items go to Albert.
5. **Definition of done met:** yes.
6. **Suggestion:** fact_diff.py checks each quoted fragment in a Sources line against script.md and flags any that no longer appear (the same N6 slip came back two rounds running).

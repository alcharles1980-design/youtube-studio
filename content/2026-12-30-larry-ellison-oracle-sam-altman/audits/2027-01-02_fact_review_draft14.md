Script sha: df6976365f26
Claims sha: 480301bb3b8c
Revision: 76f2bb22
Claims blob: aa23ff16275d551ed8f35852fd32f8f84d1317a3
Spoken sha: 7cae234e1d1e
Screen sha: e4e13c37cd3c
Scope: changed-lines of 2026-12-31_fact_review_draft9.md

Fact integrity: PASS

No REAL finding. Paragraph 35 now says what Ellison has said, and the seven screen fixes match their sources. What was compared: the script, ledger and screens against the version of the last full fact review (round 8, 2 January 2027, revision fdbcce2e). Lines unchanged since then were not checked again.

## Findings

1. Safe-but-noted (THIN). Paragraph 35, "The reason he gives is demand." (c301, c237).
   - True. The stored quotes show that demand is high: "The demand is astronomical." and "People are running out of inferencing capacity". Neither says by itself that demand is why he builds.
   - His own sentence that makes the link sits only in the note of c301, with no link and no saved copy. I opened the page (SiliconANGLE, 11 June 2025, https://siliconangle.com/2025/06/11/oracle-beats-expectations-insatiable-cloud-demand-sending-stock-higher/). It gives these words to Ellison, not to Safra Catz: "capex is going to go up because the demand right now seems almost insatiable".
   - Fix, no change to voice or card: save that excerpt, give it a row (or make it the quote of c301), and name it in the Sources line for this sentence.

2. Cosmetic. Paragraph 35, "Why would he build on this scale, in his eighties?" The paragraph no longer names Ellison, and neither does paragraph 34, where the last parties named are OpenAI and Oracle. If the passage is voiced again anyway: "Why would Ellison build on this scale, in his eighties?" The fact is the same.

3. Cosmetic. `voice/lines.json`, paragraph 35, the "vis" notes: the source reads "Oracle results call, 9 Sep 2025, as reported by CRN Asia; Academy interview, 22 May 1997". The script also names diginomica, 12 June 2025. Not shown or spoken. Rebuild the notes from the script.

4. Cosmetic. `visuals/relevance.md` lines 152 to 154 still carry the old sentence and the removed picture or_p35_02. Not shown to a viewer. Rebuild it.

Findings: 4
REAL: 0

## Items

| Changed item | Source opened | Mark |
|---|---|---|
| "Why would he build on this scale, in his eighties?" | c01, born 17 August 1944: 80 on the June and July 2025 dates, 81 on 9 September 2025 | SOURCED. A question, not put in his mouth |
| "The reason he gives is demand."; card "The reason he gives: demand" | diginomica and CRN Asia opened live: both quotes word for word, both Ellison's. SiliconANGLE opened live for the link. CIO Dive and Network World report the same "astronomical" remark | SOURCED; the link is THIN in the ledger, see 1 |
| "But back in 1997, he also said what keeps him working." and the quote | c10, saved interview of 22 May 1997, word for word | SOURCED. "Also" is right, since a reason now comes first |
| b6 source line | diginomica, 12 June 2025; CRN Asia, September 2025; Academy interview, 22 May 1997 | SOURCED. The old card on a customer who can't pay and its row c182 are gone with the sentence |
| b3 source line, "OpenAI, 22 July and 23 September 2025" | 22 July page: "4.5 gigawatts". 23 September page, opened live: "up to 4.5 gigawatts" and "exceeds $300 billion" | SOURCED |
| pr2 source line, adds "OpenAI, 23 September 2025" | The page gives size and length, and no payment terms | SOURCED |
| h2 card, "First copy: $48,000, by a 2007 report" | Philippine Star, 26 November 2007: "sold the first copy of Oracle Version 2 for $48,000"; the reporter's sentence | SOURCED, and more exact than before |
| q5 card, "All the money in Ellison's pocket: $1,200, by a 2007 report" | Same article: "contributed all $1,200 in his pocket" | SOURCED |
| b8, "Build first, sell later", row now c297 | Oracle 10-K, 22 June 2026: "we must incur significant capital and operating expenditures to increase our existing data center capacity" | SOURCED; the 10-K is in the source line |
| g4 source line, "Oracle releases, 18 September 2014" | Both the results release and the appointment release are dated 18 September 2014 | SOURCED |

Limits on c301, all kept by the script: no recording was heard, so nothing is played as a direct quote; the remark came before the July agreement, and the script does not tie it to that agreement or to OpenAI.

Nothing else changed:
- Script: one paragraph and its three Sources lines.
- Ledger: wording lists of c01, c10 and c237, and the new row c301. No other figure, quote or date moved.
- Screens: only the seven named. Every other difference in `SCENES.yaml` is a start time, earlier by 2.55 seconds because paragraph 35 is shorter.
- The saved diginomica excerpt matches its recorded sha256 and the live page.

## Tool runs

- fact_diff: 1 gone, 0 new. The name "Ellison" left paragraph 35 (finding 2). Three Sources lines changed, all re-read and right.
- contract_check: no FAIL; 102 of 102 spoken numbers and 30 quotations are in the ledger; 264 evidence files match. The new warning, that c301 rests on a secondary source, is fair: no official transcript is cited. The CLAIM-WORDS lines concern unchanged screens.
- ai_tells: nothing printed under a KNOWN-WRONG or SAME FACT TWICE heading. It counts "Why would he build..." with its answer as a self-answered question; the script has two and the guide is one. That is style, for the cold reviewer.
- facts_check: PASS, 121 SEC rows, no pull edited.

Handoff note:
1. Done: changed-lines fact review of draft 14: paragraph 35 and screens b3, pr2, h2, q5, b6, b8 and g4, against saved sources and five live news pages plus OpenAI's.
2. Result: Facts: PASS. 0 REAL.
3. Open doubts: none that block. Finding 1 should be closed in the ledger; that changes the Claims sha, so do it knowing a new stamp is needed.
4. For the next stage: the recorded voice of paragraph 35 still says the old line and must be replaced before any cut.
5. Definition of done met: yes, for the changed lines.
6. Suggestion: see the last line.
Suggestion: have contract_check warn when a row's note quotes a source that has no row, link or saved copy of its own, since the strongest evidence for c301 sits only in its note.

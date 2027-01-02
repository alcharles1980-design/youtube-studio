Script sha: 5bb7cc6befa1
Claims sha: 6b34cdae5de5
Revision: 88a70ee8
Claims blob: c3a278e7c5db8395e83750e4c746c104131f3e68
Spoken sha: f993eba79e01
Screen sha: b5f6f3a72ce9
Scope: full

Fact integrity: FAIL

Facts: Fix first. The spoken script is clean. All four REAL findings are words on screen; none needs a new voice line or a changed figure. I read every headline, label, chart, board cell, quote and source line of the 56 scenes in the frozen SCENES.yaml, and the fixed board labels in `visuals/v5/page2.html`, beside the voice, the rows and the saved sources.

## Findings

1. **REAL. w3, third picture (4:35): "No Oracle filing we've seen uses the word".** False. We hold Oracle's 10-K of 22 June 2026, and it uses "bankruptcy" twice (saved file, lines 322 and 1509); the 10-K of 20 June 2024 uses it too. Neither is about 1991, but the card does not say so, and row c254's own note asks for "about 1991" beside it. The search with no hit was of the 10-K for the year to May 1994. Fix: **"Oracle's 1994 yearly report doesn't use the word"**, and add "Oracle 10-K for the year to May 1994" to the source line, which names only Network World.
2. **REAL. i2, last picture (10:51): "More cash out than in".** False for the period on the chart. The 10-Q of 15 December 2026 shows cash rose by $5,167m in those six months, once money from investors is counted. Row c169 was corrected on 31 December to forbid this wording. The chart's bars and the $29.8bn gap are right. Fix: **"Building took more than the business brought in"**.
3. **REAL. b5, first picture (8:53), chart title: "Agreed July 2025, announced 23 September".** The July agreement was announced by OpenAI on 22 July 2025 (its page "Stargate advances with 4.5 GW partnership with Oracle", row c120). Only its size was made public on 23 September, which is what the voice says ("made public its own number"). Fix: **"Agreed July 2025, size made public 23 September"**.
4. **REAL. q5, third picture (2:19): "Find any fact again, fast".** "Any" and "fast" are in neither the voice ("a better way for computers to store facts and find them again") nor the IBM page (row c30). The next scene says the experts thought it would "never be fast enough to be useful", so the card contradicts the story. Fix: **"Store facts, and find them again"**.
5. **Safe-but-noted. Source lines that leave out a document the picture uses.** No figure is wrong. i4: $1.73 needs the year to May 2026, so add "Oracle 10-K, 22 June 2026". i5: the 1991 column of the board needs "Oracle 10-K for the year to May 1994; company history". b3: "Ellison, 80: chairman and technology chief" rests on Oracle's releases of 18 September 2014 and 22 September 2025. g3: "ignored the experts" rests on the USC speech, and "now the expert" on InformationWeek.
6. **Cosmetic. j2, source line.** It names the 10-Q of 11 September 2026; no figure on the screen comes from it. Drop it.
7. **Cosmetic. b3, source line: "CRN Asia, 9 September 2025".** That is the day of the call. The saved copy gives no publishing day, and j6 says "CRN Asia, September 2025". Use j6's form in both.
8. **Cosmetic. i1, small line: "39% more in the two years after".** Reads like growth. Clearer: "Another 39% of it in the two years after".
9. **Safe-but-noted. k2, "Now: $9.7bn profit, $39.7bn from investors" and the last board ("BETTER: $9.7bn profit").** No period on these two, while the 1991 loss is a full year. The voice says "from June to November 2026" and the earlier board says "six months". Add "six months".
10. **Safe-but-noted. w2, "January 1991: the banks step back".** Right on the credit line ($170m to $80m), but the same source says the banks also granted "much-relaxed loan covenants". A small line would be fairer.
11. **Cosmetic. k3, "Could orders be leaving?"** Orders already left the pile (j4). The open question is why: "Are orders leaving unpaid?" or the voice's own words.

Findings: 11
REAL: 4

## Items

| Scenes | What was checked | Mark |
|---|---|---|
| h00-h04 | More than $300bn, five years, OpenAI's figure; $60bn = 300 / 5; $67.4bn, year to 31 May 2026; brick-wall quote, speaker, place, paper | SOURCED |
| pr1-pr5 | Six sales lines of the 10-K; age 82 and both posts; 38.2% with options inside 60 days; terms not public | SOURCED |
| q1-q6 | 1944, 19, nine months, age 21, $1,200; speech 13 May 2016, interview 22 May 1997 | SOURCED, except finding 4 |
| h1-h4 | June 1979, February 1982; CIA 1979; $48,000 and nine months as his account; 1986 | SOURCED |
| w1-w8 | $117.4m and $80.9m (31.1%); $970.8m and $916.4m; $42.5m and $180.1m; $170m and $80m; loss of $12.4m; 1992 (1994 10-K says it outright); SEC terms as Oracle tells them, $100,000 | SOURCED, except finding 1 |
| g1-g5 | $283.7m; 2008 and 2012 quotes; $138m of $8,596m = 1.6 cents; $10.0bn; sales 2017 to 2021 up 7.1%, then 66.4%; gap 1992 to 2016 marked | SOURCED |
| b1-b8 | 11 June 2024; 10 to 20 buildings; 4.5 gigawatts; $455bn, up 359%; $20bn+ pace, 60 / 20 = 3; 0 hits for OpenAI in the 10-Q; 77%, $18.1bn | SOURCED, except finding 3 |
| i1-i3 | $638bn, 15% and 39%; 59,324 / 41,434 = $143.2 per $100; 29,510 - 59,324 = -29,814; buybacks $92.56bn; $29.8bn + $9.95bn = $39.7bn; 8.65% is the highest coupon | SOURCED, except finding 2 |
| i4, i5 | 1991: 198.1 / 1,027.9 = 19.3 cents. 2026: 134,851 / 77,808 = $1.733. Period ends, "our sums" and "leases left out" on screen; $86.9bn and $134.9bn; $9.7bn, six months | SOURCED |
| j1, j2 | "could be locked into..." exact; $263bn, 15 to 19 years; 263 / 90 = 2.9; "typically" kept | SOURCED |
| j3, j4 | No customer 10% in three years; 12% as Oracle's account; $42bn; $664bn to $638bn; both lines of the filing exact; about $46bn marked as our rough sum | SOURCED |
| j5 (living person) | 413m of 1,158.4m shares = 35.7%; shareholders' worry and the committee's view both shown, in the proxy's sense | SOURCED, fair |
| j6, k1, z1 | Each quote exact, with speaker, date and place; 2016 words marked "Not about AI" | SOURCED |
| k2, k3 | Board cells match their rows; second half of the year to May 2028; 11 March 2027; confidential papers | SOURCED |
| Quotation marks, document cards | All word for word in a saved source | SOURCED |
| Lawsuits | The bondholders' suit is not on any screen. The SEC matter is, and only as Oracle tells it | Fair |

Spoken script: same spoken sha as the passing review of 31 December 2026; read again, nothing new.

Other party checked: OpenAI files no public accounts (row c121); its own statements of 22 July and 23 September 2025 were read beside Oracle's filings.

## Tool runs

- ai_tells: KNOWN-WRONG empty, SAME FACT TWICE empty.
- fact_diff: 6 gone, 3 new, all in the hook that was shortened on purpose. Its one screen warning (b5, "Five years, spread evenly: our sum") is a correct label.
- contract_check: 102 of 102 spoken numbers in the ledger, 30 quotations word for word, every sum repeated. The CLAIM-WORDS lines for j4 were read: none misleads beside the voice. It also lists c297 and c299 as rows with no note of a check on the other party; neither names one (leases in general, investors in general).
- facts_check: PASS, 121 rows from the SEC.

Handoff: fact-checker to showrunner.
Done: full fact review of the frozen screens and the script.
Result: Fix first; 4 REAL, all card wording (w3, i2, b5, q5).
Next: art-director rewords the four cards and adds the w3 source; then a changed-lines fact review.
Open: source lines in finding 5 can go in the same pass.
Suggestion: have contract_check fail when a screen line uses wording its own ledger row's note forbids ("NOT ...", "never ..."); findings 1 and 2 were both already written in the notes of c254 and c169.

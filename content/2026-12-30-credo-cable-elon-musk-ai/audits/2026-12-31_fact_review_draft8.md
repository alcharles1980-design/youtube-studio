Script sha: 29f079390003
Claims sha: 6907d4485382
Revision: 220e6c9a
Claims blob: 7041fbd251becb31e4100fb00ad179802464938f
Spoken sha: 0cb7f1d44ff2
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

Both REAL findings are on-screen cards. No spoken sentence failed, and each fix is a few words.

## Findings

1. **REAL (OVERCLAIM, N19). Chapter 4, "The annual report open at one lit line", line 48.** Card: "ORDERS MAY BE CANCELLED AT FAIRLY SHORT NOTICE, WITHOUT PENALTY (c168)". The Form 10-K of 15 Jun 2026 opens that sentence with "In some cases", and the sentence before it says cancelling is "upon specified notice and subject to negotiated limitations". The card turns some cases into the general rule. Row c168's quote starts after "In some cases", so the ledger hides the limit.
   Rewrite: "IN SOME CASES, ORDERS CAN BE CANCELLED AT FAIRLY SHORT NOTICE, WITHOUT PENALTY". Put "In some cases," back into c168's quote and fact.
2. **REAL (OVERCLAIM, N19). Payoff, "The 2023 bars return", line 66.** Small print: "NO LONG-TERM COMMITMENTS, CREDO FORM 10-K (c166)". The filing says "We generally do not obtain long-term commitments". The card drops "generally" and credits the absolute form to the filing. Chapter 4 quotes it correctly.
   Rewrite: "GENERALLY NO LONG-TERM COMMITMENTS, CREDO FORM 10-K".
3. **Safe-but-noted (THIN, N15).** Some Sources quotes stop before the fact they support. c16 is cited for "a data centre that wasn't its own" but quotes only the link flaps. c142 and c131 are cut before $1.3 billion and $249 million, and c84 before "August 2011". The saved copies hold all of them.
4. **Safe-but-noted. "Spring of 2024" (Promise).** It rests on "18, 20 months ago" (10 Dec 2025). Brennan's January 2026 talk says "I guess, two years ago", and Credo's page says "almost two years ago". The more exact account is used, and the card says "by Brennan's account".
5. **Safe-but-noted. Hock Tan (chapter 5).** He said "In scaling out, we are fine with optical". "Linking one rack to another" is our gloss and has no row of its own.
6. **Safe-but-noted. "No other buyer came close" (chapter 4).** True of the end-customer table (51, 12, 12). The same filing's table of contracting parties has a Customer B at 21%. Keep the card on the end-customer table.
7. **Safe-but-noted. Payoff, 2023.** The fall is retold without the weaker economy, which Credo also blamed. The hook card and chapter 3 say it. A small print here would match.
8. **Safe-but-noted. Our own searches.** "No figure", "no words from Musk" and "anywhere we could find" have no ledger row. They are worded as our search, so they stand.
9. **Safe-but-noted. Purple cables at xAI (chapter 1 pictures).** No source gives the colour of xAI's cables, and Brennan says not all are purple. Keep it as illustration.

Findings: 9
REAL: 2

## Items

| Item | Mark |
|---|---|
| Hook: $275M, "about half", more than all of the year-ago quarter | SOURCED: 51% x 540.189 = 275.5; 268.0 a year before |
| Customer A is xAI | Never stated as fact. Marker in the hook, argued once in chapter 4, "who we take to be xAI" on the card |
| Evidence for it: about 50% unnamed on the call; xAI "surge" later on the call; A 51%, D 12%, E 12% | SOURCED, each as said (c05, c04, c26, c36, c186) |
| Rise 272M, buyer +233M, 85%; D -48M; others +87M | SOURCED, reworked: 272.2, 232.6, 85.5%, -47.7, 87.3 |
| Growth without A 18%; without A and D 78% | SOURCED, reworked: 17.6%, 77.5%; shown together |
| Six quarters 78, 43, 159, 148, 134, 275; "smallest of the six", "nearly halved", "doubled" | SOURCED, reworked; matching said to be ours |
| 63% customer is today's D, a different one from A | SOURCED: 63/20, then 33/42, then 42/38 across the filings |
| 2023: 52%; 54.3M to 32.1M; 184.2M against at least 200M; 193.0M next year | SOURCED; -40.9% reworked |
| Yearly chart 2020-2026; 6.9 times; losses 15.9M and 28.4M | SOURCED (EDGAR pull, 8-K, 10-K) |
| Founders | SOURCED: Lam and Cheng "both helped found"; no count given and Brennan not called a non-founder, so it agrees with the prospectus's four |
| Brennan: 11 years at Marvell, Credo from December 2013 | SOURCED (proxy) |
| Cable length: 3 to 7 m; 7 the maximum, then 5 (Sep 2025); 7 or 6 (Dec 2026); over 7 m "customers" | SOURCED; both December figures kept |
| 7 m in 2018 at half the speed | SOURCED (400G, "up to seven meters") |
| 18 racks to 6; all optics; 20 to 30%; flap cost | SOURCED |
| Merzouk, Manley, buckets, causes of drops | SOURCED; quotes word for word |
| Marvell 12 m and 9 m, optional feature, samples, Q1 2027 | SOURCED |
| DustPhotonics: 13 Apr, 28 May 2026, $1.3bn, 97% of a year's sales | SOURCED |
| Mesh Optical: 6 July 2026, $249M in shares; no replacement claim | SOURCED (SpaceX 10-Q, 22 Oct 2026) |
| Light sales over $600M; more than 10 times; cables 50-60% | SOURCED, said as forecasts |
| Pay award; $5bn plan; 3.7 times | SOURCED |
| All 13 spoken quotations | SOURCED, word for word |
| Order-cancellation card (c168) | OVERCLAIM, finding 1 |
| Payoff commitments card (c166) | OVERCLAIM, finding 2 |
| Summary lines: hook, chapter ends, payoff, close | Agree with the script's own figures |

No accusation words are used. The patent settlement card says only that terms are confidential.

## Tool runs

Read, not run by me:
- **contract_script:** 0 FAIL, 64 WARN. 88 of 88 spoken numbers in the ledger; 13 quotations match; 213 evidence files match their sha256. I read the 13 counterparty exceptions; each is a closed deal or not a deal. The SCOPE warning on c208 is fine: the paragraph's quote says "we continue to expect".
- **fact_diff:** 31 gone, 22 new, against the script of the draft 6 value review. The new figures, dates and quotes all match their sources.
- **ai_tells:** KNOWN-WRONG empty, SAME FACT TWICE empty.
- **facts_check:** the EDGAR pull passes.

By hand: I read the saved excerpts behind the script's rows and reworked its main sums. I did not open live links or hear recordings; call and conference words rest on third-party transcripts, as the script says. `visuals/spec.py` is still the starter template, so the cards were judged from the script's notes.

## Handoff note

1. Done: full fact review of draft 8, this file only.
2. Checks run: the four attached outputs read; main sums reworked; quotes compared with the saved copies.
3. Open doubts: findings 3 to 9, none blocking.
4. For the next stage: scriptwriter fixes the two cards; source-researcher restores "In some cases" in c168.
5. Definition of done met: yes for the review; verdict is Fix first.
6. Suggestion: see the last line.

Suggestion: have contract_check compare each ledger quote with its saved sentence and warn when the quote leaves out a limiting opening ("In some cases", "generally", "typically"), and when a card citing that row lacks the limit (N19; evidence c168, c166).

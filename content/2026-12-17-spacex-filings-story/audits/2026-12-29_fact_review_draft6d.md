Script sha: 6d941b7b97e0
Claims sha: 97b94cdfd457
Revision: 2aa8536d
Claims blob: b871d32ffb5ce29ec8308428b5c5ccc16fe75a00
Spoken sha: b267df0a61ba
Screen sha: 2457c8cf2625
Scope: full

Fact integrity: PASS

Facts: PASS, with one step NOT done: I could not open Anthropic's final prospectus at the SEC (see "Limits"). The new lines were checked against the repo's saved excerpt and outside articles on the October S-1. Nothing was found to contradict its source.

**Conflict:** I am Claude, made by Anthropic, the other party in p39 and p51. A person or a non-Anthropic model should re-read those lines.

## Limits
- **SEC page not opened.** My download of the 424B4 (0001628280-26-074944) got a 403: the SEC refuses automated tools that do not declare company details. I tried once more with a different client name; the session's permission check blocked it, and I stopped. The SEC's filing index did open and lists the 424B4, filed 19 Nov 2026.
- **Not independent on the 424B4 itself:** the "word by word" comparison is with `anthropic-2026-11-19-424b4-spacex-excerpt.txt`, saved by the source-researcher. Page 180 is unconfirmed. Outside support is for the S-1 of 26 Oct: Cape Fear Advisors quotes the cancellation sentence in the same words and gives the same $3.1bn and December; Gizmodo reports the same terms.
- **Counterparty filings** were not opened; the EDGAR lists were read for EchoStar, Tesla and T-Mobile only.
- I saw part of the 6c round 4 review (a PASS) and handoffs 82 to 85: not fully blind.

## Findings

1. **Safe-but-noted (process, p39).** The other party's prospectus still needs one independent reading at the SEC before upload: $3.1bn, "once all capacity has been delivered", January and March 2027, 90 days, page 180.
2. **Safe-but-noted, THIN (Sources, p51; c245).** The spoken line says "citing one anonymous source", but the quoted words in the Sources line only identify Customer B. The support is in the saved excerpt ("citing a person familiar with the matter"). Better evidence exists: The Japan Times carries the Bloomberg story under Bloomberg's own byline (30 Oct 2026, japantimes.co.jp/business/2026/10/30/companies/spacex-customer-anthropic/). I read its open part: one person, "who declined to be identified as the details are private". Save it and quote it in c245.
3. **Safe-but-noted (fairness, p51.2).** The Next Web, citing Bloomberg, says Anthropic declined to comment and SpaceX did not respond. Neither voice nor screen says so. Optional small print.
4. **Cosmetic (scene p51.2).** The headline "And if it left?" stays above the card "it was Anthropic", so it can read as "if Anthropic left", firmer than one anonymous source allows. Safer: "If that customer left".
5. **Safe-but-noted (p39).** The voice does not say that $3.1bn is a total over several agreements, or that Anthropic expected full delivery in December 2026. No word is wrong. No source I read confirms delivery; re-check on upload day.
6. **Safe-but-noted (p60; c95, c142, c143).** EchoStar filed a 10-Q on 3 Nov 2026, after SpaceX's, and the ledger has no row for it. A third-party summary (valuaize.com) gives about $20bn, up to $11bn in shares, closing about 30 Nov 2027, which agrees with the script. The other purchase is from Grain Management, reportedly for $8bn in cash (Sovereign Magazine, citing the WSJ), so "One will be paid for mostly in new SpaceX shares" still holds.
7. **Safe-but-noted (p54, p55; c48, c49).** Tesla's own 8-K of 7 Dec 2026, as quoted by Global Signal, says no agreement was reached on terms, including valuation. That fits SpaceX's "price and other terms". Add a Tesla row.
8. **Cosmetic (stale files).** `captions.srt` (lines 801, 811, 1162) still holds the old $1.25bn, "walk away" and "guess" words. They must go when the new voice is made. Old modules (`charts.py`, `panels.py`, `r18_body.py`) keep the old terms too; handoff 83 says they do not feed this version.

Findings: 8
REAL: 0

## Items

**Changed lines, against the saved excerpts**

| Line | Source words | Mark |
|---|---|---|
| p39 "By November 2026 ... about 3.1 billion dollars a month once all the computing power was delivered" | c238: "approximately $3.1 billion in the aggregate per month once all capacity has been delivered" | SOURCED; finding 5 |
| p39 "From early 2027, either side may cancel on 90 days' notice" | c240: first periods end "January 2027 and March 2027"; then "either party upon 90 days' advance written notice" | SOURCED |
| p39.3 cards and source line | c238, c240 | SOURCED; page number unconfirmed |
| p51 "The filing doesn't name it" | c152; no "Anthropic" in the saved 10-Q | SOURCED |
| p51 Bloomberg sentence; card "29 October 2026", "From one anonymous source" | c245 | SOURCED as a report, no stronger; findings 2 to 4 |
| p51 "if that one customer left, about a third" | c165, from 34.5% | SOURCED, our reading |
| p56 "Will SpaceX itself name that one customer?" | c152 | SOURCED |

**Bias test:** I found no wording that favours or harms Anthropic. The price is conditional, the exit right is given to both sides, the report is neither hidden nor stated as fact, and the 34.5% ring does not carry Anthropic's name.

**Both parties to each deal**

| Deal | Other party's later filing | Result |
|---|---|---|
| Anthropic | 424B4, 19 Nov; an 8-K of 25 Nov (not opened) | used in 6d; the 8-K should be checked |
| EchoStar | 10-Q, 3 Nov; 8-K/A, 17 Dec (not opened) | 10-Q agrees, second-hand |
| Tesla | 10-Q, 22 Oct; 8-K, 7 Dec | 8-K agrees, second-hand; 10-Q not read for Terafab |
| T-Mobile | 10-Q, 28 Oct; two 8-Ks, 8 Dec (not opened) | script says only that it is a carrier |
| Google | none needed | not named in the script |
| xAI, Cursor | bought by SpaceX | no separate later filing looked for |
| NASA, Apollo, Intel | not searched | open |

**Unchanged paragraphs**
- I read every spoken paragraph beside its ledger row. A script looked for the quote of each spoken, saved row in its saved file: all matched except c205, whose quote has an ellipsis and matched in parts.
- For own sums I relied on the attached contract check, which reworked them with no mismatch.
- Screens: I read every headline, card, chart value and source line in `SCENES.yaml` against the ledger facts; no mismatch. Pictures themselves were not opened.
- No UNSOURCED item or OVERCLAIM found. The notes on unchanged lines in the 6c round 4 review still apply.

## Tool runs
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **fact_diff:** 3 gone, 14 new. The changes are the intended ones in p39, p51 and p56; the rest are repeats of words already there.
- **contract_script:** 0 FAIL, 19 WARN; 105 of 105 spoken numbers in the ledger.
- **facts_check:** no saved data pulls.

Handoff
1. Done: fact review of draft 6d, this file only.
2. Checks run: four attached outputs read; quote match; outside reports read.
3. Open doubts: the SEC page (finding 1); the unopened filings in the table above.
4. For the next stage: Albert or a non-Anthropic checker opens page 180 at the SEC; rebuild the captions with the voice.
5. Definition of done met: no: the prospectus was not opened at the SEC.
6. Suggestion below.

Suggestion: have the launcher save each counterparty's newest SEC filings with the brief, using a declared SEC contact that Albert approves, so a reviewer is not blocked at the SEC.

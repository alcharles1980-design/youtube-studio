Script sha: 6fb1a5308985
Claims sha: 455730808f58
Revision: a03a7dd7
Claims blob: eeb56464d8eeee7ce12275c4849f05764ed3afb6
Spoken sha: ef317b98b334
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

REAL findings: 2, both small and quick to fix. No spoken quotation is wrong.

## Findings

1. finding-1 (REAL, spoken, line 49, chapter 5): "a right to buy up to about 59 million Marvell shares, or about 7 percent of the company".
   - Row c77 proves something narrower: 58,970,907 shares equal 6.71 percent of the 878.2 million shares that exist now. Google's shares would be new ones, so using the whole right would give it 58.97 / (878.2 + 58.97) = 6.3 percent of the company, about 6.
   - The script uses that second method for Nvidia (c45, "about 2.4 percent of Marvell's shares") and for the joined company (c296). Two stakes in one film are therefore worked out on two bases, and the voice does not say so. The card's small print does ("6.7% of its ordinary shares, 24 November 2026, our sum").
   - Rewrite: "a right to buy up to about 59 million Marvell shares, which would be about 6 percent of the company, at a fixed price." Change c77 to c63 / (c78 + c63) and the card to about 6.3%. Or keep the figure and say "equal to about 7 percent of the shares it has now".

2. finding-2 (REAL, on screen, line 71, Close): the list card is headed "WHO HOLDS A STAKE OR A RIGHT, 31 OCTOBER 2026" and includes "LUMENTUM'S OWNERS, ABOUT A THIRD IF IT CLOSES".
   - The merger agreement is dated 1 November 2026 (c194), so on the card's date Lumentum's owners had no agreed claim.
   - Rewrite: take that entry out of the dated list and set it apart as "AGREED 1 NOVEMBER 2026: LUMENTUM'S OWNERS, ABOUT A THIRD IF IT CLOSES".

3. finding-3 (safe-but-noted, line 55): "But one investor was on both sides of this deal: Nvidia." The rows prove that Nvidia was on both sides, not that it was the only one; large funds may hold both shares. Safer: "And Nvidia was already an investor on both sides of this deal."

4. finding-4 (safe-but-noted, lines 53 and 16): "Murphy was betting Marvell again, as he had on Cavium" and "what he handed over to keep that bet going" are our readings in the narrator's voice. No row has Murphy calling Lumentum a bet. The Payoff marks the same thought with "we think". Safer: "To us, Murphy was betting Marvell again".

5. finding-5 (safe-but-noted, card, line 21): "JURY FINDS AGAINST MARVELL ... ABOUT $1.54 BILLION" matches Marvell's 2016 release (c111). I doubt the source line: from memory, not checked here, the jury's own award was lower, the judge raised it, and an appeal court later changed it. Open the court record, or drop the figure from the card. The voice gives no figure.

6. finding-6 (safe-but-noted, card, line 11): the Switzerland quote card leaves out "in many ways", which the voice keeps. Add it to the card.

7. finding-7 (safe-but-noted, line 54): Hurlston's "we're down in line with the market" comes straight after Marvell's valuation, so a listener will take "we" as Marvell. The transcript does not settle it; only the card says so.

8. finding-8 (safe-but-noted, card, line 44): "WHY AN INVESTMENT WITH EVERY ANNOUNCEMENT?" is our short form of the interviewer's question, but only the production note says so. Print "IN SHORT" on the card, with no quotation marks.

9. finding-9 (THIN, safe-but-noted): the Sources section covers spoken sentences only. Card-only figures have a document and date in the picture note but no Sources line. I found the main ones in the ledger, and those I opened in the saved filings match (see Items). Separately, the later filings of Nvidia, Google and Amazon named in `counterparty_checked` are not kept in `research/sources`, so that check cannot be repeated from the repo.

Findings: 9
REAL: 2

## Items

| Item | Mark |
|---|---|
| Nvidia's stake: $2 billion cash, 31 March 2026; up to 21,778,000 shares; no redemption; no vote for directors; 2.4% | SOURCED |
| "About a quarter" of $8.2 billion, last full year | SOURCED, our sum |
| Competitor lists, February and March 2026; founding, first chips, directory calls, Seagate | SOURCED |
| 2016 settlement, board committee, 2019 regulator charge, founders' employment ended | SOURCED; "neither admitted nor denied" kept; no cause claimed |
| Murphy: age 43, 22 years, June 2016; about 900 jobs, one in six | SOURCED; base on card |
| Podcast lines (needed him more, bet on himself, 4 names, 85 percent, huge risk, custom) | SOURCED as reported speech; not confirmed by recording; never in quotation marks or on a quote card |
| Keynote quotes (Switzerland, connectivity, Dreamhouse, whole future, buy something) | SOURCED word for word; confirmed by speech recognition |
| CNBC quotes (ecosystem, stake in that future, fantastic investment, infusion of capital) | SOURCED word for word; confirmed by speech recognition. The disputed "investor in them" is only paraphrased |
| UBS and earnings call quotes | SOURCED word for word in transcripts filed with the SEC |
| Tom's Hardware quote and shared reading | SOURCED, attributed |
| Five years of losses, $2.68 billion; $2.67 billion profit; write-downs above the last two losses | SOURCED; periods said; sum reworked |
| Sales 3.5 times; down more than a third | SOURCED, our sums |
| Google: July agreement, 240 steps, $120 billion over 6.5 years, $18 billion a year, more than twice one year's sales | SOURCED; the multi-year total is turned into a yearly figure before it is compared |
| Google's right as "about 7 percent of the company" | OVERCLAIM, finding-1 |
| Lumentum: dinner, 4.5 swap, a third, 51 percent fall, vote date | SOURCED; no cause given for the fall |
| 12.9 and 34.7 million shares, $4 billion, 2.6 percent | SOURCED, our sums; both conditions said |
| Forecast above $22 billion; record quarter; 22 and 46 percent | SOURCED; the filing says "a new record" for quarterly revenue |
| Close list card dated 31 October 2026 | OVERCLAIM, finding-2 |
| Card-only: China 43%, $12.1 billion to suppliers, $115 billion, $52.0 billion, $5.8 billion fee, 40/72/74% data centre share, $80 billion and $30 billion targets | THIN in Sources; right in the ledger |

## Tool runs

- contract check: 0 FAIL, 21 WARN. 23 quotations matched, 89 of 89 spoken numbers in the ledger. I read its warning lists.
- fact diff, against draft 6: 16 mentions gone, 27 new. The changes read as intended. The 7 percent in finding-1 is new in this draft.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are empty.
- facts check: PASS, 90 rows.
- `visuals/spec.py` is still the starter file, so cards were judged from the script's picture notes.

Done: full fact review of draft 7; only this file written.
Checks run: the four attached outputs read; key sums reworked; quotes read in their saved sources.
Open doubts: finding-5 (the jury figure) needs the court record.
For the next stage: fix finding-1 and finding-2, then a short confirmation round.
Definition of done met: yes; the result is Fix first.
Suggestion: have contract_check list every own row whose sum is a share of a company, with its denominator, and warn when one script mixes "of existing shares" with "after the new shares".

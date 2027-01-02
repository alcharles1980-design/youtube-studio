Script sha: 78562c87e958
Claims sha: f92225b48d96
Revision: 0b409282
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 74c3907cb3ed
Scope: full

Fact integrity: FAIL

Two REAL findings, both on one chart (scene c3h, 6:00). The spoken script has none. No quote, source line or sum of ours is wrong.

## Findings

1. **REAL. Scene c3h, 5:59 to 6:06, chart title "BOTH TAKEN OFF PROFIT".** The bars are the yearly charge (-$1,097.9m, -$1,052.6m) and the net loss (-$933.4m, -$885.0m). A net loss is not taken off profit: it is the result after everything, this charge included (Form 10-K, 11 Mar 2026: the segment table takes "Amortization of acquired intangible assets" off net revenue on the way to "Net income (loss)"). Read without the voice, the title says the two add up, about $2.0bn a year. The voice only compares them ("cost more than the whole loss"). Fix, title only: "CHARGE AGAINST NET LOSS". The bars and the phrase below can stay.

2. **REAL. Same chart, bar labels "Charge, 2024", "Net loss, 2024", "Charge, 2025", "Net loss, 2025".** These are the years to 3 February 2024 and 1 February 2025 (c161, c162, c246), so "2024" is almost all calendar 2023. The chart about ten seconds earlier (c3gb) labels the same -$933.4m "Feb 2024" and the same -$885.0m "Feb 2025". Fix: "Charge, to Feb 2024", "Net loss, to Feb 2024", "Charge, to Feb 2025", "Net loss, to Feb 2025".

3. **safe-but-noted. Scene c4kb, 9:20, "Not his reason for investing".** The voice says only that he "wasn't explaining the investment there". Alone, the label could be read as ruling that reason out. The list on the same picture ("Not about the investment", "But it fits his CNBC answer") puts it right. Better: "He was not explaining the investment".

4. **safe-but-noted. Scene c4g, 8:04, "Marvell: custom chips. Nvidia: the rest".** Marvell also supplies networking (c12). The list on the same picture says so. Better: "Nvidia: other parts", as the voice has it.

5. **safe-but-noted. Scene c6kb, 14:15, "About 2.6% of the joined firm's shares" and "NVIDIA'S SLICE".** The two conditions (the deal closes, both stakes convert) are on the card before, not on this one. Better ring label: "of the joined company's ordinary shares, if both happen (our sum)".

6. **cosmetic. Scene c6j, 13:46, source line "Marvell 10-Q"** has no date; every other source line has one. Add "1 Dec 2026".

7. **THIN, safe-but-noted. Podcast rows c129, c130, c138, c145, c146, c247, c248** rest on automatic captions not checked against the recording. Voice and screen word them as his account, never as quotations.

Findings: 7
REAL: 2

## Items

Every screen in the frozen SCENES.yaml was read against its ledger rows, the words spoken and, for the rows below, the saved source.

| Items | Mark |
|---|---|
| Nvidia's payment: $2bn, cash, 31 Mar 2026, preferred shares, at most 21,778,000 ordinary shares, no vote for directors, no redemption right (Marvell 8-K, 31 Mar 2026) | SOURCED |
| Competitor list: Marvell and Lumentum both under networking (Nvidia 10-K, 25 Feb 2026) | SOURCED |
| Quarter to 31 Oct 2026: $3,155.2m, a record; 84% data centre; 22% and 46% buyers (release and 10-Q, 1 Dec 2026) | SOURCED |
| Founders' jobs ended by the board on 1 Apr 2016, no cause given (8-K, 5 Apr 2016); both stayed on the board, which the film does not say and does not contradict | SOURCED |
| SEC: $5.5m, misled investors, neither admitted nor denied (release 2019-175) | SOURCED |
| Audit committee: both quoted phrases (release, 1 Mar 2016) | SOURCED, exact |
| Sales and loss bars, all years | SOURCED; labels in c3h wrong (finding 2) |
| Google warrant: 58,970,907 shares, $206.58, 240 steps of $500m, to 29 Jan 2033, "discretionary", none vested, $8.1bn (8-K, 19 Aug 2026; 10-Q, 1 Dec 2026) | SOURCED |
| Amazon warrant: 4,180,683 shares, about 3.9m earned by purchases (8-K, 2 Dec 2024) | SOURCED |
| Lumentum: dinner 11 Aug, agreement 1 Nov, 4.5 shares, 33%, $52.0bn, $251.65, $122.28, $149.16, votes 9 Feb 2027 (prospectus, 22 Dec 2026; 10-Q) | SOURCED |
| Nvidia chief executive: resigned 11 Nov, reinstated 22 Nov 2026 (Nvidia 8-Ks) | SOURCED |
| Forecast: over $22bn, year to January 2028, raised (call, 1 Dec 2026) | SOURCED |

**Quotes.** Every quoted or highlighted line was matched word for word to a saved source, and the speaker checked. Murphy: Switzerland, connectivity, Barbie, "bet the whole future", "homerun", "infusion of capital", "sense in waiting", "mutual investment", "you never know". Huang: ecosystem, stake, "buy everything", "fantastic investment". UBS's Timothy Arcuri: "reacted fairly negatively" and the valuation line. Lumentum's Hurlston: "down in line with the market". Tom's Hardware: "to reduce their dependence on Nvidia GPUs". All correct.

**Our sums, worked again.** 24.4%; 28.3%; 36.3%; 16.6%; 3.54 times; five losses $2,680.2m; 2.42%; 3.07%; 6.29%; $120bn; $18.46bn a year, 2.25 times; 51.4%; 12.94m + 21.78m = 34.72m shares; 2.63%; 2.68 times; 68%. All match the screen and are marked ours on the card or in the source line.

**Charts.** Every bar and ring equals its row. The 2024 charge (1,097.9) is in row c246's quote, not its value.

**Claims in words.** "No reason for the cash" is kept to the announcement. "No filing we read" is scoped. The record is said of a quarter's sales only. No UNSOURCED or OVERCLAIM sentence in the voice.

## Tool runs

- ai_tells: KNOWN-WRONG empty; SAME FACT TWICE empty.
- fact_diff: 0 gone, 0 new; no Sources line changed.
- contract_check: read. Its two CLAIM-WORDS warnings on c7hb are not faults: "partly" belongs to Cavium and Inphi, whose own label on that scene says "partly paid in shares". COUNTERPARTY warnings c217 and c218 are rows no screen uses.
- facts_check: PASS, the SEC data file is unedited.
- No checking tool was run by me; the sums and quote matches are my own read-only work on the frozen copy.

Handoff note
1. Done: full fact review of draft 11, script and every screen; this file only.
2. Checks run: the four attached outputs read; quotes, sums, bars and rings checked against the ledger and saved sources.
3. Open doubts: the podcast rows are still not confirmed against the recording.
4. For the next stage: Fix first. Both REAL faults are words on one chart (c3h, in visuals/parts/04_ch3.yaml); no spoken word changes.
5. Definition of done met: yes.
Suggestion: have the screen check compare each chart label's year with its row's as_of, and fail a bare year when the fiscal year ends in January or February.

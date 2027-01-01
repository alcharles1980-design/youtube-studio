Script sha: f894065269b9
Claims sha: a04d67b84922
Revision: a2017fdf
Claims blob: b7f373aad99ac19ade4d5f3fa1210d714d1617ec
Spoken sha: 8eccbdf35dae
Screen sha: 54f575c8d5c6
Scope: full

# Fact review, draft 9, round 11: full, with Nvidia's change of chief executive

Fact integrity: PASS

No spoken line or label is false. Rows c319 and c320 are right. But handoff/31 is only partly right that nothing in the film is touched: it checked Huang's job title and missed two places where a viewer may feel something was left out (findings 1 and 2). Both are for Albert to decide before the voice is made.

## Findings

No REAL finding.

1. **Safe-but-noted; decide before the voice. Chapter 6, share-price passage.** "But from 28 October 2026, the last trading day before talk of the deal began, to 20 November 2026, Marvell's share price fell by about 51 percent", then "The market reacted fairly negatively to the deal".
   - **What is missing:** Huang resigned on 11 November, inside those dates. He was reinstated on 22 November, a Sunday, two days after they end. The film never says so.
   - **Size (Yahoo Finance daily closes, read today, not saved):** Nvidia fell about 42% over the same dates. Marvell rose about 18% on 23 November, the day the return was announced.
   - **Why it is not REAL:** the figures are right, the script names no cause, the "negatively" line is the analyst's, and the next line says the whole market was down.
   - **Optional line:** "In those same weeks, Nvidia's own chief executive resigned, and he was reinstated on 22 November 2026." Rows c319 and c320 support it. Do not say it moved Marvell's price: nothing we hold shows that (N13, N18).

2. **Safe-but-noted; same decision. Chapter 4 and Payoff, Huang's reason.** The answer to the title rests on his account of 31 March.
   - **What Nvidia has since filed:** its 8-K of 9 December 2026 says he resigned "due to his violations of the Company's Code of Conduct and Conflict of Interest Policy". Its 10-Q of the same day says the board considered his "lack of candor" about certain relationships, and that an investigation continues.
   - **Why it is not REAL:** the 10-Q names neither Marvell nor Lumentum, so nothing ties this to the $2 billion. The film calls the answer his own, says "Both men have an interest in how the deal looks" and adds "That still isn't proof".
   - If it is ever mentioned, use the filing's words and say who filed them.

3. **Safe-but-noted. Ledger notes on c319 and c320.**
   - c319 says "The release gives no reason: say none". That is true of the release, but the 9 December 8-K gives one.
   - c320 says that 8-K "was not opened". I opened it: Item 5.02, pay changes. It calls Huang President and Chief Executive Officer after his reinstatement, so "who runs Nvidia" stands.
   - Save that 8-K and correct both notes.

4. **Safe-but-noted, for the pictures review. mv_p02_04.** "Jensen Huang, who runs Nvidia" now sits over an empty leather jacket on a hanger. After November that can look like a hint that he left. Use another picture.

5. **Safe-but-noted, for the pictures review. mv_p03_01.** "Matt Murphy, chief executive, Marvell" sits over a lifelike AI picture of a man seen from behind. The credit "ILLUSTRATION" is honest, but R6 says named people are drawn, never photographed.

6. **Safe-but-noted, from round 9. mv_p21_04.** "$1.8bn pre-tax gain: car chips sold": better "car chip business sold" (c165).

Findings: 6
REAL: 0

## Items

**What changed since the last PASS (cc762556 to a2017fdf).** Two ledger rows. In SCENES.yaml, 35 values: 11 credits ("PAINTED PORTRAIT" to "ILLUSTRATION") and 24 shot labels. No other on-screen word or number changed. I looked at all 11 new pictures.

**The two filings, opened on SEC EDGAR (cover page and exhibit) and in the saved copies**

| Row | Filing | Mark |
|---|---|---|
| c319 | 8-K, report date 11 Nov 2026, filed 12 Nov, 0001045810-26-000082. Quote word for word; the cover says the board accepted the resignation on 11 November, "effective immediately" | SOURCED |
| c320 | 8-K, report date 22 Nov 2026, filed 23 Nov, 0001045810-26-000090. Quote word for word; the cover says the board reinstated him on 22 November | SOURCED |

**Every line or label that touches Huang's job**

| Place | Mark |
|---|---|
| Hook, voice and label: "Jensen Huang, who runs Nvidia" | True on 31 March 2026 and in Nvidia's newest filings |
| Screen notes, "CHIEF EXECUTIVE, NVIDIA", 31 March and 2 June 2026 | True on both dates |
| Any line set between 11 and 22 November | Only the share-price passage (finding 1) |

**Everything else**

| Group | Result |
|---|---|
| 170 ledger rows used by the script or screens | Every filed or published quote found in its saved file; all 63 evidence files match their sha256 |
| Quotes in the voice and on screen | Word for word with their rows |
| Spoken sentences against their Sources lines | All read: numbers, dates, people and quotes SOURCED; opinions are marked "to us" or "we think" |
| Claims in words | "a new record" is the results release's own (c171), said as quarterly sales; "No filing we read adds Nvidia's two stakes" is limited to what we read |
| People | SEC charge and founders' exit match the records |
| Our sums, 23 reworked | All hold, including 24.4%, 28.3%, $2.68bn, 3.54 times, $120bn, $18.46bn a year, 51.4%, 34.72m shares and 2.63% |

**Other parties' newest filings, checked on EDGAR to 1 January 2027**

| Party | Newest filing | Effect |
|---|---|---|
| Nvidia | 10-Q and 8-K, 9 Dec 2026 | Neither Marvell nor Lumentum is named in the 10-Q; no changed terms |
| Broadcom | 10-K, 16 Dec 2026 | Does not name Google or the TPU, so it neither repeats nor changes the April agreement (c62) |
| Lumentum | DEFM14A, 22 Dec 2026 | Both votes on 9 February 2027, as said |
| Marvell | 8-K, 10 Dec 2026; prospectus, 22 Dec | The 8-K is only a $0.06 dividend; no changed terms |
| Alphabet | 8-K, 29 Dec 2026, Item 1.05 (cyber incidents) | Seen in the index, not opened |
| Amazon | None since 8 December | None |

**Limits.** I did not listen to the recordings. The podcast rows remain reported speech from captions.

## Tool runs

- ai_tells (round 11): read. KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff (round 11): read. 0 gone, 0 new. One Sources line changed (c111); its quote is in the saved judgment.
- contract_check (round 11): read. 0 FAIL, 25 WARN. I reopened c319 and c320 as it asks. Its two screen-wording warnings are harmless: c4f.2 matches the filing and c7hb is a headline. c217 and c218 are not used in the film.
- facts_check (round 11): read. PASS.

Handoff: facts pass. Put findings 1 and 2 to Albert as one question before the voice is made. Any changed line needs a new fact review. Check EDGAR again on upload day, because "who runs Nvidia" is in the present tense.

Facts: PASS

Fact integrity: PASS

Suggestion: when a dated status row such as c319 is added, have a check list every spoken date range that contains that date, not only the lines that name the person; that would have found the 28 October to 20 November passage.

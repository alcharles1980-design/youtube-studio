Script sha: 78562c87e958
Claims sha: f92225b48d96
Revision: 3d35e35f
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 6445e7422e9c
Scope: full

Fact integrity: PASS

Not a fresh pair of eyes: I also wrote the previous round on this draft (`2027-01-01_fact_review_draft11.md`, script 47380006fb9c). This round confirms the fixes, compares the two versions, and carries the full item check over from that round for everything that did not change.

What changed since the version I passed:
- **Spoken words:** none. The Spoken sha is the same (46395da02bfb), and a line comparison of the two scripts shows one changed line, in its picture note only.
- **Ledger:** none. The claims blob is the same.
- **Screen words:** two scenes only, h04b and c6cb. I compared every headline, card, graphic and source line in `SCENES.yaml`.

Earlier findings, checked again:
- **REAL 1, old cards in h04b: fixed.** Headline "By the end, you'll know"; cards "What Nvidia got for its money", "Why we think it paid", "What Marvell's boss gives up in deals like this". They match the sentence spoken, and the scene's `spoken` text is the script's sentence word for word.
- **Date card "11 November 2026: resigns": fixed.** The source line now reads "Nvidia Forms 8-K, filed 12 and 23 Nov and 9 Dec 2026". The 9 December filing gives the 11 November date (c321).
- **Picture note "no reason given": fixed.** It now says the card gives no reason and Nvidia's filing of 9 Dec 2026 does (c321). That is true.
- **The silence on Nvidia's filed reason: decided.** `memory/DECISIONS.md` records that Albert was told of the reason, shown a wording with it, and answered on 1 Jan 2027, 04:43 ET: "For nvdia line keep as is". The line stands. It is true as spoken.

## Findings

1. **Safe-but-noted.** Hook sentence and its new card: "what Marvell's boss gives up in deals like this". What is handed over is shares and rights in Marvell, not anything of Murphy's own. The Payoff makes this clear. No change needed for facts.
2. **Safe-but-noted.** c27 and c28 rest on Tom's Hardware, a secondary source. The voice names it and calls it a view.
3. **Safe-but-noted.** Re-check on upload day: the 9 February 2027 votes, the date of Marvell's next results ("no date yet as of 30 December 2026"), and Huang's status on EDGAR.

Findings: 3
REAL: 0

## Items

| Item | Mark |
|---|---|
| New h04b headline and three cards | Match the voice; no figure or date of their own |
| h04b source line, Marvell Form 8-K, 31 Mar 2026 (c01) | SOURCED |
| c6cb source line and both dates (c319 to c322) | SOURCED |
| "In those same weeks, Nvidia's own chief executive resigned, and he was reinstated on 22 November 2026." | SOURCED; no cause and no link to Marvell's price is said |
| Every other spoken sentence, quote, number and date | Unchanged; marks carried over from the previous round (all SOURCED, or called ours) |

## Tool runs

- **ai_tells:** identical to the last round; KNOWN-WRONG and SAME FACT TWICE empty.
- **fact_diff:** 0 gone, 0 new, no Sources line changed, and no card left holding deleted words.
- **contract_script:** 0 FAIL, 24 WARN. LEDGER-CHANGED passes. REVIEWED-VERSION only says this version had no review yet.
- **facts_check:** PASS, 90 rows.

Suggestion: let review.py launch a "confirmation" scope when the Spoken sha and the claims blob are unchanged, so the brief asks only for the changed notes and cards and does not tell a returning reviewer that the video is new to them.

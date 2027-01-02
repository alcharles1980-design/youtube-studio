Script sha: c8aafff98fad
Claims sha: 309f5b7415ab
Revision: 62dd277c
Claims blob: 599e7a990106d516a7a57bf7d45362139c2b53d5
Spoken sha: ba3d22e42b68
Screen sha: 28083fcea943
Scope: full

# Fact review, draft 15, round 11: the script and every word on screen

Fact integrity: PASS

Facts: PASS. No figure, date, name, quote or source line in the script or on the 91 scenes is wrong. What is left is small wording, listed below; none of it has to change before the film goes on.

## Findings

1. Safe-but-noted. c6h, 931.5 s (15:31), headline `Over $600M from light` with the card `Light alone: more than all sales then`. The voice says "If he's right" (c140, c224). The card before it says "Brennan expects" and the bars after it say "Forecast: light", so the screen does call it a forecast, but this one card does not. Better: `If he's right: more than all sales then`.

2. Safe-but-noted. po3, 1007.0 s, ring `90%`, `top ten customers, year to May 2026`. The annual report says "approximately 90%" (c169) and the voice says "about 90". Better: `about 90%`.

3. Safe-but-noted. c6e, 898.7 s, a real NASA photograph behind `SpaceX has owned xAI since February 2026`. It shows a Falcon 9 launch of 6 March 2020. The date in the card belongs to the purchase, not the photo. `visuals/sources.yaml` says the picture is "Labelled on screen as a Falcon 9 in 2020", but no such label is in the scene. Better: add the year to the credit, or correct that note.

4. Safe-but-noted. po5, 1029.4 s, `More large buyers: safer` and `Links past copper's reach: less safe`. Both are our judgement and neither the card nor the source line says so (the "how safe" card in po2 does). The voice does not mark it here either. Better: end the source line with `our reading`.

5. Safe-but-noted. po6, 1055.5 s, `Credo's next results: no date yet`. True as of 30 December 2026 and dated on the card (c238; events list read 30 and 31 December). Re-check on upload day, with Marvell's "January to March 2027".

6. Cosmetic. c6d, 890.5 s, `The financial year ended then`. It follows `Deal closed: 28 May 2026`, but the year ended on 2 May 2026 (c44). The voice says "that same month". Better: `The financial year ended that month`.

7. Cosmetic. c3f, 476.3 s: the source line says "our sum", and no sum of ours is shown there (the row is c107, the 41% drop). po3, 1000.1 s, is the same (row c46, a comparison that is not on screen).

8. Cosmetic. c1u, 288.6 s: the source line under `No figure found` and `No words from Musk found` names one call (1 June 2026). That call holds "fully deployed" without a figure (c09); it cannot show that nothing exists. The wording "found" keeps the cards honest.

9. Cosmetic. h00, 3.3 s: `Credo sells cables that link servers` rests on Credo's website (c60, c62), and the source line names only the 10-Q.

Findings: 9
REAL: 0

## Items

| Item | Mark |
|---|---|
| Customer shares: A 51%, D 12%, E 12% (quarter to 31 Oct 2026); 52% (quarter to 28 Jan 2023); 63% (year to May 2025) | SOURCED in the saved tables |
| Sales, profit and loss, years to April 2022 to May 2026, and the quarters | SOURCED; periods labelled by the right end month |
| Six quarters of one buyer: 78, 43, 159, 148, 134, 275 | Our sums, right; the letters B, C and A match by their shares across filings |
| Rise of $272M = +233 - 48 + 87; 85% | Our sums, right, marked |
| 41% drop, 6.9 times, a fifth, 97%, 23 feet, under six weeks, about six years | Our sums, right |
| Customer A is xAI | Marked as our reading: h01 (card and source line), c4f; elsewhere the chart says only Customer A |
| xAI as one of those with links over 7 metres; Customer D as the 63% buyer | Marked as our reading and our matching (c1n, c4k) |
| 18 to 6 racks; 3 to 7 metres; 99.9% uptime; 20 to 30% lost | SOURCED, told as Brennan's account |
| 16 quote cards and 10 document lines | SOURCED word for word; right speaker, date and event |
| Broadcom and Hock Tan, 4 March 2026; rivals list | SOURCED |
| Marvell: 12 metres with an optional feature, samples only, January to March 2027 | SOURCED in Marvell's own release |
| DustPhotonics $1.3bn, closed 28 May 2026; Mesh Optical $249M in SpaceX shares, 6 July 2026; xAI owned since 2 February 2026 | SOURCED in the buyer's own filing |
| Light $600M+, over 10 times; cables 50-60%, year to May 2027 | SOURCED, his forecasts (finding 1) |
| Cancelling orders; no long-term commitments | SOURCED; "generally" and "in some cases" are kept |
| "Never in history" | On screen as Brennan's claim |
| Two founders, job dates, pay award | SOURCED in the proxy statement |

Chart periods: quarters stand beside quarters and years beside years, except c2j, where the label says "3 months" and the heading "A year then, 3 months now".

Checked against the saved source excerpts; nothing was re-checked on the live web. Every ledger quote was found in its saved file.

**Earlier findings, read only after my own list.** All six REAL findings of round 10 are fixed: c4l headline without quotation marks; po3 `In some cases: can cancel`; the source lines of c5a, c5i, c2j and c1s; c1j `No problem at 2,000 nodes, a big one at 20,000`; c2b `Two of the founders`; po1 `One engineer praised it in public`. The three in the unstamped notes are fixed too: c6h names the year to May 2027; c2d `Not thinking of the whole product`; c3c `Not Credo's performance, Credo said`.

## Tool runs

- contract_check: 0 FAIL, 62 WARN. The secondary-source warnings are call and conference transcripts, which the film says it read. CLAIM-WORDS: c2b stands under "Two of the founders"; c3c prints "certain Credo products"; c6c prints "some parts". COUNTERPARTY: the 13 exceptions are closed deals or not deals. QUOTE-GROUND on c136 is the middle of a range, and is not on screen.
- fact_diff: 0 gone, 1 new ("AI" in the hook's last sentence), intended.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE empty.
- facts_check: PASS, the SEC pull was not edited.

Handoff
Done: full fact review of the script and all 91 scenes against the ledger and saved sources.
Result: Facts: PASS; 0 REAL, 5 safe-but-noted, 4 cosmetic.
Next: showrunner saves this review; findings 1 to 3 are worth taking only if those scenes are opened again.
Watch: re-check finding 5 on upload day.
Not done: no live web re-check; no stills or film seen.
Suggestion: have card_sources.py fail when a source line says "our sum" and no figure from an own row is shown on that scene, and warn when a real photo's promised label in sources.yaml is not in the scene.

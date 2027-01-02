Script sha: c8aafff98fad
Claims sha: 309f5b7415ab
Revision: 40253809
Claims blob: 599e7a990106d516a7a57bf7d45362139c2b53d5
Spoken sha: ba3d22e42b68
Screen sha: 2ca3f9e918cb
Scope: full

# Fact review, draft 15, round 10: the script and every word on screen

Fact integrity: FAIL

Facts: Fix first. The spoken script is clean. All six REAL findings are screen words or source lines; none needs a new voice line or a changed figure.

## Findings

1. **REAL. c4l, 684.7-698.2 s, headline `"Nothing new"`.** It stands in quotation marks, but Brennan's words are "this is not something that's new" (c123, call of 1 Dec 2026), and the card below prints them. A quoted phrase must be his exact words (N5). Fix: drop the quotation marks: `Swings are not new`.

2. **REAL. po3, about 1014.6 s, card `Can cancel` over "on relatively short notice to us and without penalty".** The annual report begins that sentence "In some cases, our customers may cancel" (c168); the sentence before it says cancelling is normally "upon specified notice and subject to negotiated limitations". The screen drops the limit, so read alone it says any customer can cancel free (N19). Fix: `In some cases: can cancel`.

3. **REAL. Source lines that name documents holding nothing shown on that screen (PILOT_LESSONS 105).** They come from wrong or surplus `rows` on one picture. The right document is also named each time.
   - c5a, 724.7 s (the cable's reach): `Credo release, 25 Feb 2026` is TensorWave and `Credo prospectus, 27 Jan 2022` is the Amazon warrant. The picture "Seven or six: the next speed" carries c149 and c151; it should carry c241.
   - c5i, 825.1 s (Brennan's rule): `Credo call, 1 Sep 2026` holds only the $600M light forecast (c140). The rule and the claim are from Barclays, 9 Dec 2026. Use c120.
   - c2j, 389.8 s: `Credo Form 10-K, 15 Jun 2026` comes from c44, the year to May 2026, which is not on screen. The ring is c98 over c37. Use c223.
   - c1s, 274.4 s (99.9% uptime): `Barclays conference transcript, 10 Dec 2025` comes from c13 (18 racks to 6) and predates the figure. Only Goldman Sachs, 10 Sep 2026, holds it. Remove c13.

4. **REAL. c1j, about 185.2 s, card `Small problem, ten times the size`.** Manley said "What wasn't a problem with 2,000 nodes, when you go to 20,000, suddenly becomes a really big problem" (c72). He spoke of no problem, not a small one, and the ten times is the system, not the problem. Without the voice the card says something else. Fix: `No problem at 2,000, a big one at 20,000`.

5. **REAL. c2b, 321.7 s, card `The founders` over a list of two, Lam and Cheng.** Credo's prospectus names four founders: Brennan, Cheng, Lam and Runsheng He (c260). The voice is careful ("both helped found"); the card presents two as the full list. Fix: `Two of the founders`.

6. **REAL. po1, about 982.6 s, card `One engineer praised it; xAI hasn't`.** A flat negative. The voice says only that xAI has not told the story "anywhere we could find", and Brennan reports xAI's people giving him the 99.9% (c20). The next card ("no telling found") is right; this one is not (N7). Fix: `One engineer praised it in public`.

7. Safe-but-noted. c5h, 821.5 s, `His pay` / `Brennan's pay rides on: Credo's sales`. The voice says "Part of his pay"; the proxy ties the FY27 share award to these goals (c156). Better: `Part of his pay`.

8. Safe-but-noted. pr5, 80.3 s: Credo's line is cut just before "up to 7 meters" (c62). Better to let the quote run on.

9. Safe-but-noted. c5g, 800.8 s: the 12 metres needs Marvell's optional feature (c127). Only the voice says so; the headline does keep "Up to".

10. Cosmetic. c3i, 524.7 s: `Net loss: $28.4M` does not say which of the two years it belongs to (April 2024, c249).

11. Cosmetic. c4b, 542.0 s: headline `Seven times in two years`; the voice says "nearly seven" and the card 6.9 (c215).

12. Cosmetic. c5a, 734.9 s: the 7 and 5 metre bars carry no date (September 2025), while the next card is dated December 2026.

13. Safe-but-noted. po6 and the script: "no date as of 30 December 2026" for Credo's next results goes stale. Re-check on upload day.

Findings: 13
REAL: 6

## Items

All 91 scenes and the spoken script were read against the ledger and the saved source excerpts.

| Item | Mark |
|---|---|
| Customer shares: A 51%, D 12%, E 12%; the 52% and 63% customers | SOURCED |
| All sales, loss and profit figures, 2022 to 2026 | SOURCED |
| Our sums: $275M, six quarters, +$272M = +233 - 48 + 87, 85%, 41%, 6.9 times, a fifth, 97% | SOURCED, worked out again, right |
| DustPhotonics $1.3bn; Mesh Optical $249M in SpaceX shares; xAI owned since February 2026 | SOURCED in the buyer's own filing |
| Customer A is xAI; xAI had links over 7 metres; Customer D is the 63% buyer | Marked as our reading or matching (h01, c4f, c1n, c4k); never given as Credo's words |
| 18 to 6 racks, 3 to 7 metres, 99.9% uptime | SOURCED, told as Brennan's account |
| Quotes of Brennan, Merzouk, Manley and the filings | SOURCED word for word, right speaker and date, except findings 1 and 2 |
| Barclays 2024, 2025, 2026; Goldman Sachs 2025, 2026 | Right event for each fact, except the surplus names in finding 3 |
| Hock Tan, 4 March 2026; Marvell, 8 December 2026 | SOURCED |
| Light $600M+, over 10 times; cables 50-60% | SOURCED, shown as his forecasts |
| Cancelling orders; "xAI hasn't" | Spoken SOURCED; screen OVERCLAIM (findings 2, 6) |

Charts: bar values, signs, periods and ring shares match their rows. Quarters are compared with quarters except in c2j, where "a year then, 3 months now" says so. No ledger row looked doubtful, so none was re-checked on the live web; the check was against the saved excerpts.

## Tool runs

- contract_check: 0 FAIL, 62 WARN. The secondary-source warnings are transcripts, which the film says it reads. I read its CLAIM-WORDS list: c2b became finding 5; the c3c and c6c lines are fine, because the card keeps "certain Credo products" and "some parts". Its COUNTERPARTY exceptions are closed deals or not deals.
- fact_diff: 0 gone, 1 new (the word "AI" in the hook's last sentence), intended.
- ai_tells: KNOWN-WRONG empty, SAME FACT TWICE empty.
- facts_check: PASS, the SEC pull was not edited.

Handoff
Done: full fact review of the script and all 91 scenes.
Result: Facts: Fix first; 6 REAL, all screen words or source lines.
Next: fix findings 1 to 6 in the scene parts and rejoin; correct the `rows` before the source lines; then a changed-lines fact review.
Watch: keep finding 7's "Part of" if c5h is opened.
Not done: no live web re-check; no stills or film seen.
Suggestion: have card_sources.py warn when a picture's `rows` share no figure or key word with that picture's own screen text; it would have caught all four wrong source lines in finding 3.

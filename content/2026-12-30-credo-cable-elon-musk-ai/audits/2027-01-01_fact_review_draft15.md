Script sha: c8aafff98fad
Claims sha: 369c825ee570
Revision: 02ffe483
Claims blob: f5ec9473f13e47f70db843a052bd6bb1726bd29b
Spoken sha: ba3d22e42b68
Screen sha: 26c34746f45d
Scope: full

Fact integrity: PASS

No spoken sentence is UNSOURCED or an OVERCLAIM. The one new sentence brings no fact of its own, and the film delivers what it promises.

## Findings

1. **Safe-but-noted (the new sentence).** Hook: "By the end, you'll know both, and what could send AI builders back to light." "Both" means why Musk's company swapped and how safe Credo is. The film's answers are softer than "know": the Payoff gives the first as "By Brennan's account" and says xAI itself hasn't told that story, and the second is "our reading". Both limits are said aloud, so this is not an overclaim. A tighter promise: "By the end, you'll have Brennan's answer to the first and ours to the second, and you'll know what could send AI builders back to light." The last part is delivered in chapters 5 and 6 (longer links, shorter copper at the next speed).
2. **Safe-but-noted (screen, before the render).** The new sentence has no scene. Scene h03 in `SCENES.yaml` ends at "how safe is Credo?" and its list shows two questions, while the picture note asks for a third, "WHAT COULD BRING LIGHT BACK?". No card is wrong today; one is missing.
3. **Safe-but-noted.** The hook says the swap as plain fact ("why did Musk's company swap..."). It rests on Brennan's transcripts (c06), with an engineer "assisting xAI" praising the cables in Credo's release. Chapter 1 and the Payoff both say whose account it is.
4. **Safe-but-noted.** Most of Brennan's remarks come from third-party transcripts that nobody has heard against a recording. They are worded as reported speech, and the Close tells the viewer so.
5. **Safe-but-noted.** "Then that buyer pulled back" joins the 52% customer of the quarter to January 2023 with the unnamed "largest customer" of the 14 February 2023 filing. No filing says they are the same, though nothing else fits: Customer A was 52% of that quarter's sales.
6. **Safe-but-noted (THIN).** "SpaceX's filing doesn't say that Mesh will replace a single cable" is an absence, and c131 saves only an excerpt. I searched the full 10-Q kept with the SpaceX film (`content/2026-12-17-spacex-filings-story/research/sources/spacex-2026-10-22-10q-q3.txt`): the word copper does not appear in it, nor does Credo, and its Mesh passages mention no replacement. The sentence is right; name that file in c131.
7. **Cosmetic.** Opening label "More than all year-earlier sales" can be heard as a whole year. The bars beside it say Aug-Oct 2025, which is right. Clearer: "More than all sales, same months of 2025".
8. **Safe-but-noted.** Re-check on upload day: Marvell's general sale (expected January to March 2027), and Credo's next results, which had no date as of 30 December 2026. "The latest quarter" goes stale when they come out.

Findings: 8
REAL: 0

## Items

The quote of every non-own row named in the script (149 rows) was found in its saved source; none missing. I read the saved excerpts behind the spoken lines and compared the spoken sentences with them.

| Item | Mark |
|---|---|
| Hook: about $275 million (51% of $540.2 million), about half; no name in the filing | SOURCED; sum redone |
| "We think it's xAI" | Called ours; rests on the 50% remark, xAI named as the surge, Customer A 51%, next two 12% each |
| 2023: $54.3 million to $32.1 million, down 41%; weaker economy also named | SOURCED |
| Spring 2024, "very frustrated", 18 racks to 6, 3 metres to 7, flaps, no spare link | SOURCED, as Brennan's account |
| "about 20 to 30% of their productivity", "fighting link flaps constantly", "They were using all optics previously" | SOURCED, word for word |
| Manley of Oracle: 2,000 against 20,000, buckets, "They're full of optics" | SOURCED |
| 400G cables to 7 metres in 2018; 800G family, 10 October 2024; twice the speed | SOURCED |
| 99.9 percent uptime | SOURCED, as passed on by Brennan |
| Merzouk's quote, and his tie to xAI | SOURCED, in its own sentence |
| Founders, Marvell dates, Brennan's 11 years, December 2013, listing in January 2022 | SOURCED |
| $200 million expected, $184 million reached; "generative AI"; "multiple customers" | SOURCED, in context |
| $193 million to $1.3 billion, 6.9 times; loss to profit; over 90% of growth from cables | SOURCED; sum redone |
| Rise of $272 million: +233, -48, +87; 85% | SOURCED; sums redone |
| Six quarters ($78, 43, 159, 148, 134, 275 million); "smallest of the six", "nearly halved", "doubled" | SOURCED; redone from the filings' shares; matching called ours |
| 63% customer, year to May 2025 | SOURCED; matching named on screen |
| Reach at the next speed: five metres (September 2025), seven or six (December 2026) | SOURCED |
| Broadcom "fine with optical" when scaling out; the voice says linking racks | SOURCED; the same answer sets it against links inside a rack |
| Marvell: 12 and 9 metres with an optional feature, samples only | SOURCED |
| "Never in history, he claimed" | SOURCED, as his claim |
| DustPhotonics $1.3 billion, 28 May 2026, about 97% of a year's sales | SOURCED; sum redone |
| Mesh Optical $249 million in shares, 6 July 2026; "less than six weeks" (39 days) | SOURCED |
| Light sales over $600 million against $436.8 million | SOURCED, as his forecast |
| Top ten about 90%; no long-term commitments; cancelling "in some cases" | SOURCED; scope words kept |

Deals: the deal rows name the other party's filing, read 30 Dec 2026, or say why there is none. I opened only the saved copies.

## Tool runs

- **ai_tells:** KNOWN-WRONG empty; SAME FACT TWICE empty.
- **fact_diff:** 0 gone, 1 new ("AI", in the new sentence). No figure, date or quote changed.
- **contract_script:** 0 FAIL, 61 WARN, mostly secondary sources (finding 4). LEDGER-CHANGED passes. The COUNTERPARTY exceptions are finished deals or not deals.
- **facts_check:** PASS, 75 rows.

Handoff note:
1. Done: full fact review of draft 15. Facts: PASS.
2. Checks: see Tool runs.
3. Open doubts: none on the spoken facts.
4. Next stage: art-director adds a scene for the new hook sentence.
5. Definition of done met: yes.
6. Suggestion: see the last line.

Suggestion: have contract_check list every spoken sentence that no scene in SCENES.yaml covers, for the paragraphs that already have scenes; it would have caught finding 2.

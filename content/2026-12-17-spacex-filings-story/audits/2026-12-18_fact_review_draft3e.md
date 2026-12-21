Script sha: edbf5fb02b20
Claims sha: c18f97d18d6b
Revision: 556fedf
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: 9a1b118c44a8
Screen sha: 4ab36934f413
Scope: full

# Fact review: 2026-12-17-spacex-filings-story, draft 3e, round 3 (fact-checker, fresh context, 18 Dec 2026)

I read from the frozen copy (/tmp/review/..._fact_3e). The script and claims shas match the stamp. I read the lesson card first (i001, i006, i075: N19 and N20).

What I checked:
- All 105 claims quotes, against their saved files in research/sources/, with my own normalised search: 0 missing.
- The passage behind every spoken line, re-read in the saved source.
- Every `own` sum, worked out again by hand.
- The three edits since 3d, read against draft 3d (a diff shows only those three lines and the Changes log moved).

Fact integrity: FAIL

## Findings

1. **REAL (N19 on screen; an OVERCLAIM that the script itself contradicts).** Line 76 card: "LOCK-UP: LAST RELEASE UNDER IT 8 DEC 2026". The 424B4 schedule ("Shares Eligible for Future Sale") makes 8 Dec 2026 the last release of the **180-day** lock-up only ("representing the remaining shares subject to the 180-day lock-up period"). An **extended** lock-up keeps releasing shares after that date: on the Q4 2026 results, 18 Mar 2027, the Q1 2027 results, 17 May 2027, 12 Jun 2027 (all of Musk's shares, up to 6.4 billion) and the Q2 2027 results. The c42 fact says "180-day" too. With that word gone, the card tells the viewer the lock-up is over, and line 82 then says Musk's shares leave the lock-up on 12 June 2027. Rewrite the card as "180-DAY LOCK-UP: LAST RELEASE 8 DEC 2026; MUSK'S SHARES LOCKED TO 12 JUN 2027, SHARE COUNTS 'UP TO'", or drop the lock-up from this scene. It is not spoken here.
2. Cosmetic: line 37 card, "LARGEST CONSTELLATION OF ITS KIND IN LOW ORBIT (SPACEX'S WORDS)". This is a paraphrase labelled as their words. The 424B4 says "the largest LEO constellation in existence". Tag it "(SPACEX'S CLAIM)" or use their words. Carried over from round 2, not fixed.
3. Cosmetic (N19): line 68 card, "1.7 GW OF COMPUTING". It drops "nameplate", which the voice keeps (c94). Use "1.7 GW NAMEPLATE COMPUTE". Carried over.
4. Cosmetic (N6): several Sources "said" lines no longer match the spoken text. The figures are unaffected. Carried over:
   - ch. 3: "it spent it spent".
   - ch. 4: "It named AI computing first ... gave no amount".
   - ch. 5: "Running the business made a small profit".
   - ch. 6: "its sales almost doubled", "In the same three months ... it made", "the plan reaches all the way to orbit".
   - Payoff: "The first is SpaceX's next quarterly results ...".
   - Close: "97 of 131 rows" (the ledger now has 105 of 134 primary).
5. Safe-but-noted: line 80, "Since June 2026, the new money has come from the shareholders ... along with the buyers of its bonds ... it is the share sale's cash that is being spent." This holds to 30 Sep 2026. On 1 Dec 2026, though, SpaceX signed a master lease: an Apollo-managed lessor will buy up to about $51.3bn of GPU pods for SpaceX to lease (8-K, 4 Dec 2026; c50). That shows only on the line-68 card. In a December video that answers "who pays", either say it or scope the line "to September 2026".
6. Safe-but-noted: line 17 Sources. "NASA's first award came in August 2006, c09" says more than c09, which says only "the first funded Space Act Agreements of the COTS competition". The spoken order is still sound: NASA SP-2014-617 says Musk founded SpaceX in 2002 "using ... capital from a previous venture, PayPal". The REGDEX notice of 19 Aug 2002 is the earliest in the saved EDGAR list. "Share sale" for a paper REGDEX is a little narrower than the filing shows (round 2, finding 9).
7. Safe-but-noted: the narration says "Starlink" for the Connectivity segment throughout (lines 13, 39-43, 50, 56-58, 71). The 424B4 defines that segment as "Starlink and associated offerings" and says it is "primarily driven by Starlink". The usage is fair; it is noted for the scope rule.
8. Safe-but-noted: line 6, "the 14.6 billion it took in from customers" is revenue, not cash received. Line 55 card, "BRIDGE LOAN ($20B)", is the facility size. The 10-Q says it "was repaid in full in June 2026 using proceeds from the SpaceX Notes" but gives no drawn amount on that line.
9. Safe-but-noted: line 66, "Starship made its first orbital flight" is the company's own record ("our first orbital Starship flight"; the Q3 release lists it among the quarter's highlights) and is not attributed. The next sentence is attributed ("According to SpaceX"). It would be safer as "its first orbital flight, by SpaceX's account".
10. Safe-but-noted: line 81, "it has not yet announced their date". No saved filing (8-Ks to 7 Dec 2026, the Q3 release) gives a Q4 results date. Re-check before upload.

Findings: 10

## Items

| Line | Item | Mark |
|---|---|---|
| 6 | $19.6bn capex vs $14.6bn revenue, Q3 2026 | SOURCED (c71, c51); finding 8 |
| 7, 18 | Mar 2006, ~30 s, Pacific atoll, fuel leak; Falcon 1 first rocket | SOURCED (c03; NASA SP "its first launch vehicle, the Falcon 1") |
| 12-13 | three businesses; 12% / 36% / 52% (one in eight, a third, half) | SOURCED, recomputed (c52-c54, c64, c65) |
| 16-17 | 14 Mar 2002, Musk founder; first Reg D notice Aug 2002 | SOURCED (c01, c129); finding 6 |
| 19-22 | 18 Aug 2006, $278m, milestones, +$118m = $396m, $454m / 53%, Silicon Valley rounds, struggles, Shotwell paraphrase + quote (interview 15 Jan 2013) | SOURCED, quote word for word (c08-c11, c123-c127) |
| 23-25 | Mar 2007 ~300 km, roll; Aug 2008 collision; 28 Sep 2008 orbit; FAA "first ... privately developed and operated" | SOURCED (c04-c07) |
| 28-33 | 23 Dec 2008, $1.6bn, 12 flights; milestones through 2012; 4 Jun 2010; 25 May 2012; Dragon cargo first (attributed); crew 78 / 20; Dec 2015 landing, "success", quote; 2017 reuse; 34 reflights; 540 of ~650 | SOURCED (c12-c17, c19, c126, c128) |
| 36-43 | Starlink 2019 / 2020; largest constellation; 9,600 / 10.3m / 164; $3.9bn to $11.4bn, 2.9x; $0.47bn / $2.0bn / $4.4bn > $4.1bn; 170 missions, >80% mass; rockets slow, -$657m; $3.0bn Starship R&D; no paying mission before Q3 2026 | SOURCED (c18, c20, c21, c27-c30, c34, c68, c87); card finding 2 |
| 46-52 | prospectus Jun 2026; xAI 2 Feb 2026, owned X; common control recast; 34% a year, 1.8x; -$2.6bn; AI -$6.4bn > $4.4bn; $12.7bn of $20.7bn; $135; $75.0bn / $86.25bn / $85.7bn; 15 Jun; use-of-proceeds order | SOURCED, recomputed (c02, c24-c26, c31-c33, c35-c39, c44, c62, c112, c121) |
| 55 | $25bn bonds 26 Jun; bridge loan repaid in full; rest general purposes | SOURCED (c45, c63; 10-Q Note 9) |
| 56-61 | +161%, AI fastest; 5,211 - 1,211 - 3,295 = 705; 19,593 - 9,631 = 9,962; cash + securities -10,154; 84%; $2.18 / $0.29 / $0.91 | SOURCED, recomputed (c51, c54-c61, c66, c70-c77, c82) |
| 64-68 | 9M $13.7bn to $27.1bn; capex 3.47x; +2% / +57% / 4.8x; backlog $28.4bn to $63.0bn, 2.2x, 67%; $14.1bn (Q2 release); first orbital Starship / first paying mission, 26 V3; Starship V3 100 t (plan), 99% aim; Starbase 2029; 1.7 GW nameplate; $51.3bn lease, 8.28%; Terafab >$16.8bn (Texas); orbital-compute quote | SOURCED (c50, c83-c85, c87, c88, c90-c92, c94, c96, c98-c107, c115-c119); 3d card fix correct; findings 3, 9 |
| 71 | Starlink Q3 $2.4bn vs $1.2bn; AI first quarterly operating profit +$431m | SOURCED. N20 checked at every level: years 2023-2025 losses; Q1 2025 -936, Q2 -1,524, Q3 -1,722, Q4 (derived) -2,173; Q1 2026 -2,469, Q2 -1,257; 9M 2026 -3,295; Q3 2026 +431. The 3d card fix is correct and says the unit |
| 72-77 | Customer A 20.9% (2025 column, checked); Musk titles at the sale; 82.3%; key-person risk; launches 35 vs 44; ARPU $69 / $66 / $83; 13.6m; committee 20 Oct; 7 Dec quote, dissolved, stand-alone | SOURCED, quote word for word (c02, c23, c40, c41, c48, c49, c86, c97, c131) |
| 76 | card "LOCK-UP: LAST RELEASE UNDER IT 8 DEC 2026" | OVERCLAIM (finding 1) |
| 80-83 | payoff chain; H1 2027 spectrum; 12 Jun 2027 Musk lock-up; both quotes | SOURCED (c10, c39, c43, c95, c123, c129); finding 5 |

THIN: none. UNSOURCED: none. OVERCLAIM: one, on screen (finding 1).

Quotes: 6 of 6 match their rows and saved sources word for word, and each stands beside its own sentence (N17).

Draft 3e's three edits:
- "a different kind of success" now claims no "first" (N20 cleared).
- The Starship V3 card now names the rocket.
- The AI card now says "operating profit" with the figure.

## Tool runs

- **contract_check (script stage):** 0 FAIL, 9 WARN.
  - Every `own` row recomputes; 87 of 87 spoken numbers are in the ledger; 6 quotes match.
  - x01-x03 are secondary and unused. The script never says "largest IPO", the $102bn figure or the rival's claim.
  - The 12 amounts written in words are counts or turns of phrase.
  - NAMES is a voice-stage warning.
  - REVIEWED-VERSION is expected: this is the new review.
  - LEDGER-CHANGED: pass.
- **fact_diff (vs the 3d review's script):** 1 gone, 0 new. The gone "first" is the one from "a different kind of first" (line 32). The tool prints line 7 as its context, but line 7 is unchanged (my diff of 3d against 3e confirms). The Sources changes are only the new Changes-log lines. The two "said as" WARNs are old Changes-log entries. Cards left behind: none.
- **ai_tells:** the KNOWN-WRONG list is empty, and so are SAME FACT TWICE, month without a year and time running backwards. The one self-answered question (Payoff) is within the allowance.
- **facts_check:** "no saved pulls in research/data". This video has no data pulls. All 105 primary rows rest on saved copies in research/sources/, which I opened. Only x01-x03 cannot be checked again, and they are unused.
- Note: visuals/spec.py and hook_page.py are still the starter templates. The only on-screen text so far is in the script's brackets, which is what I checked.

1. **Done:** fact review of draft 3e, round 3. Verdict Facts: Fix first, 1 REAL (finding 1: line-76 lock-up card). Report: audits/2026-12-18_fact_review_draft3e.md.
2. **Checks run:** the four launcher outputs; my own quote search of all 105 quotes (0 missing); the own sums recomputed; N20 for AI's operating result at every published level; the Customer A column order; the lock-up schedule; the bridge loan's repayment.
3. **Open doubts:** finding 5 (the Apollo lease against the Payoff's "new money").
4. **For the next stage:** the scriptwriter makes a one-line card edit at line 76 (finding 1), ideally with cosmetic findings 2-4 too. Then a short confirmation fact round on the new sha.
5. **Definition of done met:** yes for the review; no for the draft.
6. **Suggestion:** see the last line.

Suggestion: contract_check should compare each card's words with its row's "fact" and flag a scope word the card drops ("180-day", "nameplate", "operating") the way it does for spoken text. All three on-screen findings across rounds 2-3 were a dropped scope word on a card.

Script sha: f5277baf9362
Claims sha: 86c246408bd4
Revision: 96d4119
Claims blob: 26cc16b146eac433d2d19f6a72f5b25e09ff5d20
Spoken sha: ffa225f5754f
Screen sha: 4ce3a5531568
Scope: full

# Fact review, draft 4, round 33 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/. script.md and claims.yaml are unchanged (the Script, Claims and Spoken shas match round 32, and LEDGER-CHANGED passes). Only the screens changed: 31 `sub=` source lines in visuals/panels.py and P38's `_p03_Q3` line in spec.py (audits/2026-12-20_art-director_card_sources.md). I checked every panel that spec.py draws and whose `sub`, `kick` or text names a document against the saved text in research/sources/, searching with whitespace collapsed so that words split across lines still matched. All 31 changed source lines now name documents that hold their figures. Each one that shows our own sum says "our arithmetic", "our sums" or "our reading". The one REAL finding is in two older "document page" panels, which highlight our words as if they were the document's.

## Findings

1. **REAL, words shown as a document's that the document does not contain (N5 / N17 class; carried, not caught in earlier rounds).** First, P30 sentence 1 ("Then, in June 2026, SpaceX published its prospectus, the document a company files before selling shares to the public."). Panel `prospectus` (panels.py 238-239, drawn at spec.py 208) is a `doc` page with the kick "SPACEX 424B4 PROSPECTUS, JUNE 2026". Its highlighted text is "The document a company files before selling shares to the public". That is our definition. The phrase is not in spacex-2026-06-12-424b4.txt, and the 424B4 never defines "prospectus". Second, P7 sentence 2: panel `sec` (panels.py 157-159, spec.py 93) is a `doc` page with the kick "SEC EDGAR, SPACEX FILING INDEX". It highlights two sentences, "SpaceX filed its first notice of a private share sale with the SEC in August 2002. A paper filing: no amount is shown online." The saved index (spacex-edgar-regd-filing-list.txt) is a table of rows. It holds the facts ("2002-08-19 | REGDEX | ... .paper"), but not those words. The panels' own rule (panels.py line 6, "a document page with its REAL words highlighted", and spec.py line 68, "no document page without its real words") is broken. A viewer who opens the 424B4 will not find the highlighted line. The other nine doc pages (`founded`, `incr`, `landing`, `constellation`, `recast`, `orbitq`, `dissq`, `shotwell`, `shotq`) match their saved files word for word.
   **Fix (screens only):** make `prospectus` a plain card, for example a `cols` panel titled WHAT A PROSPECTUS IS with sub "In plain words", or keep the `doc` kind with kick "IN PLAIN WORDS" and no 424B4 label. For `sec`, set kick "SEC EDGAR FILING INDEX: OUR SUMMARY", or show the index row itself as the highlighted text: "2002-08-19 | REGDEX | paper filing". Re-render both. No script or ledger change.
2. safe-but-noted (N19). `alone` (panels.py 379-380) says "ALONE COULD DECIDE ANY VOTE OF THE SHAREHOLDERS". The 424B4 says "able to control the outcome of matters requiring shareholder approval". The same document's Texas anti-takeover section (TBOC 21.606) requires two-thirds of the shares not owned by an affiliated shareholder for some business combinations with that shareholder. "ANY" is wider than the filing. The script's "enough to decide them on his own" is within it. Suggest "COULD DECIDE SHAREHOLDER VOTES ON HIS OWN".
3. safe-but-noted. `terafab` / `tx` (panels.py 364-365, 409-410) say "THE CHIP PLAN HAD BECOME A NAMED PROJECT", where the script says "had become real". The 424B4 already named Terafab, but it said specific projects were "not yet determined". The Texas release names "the Terafab project" and its first phase, so the card holds. It is not the script's wording.
4. safe-but-noted. `bondsheld` says "A MAIN SOURCE" for both cash and government securities. That wording is from the Q3 10-Q's liquidity paragraph, not from Note 7 or the release. The card names the Q3 10-Q, so the document named holds it.
5. safe-but-noted. `lease` says "AN APOLLO-MANAGED ENTITY", where the 8-K of 4 Dec says "an entity managed by an affiliate of Apollo Global Management". `appol`'s "APOLLO-LINKED" is the closer wording.
6. safe-but-noted (carried from rounds 31-32; unchanged). The 67% box runs ahead of the voice in P46. The hook_page.py comments give old seconds. c170 is THIN for "main sources of cash", and the THIN list stands. "Date not yet announced" needs a re-check on the upload day. Three MONTH WITHOUT A YEAR lines take their year from the sentence before. `pays4` now says "our arithmetic" (round 32 finding 4 is closed).
7. cosmetic. `p01_faa` (charts.py 341) writes "PRIVATELY DEVELOPED ... LIQUID-FUELLED", where the FAA writes "privately-developed ... liquid-fueled". There are no quotation marks, and the meaning is the same.

Findings: 7
REAL: 1

## Items

| Item (screen) | Mark |
|---|---|
| `bonds` 15 Jun close (15 Jun 8-K line 79), 11 days, $25B = 7.0+6.0+6.0+2.5+3.5 (26 Jun 8-K), "our arithmetic" | SOURCED |
| `bridge` $25B; $20,000M bridge loan, March 2026, repaid June (10-Q Q2 lines 783-795); 23 Jun 8-K "repay ... in full" | SOURCED |
| `buyers` $25B 26 Jun (8-K), "our arithmetic"; `cash_more` 85,675 (Q3 release cash flow); `times46` 85,675 / 18,674 = 4.6x | SOURCED |
| `pile` $100B (Q2 release, CFO); 93,522 and 6,487 (10-Q Q2 lines 175-176); `bothcash` "primary sources of liquidity" (10-Q Q2 line 1701) | SOURCED (c170 THIN, finding 6) |
| `cashin` 13,097 (Q3 10-Q) - 3,466 (Q2 10-Q) = 9.6; `ahead10` / `cantcover` / `gap10` 19,593 - 9,631 = 9.96 | SOURCED, our arithmetic |
| `shrink` 100,009 (10-Q Q2) to 89,855 (Q3 release 51,294 + 38,561) | SOURCED, our arithmetic |
| `bondsheld` 51,294 (release / 10-Q); 38,487 government securities (10-Q Note 7) | SOURCED (finding 4) |
| `sales3`, `tbl`, `twice`, `cents`, `balance`, `onlystar`, P38 line: 1,767 / 5,248 / 7,560 / 14,575; nine-month -1,211 / 5,211 / -3,295 / 705; capex 1,606 / 1,543 / 16,444 / 19,593 (release; Q3 segment revenue also in the 10-Q's Note 3) | SOURCED, own shares re-worked |
| `pulling`, `sales2` 13,714 to 27,083; 13,846 to 48,069 (Q3 10-Q) | SOURCED |
| `grew` 28,377 (424B4) to 62,959 (Q3 10-Q); `quarters` 62,959 / 14,575 = 4.3, 67% (10-Q) | SOURCED |
| `pays4` 2,367 / 1,190 (release); `aifirst` +431 for July to September 2026, the first positive SI result at every level shown (Q1-Q3 2026, Q3 2025, 2023-25, nine months) | SOURCED, N20 holds |
| `gw` 0.6 and 1.7 GW (release); `flight` (26 V3, first orbital, first revenue mission; V3 100 t in the 424B4); `louisiana` 2029; `v3` 60; `l35` 35 / 44 | SOURCED |
| `appol` / `lease` $51.3B, about five years, about 8.28%, 1 Dec signed, filed 4 Dec | SOURCED (finding 5) |
| `terafab` "with Tesla and Intel" (424B4); `tx` over $16.8B, 6 Aug 2026 (Texas Governor) | SOURCED (finding 3) |
| `growth` 3,869 / 11,387, 2.9x; `opdef` 4,423; `cagr` 10,387 / 18,674, 34%, 1.8x; `notsame` 2025 loss -2,589; `aisank` -6,355; `starship` 3,004; `launch_share` 170, over 80%; `sub_vs_launch` 10.3M, 31 Mar 2026 | SOURCED (424B4) |
| `customers` (United Airlines, Carnival, Maersk, T-Mobile), `lead3` (2019, 2020, three years), `reuse_how` (2017), `berth`, `use_of` order, `anthropic` / `yearly`, `alone` 82.3%, `lockup` 12 June 2027, `merge`, `starshield` | SOURCED (finding 2 on `alone`) |
| `nasa06` / `tl06` 18 Aug 2006, $278M; `cargo` $1.6B, 12 missions, 23 Dec 2008 (ch. 6); `payhow` / `carried` $396M, 18 milestones, $454M, 53%; Shotwell interview 15 Jan 2013 | SOURCED (SP-2014-617) |
| FAA: about 30 s and a fuel leak (2Q 2006); about 300 km and roll (2Q 2007); stage collision and "privately-developed" (2008 Year in Review) | SOURCED |
| `committee` 20 Oct 2026; `custb` / `onethird` 34.5%; `air2` first half of 2027 (release), 30 Nov 2027, $8.5B, $11.1B (10-Q); `dissq` / `dissolved` (8-K 7 Dec) | SOURCED |
| Doc-page quotes (`founded`, `incr`, `landing`, `constellation`, `recast`, `orbitq`, `dissq`, `shotq`, charts `doc` 0-5) | word for word |
| `prospectus`, `sec` doc pages | OVERCLAIM of attribution (finding 1) |
| Dates against fiscal year ends: calendar year; Q3 = July to September; nine months to 30 Sep | correct |

## Tool runs

- ai_tells (2026-12-20_ai_tells_fact_draft4_round33.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines as before (finding 6). The rest is style, unchanged.
- fact_diff (2026-12-20_fact_diff_fact_draft4_round33.txt): 0 gone, 2 new. The two new figures, 93.5bn and 6.5bn, are checked against the Q2 10-Q (93,522 and 6,487). The three Sources lines it lists (c156, c170) are the draft-4 changes already passed. On-screen text left behind: none. The tool cannot see a card's source line or a doc page's words (finding 1).
- contract_check (2026-12-20_contract_check_fact_draft4_round33.txt): 0 FAIL, 3 WARN. Every own sum is worked out again and passes. 98 of 98 spoken numbers are in the ledger, and the 3 quotations match. The amounts written in words are turns of phrase. NAMES is a voice item. SCREEN-CHANGED is the reason for this round. LEDGER-CHANGED passes.
- facts_check (2026-12-20_facts_check_fact_draft4_round33.txt): "no saved pulls". This video uses no data pulls. Every figure checked was found in research/sources/.
- My card asks me to run contract_check and facts.py myself. The brief says to read the launcher's outputs instead, so I followed the brief.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 33, screens (the spoken text is unchanged). Verdict: Fact integrity: FAIL.
2. All 31 changed card source lines, and P38, name documents whose saved text holds the figure; own sums are labelled.
3. REAL: 1. The `prospectus` and `sec` doc pages highlight our own words under a document's name (424B4; EDGAR index); neither file holds them.
4. Fix: relabel or re-kind those two panels (finding 1). Re-render. No script or ledger change.
5. Next: the art-director edits panels.py, then a short confirmation fact round. Optional: findings 2 ("ANY VOTE") and 5.
Suggestion: have contract_check (or research/tools/check_quotes.py) require every `doc`-kind panel's `quote` to appear word for word in a saved file in research/sources/ (the way the script's quotes are checked), and fail otherwise; this would have caught `prospectus` and `sec` in round 1.

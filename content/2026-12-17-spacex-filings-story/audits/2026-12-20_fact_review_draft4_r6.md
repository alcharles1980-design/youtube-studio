Script sha: f5277baf9362
Claims sha: 62edc7588a0f
Revision: 21f2e8f
Claims blob: e358b010e498bca1c4064a517f31d28a7b082723
Spoken sha: ffa225f5754f
Screen sha: 4e45136cc953
Scope: full

# Fact review, draft 4, round 35 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). script.md is unchanged since round 34 (same Script and Spoken stamps). This round covers the v3 screens: commits 4da9395 and ccff855, between ef87b06 and 21f2e8f. They brought new scenes (scenes.py, with alternate scenes for the pace swaps), resized cards, rows c177-c182, renamed ids, the NASA page split out (doc_nasa), "EVERY DOLLAR OF SALES", an "OTHER" label on the gap chart, and edited source lines. I checked every changed word, figure and source line against the saved sources. I also matched each figure on screen to the claims rows it was matched to (card_sources.rows_for) and looked at the rendered cover images.

## Findings

1. **REAL (OVERCLAIM, in a picture).** The new alternate-scene pool (scenes.py `scene_for`) puts `sea_debris_dark_v2` behind success statements. That scene is the Falcon 1 wreck: a broken stage sinking off a smoking atoll. It now sits behind:
   - two_veh stage 1, and its swapped-in variant two_veh_8, "RESULT: BOTH CAME GOOD / THE MONEY BUILT TWO WORKING VEHICLES" (P19, "within a few years both were flying");
   - the new `CV('attempts', 0, 0.4)` in P19 step 0. It shows three crossed-out failures over the same wreck, during the same sentence;
   - the swapped-in starship_4, "NAME: STARSHIP, SPACEX'S NEXT-GENERATION ROCKET" (P28). This reads as a Starship crash, and no Sources line says one;
   - nine_1 (P45, twice) and backlog_2 (P46).
   
   The pictures say failure where the words say success. No source links the two (N13). Fix: take `sea_debris_dark_v2` out of the pool. The other event scenes (atoll_rocket_dusk_v4, stages_separate_v2, booster_landing) should be map-only too. Then drop `CV('attempts', 0, 0.4)` from P19.
2. **REAL (source line written to pass a check).** spec.py P25 (Starlink sales, script line 39) now reads "Source: SpaceX 424B4 (11 Jun 2026); **8-K, Q3 2026 release**; our sum". The script note's Source is "SpaceX 424B4 (11 Jun 2026); our sum". None of $3.9B, $7.6B, $11.4B or 2.9x is in the Q3 2026 release: 7,599, 3,869 and 11,387 are not in spacex-2026-10-20-ex99-1-q3-release.txt. Here is the cause. Starlink's 2024 sales, $7.6B (424B4 l.6151: 7,599), has no row with that value. card_sources.py matched "$7.6B" by value to c54 (AI's Q3 2026 sales, 7,560, Q3 release), so it asked for "Q3 2026 release". A viewer who opens that release will not find the figure. Fix: add a row for Starlink 2024 revenue, 7,599m (424B4, Connectivity 2024 vs 2023 table, saved l.6151), used_in chart starlink_sales. Then restore the source line to the script's note.
3. **safe-but-noted.** P18 gains `CV('attempts', 0, 0.4)`: three failures, with the fourth try not drawn. This is during "this new money was for deliveries", which comes after the narration has said Falcon 1 reached orbit. The card is labelled FALCON 1 and is true. But it steps back in time, and the stage 0 card leaves out the success.
4. **safe-but-noted (pictures).** Several alternate or mapped scenes suggest things the script does not say:
   - car_factory sits behind perdollar, cents and salestwo. Cars point to Tesla two chapters early.
   - padlocked_certificates (the lock-up image) sits behind the 2006 NASA panels (nasasix, payhow, cv_doc_2).
   - louisiana_coast draws a finished tower with a rocket on it, for a plan with "first launch targeted 2029". The cards do say PLAN.
   - atoll_rocket_dusk_v4 (2006 Falcon 1) sits behind launch_share 2025.
5. **cosmetic.** bell_podium (the vote_pie map scene and the P52 background) carries garbled lettering ("EM.BUE") on the drawn board.
6. **cosmetic.** The P26 tag "SALES GREW 2.9x, OUR ARITHMETIC" does not name Starlink or the years. The card's title carries them. "PROFIT GREW FASTER THAN SALES" is true: 469m to 4,423m (c178, c29) against 3,869m to 11,387m.
7. **safe-but-noted (tool).** card_sources.py passes a figure when any row matches it by value or digits. On screen today, $10B matches c21/c24/c25/c40, $25B matches c03/c13, $1.6B (tbl) matches c13 (NASA), and 12% matches c13/c32. Only finding 2 changed a source line because of this. The rest pass on true rows as well.
8. **safe-but-noted (carried from round 34, finding 1 and finding 5; unchanged).** The rockets' "one in eight" has no calc row (1,767 / 14,575 = 0.121, my sum). docpage_quotes pools all sources. The wordings ANY VOTE, APOLLO-MANAGED and A MAIN SOURCE are carried. c170 is THIN. "Date not yet announced" needs a re-check on the upload day. Three lines give a month without a year.
9. **cosmetic (carried).** pfaa spells "LIQUID-FUELLED". It is not in quotation marks.

Findings: 9
REAL: 2

## Items

| Item (new or changed) | Source checked | Mark |
|---|---|---|
| c177 rocket_sales $3.8B (2024) | 424B4 l.6055-6059 "$4,086 / $3,796 / $290 / 7.6%"; l.6499 | SOURCED |
| c178 starlink_profit $0.47B (2023) | 424B4 l.4863-4865 "$2,006 million compared to $469 million" | SOURCED |
| c179 starlink_profit $2.0B (2024) | 424B4 l.4861 | SOURCED |
| c180 cash $89.9B | Q3 10-Q l.175-176: 51,294 + 38,561 = 89,855, re-worked | SOURCED (own) |
| c181 cash $100.0B | Q2 10-Q l.175-176: 93,522 + 6,487 = 100,009, re-worked; Q2 release "$100 billion" | SOURCED (own) |
| c182 vote_pie 17.7% | 424B4 l.24, "approximately 82.3%"; 100 - 82.3, re-worked; source line now says "our arithmetic" | SOURCED (own) |
| cash $10.15B | c82, re-worked: 89,855 - 100,009 = -10,154 | SOURCED |
| starlink_sales $7.6B (2024) | 424B4 l.6151, 7,599; no row; source line names the wrong document | OVERCLAIM of attribution (finding 2) |
| perdollar "EVERY DOLLAR OF SALES" | dashed line at 1.0 | correct |
| gap "OTHER" (16% of $19.6B) | c72: 16,4xx / 19,593 = 84% | correct |
| doc_nasa, NASA page | SP-2014-617 ch.5, word for word; docpage_quotes PASS (16 of 16) | SOURCED |
| P26 tag "PROFIT GREW FASTER THAN SALES / SALES GREW 2.9x" | c29, c30, c68, c178 | SOURCED |
| reading, new MEANS line "THE ROCKETS WERE THE PART LOSING MONEY" | script line 43, word for word | SOURCED |
| Source lines: opdef (+our arithmetic), bonds (+our arithmetic), cash (+Q2 release), vote_pie (+our arithmetic) | each names a document that holds its figure | SOURCED |
| Kind changes (rows/tiles/banner) for 40+ panels | text unchanged; no MEANS line or gloss is cut off (wrap check: none over 2 lines) | unchanged |
| Scenes behind cards | rendered covers viewed (two_veh_1/8, starship_4, nine_1, backlog_2, vote_pie_0, gap_1, cash_1, doc_2, starlink_sales_2) | finding 1 OVERCLAIM; findings 4-5 |
| Hook | backgrounds only (cash_stacks, boardroom_empty, milestone_path, datacentre_dusk) | unchanged text |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July-September; nine months to 30 Sep | correct |
| N19 / N17 / N20 on screen | no paraphrase newly drops a scope word; quotes unchanged; "first" claims (aifirst, berth) unchanged | pass |

## Tool runs

- ai_tells (..._ai_tells_fact_draft4_round35.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines as before (finding 8). The rest is style.
- fact_diff (..._fact_diff_fact_draft4_round35.txt): it compares against the 19 Dec pictures review. It shows 93.5bn and 6.5bn, both passed in rounds 31-34 (Q2 10-Q l.175-176). On-screen text left behind: none.
- contract_check (..._contract_check_fact_draft4_round35.txt): 0 FAIL, 4 WARN. c180-c182 are re-worked and pass. 98 of 98 spoken numbers are in the ledger, and the 3 quotes match. LEDGER-CHANGED names c177-c182, which I re-opened (Items). REVIEWED-VERSION points to round 34's ledger.
- facts_check (..._facts_check_fact_draft4_round35.txt): "no saved pulls". This video uses research/sources/ only, and every figure above was found there.
- I ran read-only, with bytecode off, as the caller asked: card_sources.py on the frozen copy (PASS, 76 cards) and docpage_quotes.py (PASS, 16 of 16). I also ran a row-match listing and contact sheets in /tmp/sx_fc6. My card asks me to run contract_check and facts.py myself; the brief says to use the launcher's outputs, so I followed the brief. No repo file changed apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 35, v3 screens. Verdict: Fact integrity: FAIL (Fix first).
2. REAL 1: the Falcon 1 wreck scene (sea_debris_dark_v2) is in the alternate-scene pool. It sits behind "BOTH CAME GOOD", "STARSHIP", sales and backlog, and P19 has an extra failure chart.
3. REAL 2: P25's source line names the Q3 2026 release for Starlink's 2023-2025 sales. This came from card_sources matching $7.6B to AI's Q3 sales (c54). Add a 7,599m row and restore the line.
4. All of c177-c182, the NASA page split, "EVERY DOLLAR OF SALES", "OTHER" and the other edited source lines check out against the saved files.
5. Next: scriptwriter / art-director fix findings 1-2, then a short confirmation fact round. The showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`.
Suggestion: have card_sources.py fail when a figure's only matching rows come from a different period or segment than the card's title (or list each match for a human), and have the alternate-scene pool use only scenes tagged "neutral", so an event scene (a crash, a landing) never lands behind an unrelated card.

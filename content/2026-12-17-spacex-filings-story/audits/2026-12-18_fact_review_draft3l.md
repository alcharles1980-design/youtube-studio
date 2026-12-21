Script sha: d8f5ce90cd25
Claims sha: 8f188545466d
Revision: 90dba0f
Claims blob: fa5d8cd452ab3974683adf3a05462297ee13b577
Spoken sha: dd1dd4bdffa0
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3l (round 11), 2026-12-17-spacex-filings-story

Reviewer: fresh fact-checker. I read the frozen copy (script sha d8f5ce90cd25 and claims sha 8f188545466d, both checked), the claims rows and the saved sources in `research/sources/`. I did not use the web or my memory. Lesson card `learning/agents/fact-checker.md` was read first.

Fact integrity: PASS

No item is UNSOURCED or an OVERCLAIM. The draft-3l additions (ch. 3 Starlink customers, ch. 5 revenue lines and the AI growth drivers, ch. 6 card panels, the Payoff EchoStar line) each match their rows, and I opened the source text for every row. The findings below are safe-but-noted or cosmetic. None is REAL.

**Anthropic line (the brief asked for this check; disclosure: this reviewer is also an Anthropic model).** Spoken (line 57): "SpaceX puts that mainly down to renting computing power to AI firms such as Anthropic, and to more use of Grok." The Q3 release (Ex. 99.1, line 657-658) gives "the activation of new cloud services agreements, the acquisition of Cursor, and increased Grok adoption". The Q3 documents name no cloud customer. The 424B4 (lines 1184-1190) names Anthropic as the example of its compute customers: "For example, in May 2026, we entered into Cloud Services Agreements with Anthropic". Anthropic is named once, as an example, with no adjective. The card puts the termination right beside the money ("EITHER SIDE MAY END THEM ON 90 DAYS' NOTICE AFTER THE FIRST THREE MONTHS"), as the 424B4 does. It never says Anthropic drove the growth. The 10-Q MD&A (line 1708) says the growth came from "offering cloud services to customers for the full period and signing additional contracts", and a contract signed in May 2026 sits inside that. The line is neutral and matches c140 and c141.

## Findings

1. Safe-but-noted (N19). Line 57: "SpaceX puts that mainly down to renting computing power to AI firms such as Anthropic, and to more use of Grok. It also points to Cursor". The release puts all three drivers under "primarily driven by". The script gives "mainly" to two of them and moves Cursor into an "also" sentence. Cursor's $608m is small against the $6.7bn rise, so the order is not wrong in fact, but it re-weights the company's own list. The card ("SPACEX'S OWN REASONS", three items) keeps them equal. A possible rewrite: "SpaceX puts that mainly down to three things: renting computing power to AI firms such as Anthropic, buying Cursor, a maker of AI coding software, with its own shares in August, and more use of Grok."
2. Safe-but-noted. Line 57, "AI firms" (plural). The filings say cloud services are sold to "customers" (10-Q line 535) and name only Anthropic. A second AI firm with a compute agreement is in the 424B4: Cursor, from 19 Apr 2026, line 8109, before SpaceX bought it. So the plural has support, but no filing calls the other cloud customers AI firms. This is acceptable as spoken. If it is ever challenged, say "renting computing power to other companies, such as the AI firm Anthropic".
3. Safe-but-noted. Line 66 card: STARSHIELD OVER $6B (c149) and the Q3 new orders (c150) sit on the backlog panel, beside $14.1B OF CLOUD CONTRACTS. Each figure matches its source (Q2 release; Q3 release line 359). No filing says how much of these is inside the $63bn backlog. A viewer could add them to it. When the panel is built, label them as separate contract news, or keep them apart from the backlog bars.
4. Safe-but-noted. Line 84 card and voice: "BY 30 NOV 2027" and "by the end of November that year". The 10-Q (line 1847) says "assuming an expected closing date of November 30, 2027", and the credit agreement runs "through at least November 30, 2027". The filing therefore points to that date and not earlier. "By the end of November" lands on the same day and passes, but "ON 30 NOV 2027 (SPACEX'S ASSUMPTION)" would match the card exactly. "Mostly in its own shares" is correct: $11.1bn of about $19.6bn (line 1846).
5. Cosmetic (N19, on screen). Line 69 card: "CHIP EQUIPMENT LEASE". The 8-K says "graphics processing unit pods and related equipment". On the same panel as Terafab, a chip plant, "chip equipment" can read as chip-making machinery. Suggest "AI CHIP (GPU) EQUIPMENT LEASE". The Apollo wording ("an entity managed by an affiliate of Apollo Global Management"), 1 Dec 2026, up to $51.3bn and about 8.28% all match the 8-K.
6. Cosmetic (N15, Sources note). The Sources note for ch. 5 says "a maker of AI coding software" is "not yet in a row: c47's note to be widened". c47's note now holds the 424B4 passage (lines 8110-8112, checked). The Sources line is stale, so update it.
7. Safe-but-noted (N10). ai_tells flags a month with no year twice: "bought in August" (line 57) and "by the end of November that year" (line 84). The context fixes both years: the chapter is Q3 2026, and the line before line 84 says 12 June 2027. They pass as written. Check them again if either line is moved.
8. Safe-but-noted. The cards for the draft-3l additions are not in `visuals/spec.py` yet (no match for Anthropic, Cursor, EchoStar, Starshield, T-Mobile, Apollo, Terafab or Maersk). I checked them from the script's bracket notes only. The fact check of the cards must be repeated once spec.py carries them.

Findings: 8

## Items

| Item (line) | Row(s) | Mark |
|---|---|---|
| Starlink sells to airlines, shipping firms, other businesses, governments (38) | c144, c145; 424B4 lines 7966, 7976 (United Airlines, Carnival, Maersk) | SOURCED |
| Ordinary phones through carriers such as T-Mobile (38) | c146; 424B4 line 515 "everyday smartphones", line 7988 | SOURCED |
| "Besides homes" (38) | c135 (consumer line also holds small-business plans; "other businesses" covers them) | SOURCED |
| Q3 lines: launches $1.13B, gov. programmes $0.64B, consumer $3.1B, business and gov. $2.1B, kits $0.77B, ads $0.54B, rest $7.0B (56 card) | c133-c139; 10-Q lines 564-580, 555 (sums 1,767 / 5,248 / 7,560 checked) | SOURCED |
| AI growth drivers: cloud, Cursor, Grok (57) | c140; release lines 657-658 | SOURCED (finding 1) |
| "such as Anthropic"; $1.25B a month to May 2029; 90 days' notice (57) | c141; 424B4 lines 1184-1190 | SOURCED, neutral |
| Cursor: AI coding software, August, own shares; $60B, $608M (57) | c47; 8-K 14 Aug line 51; release lines 673-681; 424B4 lines 8110-8112 | SOURCED |
| Starshield over $6B; Q3 orders 3 NASA crew, 18 NSSL (66 card) | c149, c150 | SOURCED (finding 3) |
| Apollo-managed lessor, 1 Dec 2026, $51.3B, 8.28% (69 card) | c50, c147; 8-K 4 Dec lines 50-51 | SOURCED (finding 5) |
| Terafab with Tesla (Mar 2026), Intel (Apr 2026), projects not determined (69 card) | c148; 424B4 lines 1028-1036 | SOURCED |
| "Four things come next" (82) | c51 note, c95, c43, c143 | SOURCED |
| EchoStar: by end Nov 2027, mostly shares; $19.6B, $11.1B, $8.5B; Sep 2025; FCC May 2026 (84) | c142, c143; 10-Q lines 672-673, 1846-1847 | SOURCED (finding 4) |
| 124 of 150 rows primary (Close note) | contract_check: 150 rows, 124 on primary sources | SOURCED |
| Six spoken quotes | c08, c16, c90, c49, c10, c39 | SOURCED, each found word for word in the saved source text (the Shotwell quote checked in full) |
| All other lines (unchanged since 3k) | c01-c132 as listed in Sources; c47 re-opened (LEDGER-CHANGED) | SOURCED; own sums spot-worked: 12.1%, 36.0%, 51.9%, 9.962bn, 2.175 |

N20 ("first / record"): no new "first" claim in the additions. "First notice of a private share sale ... August 2002" (line 17, unchanged): the EDGAR list's earliest Reg D filing is 2002-08-19. "First quarterly operating profit" (line 72) is unchanged and scoped to the published figures (c57). Dates against period ends: Q3 = to 30 Sep 2026, "nine months" = Jan-Sep 2026, "end of 2025" = 31 Dec 2025, and all are correct.

## Tool runs

- fact_diff (`2026-12-18_fact_diff_fact_draft3l_round11.txt`): 0 gone, 10 new. All are intended R14 additions (lines 38, 57, 84) or a tokenizer echo of unchanged lines 13, 17 and 6. I also diffed draft 3k against 3l. The only spoken changes are lines 38, 57 and 84 and "Three" -> "Four things come next". The card changes are lines 38, 56, 66 and 69. Two warnings about Sources quotes the narration does not say are not new and both concern Sources notes: one is an outline note, the other a stale "said as" phrase. The text spoken now is covered by the current Sources line. No card was left behind.
- ai_tells (`2026-12-18_ai_tells_fact_draft3l_round11.txt`): KNOWN-WRONG empty, SAME FACT TWICE empty. MONTH WITHOUT A YEAR shows 2 hits (finding 7). One storyteller throughout.
- contract_check (`2026-12-18_contract_check_fact_draft3l_round11.txt`): 0 FAIL, 4 WARN. 87 of 87 spoken numbers are in the ledger. The 6 quotes are in the ledger and each of the 26 own rows was worked out again. LEDGER-CHANGED: c47 and c133-c150, all re-opened above against the source. Words-for-numbers warnings: every "two / three / four / nine" is a count of stages, businesses, months or items told in the script, not a sourced figure. REVIEWED-VERSION: answered by this review.
- facts_check (`2026-12-18_facts_check_fact_draft3l_round11.txt`): "no saved pulls in research/data". This video uses no pulled series. Every row rests on kept text in `research/sources/`, and I opened that text for each new row.

Suggestion: have contract_check list every card figure in a script bracket note that has no matching spec.py card yet, so the fact review knows which cards it checked from notes only (finding 8).

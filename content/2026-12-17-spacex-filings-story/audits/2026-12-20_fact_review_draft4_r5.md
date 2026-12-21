Script sha: f5277baf9362
Claims sha: 86c246408bd4
Revision: ef87b06
Claims blob: 26cc16b146eac433d2d19f6a72f5b25e09ff5d20
Spoken sha: ffa225f5754f
Screen sha: 4ce3a5531568
Scope: full

# Fact review, draft 4, round 34 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: PASS

I read the text files from the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/. Its panels.py and charts.py are byte-identical to commit ef87b06. script.md and claims.yaml are unchanged since round 33: the Script, Claims, Spoken and Claims-blob stamps match, and LEDGER-CHANGED passes. Between 96d4119 and ef87b06, three cards changed (panels.py `sec` and `prospectus`, and charts.py `doc` stage 4), and six backgrounds were re-rendered. I looked at the re-rendered ones (ch_sec_0, ch_prospectus_0, ch_doc_4).

**Round 33's REAL finding is closed.**
- `sec` is now a plain `cols` card. Its sub reads "SEC EDGAR, SpaceX filing index; our summary" and its panel reads "IN PLAIN WORDS". No words are shown as the index's words. The facts on it (first notice, August 2002, a paper filing) match spacex-edgar-regd-filing-list.txt ("2002-08-19 | REGDEX | ... .paper").
- `prospectus` is now a plain `cols` card. Its sub reads "SpaceX 424B4; our summary", and the card itself says "OUR SUMMARY, NOT A QUOTE". "June 2026" matches the 424B4 (filed 12 Jun 2026).
- The Customer B page (charts.py `doc` stage 4) now highlights "revenue from Customer B relates to the SI segment". These are the 10-Q's own words, word for word, at spacex-2026-10-22-10q-q3.txt line 596, under the heading "Concentration of risk" (line 585). The gloss "34.5% OF REVENUE, JUL-SEP 2026" matches the table row at line 593 (three months to 30 Sep 2026). The card's label is "IN PLAIN WORDS".
- `pipeline/qa/docpage_quotes.py` on the frozen copy gives "PASS: all 16 document-page cards highlight the source's own words". It tests each quote against all the saved sources pooled together. So I also matched each of the 16 cards against the one file its label names (finding 2). All 16 match.

## Findings

1. **safe-but-noted** (an `own` row, worked out by me). Sources line 100, "the rockets brought in about one dollar in every eight", cites c65. c65's calc is c54 / c51 = 0.5187, which is AI's share. The rockets' share appears only in c65's `fact` text, with no calc. I worked it out: 1,767 / 14,575 = 0.121, about 1 in 8.25, so the spoken line is right. But no row's calc holds that figure, so contract_check never re-works it. Suggest a row with calc c52 / c51.
2. **safe-but-noted** (the new check). `docpage_quotes.py` passes a quote if it appears in ANY saved source file, not only in the document the card's label names. It also skips any part of a quote shorter than 12 characters. A quote taken from the wrong filing would pass. Today every card is in its named file (Items).
3. **safe-but-noted** (stamp). The Screen sha (4ce3a5531568) did not change even though panels.py and charts.py did. The stamp does not cover the files that draw the cards, so only the Revision showed this round's change.
4. **cosmetic.** The Customer B highlight starts in the middle of a sentence ("revenue from ..."), with no ellipsis. The words are exact and the meaning is unchanged (N17 holds).
5. **safe-but-noted** (carried from round 33, findings 2-6; the cards are unchanged). `alone` says "ANY VOTE", which is wider than the 424B4's "matters requiring shareholder approval". `terafab`/`tx` say "named project". `bondsheld` says "A MAIN SOURCE", wording from the Q3 10-Q. `lease` says "APOLLO-MANAGED", where the 8-K says "managed by an affiliate of Apollo". c170 is THIN. "Date not yet announced" needs a re-check on the upload day. Three MONTH WITHOUT A YEAR lines take their year from the sentence before.
6. **cosmetic** (carried). `p01_faa` spells "LIQUID-FUELLED" and has no hyphen in "PRIVATELY DEVELOPED". It has no quotation marks, and the meaning is the same.

Findings: 6
REAL: 0

## Items

| Item | Source checked (saved text) | Mark |
|---|---|---|
| `sec` card (new) | EDGAR index 2002-08-19 REGDEX .paper; labelled our summary | SOURCED, attribution correct |
| `prospectus` card (new) | 424B4 filed 12 Jun 2026; "OUR SUMMARY, NOT A QUOTE" | SOURCED, attribution correct |
| Customer B doc page (new quote) | Q3 10-Q l.596 word for word; 34.5% l.593 | SOURCED, word for word |
| 16 doc-page quotes, each against its named file | founded, landing, constellation, recast, orbitq, chart 0/1/3 -> 424B4; incr, struggle, shotwell, shotq, chart 2 -> SP-2014-617; dissq -> 8-K 7 Dec; chart 4/5 -> Q3 10-Q | word for word |
| Q3 figures on screen: capex 19,593; sales 14,575 = 1,767 + 5,248 + 7,560; Starlink 2,367 vs 1,190; SI +431; launches 35 vs 44; ARPU $83 / $66 / $69; 1.7 GW | Q3 release | SOURCED |
| Cash from the business 13,097 - 3,466 = 9,631; gap 9,962 | Q3 / Q2 10-Q cash flows | SOURCED, own sum re-worked |
| Pile 100,009 -> 89,855 (51,294 + 38,561); government securities 38,487 | Q2 10-Q, Q3 release, Q3 10-Q l.704 | SOURCED |
| Backlog 62,959, 67% | Q3 10-Q l.584 | SOURCED |
| EchoStar $11.1B shares, up to $8.5B debt, 30 Nov 2027 | Q3 10-Q l.1846-1847 | SOURCED |
| 82.3% of votes; lock-up 12 June 2027; IPO net 85,675 | 424B4 l.24, l.12733; Q3 release | SOURCED |
| Rockets "one in eight" | 1,767 / 14,575 = 0.121 (my sum; no row calc) | SOURCED (finding 1) |
| All other spoken and on-screen items | unchanged since round 33, which marked every one SOURCED (with c170 THIN); the round-33 table stands | SOURCED / THIN as before |
| Dates against fiscal year ends | calendar year; Q3 = July to September; nine months to 30 Sep | correct |

## Tool runs

- ai_tells (..._ai_tells_fact_draft4_round34.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines as round 33 (finding 5). The rest is style.
- fact_diff (..._fact_diff_fact_draft4_round34.txt): it compares against the 19 Dec pictures review's script, so it shows the draft-4 changes already passed in rounds 31-33. These are 0 gone and 2 new (93.5bn and 6.5bn, which match 93,522 and 6,487 in the Q2 10-Q), plus the c156 and c170 Sources edits. On-screen text left behind: none.
- contract_check (..._contract_check_fact_draft4_round34.txt): 0 FAIL, 3 WARN. Every own sum is re-worked and passes. 98 of 98 spoken numbers are in the ledger, and the 3 quotes match. The amounts written in words are turns of phrase. NAMES is a voice item. REVIEWED-VERSION points to round 33's FAIL, which this round answers. LEDGER-CHANGED passes. The run was at stage script, which does not include the new DOCPAGE check (that is wired into the pictures stage).
- facts_check (..._facts_check_fact_draft4_round34.txt): "no saved pulls". This video uses no data pulls. Every figure I checked was found in research/sources/.
- My card asks me to run contract_check and facts.py myself. The brief says to read the launcher's outputs instead, so I followed the brief. To confirm the new fix, I also ran `docpage_quotes.py` read-only on the frozen copy, with bytecode writing off, plus a per-document match script in /tmp/sx_check. No repo file changed.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 34, screens only. Verdict: Fact integrity: PASS.
2. Round 33's REAL finding is closed. `sec` and `prospectus` are plain "our summary" cards. The Customer B page quotes 10-Q l.596 word for word.
3. REAL: 0. All 16 doc-page quotes match the file their label names, and the Q3, Q2, 424B4 and 10-Q figures on screen were re-checked.
4. Optional: add a c52 / c51 row for "one in eight" (finding 1). Carried card wordings (finding 5).
5. Next: the showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`, then `engine.py next`.
Suggestion: have docpage_quotes.py match each quote against the saved file named by the card's label (a label-to-file map), not against all sources pooled, and include panels.py and charts.py in the Screen sha, so a card-only change shows in the stamp.

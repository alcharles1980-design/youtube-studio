Script sha: f5277baf9362
Claims sha: 7037fa30d580
Revision: 099826cd
Claims blob: 84113694cb7e152617daca2dc9685b151807bc58
Spoken sha: ffa225f5754f
Screen sha: 9206d1ec89d5
Scope: changed-lines of 2026-12-20_fact_review_draft4_r5.md

# Fact review, 2026-12-17-spacex-filings-story, draft 4, round 46 (r17)

Fact integrity: FAIL

I read the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-21_fact_4/. Its visuals/r18_body.py is byte-identical to the live file. I read the lesson card `learning/agents/fact-checker.md` first. Scope, as the brief sets it: the three screen changes in visuals/r18_body.py (lines 367-373 and 338-343), then every on-screen card, stamp, timeline, chart and quote text in r18_body.py checked against the ledger. The script, the ledger and the spoken text are unchanged since r16 (same Script, Claims and Spoken sha). I opened the saved sources for c48, c49, c175, c03, c07, c19, c20, c34, c43, c78, c79, c141 and c170 and read each quote in them.

## Findings

1. **REAL (OVERCLAIM, date):** p54, sentence 0, timeline in visuals/r18_body.py line 309: `TL('20 OCT 2026', [['20 OCT 2026', 'BOARD SETS UP A SPECIAL COMMITTEE'], ...])`. The new card at line 373 sits over the same sentence ("SPECIAL COMMITTEE, 20 OCTOBER 2026"). c48's source, the Q3 10-Q (saved spacex-2026-10-22-10q-q3.txt line 1429), says only: "As announced on our earnings call on October 20, 2026, our board of directors has formed a special committee". So 20 October is the day the committee was announced. The filing does not say when it was formed. The spoken line keeps to this ("on 20 October 2026, SpaceX said its board had set up..."), but the timeline gives 20 Oct as the date of the setting-up, which no source supports. The new card repeats the date next to the committee's name, which makes that reading stronger. Rewrite, keeping to c48: timeline item `['20 OCT 2026', 'SPACEX ANNOUNCES A SPECIAL COMMITTEE']`, and card kicker `'SPECIAL COMMITTEE, ANNOUNCED 20 OCT 2026'` (big line unchanged).
2. **safe-but-noted:** the new p54 card itself (line 373): "A LOOK AT COMBINING WITH TESLA". It keeps the filing's scope words ("to evaluate a potential combination"; N19): "a look at" is an evaluation, not a deal. Removing the stamp "A POSSIBLE COMBINATION" (line 372) loses no scope, because "a look at" carries it. In context it does not mislead. The card is dated, and the next paragraph (p55, about 10 s later) shows the 8-K quote "UNABLE TO REACH AGREEMENT ON PRICE AND OTHER TERMS" (c49, saved spacex-2026-12-07-8k.txt line 50, word for word) and "GOING FORWARD / A SEPARATE COMPANY" (same 8-K: "stand-alone strategy"). Neither the screen nor the voice uses the word "dissolved". That is acceptable, because "a separate company" carries the outcome.
3. **cosmetic:** the script's screen notes no longer match the screen. script.md line 76 still lists "stamp A POSSIBLE COMBINATION", which r18_body.py line 372 now removes. Line 77 plans cards "7 DECEMBER 2026: COMMITTEE DISSOLVED", but r18_body.py p55 (lines 311-313) has no such card. Update the notes so the script describes what is shown.
4. **safe-but-noted (N19):** p39 stamp, line 275: "EITHER SIDE MAY END IT AFTER 3 MONTHS". c141's note quotes the 424B4: "After the initial three-month period, the agreements may be terminated by either party upon 90 days' notice." The script's own screen note (line 57) plans "AFTER THE FIRST 3 MONTHS, ON 90 DAYS' NOTICE", but the stamp drops the notice. It is not wrong, and the spoken line says the same, but put the scope words back on screen: `'EITHER SIDE MAY END IT AFTER THE FIRST 3 MONTHS, ON 90 DAYS\' NOTICE'`.
5. **safe-but-noted (N17):** two quote-layout cards attributed to the FAA are paraphrases, not quotes. Line 145, "THOUGHT TO BE A FUEL LEAK": the FAA report (saved faa-2q2006-quarterly-report.txt line 122) says "thought to have been caused by a fuel leak". Line 172 spells "PRIVATELY DEVELOPED ... LIQUID-FUELLED", while the FAA 2008 review (line 386) has "privately-developed ... liquid-fueled". Neither card uses quotation marks, so neither presents the words as exact. If they stay in the quote layout, use the FAA's exact words.
6. **safe-but-noted (pictures, not facts):** the p26 swap (line 368) puts p26e, the sunrise picture of sentence 2, into sentence 0 as well. The same picture now appears twice in one paragraph. There is no text on it, so the facts are unaffected. This is for the pictures reviewer.

Findings: 6
REAL: 1

## Items

| On screen (r18_body.py line) | Row / source opened | Mark |
|---|---|---|
| p54 TL "20 OCT 2026: BOARD SETS UP A SPECIAL COMMITTEE" (309) | c48, 10-Q line 1429: "As announced ... October 20, 2026 ... has formed" | OVERCLAIM (finding 1) |
| p54 NEW card "SPECIAL COMMITTEE, 20 OCTOBER 2026 / A LOOK AT COMBINING WITH TESLA" (373) | c48 as above | SOURCED as a label; date wording to be tightened with finding 1 |
| p54 kin "TESLA: THE ELECTRIC-CAR MAKER MUSK ALSO RUNS" (310) | c175, 424B4: "has served as Chief Executive Officer of Tesla since October 2008" | SOURCED |
| p55 quote "UNABLE TO REACH AGREEMENT ON PRICE AND OTHER TERMS", 8-K 7 Dec 2026 (312) | c49, saved 8-K line 50, word for word | SOURCED |
| End card order (342-343): YOUR TURN / endcard at 0.4 / THANKS FOR WATCHING | no figures; same words as spec.py line 423 | no fact content |
| p26 picture swap p26b -> p26e (368) | no text | no fact content (finding 6) |
| p5 chart $1,767M / $5,248M / $7,560M, 12/36/52% | Q3 release rows; c65 worked out again 0.5187 (contract_check) | SOURCED |
| p11 $278M + $118M = $396M; SpaceX $454M, about 53% | ledger rows (contract_check PASS) | SOURCED |
| p21 about 650 launches, over 540 reused, to 31 Mar 2026 | c19, 424B4 saved line 7589-7590 "As of March 31, 2026 ... approximately 650 ... over 540" | SOURCED |
| p27 170 missions, over 80% by weight, 2025 | c20, 424B4 | SOURCED |
| p28 Starship $3B, about 74% of $4.1B | c34 (3,004) / Space revenue 4,086 = 0.7352 (c166) | SOURCED |
| p37 chart $93.5B cash, $6.5B securities, "money lent to governments" | c78/c79/c170, Q2 10-Q lines 694-701 (cash 23,886 + 65,625 + 4,011 = 93,522; Government securities II 6,487) and line 1701 ("primary sources of liquidity") | SOURCED |
| p39 Anthropic $1.25B a month, May 2026; stamp 3 months | c141, 424B4 | SOURCED / scope noted (finding 4) |
| p43 $100.0B -> $89.9B, down $10.15B | c180, c181, c82 worked out again (contract_check) | SOURCED ($0.07B of corporate debt sits inside "money lent to governments": immaterial) |
| p59 12 JUN 2027 lock-up ends | c43, 424B4 schedule line | SOURCED |
| Quote cards p10, p12, p20, p23, p32 | c-rows' quotes matched word for word in claims.yaml | SOURCED |
| p8, p15 FAA cards | c03, c07 | SOURCED, paraphrase (finding 5) |

Dates in the viewer's terms: SpaceX's fiscal year ends 31 December, so "Q3 2026" and "July to September 2026" are the three months to 30 Sep 2026 (10-Q). The cards match. N20: the one "first" card (p19, "FIRST COMMERCIAL SPACECRAFT ... SPACEX'S COUNT") is labelled as the company's own count and has a ledger row.

## Tool runs

- contract_check (round 46): 0 FAIL, 3 WARN. Every own row was worked out again and passes. "3 quotation(s) ... word for word". "98 of 98 spoken numbers are in the ledger". LEDGER-CHANGED PASS (blob 84113694). SCREEN-CHANGED WARN: r16's Screen sha 99183a2a5e03 differs from the current one (9206d1ec89d5), and this review covers that change. The words-as-amounts WARNs ("three", "two") are counts, not figures. NAMES is for the voice stage. Like the earlier rounds, the tool does not compare card text with rows (lesson i088). Finding 1 was found by hand.
- fact_diff (round 46): 0 gone, 2 new (93.5 billion, 6.5 billion). These are measured against the older pictures-review baseline, and I checked them again against the Q2 10-Q above. Sources lines changed for c156/c170 wording only. No Sources quote goes unspoken. No on-screen text is left behind.
- ai_tells (round 46): the KNOWN-WRONG list is empty and the SAME FACT TWICE list is empty. Three months appear without a year; each sits in a section that already states the year. Six participial tails and a sentence-length CV of 0.35 are style points, not facts.
- facts_check (round 46): "no saved pulls in research/data". No row in scope rests on a data pull. Every row checked rests on a saved page in research/sources/, and I opened each one.

Suggestion: have contract_check pull every dated item from TL/card/stamp text in visuals/*.py and compare its verb with the row's quote ("announced" vs "formed / sets up"), so a screen line cannot state a date for an event the filing dates only as announced.

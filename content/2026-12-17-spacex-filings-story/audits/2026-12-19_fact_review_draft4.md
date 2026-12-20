Script sha: f5277baf9362
Claims sha: 86c246408bd4
Revision: 435b732
Claims blob: 26cc16b146eac433d2d19f6a72f5b25e09ff5d20
Spoken sha: ffa225f5754f
Screen sha: a6add309aee2
Scope: full

# Fact review, draft 4 (file label 3za), round 30 (2026-12-17-spacex-filings-story), 19 Dec 2026

Fact integrity: PASS

I read everything from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-19_fact_4/...). "Line" means the line number in the frozen script.md. I re-opened the three LEDGER-CHANGED rows (c78, c156, c170) in their saved files: Q2 10-Q balance sheet line 175, liquidity paragraph line 1701 and fair-value table lines 690-701; Q2 release, CFO line. I matched every quote of every row the script uses against its saved copy: all of them are there (c26, c30 and c38 only differ by table layout). I worked out every own sum the script uses again from its input rows (c64-c68, c72, c73, c76, c82, c112, c115, c119, c121, c122, c158, c159, c162, c165-c167, c169, c173, c174), and all match. I read the cards in visuals/spec.py and panels.py. Round 29's three REAL findings are fixed. Line 55 now splits the 100 billion into 93.5 + 6.5. The `anthropic` card's source line is now the 424B4. The line 61 note no longer says "within days".

## Findings

No REAL finding. Everything below is safe-but-noted or cosmetic.

1. safe-but-noted (THIN, N19; line 55, "Its filings list both among its main sources of cash."). The sentence is right. The Q2 10-Q, line 1701, says "Our primary sources of liquidity are cash flows generated from operations, our total cash and cash equivalents of $93,522 million ..., short-term marketable securities of $6,487 million ..., and borrowings under our credit facilities". The script says "main sources of cash" for "primary sources of liquidity", which is a fair plain-word version, and "among" keeps the other two sources in. But c170's quote starts at "short-term marketable securities", so the Sources line does not show the words the claim rests on. Widen c170's quote to begin at "Our primary sources of liquidity".
2. safe-but-noted (N13, on screen; panel `shotwell`, panels.py 182, drawn at spec.py 118). The gloss reads "THE HARD YEARS: KEEPING STAFF PAID WHILE ROCKETS FAILED". The NASA book (lines 5425-5431) gives no dates for the struggle, and c08's note says so. Its words are "before SpaceX was able to demonstrate the capabilities of the Falcon vehicles". Suggested gloss: "THE HARD YEARS, BEFORE THE ROCKETS HAD PROVED THEMSELVES".
3. safe-but-noted (N13, line 69, carried from round 29). In "so the chip plan had become real", the Texas release (line 321) says SpaceX "will construct" a plant, so it is a planned investment. The card's "BECAME A PROJECT" is exact. "had become a project" in the voice would match it.
4. safe-but-noted (N19, line 48, carried). "as if the three had always been one company" says more than "retrospectively recast for all periods presented" (c44). No figure is affected.
5. safe-but-noted (line 84, carried). "SpaceX plans to close two purchases" during 2027: for the EchoStar purchase, the 30 Nov 2027 close is an assumption in the 10-Q (c143), and the latest date is 30 Nov 2028. "plans" is acceptable.
6. safe-but-noted (line 6). "the 14.6 billion dollars its customers paid it" uses revenue for "paid". Customers also paid in advance (deferred revenue rose, c151). The "more than" comparison holds either way.
7. safe-but-noted (THIN, carried). In each of these, the figure is in the row's note or a nearby line, not in the quote the Sources line shows: 2017 reuse and "reflown 34 times" (c16; 424B4 lines 791-793), 35 against 44 launches (c97; release lines 220-226), 12 June 2027 (c43; 424B4 lines 12739-12745), the bridge loan (c45; 424B4 line 7179, March 2026), Dragon as "first commercial spacecraft" (c15; 424B4 line 808), and the rockets' "one dollar in every eight" (Sources line cites c65, the AI share; 1,767 / 14,575 = 12.1%). All are right in the files.
8. safe-but-noted (ai_tells, MONTH WITHOUT A YEAR, lines 19, 56, 57). Each has its year in the sentence before or in the chapter title (2006; Q3 2026; August 2026, shown on the card as AUG 2026). This is not a fact error. AGENT_STANDARDS lists this ai_tells list as one that must be empty, so the showrunner rules on it.
9. safe-but-noted (line 82). "on a date not yet announced": re-check this on the upload day.
10. cosmetic (line 55, picture note). The note gives the gauge three labels: "CASH $93.5B + SHORT-TERM SECURITIES $6.5B", "CASH + GOVERNMENT BONDS" and "CASH + MONEY LENT TO GOVERNMENTS". The drawn panel (`pile`, panels.py 311-312) is right. Trim the note to the label that is drawn.

Findings: 10
REAL: 0

## Items

| Item (line) | Mark |
|---|---|
| 19.6bn capex / 14.6bn sales, Q3 2026 (6, 60) c71, c51 | SOURCED (finding 6) |
| March 2006, Pacific atoll, about 30 s, fuel leak "thought" (7, 18) c03 | SOURCED |
| 1 in 8 / over a third / about half: 12.1%, 36.0%, 51.9% (13) | SOURCED (own; finding 7) |
| 14 Mar 2002; Musk founder; Aug 2002 Reg D notice; Musk's own money (16-17) c01, c02, c129, c123 | SOURCED |
| 18 Aug 2006, $278m, milestones, financial milestones, $396m, SpaceX $454m "over half" (19-21) | SOURCED |
| Shotwell paraphrase; quote word for word; president (22) c08 | SOURCED (finding 2 on the card) |
| Mar 2007 about 300 km; Aug 2008; 28 Sep 2008; FAA "first successful orbital flight..." as reported speech (23-25) | SOURCED |
| 23 Dec 2008, "a few months", $1.6bn, 12 flights; Dragon first commercial (SpaceX's count); Dec 2015 landing; 2017; 34 (28-33) | SOURCED / THIN (finding 7) |
| Starlink 2019 / 2020, largest LEO (SpaceX says); customers; T-Mobile; Starshield, US national security (36-38) | SOURCED |
| 3.9 to 11.4bn (2.94x); 4.4bn more than 4.086bn; over 80% of mass; 3.004bn = 73.5%; -657m; first revenue mission later (39-43) | SOURCED |
| xAI 2 Feb 2026; recast, common control; 34.1% a year; -2.589bn; AI -6.355bn (47-50) | SOURCED (finding 4) |
| 15 Jun 2026; 85.675bn; 4.59x; use of proceeds in order (51-52) | SOURCED |
| 11 days; bonds; bridge loan March 2026 repaid; 100bn = 93.522 + 6.487bn; government securities; main sources (55) | SOURCED / THIN (findings 1, 7) |
| Three reasons; Anthropic $1.25bn a month, 3 months; 15bn a year; Cursor Aug 2026 (57) | SOURCED |
| 705m; 84%; 9.631bn; 9.962bn; -10.154bn; 2.18 / 0.29 / 0.91 (58-62) | SOURCED (own, worked out again) |
| 13.7 to 27.1bn (+97.5%); 3.47x; backlog 28.4 to 63.0bn, 67%, 72%; Moon payload order (65-66) | SOURCED |
| Starship Flight 14, 26 V3 satellites, first revenue mission (SpaceX); Louisiana 2029; 60 per launch (67-68) | SOURCED |
| 1.7 / 0.6 GW (2.83x); Apollo-managed lessor, up to $51.3bn, about 5 years, interest; Terafab with Tesla and Intel; Texas Aug 2026, $16.8bn+ (69) | SOURCED (finding 3) |
| Quote "We expect to begin deploying our orbital AI compute satellites as early as 2028" (69) | SOURCED, word for word |
| Starlink Q3 2,367 against 1,190 (1.99x) (72) | SOURCED |
| AI "first operating profit in the figures SpaceX has published" (72), N20 at every level: years 2023 -3,973, 2024 -1,561, 2025 -6,355; Q1 2025 -936, Q3 2025 -1,722, Q1 2026 -2,469, Q2 2026 -1,257, nine months 2025 -4,182 and 2026 -3,295; Q3 2026 +431; the unit "operating profit" is said | SOURCED |
| Customer B 34.5%, SI segment, Q3 2026 only (73) c152 | SOURCED |
| About 82% of votes (82.3%); power to control votes; CEO; dependence risk (74) | SOURCED |
| 35 / 44 launches; ARPU $69 against $83 (75) | SOURCED / THIN |
| 20 Oct 2026 committee; Tesla CEO; 7 Dec 2026 quote word for word; stand-alone (76-77) | SOURCED |
| Three open questions (78) | SOURCED (absence checked in c39, c49, c152) |
| Payoff funders; Apollo-linked; "on our reading" (81) | SOURCED |
| 12 June 2027 all of Musk's shares released (83) c43 | SOURCED / THIN |
| Two airwaves purchases, H1 2027 and assumed 30 Nov 2027; mostly in shares (11.1 of 19.6bn) (84) | SOURCED (finding 5) |
| Dates against fiscal year ends: calendar year; "third quarter, July to September" | correct |

## Tool runs

- ai_tells (2026-12-19_ai_tells_fact_draft4_round30.txt): KNOWN-WRONG is empty. SAME FACT TWICE is empty. TIME RUNS BACKWARDS is empty. MONTH WITHOUT A YEAR has three lines (finding 8). The rest is style only. The paragraphs read as one storyteller (F12).
- fact_diff (2026-12-19_fact_diff_fact_draft4_round30.txt): 0 gone, 2 new (93.5bn, 6.5bn). Both are intended, and both are in the Q2 10-Q at lines 175 and 701. Three Sources lines changed (c78, c156, c170). Following N12, I re-read each source: they hold. No on-screen text was left behind.
- contract_check (2026-12-19_contract_check_fact_draft4_round30.txt): 0 FAIL, 4 WARN. The ten amounts in words are turns of phrase or are counted in the text (three businesses, three months, three questions). NAMES is a voice-stage item. REVIEWED-VERSION is answered by this review. LEDGER-CHANGED c78, c156, c170 were re-opened (above). 98 of 98 spoken numbers are in the ledger, and the 3 quotations are word for word.
- facts_check (2026-12-19_facts_check_fact_draft4_round30.txt): "no saved pulls in research/data". This video uses no data pulls. Every row is checked against research/sources/, where every quote was found.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4 (3za), round 30. Verdict: Fact integrity: PASS.
2. REAL: 0. There are 10 findings in all (9 safe-but-noted, 1 cosmetic). None blocks the voice.
3. Re-opened c78, c156, c170 in the Q2 10-Q and Q2 release: they hold.
4. Optional tidy-ups: widen c170's quote (finding 1); Shotwell card gloss (finding 2); "had become a project" (finding 3).
5. Next: the showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`, then `engine.py next` (opening stage 4b).
Suggestion: have contract_check flag a row whose `says` paraphrases words that appear in the row's note or the saved line but not in its `quote` (findings 1 and 7), so THIN Sources lines are caught before review.

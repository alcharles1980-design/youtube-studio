Script sha: 62aea94c33b0
Claims sha: 0e7131365034
Revision: 5ae4005
Claims blob: 44819636cbc71cea6bd67c5aa121d7938529068a
Spoken sha: 825dcd16feef
Screen sha: 1b9ef5ea628c
Scope: full

# Fact review, draft 3z, round 29 (2026-12-17-spacex-filings-story), 19 Dec 2026

Fact integrity: FAIL

I read everything from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-19_fact_3z/...). "Line" means the line number in the frozen script.md. I re-opened both LEDGER-CHANGED rows (c08, c170) in their saved files. I also found every row's quote in its saved copy, including the inputs to the own sums. Every own sum I worked out myself matches its row. I read the cards in visuals/spec.py and panels.py. I checked round 28's four REAL findings: the Shotwell paraphrase and the half3 and tx cards are fixed, and the "within days" line is gone from the voice and the cards.

## Findings

1. **REAL, OVERCLAIM / N19 (line 55, sentence 4).** The script says "Altogether, by the end of June 2026, it had about 100 billion dollars in cash and in money it had lent to governments. SpaceX's filings count those holdings as short-term securities, one of its main sources of cash." A listener hears "those holdings" as the whole 100 billion. The Q2 10-Q (saved line 1701) does not count it that way. It lists "total cash and cash equivalents of $93,522 million" and "short-term marketable securities of $6,487 million" as two separate primary sources of liquidity. Note 7 (lines 695-701) also books $4,011m of government securities as cash equivalents, so even "the money lent to governments" is not all short-term marketable securities. The paraphrase drops the filing's split, which is the scope words N19 protects. Rewrite: "SpaceX's filings list both, that cash and those short-term government securities, among its main sources of money to spend." The `pile` card's label "THOSE LOANS" is closer to the filing (finding 5).
2. **REAL, wrong source on screen (line 57; panel `anthropic`, panels.py 322, drawn at spec.py 269).** The card shows "$1.25 BILLION A MONTH, TO MAY 2029", "AGREED MAY 2026" and "EITHER SIDE MAY END IT AFTER THE FIRST 3 MONTHS, ON 90 DAYS' NOTICE". Its source line reads "SpaceX 10-Q Q3 2026; 8-K 14 Aug 2026". Neither saved file contains the word Anthropic (0 hits in each, and 0 in the Q3 release). The terms come only from the 424B4 (c141, saved lines 1183-1191). The scene's own source line does name the 424B4, but the card points the viewer at the wrong documents, and the Close promises "a dated source shown on screen". Fix: sub = "SpaceX 424B4 (11 Jun 2026), Business".
3. **REAL, UNSOURCED in a picture note (line 61).** The bracket note still says "tag CAN BE SOLD WITHIN DAYS" for the September split. Round 28 (finding 1) found this unsourced: no saved filing gives a time to turn the securities into cash. The drawn card (`bondsheld`, panels.py 337) now reads "SHORT-TERM SECURITIES, A MAIN SOURCE OF CASH", so only the note was missed. Notes count as on-screen text. Fix: replace the tag with "SHORT-TERM SECURITIES, A MAIN SOURCE OF CASH (10-Q)".
4. safe-but-noted (N19/THIN, line 22). The NASA book (saved lines 5422-5434) says "seeking investors and convincing potential customers to purchase launch services before SpaceX was able to demonstrate the capabilities of the Falcon vehicles". The script's "persuading customers to buy launches before the rockets had proved themselves" drops "potential", but "persuading" carries it, so this is fine. c08's quote holds only the "I was focused..." sentence, so the Sources line for the paraphrase does not show its own words. Widen c08's quote to start at "Looking back". The quote itself matches word for word, and it travels with its own sentence (N17).
5. safe-but-noted (line 55, card `pile`, panels.py 312). "THOSE LOANS: SHORT-TERM SECURITIES": at 30 Jun 2026, $4,011m of the government securities were cash equivalents and $6,487m were marketable (Note 7). The card's source line says "Q2 2026 release", but the words are in the Q2 10-Q.
6. safe-but-noted (THIN, line 13). The Sources line for "the rockets brought in about one dollar in every eight" cites c65 with "= 0.5187", which is the AI share. The rockets' share, 1,767 / 14,575 = 12.1%, appears only in c65's fact text and has no calc of its own. The claim is right.
7. safe-but-noted (N13, line 69, carried from round 28). "so the chip plan had become real": the Texas release describes a planned investment. The card's "A NAMED PROJECT" is exact, so say the same in the voice.
8. safe-but-noted (N19, line 48, carried). "as if the three had always been one company" goes further than "retrospectively recast for all periods presented" (c44). No figure is affected.
9. safe-but-noted (THIN, carried). 35 against 44 launches (c97: the table is only in the note), 12 June 2027 (c43: the date is only in the note), the bridge loan (c45 note), and Dragon as "first commercial spacecraft" (c15 quotes NASA's caption; the words are in the 424B4, saved line 808). All are right in the files.
10. safe-but-noted (line 84). "during 2027, SpaceX plans to close two purchases": the EchoStar close of 30 Nov 2027 is SpaceX's assumption, and the filing allows it to run as late as 30 Nov 2028 (c143). "plans" carries this.
11. safe-but-noted (N10, line 82). "on a date not yet announced": re-check this on the upload day.
12. cosmetic (line 3). The header still says c173-c176 are "proposed in drafts/claims_proposed_draft3y.yaml". They are in claims.yaml.

Findings: 12
REAL: 3

## Items

| Item (line) | Mark |
|---|---|
| 19.6bn capex / 14.6bn sales, Q3 2026 (6, 60) c71, c51 | SOURCED |
| March 2006, Kwajalein, ~30 s, fuel leak (7, 18) c03 | SOURCED |
| 1 in 8 / over a third / about half: 12.1%, 36.0%, 51.9% (13) | SOURCED (own, re-worked; finding 6) |
| 14 Mar 2002; Musk founder; Aug 2002 Reg D (16-17) c01, c129, c123 | SOURCED |
| 18 Aug 2006, $278m, milestones, +$118m = $396m, SpaceX $454m over half (19-21) | SOURCED |
| Shotwell paraphrase and quote; 15 Jan 2013 (22) c08, footnotes 239/243 | SOURCED / THIN (finding 4) |
| Mar 2007 ~300 km; Aug 2008; 28 Sep 2008; FAA "first successful orbital flight..." (23-25) | SOURCED |
| 23 Dec 2008, $1.6bn, 12 flights; Dragon first commercial; 2015 landing; 2017 reuse; 34 (29-33) | SOURCED |
| Starlink 2019/2020, largest LEO; customers; T-Mobile; Starshield (36-38) | SOURCED |
| 3.9 to 11.4bn (2.94x); 4.4bn > 4.086bn; over 80% of mass; 3.004bn = 73.5%; -657m (39-43) | SOURCED |
| xAI 2 Feb 2026; recast; 34.1% a year; -2.589bn; AI -6.355bn (47-50) | SOURCED (finding 8) |
| 85.675bn; 4.59x; 15 Jun 2026; use of proceeds (51-52) | SOURCED |
| 11 days; bonds; bridge loan; ~100bn (55) | SOURCED / THIN |
| "those holdings as short-term securities" (55) | OVERCLAIM (finding 1) |
| Reasons; Anthropic $1.25bn a month, 3 months, 90 days; 15bn a year (57) | SOURCED; card source line wrong (finding 2) |
| 705m; 84%; 9.631bn; 9.962bn; -10.154bn; 2.18 / 0.29 / 0.91 (58-62) | SOURCED (own, re-worked) |
| "CAN BE SOLD WITHIN DAYS" (61, note) | UNSOURCED (finding 3) |
| 13.7 to 27.1bn (+97.5%); 3.47x; backlog 28.4 to 63.0bn, 67%, 72%; Moon order (65-66) | SOURCED |
| Starship Flight 14; Louisiana 2029; 60 per launch; 1.7/0.6 GW (2.83x); Apollo $51.3bn, ~5 years; Terafab; Texas $16.8bn (67-69) | SOURCED (finding 7) |
| Quote "We expect to begin deploying..." (69) | SOURCED, word for word |
| Starlink Q3 2,367 against 1,190 (1.99x) (72) | SOURCED |
| AI "first operating profit" (72), N20 at every level: years 2023 -3,973, 2024 -1,561, 2025 -6,355; quarters Q1-Q4 2025 -936 / -1,524 / -1,722 / -2,173 (derived), Q1-Q2 2026 -2,469 / -1,257; Q3 2026 +431; unit "operating profit" said | SOURCED |
| Customer B 34.5%; 82.3% of votes; dependence risk (73-74) | SOURCED |
| 35/44 launches; ARPU $69 against $83 (75) | SOURCED / THIN |
| 20 Oct 2026 committee; Tesla; 7 Dec 2026 quote, word for word (76-77) | SOURCED |
| 12 Jun 2027; two airwaves deals; $11.1bn of $19.6bn in shares (83-84) | SOURCED (finding 10) |

## Tool runs

- fact_diff (round 29): 0 fact mentions gone and 0 new. Two Sources lines changed: c08 (the Shotwell paraphrase) and c170 (the securities line). I read both sentences against their sources (findings 1 and 4). No orphaned cards.
- contract_check --stage script: 0 FAIL, 4 WARN. 96 of 96 spoken numbers are in the ledger, 3 quotes match word for word, and all 37 own rows PASS. I re-worked every own row myself, and all agree. The amounts written in words are turns of phrase. NAMES is for the voice stage. REVIEWED-VERSION is answered by this file. LEDGER-CHANGED: I re-opened c08 and c170.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty. The three MONTH WITHOUT A YEAR lines have the year in their paragraphs (2006, 2026).
- facts_check: no saved pulls in research/data. Every row the script uses was found in its saved copy in research/sources/.

## Handoff
1. Done: fact review round 29 of draft 3z. I wrote this file only.
2. Checks run: I read the four launcher outputs without re-running them. I re-opened c08 and c170 in the Q2 10-Q and the NASA book. I matched every used row's quote to its saved file, re-worked all 22 own sums, checked the 3 quotes word for word, checked N20 at year and quarter level, and read the spec.py and panels.py cards.
3. Open doubts: finding 3 is in a picture note only; the drawn card is already right.
4. For the next stage: scriptwriter (Fix first). Finding 1 changes spoken words (the voice line). Findings 2 and 3 are panels.py and note edits.
5. Definition of done met: yes. Facts: Fix first (3 REAL).
Suggestion: NEW: have contract_check search each card's source line (panel `sub`) in the saved files it names for the card's figures and names, and flag a card whose source does not contain them (finding 2; round 28 finding 4 was the same class).

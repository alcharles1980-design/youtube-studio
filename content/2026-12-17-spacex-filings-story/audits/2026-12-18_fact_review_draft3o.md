Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 0b17b67
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 4ab36934f413
Scope: full

# Fact review: 2026-12-17-spacex-filings-story, draft 3o (round 14, full scope)

Fact integrity: PASS

The fact-checker read the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-18_fact_3o. It read `learning/agents/fact-checker.md` first, then `pipeline/qa/fact_review_prompt.md`, AGENT_STANDARDS, and SCRIPT_FLAWS C (N17, N19, N20). Every primary row's quote was checked word for word against its saved file in `research/sources/`, all 124 of them, and none was missing. The 26 `own` rows were worked out again by hand. The new phrase in chapter 5 (c140, c141, the rows LEDGER-CHANGED names) was re-read against the 424B4, the Q3 release and the Q3 10-Q.

**New since 3n.** Chapter 5, line 57 now says: "New contracts renting computing power to other companies, such as the AI firm Anthropic, had started". The 424B4 (lines 1185-1186) supports it: "select compute capacity to third-party customers. For example, in May 2026, we entered into Cloud Services Agreements with Anthropic PBC". "Other companies" keeps the filing's scope ("third-party customers"), so N19 is met. "Such as" keeps it an example. The Q3 release (line 657-658) gives "activation of new cloud services agreements, the acquisition of Cursor, and increased Grok adoption" as the three primary drivers. The 10-Q (line 1708) adds "offering cloud services to customers for the full period and signing additional contracts". So "had started" holds. N17 is met: no quoted words are moved out of their own sentence. The REAL finding of draft 3n is fixed.

## Findings

No REAL findings. The ones below are cosmetic or safe-but-noted.

1. **Cosmetic. Sources line for chapter 5.** Line 57 is sourced, but its Sources note still says the Cursor description "is not yet in a row: c47's note to be widened by the source-researcher". c47's note now holds the 424B4 passage (lines 8110-8112, "Cursor develops and operates an AI-native integrated development environment ..."). Fix: drop the stale clause.
2. **Safe-but-noted. On-screen text.** `visuals/spec.py` is still the starter template (example cards only). The only on-screen text so far is in the script's [bracket] notes. Every figure in those notes was checked against its row (Items). The pictures review must check the built cards again, above all the Anthropic card (line 57). Its terms match c141's note: $1.25B a month to May 2029, either side may end the agreements on 90 days' notice after the first three months.
3. **Safe-but-noted. Payoff, line 81.** "Since June 2026, the new money has come from the shareholders who bought into the share sale, along with the buyers of its bonds." The Apollo equipment lease (c50, c147; 1 Dec 2026, up to $51.3B) is on screen in chapter 6 and is not named here. It is a finance lease for equipment, signed after the quarter the sums cover, so this is not an overclaim. "It is the share sale's cash that is paying the difference" is said as "on our reading of the figures", and it rests on c122 and c82 with c38.
4. **Safe-but-noted. Line 57, "more people were using Grok".** The release says "increased Grok adoption across enterprise customers and consumers". "People" is a loose fit for business users. The scope is not widened.
5. **Safe-but-noted. fact_diff "SOURCES QUOTES NOT IN THE SCRIPT".** Both warnings ("SpaceX counted 1.7", "In late June it also sold bonds") quote earlier drafts' wording in the `## Changes` history. They are not in the live Sources lines, which match the spoken words ("reported", "eleven days after"). This is open lesson i105.
6. **Safe-but-noted. Tool warnings read one by one.**
   - ai_tells MONTH WITHOUT A YEAR: "in August" sits inside chapter 5, which is about the third quarter of 2026, and the card shows 14 AUG 2026. "by the end of November that year" refers to 2027, from lines 82-83, and the card shows 30 NOV 2027.
   - contract_check's 12 amounts in words ("three businesses", "two stages", "nine months", "four things") are counts the script itself makes. They are not sourced figures.
   - facts_check "no saved pulls": the video has no `research/data` pulls. Every primary row rests on a saved document, and every quote was found in it.
7. **Safe-but-noted. Disclosure.** This reviewer is an Anthropic model checking a line that names Anthropic. The line uses the filing's own example and gives Anthropic no more weight than the release gives the cloud contracts. The card shows the 90-day termination term as well as the fee.

Findings: 7

## Items

| Item (line) | Rows | Mark |
|---|---|---|
| $19.6B capex, $14.6B revenue, Q3 2026 (6) | c71, c51 | SOURCED |
| March 2006, ~30 s, atoll, fuel leak (7, 18) | c03 (FAA 2Q06, line 122) | SOURCED |
| 12% / 36% / 52%, "one in eight", "more than a third", "about half" (13) | c64, c65, c52-c54; 0.121 / 0.360 / 0.519 recomputed | SOURCED |
| 14 Mar 2002, Musk founder; Reg D notice Aug 2002 (16-17) | c01, c129 | SOURCED |
| 18 Aug 2006, $278M, milestones, quote (19-20, 85) | c09, c10, c126, c127 | SOURCED |
| +$118M, $396M, $454M, over half, 53% (21) | c11, c124, c125 (0.534) | SOURCED |
| Silicon Valley rounds; financial struggles; Shotwell paraphrase and quote (21-22) | c123, c08 (NASA text lines 5427-5434) | SOURCED |
| Mar 2007, ~300 km, roll; Aug 2008 collision; 28 Sep 2008 orbit, FAA "first" (23-25) | c04-c07 | SOURCED (the "first" is FAA's own words, attributed) |
| 23 Dec 2008, $1.6B, 12 flights; "few months later"; through 2012 (28-30) | c12, c13, c128 | SOURCED |
| 4 Jun 2010; berthed 25 May 2012; first commercial cargo both ways (31) | c14, c15 | SOURCED (attributed to SpaceX) |
| Dec 2015 landing, quote; 2017 reuse; 34 reflights; 540 of 650; 78 crew (32-33) | c16, c17, c19 | SOURCED |
| Starlink 2019 / 2020; largest constellation; 9,600, 10.3M, 164 (36-38) | c18, c21 (424B4 lines 610-657) | SOURCED |
| Customers: airlines, ships, governments, T-Mobile (38) | c144-c146 | SOURCED |
| $3.9B to $11.4B, 2.9x; profit $0.47B / $2.0B / $4.4B > $4.1B rockets (39-40) | c29, c30, c27, c68 | SOURCED |
| 170 missions, over 80% of mass (41) | c20 | SOURCED |
| Rocket sales $3.6B / $3.8B / $4.1B, -$657M; Starship R&D $3B (42) | c27, c28, c34, c87 | SOURCED |
| Prospectus June 2026; xAI 2 Feb 2026; recast (46-48) | c02, c35, c44 | SOURCED |
| 34% a year, 1.8x; group loss in 2025; AI -$6.4B > $4.4B; AI revenue sources (49-50) | c112, c69, c26, c121, c132 | SOURCED |
| $135; greenshoe exercised; 15 Jun; $85.7B net; $75.0B / $86.25B; use of proceeds (51-52) | c36-c39, c62 | SOURCED |
| Bonds $25B 26 Jun, 11 days; $20B bridge loan (Mar 2026) repaid (55) | c45, c46, c63; 10-Q lines 790-798 | SOURCED |
| Q3 +161%; AI fastest; revenue lines (56) | c51, c54, c133-c139 (sums check) | SOURCED |
| Three reasons; Anthropic; Cursor Aug, shares, $60B, $608M (57) | c140, c141, c47 | SOURCED |
| Nine-month sum 5,211 - 1,211 - 3,295 = 705 (58-59) | c59-c61, c66, c58 | SOURCED |
| Q3 gap 19,593 - 9,631 = 9,962; cash and securities -10,154 (60-61) | c71, c74-c76, c122, c78-c82 | SOURCED |
| 84% AI; $2.18 / $0.29 / $0.91 per dollar (62) | c72, c73 | SOURCED |
| 9M sales +97%; capex 3.47x; segments +2%, +57%, 4.8x (65) | c98, c99, c106, c107, c115-c119 | SOURCED |
| Backlog $28.4B to $63B, 2.2x, 67%; $14.1B; Starshield; new orders (66) | c83-c85, c96, c149, c150 | SOURCED |
| Starship first orbital flight and first revenue mission; V3; 99% aim (67) | c87, c88 | SOURCED (attributed) |
| Louisiana 2029; 1.7 GW; orbital compute quote; Apollo; Terafab; Texas $16.8B (68-69) | c91, c94, c90, c50, c147, c148, c92 | SOURCED |
| Starlink Q3 OP $2.4B vs $1.2B; AI first operating profit +$431M (72) | c56, c57; N20 checked at every published level: years 2023 -3,973 / 2024 -1,561 / 2025 -6,355; quarters Q1 2025 -936 (derived), Q2 2025 -1,524, Q3 2025 -1,722, Q1 2026 -2,469, Q2 2026 -1,257; 9M 2026 -3,295; unit said ("that quarter on its own") | SOURCED |
| Customer A 20.9%; Musk roles; 82.3%; key-person risk (73-74) | c23, c02, c40, c41 | SOURCED |
| 35 vs 44 launches; ARPU $69 vs $83, $66 (75) | c97, c86, c131 | SOURCED |
| 20 Oct 2026 committee; 7 Dec 2026 quote, dissolved, stand-alone; lock-up 8 Dec (76-77) | c48, c49, c42 | SOURCED |
| Next results undated; H1 2027 Starlink Mobile spectrum; 12 Jun 2027 Musk lock-up; EchoStar 30 Nov 2027, mostly shares (82-84) | c51 note (no date in any saved 8-K), c95 (release line 507), c43, c142, c143 | SOURCED |
| "most of them come from SpaceX's own filings" (88) | 105 of 150 rows saved from SpaceX documents | SOURCED |

## Tool runs

- **ai_tells** (`audits/2026-12-18_ai_tells_fact_draft3o_round14.txt`): KNOWN-WRONG is empty and SAME FACT TWICE is empty. The two month-without-year lines are anchored (finding 6). There is one self-answered question, the payoff's, which is allowed.
- **fact_diff** (`..._fact_diff_fact_draft3o_round14.txt`): 0 gone and 0 new, which is what a one-phrase change should show. The changed Sources line for chapter 5 was re-read against the 424B4 and the release. The two warnings come from the Changes history (finding 5). No card was left behind.
- **contract_check, stage script** (`..._contract_check_fact_draft3o_round14.txt`): 0 FAIL and 4 WARN. All 26 `own` rows were worked out again; this reviewer recomputed them and they agree. 87 of 87 spoken numbers and 6 quotes are in the ledger. LEDGER-CHANGED c140 and c141 were re-opened (above). REVIEWED-VERSION is expected, because this review is for that version. NAMES is for the voice stage.
- **facts_check** (`..._facts_check_fact_draft3o_round14.txt`): "no saved pulls". The video uses saved documents only. This reviewer checked every quote against its saved file on its own, and all 124 were found.

## Handoff
- Stage: fact review (gate 4), draft 3o, round 14, full scope.
- Facts: PASS (0 REAL; 1 cosmetic, 6 safe-but-noted).
- Read: every row's quote against its saved file; all own sums by hand; c140 and c141 against the 424B4, Q3 release and 10-Q.
- Open: the stale c47 clause in the chapter 5 Sources line (cosmetic); the cards must be checked again once spec.py is built.
- Next: the showrunner (`python3 scripts/engine.py next`).
Suggestion: have fact_diff flag a Sources note that says a row is "not yet" widened when that row's note already holds the quoted passage, so stale to-do clauses are caught before review.

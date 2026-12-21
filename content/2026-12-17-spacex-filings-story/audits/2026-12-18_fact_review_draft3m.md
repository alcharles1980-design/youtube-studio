Script sha: 5510e0816d86
Claims sha: 842eba7c1edf
Revision: f55ade9
Claims blob: bcca9bf98e4baac46f1cfa9d6f6a4840a312d429
Spoken sha: 90ce51431449
Screen sha: 4ab36934f413
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3m (round 12)

Fresh fact-checker. Read from the frozen copy. I read `learning/agents/fact-checker.md` first, then `pipeline/qa/fact_review_prompt.md`, script.md (the spoken text, the bracket notes and Sources), claims.yaml, and the saved files in research/sources/.

Fact integrity: PASS

No item is UNSOURCED or an OVERCLAIM. I compared all 80 rows the script uses with their saved files: every primary row's quote is in its saved file, word for word. Ten of them are table rows, and they match once dot leaders and pipes are stripped. I worked out the `own` rows again (contract_check passes them as well) and checked all 6 spoken quotes word for word.

## Findings

No finding is REAL. Every finding below is safe-but-noted or cosmetic.

1. **safe-but-noted (line 55, c45, new wording):** "eleven days after the share sale closed, it also sold bonds". 26 June 2026 is the issue date: in the 8-K of 26 Jun, the Company "issued $7.0 billion ..." under the indenture of that day, and the notes "were offered and sold". The share sale closed on 15 June (8-K of 15 Jun: "On June 15, 2026, the Company completed its IPO"), and 26 - 15 = 11 is right. However, the offering began on 22 June and was priced on 23 June (8-K of 23 Jun), which is 8 days after the close. "Sold" on the settlement date is defensible, and the card says "SOLD 26 JUN 2026". For the exact word: "it also issued bonds".
2. **safe-but-noted (line 33, c16, new wording; N17):** "By 2017, by SpaceX's own account, it was routinely recovering and reusing the first stage of its Falcon 9". This is true: 424B4 line 791 says "By 2017, we were routinely recovering and reusing the Falcon 9 first-stage booster". The attribution is right, because the prospectus is the company's own words. But c16's `quote` holds only the 2015 sentence. The 2017 sentence is in the script's Sources line, not in the row, and "reflown 34 times" appears only in the row's note. A quote should travel with the sentence it backs (i110).
3. **safe-but-noted (line 31, c15):** "SpaceX counts Dragon as the first commercial spacecraft to deliver cargo there and bring cargo back". This is true: 424B4 lines 808-809 say "the first commercial spacecraft to deliver cargo to and from the International Space Station". However, c15 is saved as NASA SP-2014-617 and has no note that points to the 424B4. This is the same N17 gap as finding 2.
4. **safe-but-noted (line 17, c129; carried over from rounds 2, 3 and 8):** "SpaceX filed its first notice of a private share sale with the SEC in August 2002". The 2002 entry is a paper REGDEX notice (Rule 506, item 06), and the saved list does not show the type of security. Only the 2009 Form D shows `isEquityType: true`. The claim is very likely true. For the exact wording: "a private sale of its securities".
5. **safe-but-noted (line 57, c140; N19):** the release says sales were "primarily driven by" all three of these: the cloud agreements, the Cursor acquisition and Grok. The script says "mainly" cloud and Grok, then "It also points to Cursor". That ranks Cursor lower than the filing does. The figures do not contradict it, since Cursor's $608m is a small part of $7.56bn, but the scope word moved. "AI firms such as Anthropic" uses a plural, while the filings name only Anthropic, and the line already hedges it with "such as".
6. **cosmetic (tool, fact_diff):** both "SOURCES QUOTES NOT IN THE SCRIPT" warnings are old history lines in `## Changes` (draft 3, ch. 6 "SpaceX counted 1.7"; draft 2, ch. 5 "In late June"). The spoken text now says "reported 1.7 gigawatts" and "eleven days after". This is noise, not a stale claim (i105).
7. **safe-but-noted (screens):** `visuals/spec.py` and `visuals/hook_page.py` are still the starter files (EXAMPLE cards). The on-screen claims were checked only as the bracket notes in script.md. When spec.py is built, its cards need the same check against the rows.

Findings: 7

## Items

| Line | Item | Row(s) | Mark |
|---|---|---|---|
| 6 | Q3 2026 capex $19.6bn vs revenue $14.6bn | c71, c51 | SOURCED |
| 7 | March 2006, about 30 s, Pacific atoll | c03 (FAA 2Q 2006) | SOURCED |
| 12-13 | three businesses; 12% / 36% / 52% said as one in eight, over a third, about half | c52, c64, c65 | SOURCED |
| 16-17 | 14 Mar 2002, Delaware, Musk founder; first Reg D notice Aug 2002 | c01, c129 | SOURCED (finding 4) |
| 18-25 | fuel leak; 18 Aug 2006, $278m; milestones; +$118m; SpaceX over half (53%); Silicon Valley rounds; Shotwell paraphrase and quote; 300 km, roll; Aug 2008 collision; 28 Sep 2008; FAA "first" | c03-c11, c123-c127 | SOURCED (FAA 2Q 2007 l.94-95 checked) |
| 28-31 | "a few months later"; 23 Dec 2008, $1.6bn, 12 flights; through 2012; 4 Jun 2010; berthed "almost two years on"; Dragon first commercial cargo to and from | c12-c15, c128, c17 | SOURCED (finding 3) |
| 32-33 | Dec 2015 landing, quote; by 2017 routine reuse; reflown 34 times | c16 (re-opened) | SOURCED (finding 2) |
| 36-43 | Starlink 2019 / 2020; largest LEO; customers; $3.9bn to $11.4bn; $4.4bn profit > $4.086bn rocket sales; >80% mass; slow rocket growth; $3bn Starship R&D; no revenue mission yet | c18, c20, c21, c27, c29, c30, c34, c87, c131, c144-c146 | SOURCED |
| 46-52 | prospectus June 2026; xAI 2 Feb 2026; common control (424B4 l.211); 34% a year; -$2.6bn; AI -$6.4bn > $4.4bn; ads, subscriptions, data, Grok; greenshoe; 15 Jun close, $85.7bn net; use of proceeds | c02, c35-c39, c44, c112, c121, c132, c26 | SOURCED |
| 55 | eleven days, bonds, bridge loan of March 2026 repaid, rest general | c37, c45 (re-opened), 10-Q l.790-801 | SOURCED (finding 1) |
| 56-62 | Q3 up, AI fastest; reasons; Cursor in August with shares; +$705M; ~$10bn gap; cash and securities -$10.15bn; 84%; $2.18 | c51, c54, c140, c141, c47, c66, c122, c82, c72, c73 | SOURCED (finding 5) |
| 65-69 | $13.7bn to $27.1bn; capex 3.47x; backlog $28.4bn to $63bn; first orbital and first revenue Starship flight in Q3; Louisiana, 2029; 1.7 GW nameplate; 2028 quote | c98, c99, c115, c119, c83, c84, c87, c91, c94, c90 | SOURCED |
| 72 | Starlink Q3 $2.367bn vs $1.190bn; AI first quarterly operating profit (N20 checked: 2023-25 years, 9M 2025 and 9M 2026 losses; Q1 2026 -2,469 from 424B4 l.716 and 9M -3,295; Q2 2026 -1,257; Q3 2025 -1,722) | c56, c57 | SOURCED |
| 73-78 | 20.9%; CEO/CTO/chair; 82.3%; Musk risk; 35 vs 44 launches; ARPU $69 vs $83; 20 Oct committee; 7 Dec quote, dissolved, stand-alone (8-K l.50) | c23, c02, c40, c41, c97, c131, c48, c49 | SOURCED |
| 81 | payoff chain; "on our reading ... the share sale's cash that is paying the difference" (new) | c10, c13, c21, c37, c38, c45, c122, c82 | SOURCED, ours and said as ours. Check: Q3 financing cash flow = 9M 99,819 - H1 100,291 = -472m, so no new money came in during Q3 and the gap came out of the pile the IPO built |
| 82-84 | results date not announced; H1 2027 Starlink Mobile airwaves; 12 Jun 2027 lock-up; EchoStar by end Nov 2027, mostly shares (11.1 of 19.6) | c51 note, c95, c43, c142, c143 | SOURCED |
| 85 | two quotes | c10, c39 | SOURCED, word for word |
| 88 | most figures from SpaceX filings | ledger (124 of 150 primary) | SOURCED |

## Tool runs

- **ai_tells** (2026-12-18_ai_tells_fact_draft3m_round12.txt): KNOWN-WRONG is empty, and SAME FACT TWICE is empty. The "month without a year" hits ("in August", "end of November that year") are anchored by the lines before them (Q3 2026; 2027). Only rhythm and style items otherwise.
- **fact_diff** (2026-12-18_fact_diff_fact_draft3m_round12.txt): 0 fact mentions gone and 0 new. The changed Sources lines match the three intended rewordings, and I read each changed sentence against its source (findings 1 and 2; Payoff in Items). Its two warnings are history lines (finding 6). No stale on-screen text.
- **contract_check, script** (2026-12-18_contract_check_fact_draft3m_round12.txt): 0 FAIL, 4 WARN. All 87 spoken numbers are in the ledger, 6 quotes are word for word, and the own rows are worked out again. The 12 number-words are turns of phrase, apart from "three months" and "nine months", which are periods with rows. The 27 NAMES warnings are a voice matter. REVIEWED-VERSION is expected. LEDGER-CHANGED: I opened c16 and c45 again against the 424B4 l.790-793 and the 8-Ks of 15, 23 and 26 Jun 2026 and the 10-Q (findings 1 and 2).
- **facts_check** (2026-12-18_facts_check_fact_draft3m_round12.txt): "no saved pulls in research/data". The video has no data pulls, and every row rests on a saved page in research/sources/ (24 files). Every row the script uses has its saved file, and I found its quote there.

Suggestion: have contract_check flag any `says` phrase whose key words appear neither in its row's quote nor in its note, and name the saved file and line that hold them. That would catch the c16 and c15 gaps (findings 2 and 3) without a reviewer.

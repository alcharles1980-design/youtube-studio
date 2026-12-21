Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 5e24303e
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 6801289a62a6
Scope: full

Fact integrity: PASS

Fact review, round 43 (draft 4, r14). This is a short confirmation round on the pictures after round 42's one REAL finding (P7 shown on an exchange floor).

**What changed since round 42** (`git diff ce16c4d6 5e24303e`):
- script.md, claims.yaml and spec.py did not change. The Script, Claims, Spoken and Screen shas are the same as round 42. contract_check shows LEDGER-CHANGED PASS.
- assign_scenes.py: NOT_IN now bans exchange_hall, stock_exchange_floor, bell_podium and trading_floor_bonds from P7.
- scene_plan.json has 14 entries changed: bg 3 and 49; sec, regd, launches, lthirtyfive, revsub, three_q and edu. The matching ch_/cv_ frames were re-rendered, and the committed scene map was rebuilt.

**How I checked:**
- I read each moved entry in scene_plan.json against its spec.py step, its paragraph's words and its PARA_YEARS year.
- I checked each scene against its prompt in background_prompts.py, and against FROM / DONE_ONLY / PARA_PLAN in scenes.py.
- I opened the re-rendered frames cv_regd_0, cv_sec_2, cv_lthirtyfive_0, cv_revsub_2, cv_three_q_8 and cv_edu_2.
- The committed scene map matches the frozen plan for P7, P53, P56 and P61.

## Findings

**Round 42, finding 1 (P7): confirmed fixed.**
- P7 (2002): "In August 2002, SpaceX told the SEC, the US markets regulator, that it was raising money privately, from investors rather than the public."
- The background (bg 3) and sec|0|0 / regd|0|0 now use regulator_filing: a government office desk, stamped blank forms and a typewriter. The frame cv_regd_0 shows exactly that under "IT WAS RAISING MONEY PRIVATELY".
- sec|0|2 / regd|0|2 now use incorporation_desk: a blank certificate with a wax seal. The frame cv_sec_2 shows it under "SHARES SOLD TO CHOSEN INVESTORS, NOT TO THE PUBLIC".
- Neither scene has a FROM year (the default is 2002), so neither is shown before its date.
- No exchange, bell or trading floor appears anywhere in P7. The map lists only regulator_filing and incorporation_desk.
- The incorporation scene is tagged to the March 2002 incorporation, the same year. A blank certificate does not claim a listing.

**The moved entries: each scene checked against its paragraph:**
- **P53 (2026: 35 launches against 44; revenue per subscriber).** bg 49, launches|0|0 and lthirtyfive|0|0 use blueprints_desk (rocket drawings, no words or numbers). launches|1|0 uses deal_table and launches|2|0 uses prospectus_page. revsub uses blueprints_desk and prospectus_page.
  - All of these scenes are NEUTRAL, with no event and no date, so nothing contradicts a Q3 2026 result.
  - The rocket drawings sit under "35 LAUNCHES" and do not suggest a different rocket or year (cv_lthirtyfive_0).
  - The revsub chart covers its background (cv_revsub_2), and its bars match the spoken words: $83, $66, $69.
- **P56 (2026: three questions the filings leave open).** three_q uses open_book_desk and ledger_stack (both neutral), after broken_bridge_gap. A book with blank pages under "THE FILINGS DO NOT SAY" fits the words (cv_three_q_8).
- **P61 (closing: education only).** edu|0|2 uses hourglass_coins (neutral) under "NOT INVESTMENT ADVICE" (cv_edu_2). It shows no figure, date or event.

Numbered findings:

1. safe-but-noted: P61 edu|0|2, hourglass_coins under the "education only, not investment advice" card.
   - An hourglass of coins that has mostly run through can read as "money running out". That is a mood, not a fact claim, and the paragraph makes no claim about cash.
   - The earlier calendar_desk, or open_book_desk, would be quieter.
2. safe-but-noted (cosmetic, not new): P56's bracket note in script.md lists the questions in this order: QUESTION 2 the share-sale split, QUESTION 3 the Tesla terms.
   - The rendered card (cv_three_q_8) has them the other way round: Q2 the Tesla terms, Q3 the split. That is the order the voice says them.
   - The screen is right, and the note is the stale one. Card text is unchanged since round 42.
3. safe-but-noted: round 42's findings 3-9 are untouched, because those scenes did not move in this round. They remain safe-but-noted: P20 station_earth, P46 falcon9_pad_day_v2, P54 two_towers_bridge, P49 terafab_survey_site under the compute panels, P6 launch_control, P47 in PARA_PLAN, the P28 "ROCKET SALES" scope word (N19) and the three_years order.

Findings: 3
REAL: 0

## Items

| Item | Source / rule checked | Mark |
|---|---|---|
| P7 scenes: regulator_filing, incorporation_desk (Aug 2002, private sale) | EDGAR Reg D list 2002-08-19 REGDEX .paper (c129); scenes.py FROM default 2002; NOT_IN bans the exchange scenes | SOURCED; scene OK (round 42 finding 1 fixed) |
| P53 bg 49, launches, lthirtyfive, revsub: blueprints_desk, deal_table, prospectus_page | NEUTRAL list; Q3 2026 release (35 against 44; $83 / $66 / $69); cards unchanged | OK |
| P56 three_q: open_book_desk, ledger_stack | NEUTRAL; narration line, no figure | OK |
| P61 edu: hourglass_coins | NEUTRAL; disclaimer line | OK (finding 1, safe-but-noted) |
| Spoken numbers, dates, 3 quotes | unchanged since rounds 41-42 (same shas); contract_check 98/98 numbers, 3 quotes word for word, own sums worked out again | SOURCED |

## Tool runs

- **ai_tells (round 43):**
  - KNOWN-WRONG is empty, and so is SAME FACT TWICE.
  - The month-without-year hits (18 August, the third quarter, August) each have their year in the same paragraph.
  - Rhythm CV is 0.35 (spoken text unchanged).
- **fact_diff (round 43):**
  - It compares with the 3z pictures review, so it again shows 93.5 billion and 6.5 billion as new, plus the c78 / c156 / c170 Sources lines. They were reviewed in rounds 40-42 and match the Q2 10-Q.
  - It finds no orphan screen text, and no Sources quote missing from the narration.
- **contract_check (round 43):**
  - 0 FAIL, 3 WARN. The warnings are word amounts (turns of phrase), NAMES, and REVIEWED-VERSION (round 42 FAIL). All are expected.
  - LEDGER-CHANGED PASS.
- **facts_check (round 43):** "no saved pulls in research/data". The rows rest on research/sources/. Nothing new needed opening this round beyond the EDGAR Reg D row behind P7.
- I ran no tool. I wrote no file other than this report.

Handoff: PASS, to the showrunner (`engine.py next` names the next agent).
Done: P7 confirmed on regulator / incorporation scenes, with no exchange; every moved entry (bg 3, bg 49, sec, regd, launches, lthirtyfive, revsub, three_q, edu) checked against its paragraph's words and year, and in the frames.
Fix: none required. Optional: P61 hourglass_coins back to a quieter neutral scene, and P56's bracket note to the on-screen question order.
Open: round 42's safe-but-noted items 3-9 are unchanged.
Not changed: no file other than this report.
Suggestion: have scene_map.py print which plan entries moved since the last reviewed revision, each with its paragraph year, so a confirmation round reads only the moved rows.

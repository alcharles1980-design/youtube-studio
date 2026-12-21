Script sha: d8d6ae71e31a
Claims sha: c18f97d18d6b
Revision: 0351b6e
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: 9a1b118c44a8
Screen sha: 4ab36934f413
Scope: full

# Fact review: 2026-12-17-spacex-filings-story, draft 3f, round 4 (fact-checker, fresh context, 18 Dec 2026)

I read from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-18_fact_3f). I read the lesson card first (i001, i006, i075, i088: N19 and N20).

What I checked:
- **What changed.** I diffed draft 3e against the current script. Two things changed: the line-76 card, and the c42 Sources clause with its Changes-log entry. drafts/script_draft3f.md is the same as script.md. claims.yaml has not changed (same sha and blob).
- **Quotes.** I searched all 105 claims quotes against the saved files in research/sources/, ignoring dot leaders and table bars. None is missing.
- **The six spoken quotes.** I read each one in its own sentence in the source: Shotwell in NASA SP-2014-617, footnote 243 (interview by Rebecca Wright); "to be paid in increments ..."; "what many deemed impossible"; "to fund our growth strategy"; the orbital-compute line; the 8-K of 7 Dec 2026. All match word for word, and each is said beside what its own sentence is about (N17).
- **Our own sums.** I worked out every `own` sum the script uses again, by hand, from the release and 10-Q tables:
  - 1,767 / 14,575 = 12%; 5,248 = 36%; 7,560 = 52%.
  - 454 / 850 = 53%.
  - 11,387 / 3,869 = 2.9x.
  - (18,674 / 10,387)^0.5 - 1 = 34.1%.
  - -657 + 4,423 - 6,355 = -2,589.
  - 5,211 - 1,211 - 3,295 = 705.
  - 13,097 - 3,466 = 9,631, and 19,593 - 9,631 = 9,962.
  - 89,855 - 100,009 = -10,154.
  - 16,444 / 7,560 = 2.18; 1,543 / 5,248 = 0.29; 1,606 / 1,767 = 0.91.
  - 16,444 / 19,593 = 84%.
  - 27,083 / 13,714 = +97%; 48,069 / 13,846 = 3.5x.
  - 62,959 / 28,377 = 2.2x.
- **N20 (AI's "first ... operating profit", line 71).** I checked every published level myself:
  - Years 2023-2025: all losses.
  - Quarters: Q1 2025 -936 (H1 -2,460 less Q2 -1,524); Q2 2025 -1,524; Q3 2025 -1,722; Q4 2025 -2,173 (the year -6,355 less nine months -4,182); Q1 2026 -2,469; Q2 2026 -1,257: all losses.
  - Nine months 2026: -3,295.
  - Q3 2026: +431, the first positive figure.
  - The unit "operating" is said. AI's segment adjusted EBITDA was already positive in Q2 2026 (+1,146), so the scope word is needed and is kept.

Fact integrity: PASS

## Findings

No REAL finding.

1. **The round-3 REAL finding is fixed correctly (no action).** The line-76 card now reads "180-DAY LOCK-UP: LAST RELEASE 8 DEC 2026". The 424B4 (Shares Eligible for Future Sale) lists 8 Dec 2026 as "the remaining shares subject to the 180-day lock-up period". The extended lock-up keeps releasing shares through the Q2 2027 results, and Musk's shares are released on 12 Jun 2027 ("366th day"). The card now agrees with c42 and with line 82. The c42 Sources clause is scoped the same way, and the edit is intended (N12 checked: the source supports the new words).
2. **Cosmetic, carried over from rounds 2 and 3.** The line-37 card reads "LARGEST CONSTELLATION OF ITS KIND IN LOW ORBIT (SPACEX'S WORDS)". This is a paraphrase labelled as their words. The 424B4 says "the largest LEO constellation in existence". Use "(SPACEX'S CLAIM)" or their exact words.
3. **Cosmetic (N19 on screen), carried over.** The line-68 card reads "1.7 GW OF COMPUTING". It drops "nameplate", which the voice keeps (c94: "nameplate compute"). Use "1.7 GW NAMEPLATE COMPUTE".
4. **Cosmetic (N6), carried over.** Some Sources "said" clauses no longer match the spoken text. No figure is affected.
   - Ch. 3: "it spent it spent".
   - Ch. 4: "It named AI computing first ... gave no amount".
   - Ch. 5: "Running the business made a small profit".
   - Ch. 6: "its sales almost doubled", "In the same three months ... it made its first orbital flight".
   - Payoff: "The first is SpaceX's next quarterly results, whose date ...".
   - Close: "97 of 131 rows". The ledger now has 105 primary rows of 134.
5. **Safe-but-noted (line 80).** "Since June 2026, the new money has come from the shareholders ... along with the buyers of its bonds." The Apollo GPU-pod finance lease (commitment of 24 Oct 2026, 8-K 26 Oct; master lease, 8-K 4 Dec 2026; c50) is a further source of funding after June. It shows only on the line-68 card. This is not wrong for cash raised, but a December "who pays" answer could name it, or scope the line "to September 2026".
6. **Safe-but-noted (line 81).** "It has not yet announced their date." I found no results date in any saved 8-K up to 7 Dec 2026: the 26 Oct, 6 Nov (a director resigned), 4 Dec and 7 Dec 8-Ks. The line goes stale (N10): re-check it on upload day.
7. **Safe-but-noted (line 66).** "Starship made its first orbital flight" is SpaceX's own account ("our first orbital Starship flight", Q3 release), but it is not attributed. The next sentence is attributed ("According to SpaceX"). It would be safer as "by SpaceX's account".
8. **Safe-but-noted, as in round 3.**
   - Line 6: "took in from customers" is revenue, not cash received.
   - Line 55: the $20B on the card is the bridge facility's size.
   - Line 17 Sources: "NASA's first award came in August 2006" says more than c09.
   - "Starlink" stands for the Connectivity segment ("primarily driven by Starlink").

Findings: 8

## Items

| Line | Item | Mark |
|---|---|---|
| 6 | $19.6bn capex vs $14.6bn revenue, Q3 2026 | SOURCED (c71, c51); finding 8 |
| 7, 18 | Mar 2006, ~30 s, Pacific atoll, fuel leak | SOURCED (c03, FAA 2Q 2006) |
| 12-13 | three businesses; 12% / 36% / 52% | SOURCED, recomputed (c52-c54, c64, c65) |
| 16-17 | 14 Mar 2002, Musk founder; first Reg D notice Aug 2002 | SOURCED (c01, c129); finding 8 |
| 19-22 | 18 Aug 2006, $278m, milestones, +$118m, $454m / 53%, Silicon Valley rounds, struggles, Shotwell paraphrase + quote | SOURCED; quote word for word (c08-c11, c123-c127) |
| 23-25 | Mar 2007 ~300 km, roll; Aug 2008 collision; 28 Sep 2008 orbit; FAA "first ... privately developed and operated" | SOURCED (c04-c07), attributed |
| 28-33 | 23 Dec 2008, $1.6bn, 12 flights; milestones through 2012; 4 Jun 2010; 25 May 2012; Dragon cargo first (attributed); 78 / 20; Dec 2015 landing + quote; 2017 reuse; reflown 34 times; 540 of ~650 | SOURCED (c12-c17, c19, c126, c128) |
| 36-43 | Starlink 2019 / 2020; largest constellation; 9,600 / 10.3m / 164; $3.9bn to $11.4bn, 2.9x; $4.4bn > $4.1bn; 170 missions, >80% of mass; rockets slow, -$657m; $3.0bn Starship R&D; no paying mission yet | SOURCED (c18, c20, c21, c27-c30, c34, c68, c87); finding 2 |
| 46-52 | prospectus Jun 2026; xAI 2 Feb 2026 with X; recast; 34% a year, 1.8x; -$2.6bn; AI -$6.4bn; $12.7bn of $20.7bn; $135; $75.0bn / $86.25bn / $85.7bn; 15 Jun; use of proceeds | SOURCED, recomputed (c24-c26, c31-c39, c44, c62, c112, c121) |
| 55 | $25bn bonds 26 Jun; bridge loan repaid in full | SOURCED (c45, c63) |
| 56-61 | +161%; 705; 9,962; -10,154; 84%; $2.18 / $0.29 / $0.91 | SOURCED, recomputed (c51, c54-c61, c70-c77, c82) |
| 64-68 | 9M $13.7bn to $27.1bn; capex 3.5x; backlog $28.4bn to $63.0bn, 67%; $14.1bn; first orbital / paying Starship; 26 V3; Starbase 2029; 1.7 GW nameplate; $51.3bn lease; Terafab (Texas); 2028 quote | SOURCED (c83-c107 as listed in Sources); findings 3, 7 |
| 71 | Starlink Q3 $2.4bn vs $1.2bn; AI first quarterly operating profit +$431m | SOURCED; N20 checked at every level |
| 72-77 | Customer A 20.9% (2025); Musk's titles at the sale; 82.3%; key-person risk; 35 vs 44 launches; ARPU $69 vs $83; 13.6m; committee 20 Oct; 7 Dec quote, dissolved, stand-alone | SOURCED; quote word for word (c02, c23, c40, c41, c48, c49, c86, c97, c131) |
| 76 | card "180-DAY LOCK-UP: LAST RELEASE 8 DEC 2026" | SOURCED (c42; 424B4 schedule); finding 1 |
| 80-83 | payoff chain; H1 2027 spectrum; 12 Jun 2027 Musk lock-up; both quotes | SOURCED (c10, c39, c43, c95, c123, c129); findings 5, 6 |

THIN: none. UNSOURCED: none. OVERCLAIM: none.

## Tool runs

- **contract_check (script stage): 0 FAIL, 9 WARN.**
  - Every `own` row recomputes, and I recomputed them myself too. 87 of 87 spoken numbers are in the ledger, and the 6 quotes are in the ledger.
  - x01-x03 are secondary and unused. The script never says "largest IPO" or $102bn.
  - The 12 amounts in words are counts ("three businesses", "two stages") or periods, not figures.
  - NAMES is a voice-stage warning.
  - REVIEWED-VERSION is expected; this report is the review of d8d6ae71e31a.
  - LEDGER-CHANGED: pass.
- **fact_diff (vs the script the 3e review saw): 0 gone, 0 new.**
  - The Sources changes are the c42 clause and the new Changes-log entry, both intended.
  - The two "said as" WARNs are old Changes-log entries (3a's "counted 1.7", 3d's "In late June"), not live Sources lines.
  - Cards left behind: none.
- **ai_tells:**
  - The KNOWN-WRONG list is empty, and so is SAME FACT TWICE.
  - Month without a year and time running backwards: empty.
  - One self-answered question (the Payoff), which is within the allowance. The style items are not facts.
- **facts_check:** "no saved pulls in research/data". This video has no data pulls. All 105 primary rows rest on saved copies in research/sources/, which I searched and opened. Only the unused x01-x03 cannot be checked again.
- visuals/spec.py and hook_page.py are still starter templates, so the only on-screen text is in the script's brackets, which I checked.

1. **Done:** fact review of draft 3f, round 4. Facts: PASS, 0 REAL. Report: audits/2026-12-18_fact_review_draft3f.md.
2. **Checks run:**
   - the four launcher outputs;
   - a 3e-to-3f diff;
   - all 105 quotes searched (0 missing);
   - the 6 spoken quotes read in their sentences;
   - every own sum recomputed;
   - N20 at every published level;
   - the lock-up schedule;
   - the late-2026 8-Ks.
3. **Open doubts:**
   - finding 5 (the Apollo lease and "new money" since June);
   - finding 6 (re-check the results date on upload day).
4. **For the next stage:** the showrunner (`engine.py next`). Cosmetic findings 2-4 can ride along with any later edit; they block nothing.
5. **Definition of done met:** yes.
6. **Suggestion:** see the last line.

Suggestion: have contract_check compare every card label that claims attribution ("(SPACEX'S WORDS)", "THEIR WORDS") with its row's quote word for word, and flag scope words a card drops ("nameplate"); the only on-screen issues left after three rounds are these two.

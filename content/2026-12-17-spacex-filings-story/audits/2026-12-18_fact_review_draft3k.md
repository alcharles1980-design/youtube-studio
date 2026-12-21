Script sha: 191ec226e5fd
Claims sha: a6ca0d1f7371
Revision: 584786e
Claims blob: 0be7cfb525d0782a6b86c4c2154e46ff38c93db2
Spoken sha: 99c78f015392
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3k (round 10), 2026-12-17-spacex-filings-story

Read from the frozen copy (/tmp/review/..._fact_3k). Fresh reviewer. I read every spoken line and every bracketed screen note against claims.yaml and the saved sources in research/sources/. All 106 quoted rows were found in their saved copies by my own normalised search. I checked each `own` sum by hand from its inputs. N20 (AI's "first" operating profit) was checked at every published level.

Fact integrity: PASS

## Findings

No REAL finding. Two lines (42, 66) changed from "paying" to "revenue" since round 9. Both now match the release's "first revenue-generating Starship mission" (Q3 release, line 16) and keep its scope.

1. safe-but-noted (c87, N17/N19, line 66): the spoken claim "Starship's first mission to bring in revenue" rests on the release headline bullet ("Successfully launched our first revenue-generating Starship mission, delivering 26 Starlink V3 satellites"). That bullet sits in c87's note. The row's `quote` holds the other bullet ("Completed Starship Flight 14, our first orbital Starship flight ..."). Both bullets are in the saved release, and they name the same payload (26 V3 satellites, Q3), so "that was also" is a fair join. Suggested fix for the ledger only: put the headline sentence in c87's quote, or in a second row, so the quote travels with its own claim.
2. safe-but-noted (line 42, N19): "a rocket that had not yet flown a mission that brought in revenue" is true by the same release: the first revenue-generating mission came in Q3 2026, and 2025's flights were not. "Revenue" is SpaceX's own label for a flight that carried its own satellites. Line 66 attributes it ("According to SpaceX"); line 42 states it plainly. This is acceptable because it is a negative about 2025, but the scope word is the company's.
3. safe-but-noted (line 80, N13): "it is the share sale's cash that is being spent" is our inference, stated without "on our reading". It checks out against the 10-Qs. In Q3, financing was about -0.5bn (99,819 - 100,291), so the 9.96bn gap came out of the pile. Of the 100.0bn at 30 Jun, 85.7bn was net IPO money (c38). Optional: "...it is, in effect, the share sale's cash that is being spent."
4. safe-but-noted (line 36): "SpaceX began launching cargo of its own in 2019, the first Starlink satellites". c18 supports "our first satellite launch in 2019". But the FAA 2008 Year in Review (saved) says Falcon 1's fourth flight carried "a dummy payload" and does not say whose. Optional, tighter: "began launching satellites of its own in 2019".
5. cosmetic (Sources, Payoff line 99): the note says the 2009 Form D ($60m offering, $15.025m sold, c130) is "on screen only". No card in the script shows it (the Payoff card reads MUSK AND PRIVATE INVESTORS, FROM 2002). Either add the figure to the card or drop "on screen only".
6. safe-but-noted (N10, lines 80-81): "has not yet announced their date" and "building now running ahead" are true on the Q3 2026 filings and 8-Ks to 7 Dec 2026 (none gives a results date). They go stale when the Q4 date or results appear. Re-check on EDGAR before upload, as the Sources line already says.
7. safe-but-noted: visuals/spec.py is still the starter template, with example cards only. The on-screen text exists only as bracketed script notes, and I checked it there. fact_diff's card check (i006) therefore has nothing to compare yet. Re-run this check once spec.py is built.

Findings: 7

## Items

| Line | Item | Source checked | Mark |
|---|---|---|---|
| 6 | $19.6bn building, $14.6bn sales, Q3 2026 | Q3 release capex Total $19,593; revenue $14,575 | SOURCED |
| 7, 18 | March 2006, ~30 s, Pacific atoll, fuel leak "FAA thought" | FAA 2Q2006, c03 | SOURCED |
| 12-13 | three businesses; 12% / 36% / 52% ("one in eight", "more than a third", "about half") | c52-c54; c64, c65 recomputed | SOURCED |
| 16-17 | 14 Mar 2002 Delaware; Reg D notice Aug 2002 | 424B4 c01; EDGAR list c129 | SOURCED |
| 19-21 | 18 Aug 2006, $278m; milestones; +$118m = $396m; SpaceX $454m, 53%; Silicon Valley rounds | NASA SP-2014-617 c09-c11, c123-c127; 454/850 = 0.534 | SOURCED |
| 22 | Shotwell paraphrase and quote; "financial struggles"; interview 15 Jan 2013 | NASA book p. text and fn 239/243 | SOURCED (quote word for word) |
| 23-25 | Mar 2007 ~300 km, roll; Aug 2008 collision; 28 Sep 2008 orbit; FAA "first ... privately developed and operated liquid-fuelled" | FAA 2Q2007, 2008 YIR | SOURCED |
| 28-30 | 23 Dec 2008, $1.6bn, 12 flights; "a few months"; milestones through 2012 | NASA book c12, c13, c128 | SOURCED |
| 31 | Falcon 9 4 Jun 2010; berthed 25 May 2012; "first commercial ... to and from"; 78 crew / 20 countries | NASA book c14, c15; 424B4 lines 808-811 | SOURCED |
| 32-33 | Dec 2015 landing, "what many deemed impossible"; by 2017 routine reuse; reflown 34 times; 540 of ~650 | 424B4 lines 791-793, c19 | SOURCED |
| 36-38 | Starlink 2019 / 2020 service; "largest ... in low orbit"; ~9,600 sats, 10.3m, 164 markets | 424B4 lines 651-657, 828 | SOURCED (see 4) |
| 39-42 | Starlink $3.9bn to $11.4bn, 2.9x; op. income $0.47/2.0/4.4bn; > rocket sales $4.1bn; >80% mass; rocket sales 3.6/3.8/4.1; Starship R&D $3.0bn; -$657m | c27-c30, c34, c20; c68 recomputed | SOURCED (see 2) |
| 46-50 | 424B4 June 2026; xAI 2 Feb 2026, owned X; recast; 34%/yr, 1.8x; -$2.6bn; AI -$6.4bn > $4.4bn; AI sales mix | c35, c44, c24-c26, c31, c132; c112 recomputed | SOURCED |
| 51-52 | $135; base $75.0bn; $86.25bn ours; closed 15 Jun 2026, $85.7bn net; option exercised in full; use of proceeds order | c36-c39, c62 | SOURCED |
| 55 | bonds 26 Jun 2026 ($25bn), bridge loan ($20bn, March 2026) repaid in full, rest general purposes | 8-Ks 22/23 Jun; 10-Q Q3 lines 790-801 | SOURCED |
| 56-61 | Q3 +161%; AI fastest; nine-month 5,211 - 1,211 - 3,295 = 705 = reported; gap 19,593 - 9,631 = 9,962; cash+securities 100,009 to 89,855; 84%; $2.18 / $0.91 / $0.29 | Q3 release tables; 10-Qs; own sums recomputed | SOURCED |
| 64-65 | 9M sales 13.7 to 27.1 (+97.5%); capex 3.47x; segment +2% / +57% / 4.8x; backlog 28.4 to 63.0bn, 2.2x, ~67%, $17.5bn deferred; $14.1bn cloud | c83-c85, c96, c98-c119 | SOURCED |
| 66-68 | first orbital Starship flight, 26 V3; first revenue-generating mission; V3 100 t plan, 99% aim; Starbase Louisiana 2029; 1.7 GW nameplate; orbital compute "as early as 2028"; lease $51.3bn / 8.28%; Terafab >$16.8bn (Texas) | Q3 release lines 16, 357-363; 424B4; 8-K 4 Dec; Texas release | SOURCED (see 1) |
| 71 | Starlink Q3 $2,367m vs $1,190m; AI first operating profit +$431m | Q3 release; AI losses at every level: 2023 -3,973, 2024 -1,561, 2025 -6,355, Q1/Q2/Q3 2025 -936/-1,524/-1,722, Q1/Q2 2026 -2,469/-1,257, 9M 2026 -3,295 | SOURCED (N20 passes; unit said) |
| 72-74 | Customer A 20.9%; CEO/CTO/chairman; 82.3% votes; dependence risk; launches 35 vs 44; ARPU $69 vs $83 ($66 Q2); subs 12.0 to 13.6m | c23, c02, c40, c41, c97, c86, c131 | SOURCED |
| 75-77 | committee 20 Oct 2026; 7 Dec 8-K words; dissolved; stand-alone; lock-up 8 Dec 2026; open questions | 10-Q c48; 8-K 7 Dec (read in full); c42 | SOURCED (quote word for word) |
| 80-83 | Payoff chain; next results undated; spectrum deal H1 2027; 12 Jun 2027 Musk lock-up ("up to 6.4bn ... all shares held by Mr. Musk"); two quotes | c10, c39, c43, c95; 424B4 lines 12739-12745 | SOURCED (see 3, 5, 6) |
| 86 | "most ... from SpaceX's own filings" (106 of 132 primary) | contract_check count | SOURCED |

Quotes (6): all word for word against the saved sources (c08, c16, c90, c49, c10, c39). No accusation words.

## Tool runs

- **ai_tells (round 10):** KNOWN-WRONG is empty, and SAME FACT TWICE is empty. There is one self-answered question (the Payoff's, allowed once). The repeated 4-word phrases ("so who has paid", "who has paid for") are the deliberate hook-to-payoff echo. One opener repeats ("That year / That business", F4): style, not fact.
- **fact_diff (against the script round 9 reviewed):** 0 gone, 0 new. Sources lines changed in ch. 3, 4, 6, 7 and Close. I read each one; they describe the new "revenue" wording and update the count to 106 of 132, and no number changed. The two SOURCES QUOTES WARNs are inside the Changes history (draft 2 and 3 notes), not live notes (lesson i105). No orphaned on-screen text, because spec.py has no real cards yet (finding 7).
- **contract_check (stage script):** 0 FAIL, 4 WARN. All 87 spoken numbers and all 6 quotes are in the ledger, and every own sum passed. The 12 number words are counts or turns of phrase. NAMES is a voice task. REVIEWED-VERSION is answered by this review. LEDGER-CHANGED c87: re-opened and checked against the saved release (finding 1).
- **facts_check:** "no saved pulls in research/data". The video uses saved pages only (research/sources/). Every quoted row was found again in its saved copy, so no row is left that cannot be checked again.

Done: full fact review of draft 3k against claims.yaml and the saved sources; report at content/2026-12-17-spacex-filings-story/audits/2026-12-18_fact_review_draft3k.md.
Checks run: read the four launcher outputs (ai_tells clean lists; fact_diff 0/0; contract_check 0 FAIL / 4 WARN; facts_check no pulls); found all 106 quotes in their saved copies; recomputed the own sums; checked the AI "first" at every published level; re-read c87 in the Q3 release.
Open doubts: c87's quote field does not hold its revenue words (finding 1); Payoff line 80 is our reading (finding 3); the next results date needs a re-check on EDGAR before upload.
For the next stage: no fix is required before voicing. Findings 1, 4 and 5 are optional ledger or notes edits; if any is taken, run a short confirmation round with the new sha.
Definition of done met: yes (review complete; verdict PASS, 0 REAL).
Suggestion: NEW - have contract_check flag a row whose "says" phrase holds a scope word (here "revenue") that is in the row's note but not its quote, so the quote always travels with the claim it backs (c87, finding 1).

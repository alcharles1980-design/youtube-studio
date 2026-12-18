Script sha: 07465b618b90
Claims sha: 7b4e77857452
Revision: 7263f0a
Claims blob: 98019f3732a508a43bd7259fe987e7add1527e1a
Spoken sha: ea660711caa1
Screen sha: 4ab36934f413
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3i (round 7, full)

Fact integrity: FAIL

The fresh fact-checker read this. It used the frozen copy of the script and claims.yaml, the saved sources in `research/sources/`, and the four tool outputs from the launcher. Every row the script uses was opened in its saved source, every quote was checked word for word, and every `own` sum was worked out again.

## Findings

1. **REAL (N19 scope, OVERCLAIM; new sentence, line 50, c132).** "Its sales come from advertising on X, and from subscriptions, data deals and access to its Grok AI models."
   - c132 is the June 2026 prospectus. It describes the segment as filed, and the 2025 figures fit that description: advertising $1,844m and AI solutions & infrastructure $1,357m (424B4 segment table).
   - The sentence is in the present tense, and the video speaks as of December 2026. By then, most of the AI business's sales come from something the list leaves out. In the Q3 2026 release, SI solutions & infrastructure was $7,022m of $7,560m. The release says this was "primarily driven by the activation of new cloud services agreements, the acquisition of Cursor" (ex99-1 Q3, SI highlights, and line 20: "+$6.7 billion ... driven by cloud services agreements, the acquisition of Cursor"). The Q2 release puts $1.6bn of Q2 AI revenue down to the Cloud Services Agreements. None of these is in the prospectus list.
   - The viewer has already heard (Promise) that AI is about half of Q3 sales and will hear (ch. 5) that it "grew fastest". The present-tense list tells them that growth came from ads, subscriptions and Grok access. The sources do not support that.
   - Rewrite (keeps to c132 and the paragraph's 2025 frame): "In 2025, its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models." Optionally keep "API access to its Grok models", which is the filing's scope word.
   - The c132 row must then say `as_of` 2025 (or "as filed"), and its `says`/`used_in` must be set (finding 2).

Findings: 1

**Cosmetic (ledger, not the script):**

2. c132 still has `says: []` and `used_in: [outline]`, even though line 50 now speaks it. Its own note asks for these to be set when the line is spoken. contract_check cannot see this because the sentence has no number. Fix it together with finding 1.

**Safe-but-noted:**

3. Line 17, "first notice of a private share sale" (c129). The EDGAR extract shows only a paper REGDEX (Regulation D) notice dated 19 Aug 2002, with no form content. Regulation D covers any securities, so "share" is narrower than the source. "First" holds: it is the earliest row in the list.
4. Line 81, "has not yet announced their date". The saved 8-Ks run to 7 Dec 2026 and none of them gives a date. Re-check EDGAR before upload, as the Sources line already says.
5. Line 80, "it is the share sale's cash that is being spent", and "the new money has come from the shareholders ... along with the buyers of its bonds". This is our reading: of the $100.0bn at 30 Jun, $85.7bn came from the IPO, and the Q3 gap is about $10bn against a fall of $10.15bn. The Apollo equipment lease (up to $51.3bn, signed 1 Dec 2026; ch. 6 card) is also outside financing that started after June, and the Payoff does not name it. Acceptable because the lease is future financing, but worth knowing.
6. Line 18, "the FAA thought". The FAA report is passive ("is thought to have been caused by a fuel leak"). The attribution is fair, since this is the FAA's own report.
7. `visuals/spec.py` is still the starter template with example cards. The on-screen text exists only in the bracket notes, and this review checked those. The picture plan will need its own check against the rows when it is written.

## Items

| Item (line) | Source checked in saved file | Mark |
|---|---|---|
| Q3 2026 capex $19.6bn; revenue $14.6bn (6) | Q3 release: Total capex $19,593; revenue $14,575 | SOURCED |
| Mar 2006 failure, ~30 s, Kwajalein; fuel leak (7, 18) | FAA 2Q 2006 | SOURCED |
| Three businesses; 12% / 36% / 52% (12-13) | Q3 release segments 1,767 / 5,248 / 7,560; own sums recomputed | SOURCED |
| Incorporated 14 Mar 2002, Delaware, Musk founder (16) | 424B4 Corporate Information | SOURCED |
| First Reg D notice Aug 2002 (17) | EDGAR extract, earliest row 2002-08-19 | SOURCED (note 3) |
| 18 Aug 2006, $278m, paid on milestones; financial milestones placed early; reviews and tests; +$118m = $396m; SpaceX ~$454m, over half (53%); Silicon Valley rounds (19-21) | NASA SP-2014-617 chs 3, 5 | SOURCED |
| Shotwell, president; challenge; quote; "financial struggles" (22) | SP-2014-617 p. 54-55; quote word for word | SOURCED |
| Mar 2007, ~300 km, roll control, no orbit (23) | FAA 2Q 2007 | SOURCED |
| Aug 2008 stage collision; 28 Sep 2008 orbit, 4th try; FAA "first successful orbital flight of a privately-developed and operated liquid-fueled rocket" (24-25) | FAA 2008 Year in Review; SP-2014-617 | SOURCED (N20 attributed) |
| CRS 23 Dec 2008, $1.6bn, 12 flights, "only a few months" (28-29) | SP-2014-617 ch 6 | SOURCED |
| Milestones through 2012 (30) | c128, demos to May 2012 | SOURCED |
| Falcon 9 4 Jun 2010; Dragon berthed 25 May 2012; "first commercial spacecraft" (attributed); crew later, 78 from 20 countries (31) | SP-2014-617; 424B4 Business | SOURCED |
| Dec 2015 landing, "what many deemed impossible"; by 2017 routine reuse; refly 34 times; 540 of ~650 (32-33) | 424B4 l. 788-793; the filing's verb is kept | SOURCED |
| Starlink 2019 / 2020; "largest LEO constellation in existence"; 9,600, 10.3m, 164 countries, territories and markets (36-38) | 424B4 | SOURCED |
| Starlink sales $3.9bn to $11.4bn, 2.9x; op income $469m to $4.42bn; > Space revenue $4.09bn (39-40) | 424B4 segment tables | SOURCED |
| 170 missions; >80% of mass to orbit (41) | 424B4 l. 608 | SOURCED |
| Space $3.56 / 3.80 / 4.09bn; -$657m; Starship R&D $3,004m; no paid flight until Q3 2026 (42) | 424B4 l. 703; Q3 release | SOURCED |
| Prospectus Jun 2026; xAI 2 Feb 2026, owned X; common control recast (46-48) | 424B4 Note 1, Basis | SOURCED |
| Group $10.4 / 14.0 / 18.7bn, 34% a year, 1.8x; 2025 op loss -$2.59bn (49) | 424B4; own sums recomputed | SOURCED |
| AI sales sources (50) | c132, 424B4 l. 5386 | **OVERCLAIM (finding 1)** |
| AI 2025 loss $6.36bn > Starlink $4.42bn; AI capex $12.7bn of $20.7bn (50) | 424B4 l. 718, 18758 | SOURCED |
| $135; underwriters' option in full; closed 15 Jun; net $85.675bn; base $75.0bn; $86.25bn (51) | 8-K 15 Jun; 424B4 cover; Q3 10-Q | SOURCED |
| Use of proceeds order (52) | c39 quote | SOURCED |
| Bonds $25bn, 26 Jun; $20bn bridge (Mar 2026) repaid in full in June (55) | 8-K 26 Jun (7+6+6+2.5+3.5); 10-Q Q3 l. 801 | SOURCED |
| Q3 sales up 161%; AI fastest (+830%) (56) | Q3 release | SOURCED |
| 9M op results +5,211 / -1,211 / -3,295 = 705 = reported total (57-58) | Q3 release | SOURCED |
| Q3 op cash $9.631bn (13,097 - 3,466); gap $9.96bn; cash + securities $100.009bn to $89.855bn (59-60) | 10-Qs Q2, Q3 | SOURCED |
| AI 84% of capex; $2.18 / $0.29 / $0.91 (61) | Q3 release capex 16,444 / 1,543 / 1,606 | SOURCED |
| 9M sales $13.7bn to $27.1bn; capex $13.8bn to $48.1bn; segments +2%, +57%, 4.8x (64) | 10-Q Q3 | SOURCED |
| Backlog $28.4bn to $63.0bn, $17.52bn deferred, 67% within a year; $14.1bn cloud contracts (65) | 10-Q Q3 l. 584; Q2 release | SOURCED |
| Starship first orbital flight, Q3, 26 V3 satellites, first revenue-generating; V3 100 t, 99% aim (66) | Q3 release l. 16; 424B4 | SOURCED |
| Starbase Louisiana, 2029 (67) | Q3 release | SOURCED |
| 1.7 GW; orbital AI quote; $51.3bn lease at ~8.28%; Texas >$16.8bn (68) | Q3 release; 424B4; 8-K 1 Dec; Texas release | SOURCED |
| Starlink Q3 op income $2,367m vs $1,190m; AI +$431m, first at every published level (71) | Q3 release; 424B4 (2023-25 annual, Q1 2025, Q1 2026); Q2 release | SOURCED (N20 checked at year, quarter and nine-month levels; unit said: operating profit) |
| Customer A 20.9% (72) | 424B4 l. 15637 | SOURCED |
| Musk's titles; 82.3% votes; key-person risk (73) | 424B4 cover, Risk Factors | SOURCED |
| 35 vs 44 launches; ARPU $69 vs $83; subscribers 13.6m vs 7.2m (74) | Q3 release tables | SOURCED |
| 20 Oct 2026 committee; 7 Dec quote, dissolved, "stand-alone strategy"; 180-day lock-up, 8 Dec (75-76) | 10-Q Q3; 8-K 7 Dec; 424B4 | SOURCED |
| Spectrum deal H1 2027; 12 Jun 2027, all of Musk's shares, "up to" (81-82) | Q3 release l. 507; 424B4 l. 12739 | SOURCED |
| Payoff quotes (83) | SP-2014-617; 424B4 | SOURCED |

Dates in the viewer's terms match the fiscal year ends (calendar years; Q3 = July to September 2026). All six quotes match word for word, each with its own sentence (N17).

## Tool runs

- **ai_tells (round 7):** every list that must be empty is empty: KNOWN-WRONG, SAME FACT TWICE, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS, FRAGMENTS, FILLER and CHANNEL-CONTEXT. The new line appears only under TRIPLETS, which is not a fact matter.
- **fact_diff:** 0 gone, 1 new (the name `Grok AI`, line 50). The change is intended, but its tense overclaims (finding 1). The ch. 4 Sources line was rewritten to add c132. Two WARNs say that Sources "said as" notes in the Changes history no longer match the narration; these are old history notes, not current claims. No stale on-screen text.
- **contract_check (script):** 0 FAIL, 10 WARN.
  - x01 to x03 are lead-only and not spoken.
  - The small number words ("three", "two", "nine") are turns of phrase or segment counts.
  - LEDGER-CHANGED c132: reopened, see findings 1 and 2.
  - REVIEWED-VERSION: expected; this is the new review.
  - Own sums and quotes PASS.
- **facts_check:** "no saved pulls in research/data". The video uses saved documents in `research/sources/`, and every row was opened there (my own quote scan matched every row's quote or table figure).

1. **Done:** full fact review of draft 3i, written to audits/2026-12-18_fact_review_draft3i.md. Facts: Fix first.
2. **Checks run:** read the four launcher outputs (ai_tells clean; fact_diff 1 new; contract_check 0 FAIL / 10 WARN; facts_check no pulls). Every quote and table figure was scanned against `research/sources/`. The 0 FAIL count covers the own sums.
3. **Open doubts:** "share sale" for a bare REGDEX (line 17); the next results date must be re-checked before upload (line 81).
4. **For the next stage:** scriptwriter: put line 50 in the past tense with "In 2025", and set c132's says, used_in and as_of. Then run a short confirmation fact round.
5. **Definition of done met:** yes for this review; the script is not cleared.
6. **Suggestion:** NEW (N19): contract_check should flag any row spoken in the present tense whose `as_of` is earlier than the newest filing the script uses, when a later source row covers the same segment. It should also flag rows that are cited in Sources but have `says: []`.
Suggestion: have contract_check flag a row cited in the script's Sources with `says: []`, and present-tense lines resting on a row older than the newest filing used for the same segment (N19, c132).

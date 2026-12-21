Script sha: 600673c96685
Claims sha: 7d15f9283162
Revision: 51cc97f
Claims blob: 2d216e079140adb5488df8e1cea24cb3121e391e
Spoken sha: 405cf30cb30a
Screen sha: ff1b24870e40
Scope: changed-lines of 2026-12-19_fact_review_draft3o_r6.md

Fact integrity: PASS

Facts: PASS, 0 REAL. The new spoken sentence (line 69, Terafab) and every screen word changed since round 25 match their rows and the saved copies. Read: the frozen copy; `git diff db5054e 51cc97f` (the spoken text differs only by that sentence; hook_page.py unchanged); the saved sources; the chart images; the stills in /tmp/art7 (made before f1ac5c5). Disclosure: I am an Anthropic model; the Q2 cloud agreements on the new p46 card may include Anthropic's (c141); the card names no customer.

## Findings
1. cosmetic (R12, P6). Notes and Sources lag the screens drawn after the script commit (e0a9c83, f1ac5c5):
- Line 66's note, Sources ch. 6 and Changes line 108 say the $14.1B cloud and Starshield boxes are "not drawn now"; p46, sentence 2, draws the card Q2 2026 CONTRACTS / CLOUD $14.1B, STARSHIELD OVER $6B.
- Line 69's note (MAR 2026, APR 2026, TEXAS ... $16.8B; Source "Texas Governor, 6 Aug 2026"), Sources ch. 6 ("the March and April dates and Texas's first phase on the card only") and the hook's Sources ("one ch. 6 card also uses the Texas Governor's release") describe a panel that was dropped. The screen draws the kin TERAFAB: A CHIP PLAN WITH TESLA AND INTEL, JUN 2026, the stamp NO PROJECTS DECIDED (JUN 2026) and, under the lease, THE LESSOR BUYS, SPACEX LEASES (in no note).
- Sources ch. 6 has c148 the wrong way round since 5fd6674: "Any specific projects ... have not yet been determined" is now its quote (424B4 874-880, not "874-878"); the March and April words are in its note.
Rewrite: notes and Sources to the screens (line 66 "card Q2 2026 CONTRACTS: CLOUD $14.1B, STARSHIELD OVER $6B (c96, c149)"; line 69 the kin and two stamps above); drop the Texas asides, or redraw (finding 2).
2. safe-but-noted (R5; c148's note). The Terafab sentence is right and dated twice ("When SpaceX sold its shares ... had been decided"; "(JUN 2026)"; 424B4 874-880; "very early stages", 3574-3575). With the Texas small print gone, nothing tells a 2027 viewer that on 6 Aug 2026 Texas announced the first phase, "a capital investment of more than $16.8 billion" (Texas release line 321; c92). Not an error; for the protection the Sources describe, put back a dated small print TEXAS ANNOUNCED A FIRST PHASE, 6 AUG 2026. The /tmp/art7 stills (st/still_681.0.jpg, sh.jpg, s6.jpg) show the earlier stamp NO PROJECTS DECIDED YET, which says it of today: never use them.
3. safe-but-noted (N13). Line 66: the Q2 card sits above SOME ALREADY PAID FOR and BACKLOG, so it reads as part of the $63bn. No source says so: the 10-Q's backlog "does not include amounts related to performance obligations that are billed and recognized as they are delivered" (line 584), and the cloud agreements had "resulted in $1.6 billion in incremental AI infrastructure revenues for the second quarter" (Q2 release line 12). The card draws no link: keep it so, and never say in words that they are in the backlog.
4. safe-but-noted (THIN, N15; N20). Line 31: with the 78-crew stamp cut, c17 backs FIRST CREW FLIGHT 2020, but its quote says only "Since 2020". The "first" is in the same passage (424B4 808-811, "eight years later, the first privately built vehicle to fly humans") and at 9894-9896 (Demo-2, May 2020): right. Widen c17's quote to 808-811 at the next ledger edit.

Findings: 4
REAL: 0

## Items
| Line (entry) | Changed item | Saved copy, lines (row) | Mark |
|---|---|---|---|
| 69 (p49) spoken | "When SpaceX sold its shares, it also had a plan, called Terafab, to make chips with Tesla and Intel, though no projects had been decided" | 424B4 874-880, word for word (c148); dates 1027-1036 (note); close 15 Jun 2026 (c37) | SOURCED; 2 |
| 69 screen | TERAFAB: A CHIP PLAN WITH TESLA AND INTEL, JUN 2026; NO PROJECTS DECIDED (JUN 2026); Source: SpaceX 424B4 (11 Jun 2026) | 424B4 874-880 (c148) | SOURCED; 1 |
| 69 screen | THE LESSOR BUYS, SPACEX LEASES | 8-K 4 Dec 2026 line 50 (c50, c147) | SOURCED; 1 |
| 66 (p46) | Q2 2026 CONTRACTS: CLOUD $14.1B, STARSHIELD OVER $6B; source line names the Q2 release | Q2 release lines 7, 11, 12 (c96, c149) | SOURCED; 1, 3 |
| 66 | 67% box to 0.3 of sentence 5; SOME ALREADY PAID FOR at 0.5 | 10-Q 584 (c83) | timing only |
| 40 (p26) | STARLINK SALES 2.9x, OUR ARITHMETIC (years on the chart) | 424B4 6590, 710; c68 = 2.943 | SOURCED |
| 31 (p19) | 78-crew stamp cut; FIRST CREW FLIGHT 2020 | 424B4 808-811, 9894-9896 (c17) | SOURCED; 4 |
| 46, 52, 74 | p30 and p36 timing; 82.3% inside the red (image read), 17.7% = 100 - 82.3 | c35, c39, c40 | words unchanged |
| c13 | source now NASA ch. 8 | 9211-9214 (ch. 8 from 9117); ch. 6 has the date (8223) and contract (8361-8366), so P16/P17's "chapter 6" holds | SOURCED |
| Sources ch. 4, 5 | c37 for the close; +830%, +6%, +69% | 7,560/813, 1,767/1,666, 5,248/3,097 | SOURCED |

## Tool runs
- fact_diff: 0 gone, 4 new (Intel, Terafab, Tesla; "SpaceX" pinned on the unchanged hook line is a count artifact). Changed Sources lines match rows or screens except finding 1; its two quote WARNs are old "## Changes" lines (204, 221); no left-behind screen words. My own diff: the Terafab sentence is the only spoken change.
- contract_check --stage script: 0 FAIL, 4 WARN. 26 own rows worked out again (c68 by hand too); 85 of 85 spoken numbers; 4 quotes word for word; counts in words, none new; NAMES 24 (new Terafab, Intel: voice test lines); REVIEWED-VERSION answered here; LEDGER-CHANGED c148 re-opened.
- ai_tells: KNOWN-WRONG, SAME FACT TWICE, TIME RUNS BACKWARDS empty; MONTH WITHOUT A YEAR 2 anchored lines, unchanged since round 25 (AGENT_STANDARDS 5 says empty). The new sentence leans on the lease line ("also") and hands on to "Further out" (F12).
- facts_check: no saved pulls; my own pass found all 126 quoted rows in their saved files.

## Handoff
1. Done: fact review round 26 of draft 3t (changed lines); this file only.
2. Checks run: the four launcher outputs read, not re-run; git diff db5054e..51cc97f; rows re-read in the saved copies; all quotes found; sums worked out again; images viewed.
3. Open doubts: finding 2 is an editorial choice, not a wrong fact.
4. For the next stage: showrunner (engine.py next). Pictures review: new p49 stills; the stale sheet /tmp/art7/sh.jpg shows THE LESSOR BUYS beside the Terafab kin (672.5-676 s); still_676.0.jpg and the current spec (two blank stamps; page_tmpl shows the last two) do not. A lease stamp beside Terafab is the reading c50's note forbids.
5. Definition of done met: yes. Facts: PASS (0 REAL).
Suggestion: NEW - have fact_diff's screen section also list the reverse: every string spec.py draws for a paragraph that its [note] lacks, and every figure a note calls "not drawn" that spec.py draws; notes lagging screens recurred three rounds running (24 finding 6, 25 finding 4, 26 finding 1).

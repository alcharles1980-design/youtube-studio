# Handoff: source-researcher to scriptwriter (30 Dec 2026)
1. **Done:** outline requests 1 to 5: 37 new rows, c185 to c221 (ledger sections 11 to 14), 9 new saved sources, two notes corrected (c49, c51). The ledger is now 221 rows: 136 primary, 48 secondary, 37 our own sums; 136 of the 184 sourced rows (74 percent) are primary. Boxes for the showrunner to tick (status section 1): claims ledger started; R14 rows; R27 rows; own data pulled (`facts.py check` PASS).
2. **Checks run:** `contract_check.py --stage script` (there is no outline stage in the tool): every sum agrees, R14 PASS, 2 FAIL, both STORY because no script exists yet. `quote_ground.py` 0 FAIL, 1 WARN (c136, middle of a range); `xbrl_match.py` 0 FAIL; `evidence_check.py` 0 FAIL; `tests/test_story_standard.py` 9 passed; `safety_check.py` 1 FAIL, the empty script template. None of the 3 FAIL is in the ledger or the outline.
3. **Open doubts:** (a) the 1 December 2026 call is still not heard (last section). (b) **The outline needs the changes in the table below before chapters 1, 2 and 4 are written.** (c) The filing gives no sales figure for the firms Credo bought in the year; they sit inside "everyone else".
4. **For the next stage:** the two growth numbers go together or not at all. The quotes in the third table are safe in quotation marks. Until the recording is heard, words from calls and conferences stay reported speech.
5. **Definition of done met:** yes for the ledger, requests 1 to 5. Request 6 (recordings): not possible without a registration. The Sources section of `script.md` waits for a script.
6. **Suggestion:** NEW: when a table is saved as evidence, save the whole table, not the rows wanted. Evidence: our first excerpt of the 10-Q's customer table stopped after two of its four customers, so handoff 01 missed Customers E and F and said "most" of the fall was Customer D when it was all of it.

## The growth numbers (10-Q of 2 December 2026, table of end customers; quarter to 31 October 2026 against quarter to 1 November 2025)
| Buyer | Share now | Share a year before | Our sum, million dollars | Rows |
|---|---|---|---|---|
| All sales | 100% | 100% | 268.0 to 540.2, up 101.5% | c37, c38, c39 |
| Customer A | 51% | 16% | 42.9 to 275.5 | c26, c27, c55, c45 |
| Customer D | 12% | 42% | 112.6 to 64.8, down 42% | c36, c185, c192, c53, c193 |
| Customer E | 12% | 24% | 64.3 to 64.8, flat | c186, c187, c197, c196 |
| Customer F | under 10% | 11% | not given now | c188 |
| **All but A** | 49% | 84% | 225.1 to 264.7, **up about 18%** (range 16 to 19) | c48, c47, c49 |
| **All but A and D** | 37% | 42% | 112.6 to 199.9, **up about 78%** (range 69 to 87) | c190, c189, c191 |

- **18 percent means:** everyone except Customer A, together, bought 18 percent more. It is low because Customer D shrank. It does not mean the rest of the business barely grew.
- **78 percent means:** everyone except A and D, together, bought 78 percent more. It is high because it leaves out the big buyer that shrank. It does not mean every other buyer grew: E was flat.
- **Neither is Credo's "real" growth.** The line that leaves nobody out: **of every 100 dollars of growth, about 85 came from Customer A** (c202). A 233 up, D 48 down, everyone else 87 up, together 272 million (c198 to c201).
- On the quarter before: everyone but A fell about 23 percent (c51); everyone but A and D rose about 7 percent (c195, range 1.5 to 13).

## Changes to the outline (the story-editor's; exact line and wording)
| `outline.md` line | Now | Proposed |
|---|---|---|
| 9 | "take it out and Credo grew about 18 percent in a year, not 101.5 (c49, OURS; c39)" | "of every 100 dollars of growth, about 85 came from that buyer (c202, OURS)" |
| 17 | "(c36 quote: 42 percent). See row request 1." | "(c185: 42 percent). Without both buyers the rest grew about 78 percent (c191), said straight after the 18." |
| 65, spoken figures | "18 percent, not 101 (c49 OURS, c39) · 23 percent (c51, OURS)" | "18 percent without one buyer, 78 without two (c49, c191, OURS; one pair) · 85 of every 100 dollars (c202, OURS)". The 23 percent goes: with the 101 it makes too many figures. |
| 72 | "the boom, with one buyer taken out, is about 18 percent (c49)" | "about 85 of every 100 dollars of growth came from one buyer (c202)" |
| 107 | "And against the quarter just before, sales to everyone else fell about 23 percent (c51, OURS)." | "Take out Customer D as well, which had shrunk, and the rest grew about 78 percent (c191, OURS). Both are true. The one that leaves nobody out: of every 100 dollars of growth, about 85 came from Customer A (c202, OURS)." |
| 108 | "Most of that fall is one other buyer, Customer D: about 158 to 65 million" and "(c36 quote)" | "Customer D, the biggest buyer a year before at 42 percent (c185), bought about 42 percent less (c193, OURS, card)." |
| 83 | "If Credo's cable could go from 3 metres to 7" | Keep, as reported. Add: "Card: 7 metres at 800G. Credo's filing dates its first cables, up to seven metres at 400G, to 2018 (c220)." Never say nobody had built one that long. |
| 91 | "the years are counted back from his 'seven or eight years ago'" | "the filing dates the first cables to 2018 (c220)" |
| 135 | "Sales to everyone else fell in the quarter" | "The biggest buyer of a year before bought 42 percent less (c193)" |
| 140 | "With request 2 also: ..." | "Also: c207 (1,110), and his 1 December 2026 statement, c204 in chapter 4 and c203 in the ending; c205 in chapter 6." |
| `brief.md` 32 and 50 | the 18 percent alone; "no row yet, not to be used" | add "beside about 78 percent without the two biggest (c191) and 85 of every 100 dollars (c202)"; delete row 50 |

## Brennan in writing (the company's own releases; nothing to hear)
| Day | Words | Row | Where it could go |
|---|---|---|---|
| 30 Nov 2022 | "we continue to expect we will achieve at least $200 million in revenue for the full fiscal year" | c208 | Chapter 3, before the cut: the year ended at 184.2 million (c213) |
| 31 May 2023 | "Most recently, the hyperscale landscape has shifted swiftly and dramatically." (the next sentence is c113) | c207 | Chapter 3 |
| 24 Aug 2023 | growth "led by multiple customers", "a more diversified revenue base" | c209 | Chapter 4: one customer was then 63 percent of fiscal 2025 (c33 quote) |
| 2 Dec 2024 | "this turning point has arrived, and we are experiencing even greater demand than initially projected" | c210 | Chapter 4 |
| 13 Apr 2026 | "a vertically integrated connectivity platform that spans from copper to optical" | c206 | Chapter 6 |
| 1 Sep 2026 | "Our portfolio now spans connectivity from millimeters to kilometers" | c205 | Chapter 6 |
| 1 Dec 2026 | "fundamentally improve the economics of AI"; "copper and optical connectivity solutions" | c203, c204 | Chapters 4, 6, ending |

With c21, c22 and c113 that is eleven written rows. None of them names xAI.
Also new: sales by year (c211 to c214) and "6.9 times in two years" (c215); Oracle's links longer than 7 metres (c216, reported); designs before chips (c217 reported; c218 and c219 filed).

## The 1 December 2026 call: what exists (tried again 30 Dec 2026)
- **Official recording: exists, not heard.** Credo's event page and results page both link one webcast, `https://events.q4inc.com/attendee/413791327`. It opens only after a registration in a person's name; I did not register.
- **Official transcript: none found.** Credo's event list and financial-reports list carry no transcript file for any quarter. The SEC list of Credo's filings since 15 November shows the results 8-K and the 10-Q and no transcript; an SEC full-text search for one gives 0 hits.
- **Third-party transcripts:** the three already saved agree on the xAI words. Quartr's public page has a summary, no audio.
- So c04, c05, c06, c121 and c123 stay "according to transcripts of the call". One registration by Albert would settle it.

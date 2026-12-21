Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: a4d05e6
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: d751a517b5a4
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3o, round 15 (fact-checker, fresh context, 18 Dec 2026)

Fact integrity: PASS

Read from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-18_fact_3o). What is new is `visuals/hook_page.py` (the opening's 13 shots). I checked every number, date, label and name that page draws against claims.yaml and the saved sources. I also looked at the rendered contact sheet (WORK/opening-test-contact.jpg, 0-28 s). The cards on screen match the code. Script and ledger are unchanged since round 14 (fact_diff: 0 gone, 0 new; LEDGER-CHANGED PASS). For full scope, I re-opened the hook rows and every quoted phrase in its saved source.

## Findings
None of the findings is REAL. All are labelled below.

1. safe-but-noted. hook_page.py `records` shot, stamp "FROM THEIR OWN RECORDS" (script line 8 note). The script says "Its own filings, with NASA's and the FAA's records". The SEC filings are SpaceX's own. The NASA and FAA documents are those agencies' records, and NASA SP-2014-617 is a published history. "Their own" can be read as "each source's own", so it is not wrong, but it is loose. If it is ever reworded: "FILINGS AND RECORDS" or "THE RECORDS THEMSELVES". No change needed for this round.
2. safe-but-noted. hook_page.py defines a shot `steps` ("AT EACH STEP / SINCE ITS FIRST DAYS") that is not in the SHOTS list, so it is never drawn (the contact sheet confirms this). It holds no fact. If it is ever switched on, it matches the spoken line 9.
3. cosmetic. The hook_page.py docstring and the NUMBER_HOLDS comment still say "ESTIMATED timings" next to "fitted 18 Dec 2026 to voice/hook_durs.json". This affects timing only, not facts.
4. cosmetic. fact_diff "SOURCES QUOTES NOT IN THE SCRIPT" has two Sources notes whose "spoken" wording has drifted from the narration. Ch. 6 says "SpaceX counted 1.7" but the script says "SpaceX reported 1.7 gigawatts". Ch. 5 says "In late June it also sold bonds" but the script says "eleven days after the share sale closed, it also sold bonds". The facts underneath are the same: the release gives 1.7 GW at 30 Sep 2026, and 15 Jun + 11 days = 26 Jun. Only the Sources notes are out of date. Bring the two notes in line with the spoken words at the next edit.

Findings: 4

## Items
Hook page (on screen), each checked in the saved source:

| On screen | Row / source | Check | Mark |
|---|---|---|---|
| "SpaceX" wordmark (our lettering) | name | n/a | SOURCED |
| THREE MONTHS TO / SEPTEMBER 2026; SPACEX · JULY TO SEPTEMBER 2026 | c71, c51; Q3 release columns "Three Months Ended September 30, 2026"; 10-Q: fiscal year ends 31 Dec | The quarter in the viewer's terms matches the fiscal period | SOURCED |
| $19.6 BILLION, SPENT ON BUILDING, red bar | c71; ex99-1 Capex "Total $19,593" (line 178) | 19.593 rounds to 19.6; "building" = capital spending (Sources line, Hook) | SOURCED |
| $14.6 BILLION, TAKEN IN FROM CUSTOMERS / TAKEN IN, yellow bar | c51; "Total $14,575" (line 85), "Revenues of $14.6 billion" | Rounds correctly; same wording as the spoken "took in from customers" | SOURCED |
| LESS THAN SPENT; SPENT MORE THAN IT TOOK IN; $19.6B / $14.6B bars | c71 vs c51 | 19,593 > 14,575; bars at 26 and 32 px per $1bn, ratio 19.6 : 14.6, to scale | SOURCED |
| Source: SpaceX Q3 2026 results release, 20 Oct 2026 | 8-K: "Press Release Dated October 20, 2026" | Date is right | SOURCED |
| KWAJALEIN ATOLL / MARCH 2006 | c03; FAA 2Q 2006: "On March 25 ... from Kwajalein Atoll in the Pacific Ocean" | Month and year only, as the c03 note requires | SOURCED |
| ABOUT 30 SECONDS / AFTER LIFT-OFF; stopwatch to 30; FAILED | c03: "failed approximately 30 seconds into its initial launch attempt" | "after lift-off" is a fair paraphrase; "about" is kept | SOURCED |
| Source: FAA, 2Q 2006 launch report | "Second Quarter 2006 Quarterly Launch Report" | Matches | SOURCED |
| SEC FILINGS / NASA / FAA cards; FROM THEIR OWN RECORDS | Hook Sources line | See finding 1 | SOURCED (noted) |
| WHO HAS PAID FOR SPACEX?; AND WHAT IS IT BUILDING?; WHAT IS IT BUILDING WITH ALL THAT MONEY? | questions, no claim | n/a | n/a |
| Corner cards SPENT ON BUILDING $19.6 BILLION / TAKEN IN $14.6 BILLION | c71, c51 | Same as above | SOURCED |

Spoken text, full scope (unchanged since round 14). Quotes re-found word for word in the saved sources:
- "I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it" (NASA SP-2014-617, lines 5431-5433)
- "to be paid in increments upon successful milestone completion" (SP-2014-617, line 5380-5382; the line break is only in the text extraction)
- "what many deemed impossible", "We expect to begin deploying our orbital AI compute satellites as early as 2028", "to fund our growth strategy" (424B4)
- "unable to reach agreement on price and other terms" (8-K, 7 Dec 2026)

The FAA "first successful orbital flight" wording is in the FAA 2008 Year in Review. Contract check: 87 of 87 spoken numbers are in the ledger, all 6 quotes match, and every own row (c62-c125) was worked out again and passed. The 12 amounts written in words that the tool flagged are counts of named things in the same sentence ("three businesses", "two stages", "nine months" = January-September), not figures. The fact_diff on-screen check shows no card left behind after a rewrite.

## Tool runs
- ai_tells (round 15): KNOWN-WRONG list is empty, and SAME FACT TWICE (F29) is empty. Two N10 hits ("by the end of November that year", "renting ... Anthropic") have the year given in the sentence or the one before, so they are acceptable. Style counts are not fact issues.
- fact_diff: 0 gone, 0 new. The Sources lines that changed are the ch. 5 Anthropic wording and the draft 3o note, both intended. Two SOURCES-QUOTES WARNs (finding 4). No stale on-screen text.
- contract_check (stage script): 0 FAIL, 3 WARN. The WARNs are the words-as-amounts list (read above), voice names (not a fact matter) and SCREEN-CHANGED, which this review answers.
- facts_check: "no saved pulls" in research/data. That is expected: this video rests on research/sources/ text files, and I opened every row I used there.

Suggestion: have fact_diff list each on-screen string in hook_page.py and spec.py next to the claims row whose value it shows, the way contract_check does for spoken numbers, so a screen-only round can tick each card mechanically.

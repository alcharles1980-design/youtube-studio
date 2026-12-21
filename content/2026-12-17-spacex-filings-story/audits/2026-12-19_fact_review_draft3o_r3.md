Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: cc8e300
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: a6661ef4914b
Scope: full

# Fact review, 2026-12-17-spacex-filings-story, draft 3o, round 16 (fact-checker, fresh context, 19 Dec 2026)

Fact integrity: PASS

I read from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-19_fact_3o). I read learning/agents/fact-checker.md first. Script and ledger are unchanged since round 15 (fact_diff: 0 gone, 0 new; LEDGER-CHANGED PASS). spec.py is byte-identical to the round-15 frozen copy. Only visuals/hook_page.py changed (diffed against /tmp/review/..._2026-12-18_fact_3o).

The changes are:
- word-timed shot starts;
- one bar scale (32 px per $1bn, still 19.6 : 14.6);
- the old "gap" and "failed" shots folded into "taken" and "thirty";
- a new tag ITS FIRST ROCKET;
- in the records shot, THE PAPER TRAIL and FOLLOW THE MONEY instead of FROM THEIR OWN RECORDS;
- the `steps` shot, now drawn, with four stones: 2002 PRIVATE MONEY, 2006 NASA DEAL, 2008 FIRST ORBIT, 2026 SHARE SALE.

I opened the saved source for every stone and for every number on the page. I also checked the contact sheet WORK/opening-test-contact.jpg (0-28 s): what is on screen matches the code.

## Findings
None of the findings is REAL.

1. safe-but-noted. In the steps shot, the stone "2008 FIRST ORBIT" (c06) sits on a path under "WHO HAS PAID FOR SPACEX? / AT EACH STEP". The other three stones are sources of money, but this one is a milestone. The fact is right: NASA SP-2014-617 l.5053-5057 says "the Falcon 1's first successful launch occurred on September 28, 2008", and the FAA 2008 Year in Review table reads "28-Sep-08 Falcon 1 Flight 4 LEO Success". Still, a viewer could read it as a payer. If every stone should be a payer, use "2008 NASA CARGO DEAL" (c12/c13, 23 Dec 2008, already spoken in ch. 2). No change is needed for facts.
2. safe-but-noted. The stone "2002 PRIVATE MONEY" rests on c129, a Regulation D notice. The saved EDGAR list l.11 reads "2002-08-19 | REGDEX | ... paper". A notice shows that a private sale was made, but not how much money or from whom. The stone keeps to that because it shows no amount. It matches the spoken line "Before any NASA money, there was private money", which already passed.
3. safe-but-noted. The steps source line "Sources: SEC filings; NASA; SpaceX 424B4" names "NASA" without the document. The rows are c09 and c06, both from NASA SP-2014-617. "NASA SP-2014-617" would match the other cards. The share sale's close (15 Jun 2026) is in the 8-K (c37), and its 2026 date is also in the 424B4, so the label is enough.
4. cosmetic. Two of the script's bracket notes no longer match the screen. The Hook line 3 note still says "stamp FROM THEIR OWN RECORDS", but the screen now shows THE PAPER TRAIL / FOLLOW THE MONEY. The line 4 note does not mention the stepping-stone path, and it describes corner art as "the rocket and the counter", while the screen shows the $19.6 / $14.6 figure cards. Nothing on screen contradicts a source. Bring the notes in line at the next script edit. This also settles round-15 finding 1 on screen.
5. cosmetic. In hook_page.py, the comment above `steps` is dated "20 Dec 2026", but this review runs on 19 Dec 2026. This is a code comment only and is never shown.
6. cosmetic (carried from round 15, finding 4). The fact_diff "SOURCES QUOTES NOT IN THE SCRIPT" check gives two WARNs, for ch. 6 "SpaceX counted 1.7" and ch. 5 "In late June it also sold bonds". These Sources notes have drifted from the spoken wording, which is "reported 1.7 gigawatts" and "eleven days after the share sale closed". The facts are the same: 1.7 GW at 30 Sep 2026, and 15 Jun + 11 days = 26 Jun (c37, c45).

Findings: 6

## Items
Hook page (on screen):

| On screen | Row / saved source | Check | Mark |
|---|---|---|---|
| THREE MONTHS TO / SEPTEMBER 2026; SPACEX · JULY TO SEPTEMBER 2026 | c71, c51; Q3 release "Three Months Ended" (ex99-1 l.48); 10-Q balance sheets at 30 Sep 2026 / 31 Dec 2025 (l.92) | The fiscal year is the calendar year, so the quarter in the viewer's terms is right | SOURCED |
| $19.6 BILLION, SPENT ON BUILDING, SPENT | c71; ex99-1 l.178 "$19,593" | Rounds to 19.6 | SOURCED |
| $14.6 BILLION, TAKEN IN FROM CUSTOMERS / TAKEN IN | c51; ex99-1 l.85 "$14,575" | Rounds to 14.6 | SOURCED |
| SPENT MORE / THAN IT TOOK IN; bars to scale | c71 > c51 | 32 px per $1bn for both bars | SOURCED |
| Source: SpaceX Q3 2026 results release, 20 Oct 2026 | ex99-1 l.692, 8-K of 20 Oct 2026 | Date matches | SOURCED |
| MARCH 2006, KWAJALEIN ATOLL | c03; FAA 2Q 2006 l.120 "from Kwajalein Atoll in the Pacific"; table l.1151 3/25/2006 | Month and year only, as c03's note requires | SOURCED |
| ITS FIRST ROCKET (new) | c03 "initial launch attempt"; c06 says "Its first rocket was Falcon 1" | N20: a first for SpaceX itself; no other level applies | SOURCED |
| FAILED; ABOUT 30 SECONDS / AFTER LIFT-OFF; ring to 30 | c03 "failed approximately 30 seconds into its initial launch attempt" | "about" is kept | SOURCED |
| SEC FILINGS / NASA / FAA document cards | Hook Sources line | Matches the spoken "Its own filings, with NASA's and the FAA's records" | SOURCED |
| THE PAPER TRAIL; FOLLOW THE MONEY (new) | Spoken "let us follow the money" | A label with no fact in it | n/a |
| WHO HAS PAID FOR SPACEX?; AT EACH STEP / SINCE ITS FIRST DAYS | The spoken question | No claim | n/a |
| 2002 PRIVATE MONEY (new) | c129; EDGAR list l.11 2002-08-19 REGDEX | See finding 2 | SOURCED |
| 2006 NASA DEAL (new) | c09; SP-2014-617 l.2898-2901 "On August 18, 2006, SpaceX and RpK signed the first funded Space Act Agreements" | Year matches | SOURCED |
| 2008 FIRST ORBIT (new) | c06; SP-2014-617 l.5053-5057; FAA 2008 YIR l.198 | See finding 1 | SOURCED |
| 2026 SHARE SALE (new) | c37; 8-K l.79 "On June 15, 2026, the Company completed its IPO of 638,888,888 shares"; 424B4 l.12 | Year matches | SOURCED |
| Sources: SEC filings; NASA; SpaceX 424B4 | c129, c09, c06, c37 | See finding 3 | THIN (safe-but-noted) |
| Corner cards $19.6 BILLION / $14.6 BILLION; WHAT IS IT BUILDING WITH ALL THAT MONEY? | c71, c51 | Same as above | SOURCED |

The counter frames at 4 s ($18.9) and 8 s ($10.6) are the counters still climbing. The voice says the figure as each counter lands (fitted word times 3.68-5.14 s and 8.24-9.06 s), so these frames are not facts shown.

Spoken text and spec.py, full scope (both unchanged since round 15):
- I re-read every Hook and Sources row used above in its saved file.
- I confirmed the six quotes word for word in round 15's locations. contract_check also gives QUOTES PASS 6/6.
- 87 of 87 spoken numbers have a ledger row.
- Every `own` row from c62 to c125 was worked out again and passed in the tool. I re-did c112 by hand: (18,674/10,387)^0.5 − 1 = 34.1%.
- The 12 "amounts in words" are counts of things named in the same sentence, not figures.
- No accusation words are used.

## Tool runs
- ai_tells (round 16): the KNOWN-WRONG list is empty. SAME FACT TWICE (F29) is empty. Two N10 hits ("Anthropic" sentence, "by the end of November that year") have their year in context. The style counts are not fact matters.
- fact_diff: 0 gone, 0 new. The changed Sources lines are the intended ch. 5 Anthropic wording and the draft 3o note. There are 2 SOURCES-QUOTES WARNs (finding 6). The on-screen check found no stale card.
- contract_check (stage script): 0 FAIL, 3 WARN. The WARNs are:
  - amounts in words (read above);
  - voice names (not a fact matter);
  - SCREEN-CHANGED, which this review answers.
- facts_check: "no saved pulls" in research/data. This is expected, because the video rests on research/sources/*.txt, which I opened for every row I used.

Suggestion: have contract_check read the claims-row ids written in hook_page.py/spec.py comments beside each on-screen label (e.g. "2002 PRIVATE MONEY = c129") and check that the year or number on the label appears in that row's as_of or value, so a screen-only round can tick each card mechanically.

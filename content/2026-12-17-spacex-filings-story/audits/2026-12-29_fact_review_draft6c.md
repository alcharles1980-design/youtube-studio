Script sha: 903679a63023
Claims sha: a6e28bd56491
Revision: 016cb7a3
Claims blob: 7267b093541e35ecd217ce66f6190cf43062d98c
Spoken sha: 59e1f6b2a239
Screen sha: 8a06f656909f
Scope: changed-lines of 2026-12-28_fact_review_draft5d_r7.md

Fact integrity: PASS

No REAL finding. The one REAL finding of draft 6b (p26) is fixed, and the fixes brought in no new error. Scope: the ten changed paragraphs in the script, their claims rows and their Sources lines. The pictures (`visuals/`) are being rebuilt and were not judged; they need their own review. I also reviewed draft 6b, so this is a second look by the same reviewer. For text unchanged since 6b I rely on that round's checks of the original pages.

## Findings

1. **Safe-but-noted. c03 note:** it now says both "Local date may be 24 March" and, correctly, that 24 March is the US date and 25 March the island date. Delete the older sentence. The script is right: "March 2006" and "the morning after" (US date).
2. **Safe-but-noted. c211 note:** it cites SpaceNews ("I think we won't take SpaceX public for quite a long time") with no link or saved copy. Add https://spacenews.com/?p=40224. The spoken words are true under both versions.
3. **Safe-but-noted. p20 Sources line, "the bang was a sonic boom":** the added quote covers only the standing rocket. The boom is in the same saved file: "the sonic boom almost exactly coincided with the touchdown point". Add those words.
4. **Safe-but-noted. p47, before upload:** AP reports SpaceX hopes to launch the next Starship around the end of January. Re-check c236 and the small print "NEITHER HALF REPORTED AS FLOWN AGAIN BY 28 DEC 2026" on upload day.

Findings: 4
REAL: 0

### The nine findings of draft 6b

| 6b finding | Now | Result |
|---|---|---|
| 1 REAL, p26 "could now pay for the rest" | "could now help pay for the rest of SpaceX"; MEANS line in the picture note changed too; c29 on the Sources line | Fixed. Starlink's 2025 profit of $4,423M covers part of the $7,012M the rockets and AI lost, and it agrees with p34 |
| 2, p35 quote | Only "for quite a long time" is quoted, aloud and on the card | Fixed |
| 3, p14 "six years later" | "in 2014" | Fixed; aired 30 March 2014 |
| 4, p14 "game over" beside the 2008 staff note | Attributed; card keeps 2014 | Accepted |
| 5, $100 million | c230 records the Space.com figure | Fixed |
| 6, launch date | US and island dates added to c03 | Fixed, but see note 1 |
| 7, p20 card date | "DECEMBER 2015" | Fixed |
| 8, p47 both halves in the tower at once | Two scenes, one after the other | Fixed in the note |
| 9, THIN Sources lines | p6, p14, p20, p35, p47 now quote the words; each added quote is in its saved file | Fixed, but see note 3 |

## Items

| Line | Checked | Mark |
|---|---|---|
| p6 greenhouse, Russia, rocket prices | CBS transcript, 21 July 2019: small greenhouse, "too expensive", trips in 2001 and early 2002, then the decision to build a rocket company | SOURCED |
| p6 founded 14 March 2002 | 424B4, "founded and incorporated" | SOURCED |
| p6 "turn a large fortune into a small one" | US Senate record, 5 May 2004; exact | SOURCED |
| p8 fuel leak | FAA 2Q 2006, "thought to have been caused by" | SOURCED |
| p8 "come hell or high water, we are going to make this work" | His statement, 25 March 2006, on Kimbal Musk's blog; exact | SOURCED |
| p13 second and third failures | FAA 2Q 2007 and 2008 Year in Review | SOURCED |
| p13 "For my part, I will never give up and I mean never" | Staff note, 2 Aug 2008; exact | SOURCED |
| p14 about $100 million, his estimate | Spaceflight Now, 28 Sept 2008 | SOURCED |
| p14 "would have been absolutely game over" | 60 Minutes, 30 March 2014, on a fourth failure; exact | SOURCED |
| p14 more relief than joy; orbit 28 Sept 2008 | "much more relief than elation"; NASA for the date | SOURCED |
| p17 $1.6bn, 12 flights, 23 Dec 2008 | NASA SP-2014-617 | SOURCED |
| p17 "couldn't even hold the phone", "I love you guys" | 60 Minutes, 2014, on NASA's call; exact | SOURCED |
| p20 six months after losing a cargo flight | NASA OIG, 28 June 2015; landing in late December | SOURCED |
| p20 "many had deemed impossible" | 424B4; said as SpaceX's claim | SOURCED |
| p20 "thought at first that it had exploded" | Transcript of his call with reporters; exact | SOURCED |
| p20 ran outside; sonic boom; still standing | Same transcript | SOURCED, note 3 |
| p22 "help fund a city on Mars" | GeekWire, talk of 16 Jan 2015; exact; an aim, not a result | SOURCED |
| p26 $4.4bn, above all rocket sales | 424B4: $4,423M against $4,086M | SOURCED |
| p26 "could now help pay for the rest" | c29, c216 | SOURCED |
| p35 "for quite a long time", not before regular Mars flights | GeekWire: "But not before then"; exact | SOURCED |
| p35 "Eleven years on, the plan had changed" | January 2015 to June 2026; neutral reading | OK |
| p35 $85.7bn, 4.6 years of sales | Unchanged since draft 5d, which passed | SOURCED |
| p47 both halves caught, December 2026 | SpacePolicyOnline; AP agreed in the last round. No "first" is claimed | SOURCED |
| p47 "the fundamental breakthrough needed to make life multiplanetary" | His post, 22 Dec 2026; its subject is "Reusability", as the script says; exact | SOURCED |

The other 52 spoken paragraphs are identical to draft 5d, which passed.

## Tool runs

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are empty.
- fact_diff (against 6b): 1 gone, 2 new, all intended: the shorter p35 quote and "2014".
- contract_check: 0 FAIL, 17 WARN. I reopened the three changed rows (c29, c207, c211). Seven founder rows the script speaks rest on second-best sources; I accept them for these words.
- facts_check: no saved data pulls, so nothing to compare.

**Facts: PASS**

1. Done: fact review of draft 6c; this file only.
2. Checks run: four attached outputs read; every quote in the ten paragraphs, and each quote added to Sources, matched to its saved file.
3. Open doubts: none that affect the spoken words.
4. For the next stage: notes 1 to 3 are ledger and Sources tidying and change the shas; the rebuilt pictures need their own review.
5. Definition of done met: yes for script, ledger and Sources.
6. Suggestion: below.

Suggestion: have contract_check warn when a ledger note names another publication's wording but the row has no link or saved copy for it (NEW; c211 and SpaceNews).

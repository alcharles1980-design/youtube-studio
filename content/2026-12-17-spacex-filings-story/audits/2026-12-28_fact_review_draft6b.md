Script sha: e919a792daab
Claims sha: 7eef7e4e5af0
Revision: ade8a25a
Claims blob: c02fd2f01d7075724b9bf231483f603378193e3a
Spoken sha: 2db7da291326
Screen sha: d3a0d730b447
Scope: changed-lines of 2026-12-28_fact_review_draft5d_r7.md

Fact integrity: FAIL

One REAL finding, a single sentence in p26. Every Musk quote matches its saved source word for word. The web was used only to test the saved sources, as the caller allowed.

## Findings

1. **REAL (OVERCLAIM, N1, N13). p26, script line 40:** "The satellites that were meant to help pay for Mars could now pay for the rest of SpaceX."
   - The ledger says otherwise. Starlink's 2025 operating profit was $4,423M (c29). The rockets lost $657M (c27) and AI lost $6,355M (c31), $7,012M together. The group lost $2,589M (c26).
   - The script says so too: p34, "Starlink's whole profit couldn't cover that."
   - The Sources line gives only c216, which backs the Mars half. Nothing backs the second half.
   - Rewrite: "The satellites that were meant to help pay for Mars could now help pay for the rest of SpaceX." Add c29 to its Sources line.
   - Same fix on screen: the p26 line "MEANS: STARLINK CAN PAY FOR THE REST", `visuals/panels.py` line 445, and the SCENES.yaml card p26.2.1.
2. **Safe-but-noted, fix with 1. p35, line 51:** "We won't take SpaceX public for quite a long time". GeekWire's transcript has exactly this. SpaceNews, reporting the same talk, prints "I think we won't take SpaceX public for quite a long time". I could not hear the video, so which is right is open. The hedge matters in a passage about a changed plan (R5). Wording true under both: Musk had also said SpaceX would not go public "for quite a long time", and not before regular flights to Mars. Change the card too.
3. **Safe-but-noted. p14, line 24:** "six years later". September 2008 to 30 March 2014 is five and a half years. Better: "he told the American network CBS in 2014".
4. **Safe-but-noted. p14, "game over":** attributed and dated, so it stands. But the staff note quoted in p13 also says SpaceX had "more than sufficient funding on hand" to keep launching. Keep the 2014 date on the card.
5. **Safe-but-noted. p14, $100 million of his own:** Spaceflight Now and The Christian Science Monitor both support it. Space.com, on the same news conference, gives about $100 million as the cost of developing and testing the rocket, three failures included. Keep "by his own estimate"; add the difference to c230.
6. **Safe-but-noted. p8, "the morning after":** true by US date. Space.com puts lift-off at 5:30 pm EST on 24 March 2006; the statement is dated 25 March. The FAA dates the launch 25 March (island date); c03's note has the two dates the wrong way round.
7. **Safe-but-noted. p20 card, "TO REPORTERS, 22 DECEMBER 2015":** that is the transcript's publication date. The Space Review says the call came shortly after the 21 December flight. Use "DECEMBER 2015".
8. **Safe-but-noted. p47 picture note:** both halves "back in its arms" at once. The catches were about 22 hours apart (AP); no source I read shows both held together. Show them one after the other.
9. **Safe-but-noted (THIN Sources lines, N15).** The facts are in the saved files, but the line quotes other words:
   - p6 greenhouse and rocket price (c228 quotes only the Russia trip)
   - p14 relief (c215 quotes the "monkey" line; the words are "much more relief than elation")
   - p20 ran outside, sonic boom, still standing (c213)
   - p35 the Mars condition (c211)
   - p47 card dates 21 and 22 December (c236; AP and Engadget confirm them)

Findings: 9
REAL: 1

## Items

| Line | Checked | Mark |
|---|---|---|
| p6 greenhouse, Russia | CBS 2019: greenhouse plan, US rockets too expensive, trips in 2001 and early 2002, then the decision to build a rocket company. "So" is his own link | SOURCED, note 9 |
| p6 "turn a large fortune into a small one" | Senate record, 5 May 2004; exact; "to" sits outside the quote | SOURCED |
| p6 founding; p8 fuel leak; p17 contract | 424B4; FAA 2Q 2006; NASA | SOURCED |
| p8 "come hell or high water..." | His statement in full on Kimbal Musk's blog; exact | SOURCED, note 6 |
| p13 "never give up..." | Full note, posted 2 Aug 2008 PDT; Universe Today confirms it went to employees; exact | SOURCED |
| p14 $100 million | Spaceflight Now, 28 Sep 2008 | SOURCED, note 5 |
| p14 "would have been absolutely game over" | 60 Minutes, 30 Mar 2014; about a fourth failure; exact | SOURCED, notes 3, 4 |
| p14 relief, 28 Sep 2008 | Spaceflight Now; NASA | SOURCED, note 9 |
| p17 phone, "I love you guys" | 60 Minutes, 2014; about NASA's call that week; exact | SOURCED |
| p20 cargo flight lost | NASA OIG: 28 June 2015; just under six months before | SOURCED |
| p20 "thought at first that it had exploded" | Transcript: he ran out, the boom coincided with touchdown, he went back in and saw it standing; exact | SOURCED, notes 7, 9 |
| p22 "help fund a city on Mars" | GeekWire; SpaceNews has the same phrase and the date, 16 Jan 2015; an aim, and the card says so | SOURCED |
| p26 $4.4bn, above rocket sales | 424B4: 4,423 against 4,086 | SOURCED |
| p26 last sentence | Finding 1 | OVERCLAIM |
| p35 same talk, Mars condition | GeekWire: regular Mars flights "might be a good time to go public. But not before then" | SOURCED, note 2 |
| p47 both halves caught | SpacePolicyOnline; AP. No "first" claimed aloud | SOURCED, note 8 |
| p47 "the fundamental breakthrough..." | His post of 22 Dec 2026: the subject is "Reusability", as the script says; exact | SOURCED |

The other 52 spoken paragraphs are identical to draft 5d (I compared all 62). The p28 picture note also changed (adds "2023-25"; correct).

Second-best sources: spaceflightnow.com and geekwire.com refused my requests (403), so I used the saved excerpts for those pages. I reopened the CBS, Senate, blog, mailing-list and SpacePolicyOnline pages; the wording matches.

Re-check c236 just before upload: AP says SpaceX hopes to fly again around the end of January.

## Tool runs

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are empty.
- fact_diff: 0 gone, 44 new, all in the ten changed paragraphs. It flags the p26.2.1 card; see finding 1.
- contract_check: 0 FAIL, 17 WARN. 14 quotations match the ledger.
- facts_check: no saved data pulls, so nothing to compare.

**Fix first**

1. Done: fact review of draft 6b, changed paragraphs; this file only.
2. Checks run: four attached outputs read; saved sources opened.
3. Open doubts: "I think" in the 2015 quote (finding 2).
4. For the next stage: finding 1 needs a script and a screen edit; do 2, 3 and 7 in the same pass.
5. Definition of done met: yes for the review; the script is not ready to voice.
6. Suggestion: below.

Suggestion: have contract_check warn when a changed sentence says one business "can pay for" or "covers" another and its Sources line holds no profit or loss row (N13).

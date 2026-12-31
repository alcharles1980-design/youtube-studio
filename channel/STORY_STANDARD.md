# The story standard: tell it through the person (RULES R27; Albert's standing standard since 29 Dec 2026)

Albert, 29 Dec 2026: "the story telling approach made all the difference and so did the quotes".
All his words: `memory/CORRECTIONS.md`.

**The model film:** SpaceX v6 (`content/2026-12-17-spacex-filings-story/script.md`, draft 6c, commit 48a26c05). Paragraph numbers below are that draft's. Everything below is ours, read off that film; only the words quoted above are Albert's.

**v7 (Albert, 31 Dec 2026: "V7 is great") tells it the same way:** the same story and the same founder quotes as v6, with four paragraphs corrected (p39, p51, p56, p60). The paragraph numbers below hold; the times shifted by up to 8 seconds.

## Who
- A company or person story: its founder or lead person (`metadata.json` "lead").
- Any other type (ours): the lead person, or the people it happened to.

## What to do
1. **Quotes.** The lead's own words, spoken and on screen. v6 speaks 11 in 10 paragraphs: at 1:28, 1:55, 3:09, 3:25, 4:10, 4:55, 5:26, 8:37, 12:52 and 13:50 of about 17 minutes. Longest stretch without one: 4:15 (698 words, in the chapters that are mostly figures). One other voice from inside the company (p12) adds to the lead's and does not count for theirs.
2. **Say who, when and where** in plain speech before or around the words: "Two years later, he told the US Senate", "The morning after", "that same day" (to his staff), "he told the American network CBS in 2014", "Back in January 2015 ... in Seattle". A later look back is said as one, with its year.
3. **Turning points are scenes:** what was at stake, what went wrong, what was decided, what came of it. Failures are told, not skipped.
4. **The money story hangs on the person:** each change of who pays is a moment in their life (own money at p7 and p14, the call that brought the NASA contract at p17, what the satellites were meant to pay for at p22, the change of mind about selling shares at p35).
5. **Opening and ending.** v6 opens on a number, then the first failure, with no quote.
   The first quote comes at 1:28. The ending answers the opening question and starts with the founder.
   Keep both; a quote sooner is welcome, within the opening rules.
6. **On screen:** the words written across a drawn scene of that moment.
   v6 does this for every Musk quote but one: p49 shows "Musk:" on a painted portrait, no date or setting. Do not copy that one.
   Name, setting and date under them; not a card on white.
   No likeness invented for the moment. A look-back keeps its later date on screen.
7. **Never invented:** exact words from a dated source we hold.
   If there are none, the outline says so and who speaks instead.

## Three examples to copy
- **p14, the fourth launch.** Stake: the company. Wrong: three failures. Decided: try again with his own money. Outcome: orbit. His words say what a fourth failure would have meant, dated 2014 as a look back.
- **p17, the NASA call.** The fact (date, sum, flights) first, then how it felt to him, in his words.
- **p35, going public.** His 2015 words set against what happened eleven years later, with no verdict on him.

## What a check holds (videos dated 29 Dec 2026 or later, types A and B)
`contract_check.py` STORY (`pipeline/qa/story_check.py`).
- FAIL: fewer than 6 paragraphs with a spoken quote of the lead.
- FAIL: none in the first 320 words (about two minutes).
- FAIL: more than 900 words (about 5.5 minutes) without one.
- FAIL: a spoken quote with no dated ledger row.
- WARN instead of the first three: `outline.md` has "No usable words: <why>" and "Speaks instead: <who>".

The limits are ours. v6 measures 10, word 238 and 698; NVIDIA 10, 41 and 735; SpaceX v5 had 1.
Only a reader can judge the rest: the cold review and the viewer test ask.

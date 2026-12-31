# Handoff: source-researcher to story-editor (30 Dec 2026)
1. **Done:** `claims.yaml` (236 rows: 198 primary, 14 secondary, 24 our own sums; 198 of the 212 sourced rows, 93 percent, are primary), 42 saved sources and one SEC data pull in `research/`, `research/research.md` (corrections to the scout). 78 web calls of 80, 0 money.
2. **Checks run:** `quote_ground.py` 0 FAIL, 3 WARN (91.8355, 87.7706 and 3,155.2 million are the exact figures behind a rounded or longer quote); `xbrl_match.py` 0 FAIL; `evidence_check.py` 0 FAIL; `facts.py check` PASS; `contract_check.py --stage script`: every CLAIMS sum agrees; 2 FAIL are not the ledger's (STORY: `metadata.json` type and lead; R14: the outline table). `safety_check.py`: 1 FAIL, the empty script template.
3. **Open doubts:** the lists "Could not be verified" and "Title" below.
4. **For the next stage:** everything below. Set `metadata.json` "lead" to "Matt Murphy" (the ledger's spelling).
5. **Definition of done met:** yes for the ledger. No outline exists yet, so rows cover what the story could need, not a finished plan. The Sources section of `script.md` waits for a script.
6. **Suggestion:** NEW: `data/SOURCES.md` could say that SEC pages answer a client that names itself and refuse one that does not (403, then 200, 30 Dec 2026), and that companies file call transcripts as Form 425 during a merger: a primary source for spoken words.

## The 10 strongest true scenes
1. **Stage in Taipei, 2 June 2026.** Murphy calls Marvell "the Switzerland of the industry"; a minute later Huang runs on: "The next trillion-dollar company" (c240, c21, c22). Then the nearest thing to an answer to the title: "you don't have to buy everything from us. Just buy something from us" (c16).
2. **The competitor list.** On 25 February 2026 Nvidia's annual report names Marvell as a competitor in networking; on 11 March Marvell's names Nvidia; on 31 March Nvidia pays it 2 billion dollars (c23, c24, c01, c02).
3. **First week, July 2016.** The team shows Murphy its big win: a chip in Barbie's house. "So we decided to bet the whole future of Marvell on it" (c131, c133, c136). The 2015 Hello Barbie release can be shown (c132).
4. **Both ends of one deal.** Nvidia also put 2 billion into Lumentum; now Marvell wants to buy Lumentum, and Nvidia votes on both sides on 9 February 2027 (c37, c38, c42, c45, c47, c50, c52).
5. **Leaving a sure thing.** "needed me more than Maxim needed me", "I bet on myself" (c129, c130).
6. **The board room, December 2016 to November 2017.** One slide, four targets; then Cavium for 85 percent of what Marvell was worth: "a huge huge risk" (c138, c144 to c147).
7. **The kitchen table, 1995.** Savings and her parents' money; chips by Christmas; no customer; Dai rings directory information; Seagate says yes (c93, c94, c97 to c100).
8. **1 April 2016.** The board ends the founders' employment; eleven weeks later (20 June) they wish the new man well (c115, c116, c120). With c113 and c114.
9. **Google's paper, 18 August 2026.** A right to buy 59 million shares, earned 500 million dollars of purchases at a time: 120 billion to fill it (c63 to c67, c73, c74).
10. **The second bet meets the market, 2 December 2026.** "The market reacted fairly negatively to the deal"; "I don't think there's any sense in waiting"; the share halved in about three weeks (c203, c204, c198). Close: "but you never know" (c239).

The bill for the bet, for any chapter: five years of losses in a row, 2.68 billion dollars (c163, always with c246), then a profit that was mostly one sale (c164, c165).

## What the titles must be able to prove
**"Nvidia Invested $2 Billion in Marvell. Why?"** The first half is solid: cash, paid, 31 March 2026, new preferred shares, both companies' own documents (c01 to c11). **"Why?" is the weak half: neither company has stated why the money was needed.** The release explains the partnership, not the cheque. What can be proved: what they agreed to do (c10, c12, c13), Huang's words about customers who build their own chips (c16, c17), Marvell's board saying it brings business (c26). What is a reading, to be said as one: Nvidia earns even where its main chips are replaced (c28). Say plainly that nobody has published the reason.
- Do not carry Lumentum's purchase commitment over to Marvell (c39): the Marvell papers state none.
- "Nvidia owns 21.8 million Marvell shares" is wrong: preferred shares, unconverted at 31 October (c09).

**"Marvell: The 10-Year Bet That Won Google".** Three limits. Marvell makes chips that attach to Google's system; Broadcom has the agreement for the TPU itself (c61, c62). The filing says "expanded partnership", so Google was a customer before. Google need not buy (c67), and nothing had vested at 31 October (c72). Say the first one early.

## Could not be verified
- 53 quotes from recordings: NOT YET HEARD. Each has `recording_check` with the minute. First: c16 (the caption names no speaker), c129 to c131, c136, c102 (rough captions), c79 (press only, no filed transcript of the 27 August call).
- How the 91.84 dollar price was set; whether the antitrust waiting period has ended; what the 2 billion was spent on.
- Any statement by Google. Alphabet's, Amazon's and Nvidia's latest 10-Qs do not name Marvell.
- Who "Customer A" and the third warrant holder are (c230, c84): never guess.
- The Dreamhouse chip in a 2016 document; the text of the "job that nobody wanted" note.
- "R&D up every single year": the filings show one small fall (c244). Do not use.
- The December 2026 export act and the news about Nvidia around it: press headlines seen, no official text read, no row. It is live: compliance should look before the script names it.
- The founders' early years rest on one good article (IEEE Spectrum, 2010) and Marvell's and Berkeley's pages. No document holds their first sale.

## What expires when
| Day | What | Rows |
|---|---|---|
| 10 Jan 2027 | US export rule text (our guard: a suspended rule may return) | c255 |
| 30 Jan 2027 | our guard for sums at the 15 December share price | c32 to c34, c76, c168, c199 |
| **9 Feb 2027** | **both votes on Lumentum**; every row about the deal | c40 to c52, c194 to c202 |
| 24 Feb 2027 | Nvidia's next annual report (guard): is Marvell still on the list? | c23 |
| **about 5 March 2027** | **Marvell's next results, day not announced** (last year 5 March; guard 1 March): all latest-quarter, year and forecast rows | 74 rows carry a date; see `stale_after` |
| late April to May 2027 | next proxy: his pay | c243 |

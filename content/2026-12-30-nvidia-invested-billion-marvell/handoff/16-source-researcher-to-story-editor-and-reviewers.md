# Handoff: source-researcher to story-editor (two files), then cold-reviewer and fact-checker (31 Dec 2026, after draft 7)
1. **Done:** all 44 rows and the 9 new rows (c306 to c314) of `drafts/says_proposed_draft7.yaml` read against their sources and applied; none sent back. 295 rows, 245 primary (83 percent). `script.md` untouched.
   - c307: confirmed. The filing's column heads put 5,437 employees under January 30, 2016; heads and row are saved in `research/sources/marvell-2019-03-28-10k-employees-excerpt.txt`.
   - Cold finding-17: c81's quote now holds the vesting words (about 3.9 million of the 4,180,683 shares vest on purchases).
   - Cold finding-11, the Barbie link: NOT supported, it stays out. Marvell's 8-Ks of 29 May 2019 (0001193125-19-158945) and 6 December 2019 (0001193125-19-308318) say the sale to NXP covered its "Wi-Fi and Bluetooth technology portfolios and related assets"; neither names the MW300 chip, Mattel or Barbie.
   - Avera: spoken under c305 (10-K); c301 (captions, NOT CONFIRMED) is no longer spoken.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 21 WARN; `safety_check.py` 0 FAIL, 12 WARN; `facts.py check` PASS; `precheck.py --stage script`: run on the commit that adds this note. `claims_sweep.py`: 5 lines, all hold, as answered in handoff 15.
3. **Open doubts:** c302 is a reading of "those decisions" (scale-in products). c308: on the January 2017 count the cut would be one in five; the card names the base. The podcast rows are unheard.
4. **For the next stage:** story-editor, three lines still say 14 times:
   - `brief.md` line 34: "  - 240 steps x $500 million = $120 billion of purchases by 29 January 2033 to earn Google's whole right apart from a small time-based part: spread evenly, about $18 billion a year, more than twice Marvell's sales in the year to 31 January 2026 (c73, c309, c310, c311). Chapter 5."
   - `outline.md` line 79, last cell: "500 million dollars (c66) · 120 billion dollars by the end of January 2033 (c73, OURS; c309) · about 18 billion a year (c310, OURS)"
   - `outline.md` line 135: "4. **Our sum on screen:** 240 x 500 million = **120 billion dollars** by 29 January 2033 (c73, c309); spread evenly, **about 18 billion a year** (c310), **more than twice** all Marvell's sales in the year to 31 January 2026 (c311). A ceiling to fill the right, not an order: Google's purchases are "discretionary" (c67). Do not say nobody has done this sum."
5. **Definition of done met:** yes, except the unheard podcast rows.
6. **Suggestion:** none.

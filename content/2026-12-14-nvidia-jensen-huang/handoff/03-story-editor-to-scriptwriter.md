# Handoff: story-editor to scriptwriter (14 Dec 2026)

1. **Done:** `outline.md` written for title A ("Jensen Huang's Three Bets: How NVIDIA Grew 31 Times"), angle (a). It has a 30-second cold open, 6 chapters and an ending, about 15 minutes. The spine is "one kind of chip, three buyers (gamers, programmers, data centres), each bet paid for before it paid". It is built only from `claims.yaml`, with a row id beside every number. The `structure` block of `metadata.json` is filled in: A, 1-company-stories.md v1, big_number, now_then_back, 6 chapters, twist 42%, answer_callback, 15 min, one planned change. Two boxes in `status.md` section 2 are ticked. The fresh-agent outline read is still open.
2. **Checks run:** none by command, because this agent has no shell. By hand: every id cited in outline.md exists in claims.yaml, and its figure matches the row's `fact`. Chapter 5 cites only `sensitive: true` rows plus c149, which is asked to be marked sensitive. The metadata block was checked against `pipeline/research/structure_study.py ours_problems` (type letter, codebook words, blueprint file, integer version and chapters, non-empty change and formula). Run `python3 tests/check_repo.py` and `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script` before writing.
3. **Open doubts:**
   - The planned change differs from the brief. The brief and research.md named "a what-the-filings-say chapter" or "a two-sides chapter". Both are beats blueprint 1 already has (its "now" and "other side"), so I recorded the money-picture move instead. The showrunner or Albert may overrule.
   - The "twist" and "history parallel" beats are kept with ledger-based content (the 2012 contest; NVIDIA's own 1997). This is noted in outline.md and not counted as a change.
   - Ten rows are asked of the source-researcher at the end of outline.md. Four matter most:
     - item 1: what a GPU does (the mechanism)
     - items 3 and 4: who buys and what a data-centre order contains
     - item 5: profit for six chart years
   - Neither of the "two things to watch" has a date in any filing (c153; the fiscal 2027 10-K). Say so in the script rather than inventing one.
   - `status.md`'s heading and `metadata.json`'s `title` still carry the dropped "$40,000" title. Those belong to the showrunner and packager.
4. **For the next stage:**
   - **Words that may not appear (unsourced):** "$40,000", "$200", "30 days from going out of business", the Denny's month or booth, and the plaque story.
   - **Crayon's figures and devices that may not appear:** its unsourced figures ("$500 million", Sega's "$5 million", "one month of payroll", "1 million units in four months", "$20 million every hour", "1992"), its analogies ("smart employee" and "10,000 interns", "cheap supercomputer") and its Sega-trip scene (R9).
   - **Never say the CUDA years' losses were caused by CUDA.** No row says so, and they overlap the 2008-09 downturn.
   - **Fiscal years:** NVIDIA's fiscal year ends in late January, so say "fiscal 2026, the year to January 2026" the first time. The 1995 and 1997 figures are calendar years. Do not show the 13,331 transition figure.
   - **Customers:** never name c84's two customers, and never link them to the cloud companies in c167.
   - **Chapter 5 must stay one block.** No word of November goes in the cold open, chapter 4's last line or the ending. Chapter 6 has a second bridge line for when chapter 5 is cut. Use the filings' status words only ("the board said" for "lack of candor"), give both dates where the 10-Q and the press release differ, and include no private-life detail.
   - **Title A's "Jensen Huang's" bets** rest on c02 (CEO since the start). Do not say he alone decided a bet.
   - **Word budget:** a split by chapter is at the end of outline.md's checks.
5. **Definition of done met:** No, but the outline is handed over anyway. Every chapter has its turn, bridge line and last-line picture, the original angle is stated in one line, and every number carries an id. Two things are still open: the fresh-agent outline read, which the showrunner must run before the script starts, and the asked rows (items 1-8). Without those rows the script must use the fallbacks the outline names.

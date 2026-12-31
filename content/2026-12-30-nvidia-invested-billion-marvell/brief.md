# Brief: Nvidia Invested $2 Billion in Marvell. Why?

Filled in 30 Dec 2026 by the story-editor, after script draft 3 and its first reviews (late: the brief should come before the outline). Where the outline and draft 3 differ, this page follows draft 3 and says so.

**Albert's direction, his words** (`memory/APPROVALS.md`, `memory/DECISIONS.md`): "2. Mrvl" (30 Dec 2026, 20:43 ET, naming the company). "1. Yes 2. Yes b is good" (21:05 ET, answering: go ahead with Marvell on the Matt Murphy angle, and lead with the title "Nvidia Invested $2 Billion in Marvell. Why?"). "2. Ok" (21:55 ET, to the second title, "Marvell: The 10-Year Bet Behind Its Google Deal").

- **Type and blueprint:** A company story · `channel/blueprints/1-company-stories.md`, version 1. Evidence block read (30 Dec 2026): it began as 2 hit videos, grade D. The 21 Dec 2026 comparison (9 breakout, 11 ordinary videos) leaves one lead, the big-number hook (6 of 9 against 3 of 10), still grade D. Nothing in it is proven: the beats are guesses to test.
- **Codebook words** (as in `metadata.json`): hook_type `big_number`; order `now_then_back`; ending_type `answer_callback`; 7 chapters; main turn planned at 50%.
- **One planned change from the blueprint:** the first spoken sentence carries the big number, by 0:03.
- **Format:** Long, 16:9. Planned 16:04 (outline). Draft 3 is 2,846 spoken words, about 16:45 at 170 words a minute (scriptwriter's estimate; nothing recorded yet).
- **The one question it answers:** Why would Nvidia put $2 billion into a company its own annual report calls a competitor?
- **How far the answer goes:** the announcement gives the cash no reason (c11), but Jensen Huang was asked on CNBC the same morning and answered: an expansion of Nvidia's ecosystem, and "We want to have a stake in that future" (c273 to c276). The film gives that as his public account, then three readings called ours. It never says "the real reason". This replaces the outline's older line that neither company has said why.
- **The person the story is told through** (RULES R27; `metadata.json` "lead"): Matt Murphy, chairman and chief executive of Marvell, named to the job on 20 June 2016. His dated words, all with rows in `claims.yaml` and saved in `research/sources/`:
  - Computex keynote, Taipei, 2 June 2026, Marvell's own video: checked against the recording by speech recognition, not by a human ear.
  - CNBC, "Squawk on the Street", 31 March 2026 (c277): checked the same way.
  - Earnings call, 1 December 2026, and UBS conference, 2 December 2026: checked against transcripts Marvell filed with the SEC.
  - Podcast A Bit Personal, published 20 February 2026 (c129, c130, c138, c145, c146, c247, c248): captions only, NOT confirmed. Reported speech with the podcast named, never in quotation marks. Hearing them is owed by the source-researcher.
- **Viewer:** the adult with a salary, a bank account and a phone, who has never had money explained without jargon (`channel/voice.md`). They know Nvidia's name and probably not Marvell's.

**After watching, the viewer can explain:**
1. Why did Nvidia put $2 billion into a competitor, by its own boss's account, and what did it get for the money?
2. How does Google's right to buy Marvell shares work, and what would Google have to do to earn all of it?
3. What could go wrong with Matt Murphy's bet on data centres?

Where draft 3 answers them: 1 in chapter 4 and the Payoff; 2 in chapter 5; 3 in chapter 7. These replace the outline's three proposed lines. Rewording them after a viewer test makes that test out of date.

- **Why now / evidence it works** (`research/2026-12-30_marvell-topic/research.md`, 30 Dec 2026): Nvidia's money (31 March), Google's share right (18 August), the Lumentum deal (1 November) and a record quarter (reported 1 December) all fell in 2026; both shareholder votes on Lumentum are due 9 February 2027.
  - **Verdict: demand for Marvell alone is small.** YouTube search interest on one scale: NVIDIA 20.0, Marvell 0.0 (too low to measure). The video needs the famous names around it, so Nvidia leads the title. Expect no breakout from search.
  - **Top rivals, with multiple of the channel's normal:** [Better Buy: Marvell or Broadcom?](https://youtu.be/0c-MflvThsA), Parkev Tatevosian, 47,190 views, 6.6 times; [The AI Company Nobody Understands, Marvell Explained](https://youtu.be/hu0Ew3NZXeE), Leo Cui, 40,345, 6.5 times. The faceless history nearest our shape, [The ENTIRE History of Marvell in 14 Minutes](https://youtu.be/k3oYue8P5Qg), Tycoon Takedown, had 47 views. The biggest video only about Marvell had 78,448 (1.2 times).
- **Original angle (what we add that others don't):** follow the shares. Murphy's ten-year bet was paid for partly in Marvell shares, and in 2026 a competitor bought in, Google got a right to earn shares by shopping, and Nvidia turned out to hold a stake on both sides of his next deal. Huang's own answer is set against the filings.
- **Our own data:** Marvell's net profit or loss and sales by year, pulled from SEC EDGAR with `python3 pipeline/facts/facts.py company MRVL --out content/2026-12-30-nvidia-invested-billion-marvell`. Kept in `research/data/edgar_MRVL.csv` (90 rows, with its manifest). Years the pull lacks are read by hand from the 10-Ks filed in March 2017 and March 2019 (saved excerpts). It becomes two charts in chapter 3: five years of losses, then sales by year from January 2015 to January 2026. May it be shown? Yes, with the filing named (manifest). Share prices: only figures printed in a company's own filing.
- **Our own analysis** (`kind: own` rows, shown step by step):
  - Main sum: Nvidia's 2,876,415 Lumentum shares x 4.5, plus up to 21,778,000 from its Marvell stake = up to about 34.7 million Marvell shares, for $4 billion paid, if the deal closes and both stakes are converted (c49, c50). Chapter 6.
  - 240 steps x $500 million = $120 billion of purchases by 29 January 2033 to earn Google's whole right apart from a small time-based part: spread evenly, about $18 billion a year, more than twice Marvell's sales in the year to 31 January 2026 (c73, c309, c310, c311). Chapter 5.
  - Five years of net losses add up to about $2.68 billion (c163). Chapter 3.
  - Nvidia's share of the votes, 15 December 2026: about 2.4 percent at Marvell, 3.1 percent at Lumentum (c45, c47). Chapter 6.
- **Our own research (optional):** none. No research-lab result and no study is used.
- **Two things the top videos got wrong, skipped or rushed (rule R4)** (three rival videos studied, from captions): (1) the share right Marvell gave Google, and what it costs, is in none of them · (2) the person is missing: Murphy gets one line in the best explainer, the history video quotes nobody, and the toy-house story and the 2016 bet in his own words are in none.
- **Do not claim as new:** the $120 billion; Futurum and Stocktwits print it too (c73 note). What we add is setting it against Marvell's sales.
- **Realistic AI footage?** Yes, to be safe: treat it as yes and tick YouTube's altered or synthetic content box, unless the finished pictures hold nothing realistic. No picture is made yet. `metadata.json` still says `contains_synthetic_media: false`; the art-director owes the final answer and the matching flag.
- **Budget:** $7.50 cap for the video (above $3 a run needs Albert's OK). Spent on the topic study: $0 (5 vidIQ plan credits). No later spend is recorded for this video in `status.md`; the main chat owes that line.

## Still open on 30 Dec 2026
- Script: draft 3 has not passed. Cold review 83 of 100 (pass is 85); fact review FAIL, 3 small repairs, none in the answer to the title (`audits/`). Owed by the scriptwriter, with the source-researcher for new rows.
- Outline: it still plans passages draft 3 cut, and the older "neither company has said why" line. Owed by the story-editor.
- Dates to check again on upload day: the votes on 9 February 2027 (c52) and Marvell's next results, no day announced as of 30 December 2026 (c245). Owed by the fact-checker.

## Facts and sources
The facts live in `claims.yaml` (the claims ledger), each with its source. This table is only for leads not yet checked.
| Fact / number | Source |
|---|---|
| China export rules said to have passed Congress, 21-22 Dec 2026: not verified, no row, not used | press only (topic study, section 8) |

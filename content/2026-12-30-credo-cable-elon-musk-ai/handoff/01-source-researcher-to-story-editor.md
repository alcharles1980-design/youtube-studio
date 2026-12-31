# Handoff: source-researcher to story-editor (30 Dec 2026)
1. **Done:** `claims.yaml` (184 rows: 116 primary, 46 secondary, 22 our own sums; 116 of the 162 sourced rows, 72 percent, are primary), 43 saved sources and one SEC data pull in `research/`. Boxes for the showrunner to tick (status section 1): own data pulled (`research/data/edgar_CRDO.csv`, `facts.py check` PASS); claims ledger started; R14 rows (section 8 of the ledger); R27 rows (45 dated Brennan quotes).
2. **Checks run:** `quote_ground.py` 0 FAIL, 1 WARN (c136 is the middle of a 645 to 655 range); `xbrl_match.py` 0 FAIL; `evidence_check.py` 0 FAIL; `contract_check.py --stage script`: every sum agrees, no CLAIMS failure; its 2 FAIL are yours (STORY: `metadata.json` type and lead; R14: the outline table). `safety_check.py`: 1 FAIL, the empty script template.
3. **Open doubts:** the list "Not confirmed" below.
4. **For the next stage:** everything below. Set `metadata.json` "lead" to "Bill Brennan" (the ledger's spelling).
5. **Definition of done met:** yes for the ledger. There is no outline yet, so rows cover what the story could need. The Sources section of `script.md` waits for a script.
6. **Suggestion:** NEW: check the company's own press-release feed for a name before relying on calls (Credo's Oct 2024 release named xAI; gate 1 missed it). `https://<investor site>/feed/PressRelease.svc/GetPressReleaseList` gives every release with its text on sites run by Q4.

## The xAI finding: the angle stands, with three limits
| What | Status | Row |
|---|---|---|
| xAI uses and vouches for Credo's 7 m cables | **Confirmed, primary:** Credo's release of 10 Oct 2024 quotes an engineer "at X, assisting xAI" | c01 to c03 |
| "xAI, the customer that you saw surge this quarter" (Brennan, 1 Dec 2026) | Company's words, **by transcript only**: three separate third-party transcripts agree; recording not heard | c04 |
| "approximately 50% of total revenue" from one customer | Same status. That sentence names nobody | c05 |
| 51% from "Customer A" | **Confirmed, primary (10-Q). Not named.** No Credo SEC filing contains "xAI" | c26 |
| Customer A is xAI | **Our joining** of c04 and c26. Neither company has written it | |
Say: "The filing calls it Customer A. On the call, Brennan named xAI as the customer that surged." Title B stands only with "in one quarter" said early. Title A is the safer one: c01, c02 and c18 carry it. Do not say all of Colossus runs on these cables; no source does.

## The strongest finds (ours; not seen in the rival videos read)
1. **Without that one customer, Credo grew about 18 percent in a year, not 101.5** (c49).
2. **In the same three months sales to everyone else fell about 23 percent** (c51); another customer went from about 158 to 65 million dollars (c52, c53). Fair side: c123, c124.
3. **One buyer's orders by quarter: 78, 43, 159, 148, 134, 275 million dollars** (c54 to c58, c45). The letters change between filings; the matching is in the notes. This is our chart. It also corrects the scout: the buyer was already 28 percent the quarter before, and 35 percent a year earlier.
4. **The owner of xAI bought a maker of light links in July 2026** (Mesh Optical, 249 million dollars, SpaceX 10-Q; c131). The filing does not say it will replace copper. No "because".
5. **"We generally do not obtain long-term commitments"** (c166) beside the 51 percent.

## Scenes, in order of strength
1. xAI's row of 18 racks, squeezed to 6; "If you can build seven-meter cables" (c12 to c18; primary for the numbers: c21 to c23, customer unnamed).
2. 14 February 2023: the largest customer cuts; sales fall 41 percent in three months; "Clearly, we're learning that things can change" (c101 to c111). Never name that customer.
3. "It didn't work"; then make the whole cable; "Sure, we were laughed at" (c90 to c93).
4. Oracle's buckets of dead light modules (c73).
5. 8 December 2026: Marvell, where all three men came from, launches its own cable, up to 12 metres claimed; 9 December, Brennan answers on stage (c126 to c128, c92).
6. Musk in Memphis "four days a week, night and day" (c179).

## Not confirmed
- **46 quotes from calls and talks rest on third-party transcripts**, every one marked in `recording_check`. The company replays ask for a registration in a person's name, which I did not do; YouTube refused the audio of two re-uploads. If Albert registers, hear c04, c05, c06 first. Until then: "according to transcripts of the call".
- Primary Brennan words, safe now: c21, c22, c113. Musk, Huang and Murphy: companies' own or SEC-filed transcripts, read, not heard.
- xAI's or Musk's own words about Credo or these cables: none found. How much of Colossus uses them: not on record.
- Five-day start and 99.9 percent uptime (c19, c20): the seller retelling Memphis staff.
- No filed figure for the fall in the share price in late 2026, so the 1,700 percent (c157) never stands alone.
- Amazon: whether it kept its shares.

## What expires when
| Day | What | Rows |
|---|---|---|
| 1 Feb 2027 (our guard) | SpaceX's next results | c178, c180, c181, c184 |
| **about 2 March 2027** (day not announced; guard 1 March) | **Credo's next results: is it still half?** | all rows with `stale_after: 2027-03-01` |
| 31 March 2027 | Marvell's own date for its cables | c128 |

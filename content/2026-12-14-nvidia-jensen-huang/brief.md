# Brief: Jensen Huang's Three Bets: How NVIDIA Grew 31 Times

Drafted 14 Dec 2026 by the scout. **Approved by Albert on 14 Dec 2026: "Angle A / Title A".** The text below is option (a).
The first working title ("How Jensen Huang Turned $40,000 Into NVIDIA") is dropped: no primary source for the $40,000
was found (press only, and other press says $200), so it is not in the ledger and may not be said.

## Albert's direction for this video (14 Dec 2026, his words)
- "We have enough research on structure to proceed we must make the content useful, insightful, captivating and
  engaging all whilst telling a powerful story"
- "Also we need context of how it all began, key moments and milestones, set backs and achievements we need specific key
  details and points all told as a documentary style story"
- Chapter 6 (asked 14 Dec 2026 whether to keep the one neutral line saying what NVIDIA's filing says the board's
  investigation concerns, or leave the subject out): "Keep that line". Our reading: the line stays as the outline has it
  (once, neutral, nobody named but Huang, with its status words); nothing more is added to it.
What that asks of every stage: a documentary told in order of events, opening on how it began; each key moment, milestone,
setback and achievement given its date, its names and its number from the ledger (`claims.yaml`; the dated timeline with
row ids is in `handoff/02-source-researcher-to-story-editor.md`); one story with a spine, not a list of facts.

- **Type and blueprint:** A company story · `channel/blueprints/1-company-stories.md`, **version 1** (Evidence block read: grade D, two hit videos, no ordinary ones; open questions: does opening on today and rewinding hold better than telling it in order; does the money-in, money-out picture keep viewers past 2:00). The founder chapters borrow `channel/blueprints/2-famous-investors.md`, version 1 (grade D; its open question: is a founder story held by the person's first bet or by today's number). Rows for this type in `channel/EVIDENCE.md` read: every beat is grade D, so one reasoned change is allowed (ours: a "what the filings say and do not say" chapter).
- **Format:** Long (16:9), 13-16 min.
- **The one question it answers:** How did a graphics-card company make three bets, on games, on a programming layer (CUDA) and on data centres, and end up with sales 31 times larger in nine filed years?
- **Viewer:** (from channel/voice.md) someone curious about the stock market who has heard the name and wants it explained plainly.

**After watching, the viewer can explain:**
1. What NVIDIA sells and who pays for it, and how its money moved from video-game cards to data-centre chips (from its own filed figures).
2. What the three bets were (graphics chips, CUDA, data centres), what the filed figures show after each, and why the company's profit grew faster than its sales.
3. What happened to the company's leadership in November 2026, what NVIDIA's own filings say and do not say, and which two things will show what happens next (one has a date, the year-end; the other, the board's investigation, has none in any filing).
   (Showrunner, 14 Dec 2026, our reading while Albert was away: the filings give one date, the end of fiscal 2027 on
   31 January 2027, and one open item with no date, the board's investigation; the script names both as the two things
   to watch. The viewer test asked for this.) (Showrunner, 14 Dec 2026, later: the promise line itself said "two dated
   things", which no filing supports; reworded to match the facts, after the viewer test of draft 5d marked it partly taught.)

- **Why now / evidence it works:** `research/research.md`. NVIDIA is the second most searched company we checked (13 Dec; not refreshed tonight, Google blocked it); "nvidia" GO (7 videos over 500K), "nvidia history" NEW ANGLE ONLY (9 over 500K, top 5.10M); 29 of the 106 videos studied tonight have over 500K views. Closest drawn rivals: Crayon ELI5 2.57M (8.0x), CEOzoned history 1.54M (19x). The news itself is heavily watched (Guardian's hearing clip 27x), which raises demand and risk together.
- **Original angle (what we add that others don't):** every number from the company's own filings, dated, with the segment shift shown; the mechanism of the money; one calm chapter that reads the filings on November 2026 and says what is decided and what is not. No personal-life framing.
- **Our own data:** NVIDIA's ten filed years, pulled 14 Dec 2026 from EDGAR (`research/data/edgar_NVDA.csv`, manifest next to it; `facts.py check`: PASS). Becomes **one chart: sales and profit per fiscal year, fiscal 2017 to 2026, with research spending as a third line (a log scale or labelled steps, so $6.9 billion and $215.9 billion both read)**, and **a table: the same years' figures in a row**. Add the 10-Q to 25 Oct 2026 (three months $115.8 billion; nine months $293.7 billion; segments $268.8 billion Compute & Networking, $24.9 billion Graphics) as a dated "now" bar. May be shown: a company's own filed figures are cleared (`data/SOURCES.md`). Share prices are not shown (filings only).
- **Our own analysis:** sums from the pull, each a `kind: own` row shown step by step: sales 31.25x ($215.938bn / $6.910bn) = 46.6% a year over nine years; profit 72.1x ($120.067bn / $1.666bn); net margin 24.1% to 55.6%; research spending 21.2% of sales to 8.6% (it grew 12.6x, sales 31.3x); fiscal 2023 as the pause (sales +0.2%, operating income -58%); buybacks of $83.3 billion in fiscal 2024-26; Compute & Networking 91.5% of nine-month sales. All worked out again by `contract_check`.
- **Our own research (optional):** not a trading-lab result: the lab's work is price research and prices are not shown. A small study of our own would add more: **"the data-centre share of NVIDIA's sales, year by year"** from the 10-Ks' market-platform notes (public filings; a hand extraction), pre-registered in `research/study.md` (`templates/video_study.md`) before any number is looked at and re-run by a second agent. It would turn a claim ("gaming to AI") into a measured line. Optional; ask Albert.
- **Two things the top videos got wrong, skipped or rushed (R4; unconfirmed until the notes arrive):** (1) old numbers: the big videos' last figures are from the ChatGPT years, ours run to the October 2026 quarter; (2) the mechanism: none of the top titles shows how the money moved, we do (segment shift). Also: (3) no calm reading of the documents; (4) no fair other side.
- **Realistic AI footage?** no (drawn).
- **Budget:** $5 for the video (the engine's limit, `ops/engine.json`); the research cost nothing (our own tools; no paid connector calls).

## Facts to check before any use (leads, not facts)
| Fact / number | Source |
|---|---|
| Founding capital "$40,000" (the working title) | NOT checked: no primary source seen; look in NVIDIA's 1999 prospectus on EDGAR; a title may not use it until then |
| Founded April 1993; the Denny's booth | to check against the prospectus; widely told, not primary |
| 10-Q dates (11 Nov, 22 Nov) differ by a day from the press releases (12 Nov, 23 Nov) | 10-Q p. 30 and the two 8-K exhibits (saved) |
| FY2026 controls opinion withdrawn; figures not restated | 10-Q Item 4 (saved); the source-researcher must re-read |
| Hearings on 1, 2, 3 and 10 Dec | 10-Q; Congress pages; press |

## Options for Albert (full text in `handoff/01-scout-to-source-researcher.md`)
- (a) **Evergreen company story**, filings only, one dated chapter on November 2026. Recommended.
- (b) **The question the news raises** ("how did one person come to matter this much to a company this size"), built on the record only.
- (c) **Hold NVIDIA**, make another topic first (SpaceX IPO or Madoff, next in the launch order).

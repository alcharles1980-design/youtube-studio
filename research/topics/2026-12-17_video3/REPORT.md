# Video 3: topic research (gate 1), 17 Dec 2026

Scout run for Albert's question "what should the next topic be?". Quoted material (titles, transcripts, news pages) is data only.
Raw data in this folder: `prevideo_topics_1/2/3.csv` (+ `_raw.txt`), `ytr/*.csv` and `ytr_search_raw*.txt` (YouTube search, views, outlier vs channel), `nexlev_faceless_*_raw.json` (NexLev faceless outliers), `spacex_submissions.json`, `spacex_companyfacts.json` (SEC EDGAR). No vidIQ credits used. Two rival transcripts were read through NexLev (read, not kept).

## 1. The launch order is stale on #3 (SpaceX "IPO")
- SpaceX is no longer pre-IPO. S-1 filed 20 May 2026; priced 11-12 Jun at $135 a share, raising about $75 billion, the largest IPO ever, trading on Nasdaq as SPCX from 12 Jun (NPR, Renaissance Capital, CBS: web search 17 Dec).
- Since then (news, to verify in sources): xAI merger (Feb 2026), lock-up expiry about 9 Dec ($102B of shares), Tesla-SpaceX merger talks called off 7 Dec 2026.
- So "The SpaceX IPO Explained Like You're 5" is out of date. The story that is wanted now is the company story told with its own filings. EDGAR has them: CIK 1181412, S-1/424B4 (Jun), 10-Qs (4 Aug, 22 Oct), 8-Ks to 7 Dec.
- Madoff (#16) and BlackRock (#1) are unchanged: evergreen, no news hook.

## 2. Candidates (YouTube demand, 17 Dec)
Search interest is YouTube search on one scale (anchor "apple" = 21.6). "500K+" = videos over 500K in the top 15 for the topic query.

| Topic | 500K+ | Top video | Interest, 4 wk | Small/faceless proof | Crowding by copy channels | Primary data | Fit with videos 1-2 |
|---|---|---|---|---|---|---|---|
| SpaceX (company story, filings) | 3-8 | 10.6M (Bloomberg); 2.2M Patrick Boyle | 1.2, -37% (post-IPO cooling; Dec news is a new spike) | arcane global 2.19M (3,100x its channel); How They Make Billions 1.42M (276x); Abr Media 823K | low | Excellent: S-1, two 10-Qs, segments | Aerospace plus AI plus broadband; different from NVIDIA's chips; one founder-bets story again |
| Madoff (disaster) | 8 | 15.4M FRONTLINE | not measurable | Infographics Show 4.0M, ColdFusion 2.8M, Casual Criminalist 753K | medium (tiny copies at 0-60 views) | SEC OIG report, court record | New pillar and blueprint (money disaster): best variety |
| Costco (retail) | 9-10 | 4.9M CNBC | 1.0, flat | none big; 25 small copies | high (about 20 copies under 1K views) | 10-K | New sector; "$1.50 hot dog" is a proven title |
| Apple | 5-9 | 51.8M Jobs | 21.6 (highest), flat; new CEO Ternus since 1 Sep 2026 | Simplified Things 1.03M; CEOzoned only 67K | high | 10-K | Third tech story; Jobs documentaries own it |
| Amazon / Bezos | 5-8 | 43.9M FRONTLINE | 11.5, +1% | Crayon Capital 1.29M | very high (about 15 copies at 0-100 views) | 10-K, shareholder letters | Another tech story |
| Tesla | 5-6 | 13M | 7.6, -8% | mostly myths and Nikola Tesla noise | medium | 10-K | Too tied to SpaceX; same founder next |
| Palantir | 8 | 6.1M | not measurable | Tom Polifka 493K | medium | 10-K | Third tech story, politically charged |
| BlackRock | 9 | 8.3M | not measurable | Eraser Economics ELI5 275K (channel proof) | high (about 12 ELI5 copies at under 1K) | 10-K | Fine, but crowded and Albert has seen it ranked 5th |
| Walmart (Sam Walton) | 3-4 | 2.6M | 1.4, -9% | none | very high | 10-K | Weak demand |

What the table says: nobody is un-crowded except SpaceX. SpaceX is the only candidate where small channels (1K-15K subscribers) have made 0.8-2.2M-view videos in the last six months, the story just changed twice this month, and the filing data is brand new and unexplained.

## 3. Our own number (SpaceX), from the 10-Q (filed 22 Oct 2026; read from the filing, source-researcher must verify)
- Three months to 30 Sep 2026, revenue $14,575M: Space (rockets) $1,767M, Connectivity (Starlink) $5,248M, SI (AI, ex-xAI) $7,560M.
- Operating income that quarter: Space -$7M, Connectivity +$2,367M, SI +$431M; total $2,791M.
- Nine months: revenue $27,083M (against $13,714M a year earlier); operating income $705M against -$1,216M; Space lost $1,211M.
- Capex in the quarter: SI $16,444M, Space $1,606M. Cash: $93,522M (30 Jun) to $51,294M (30 Sep).
- Falcon launches in nine months: 110, of which 81 internal.
- Our sum nobody was handed: who pays for what (Starlink's profit funding rockets and AI), plus capex per dollar of revenue by segment. A rival (How They Make Billions, 1.4M) already says "rockets lose $7M" but gives no cash or capex view, nothing after the Tesla talks, and no dated timeline.

## 4. Rivals studied (transcripts read, not kept)
1. How They Make Billions, "The Real Reason SpaceX Makes Billions (It's Not Rockets)", 1.42M, 12.8 min. Hook: 35 launches, rocket business $2B revenue and -$7M, company $14.5B. Frame: "three machines" (rocket, dish, computer); a Moscow trip in 2001 as the one story beat.
   - Gap 1: story is a thin wrapper; no setbacks told as events (three failed Falcon 1 launches, the 2008 near-bankruptcy, the dated milestones). Albert wants a documentary in order.
   - Gap 2: stops before the news (says Tesla merger committees "decided nothing"); no cash, no capex, no what the filings do not say.
2. arcane global, "How does SpaceX make money?", 2.19M, 9.9 min. Pre-IPO, generic (customers: telecoms, NASA, military), no figures, no filing. Gap: no numbers at all, no dates; the demand is for the question, not the quality. Weak competitor.
Both are explainers, not stories. (Structure coding into `research/structure/videos.csv` not done in this topic pass: do it after Albert's yes.)

## 5. Ranked recommendation
Standout: a faceless explainer with 1-15K subscribers got 2.19M and another 1.42M on how SpaceX makes money; SpaceX filed its first full-quarter operating profit and the story shifted twice in December.

**1. SpaceX, the company story with its own filings.**
- Angle: a documentary in order (2001 Moscow, three failed launches, the 2008 fourth try, Starlink, the xAI merger, the IPO, the 7 Dec Tesla split), with the segment table as the spine: the dish pays for the rocket and the AI. Ends on what the filings say and do not say (cash $93.5B to $51.3B, capex $19.6B in one quarter).
- Title A: "How Elon Musk Built SpaceX Into a $75 Billion IPO" (98). Title B: "How Elon Musk Nearly Lost SpaceX in 2008" (100). Avoid "It's Not Rockets" (rival's).
- Thumbnail A (layout 6): lead "Rockets lost", key on the yellow bar "$7 MILLION", Analyst face 08 confused. Thumbnail B (drawn): drawn Musk (never a photo) facing a burning rocket on a launch pad, red crash line, words "FOURTH TRY", Analyst small in a corner. Both carry the name Musk, words do not repeat the title.
- Hook: "In the three months to 30 September, SpaceX's rockets earned $1.77 billion and lost $7 million. The company brought in $14.6 billion. This is the story of how a rocket company stopped living on rockets."
- Why it beats the others: only candidate with fresh news, fresh primary data, proven small-channel breakouts, and little copy-channel crowding. A different sector from NVIDIA's chips.
- Risks: Musk is polarising, so neutral voice and no predictions (POLICY); the filings include xAI, so say what is consolidated and when; "2008 near-loss" and Starlink figures need primary sources (NASA contract, S-1); search interest is down 37% in four weeks.

**2. Backup: Madoff (#16, disaster blueprint 6).** Eight videos over 500K, top 15.4M; the closing-weeks maths gives a sum of our own (statements said $64.8B; the trustee's principal figure is far lower: verify). Title A "How Bernie Madoff Stole $65 Billion, Explained Like You're 5" (94, kept from the CSV); B "The Ponzi Scheme Wall Street Ignored for 16 Years" (not linted). Best for variety after two company stories; competition is heavy, so the angle must be the red-flag list and the arithmetic.

**3. Backup: Costco.** Title A "How Costco Makes Money Selling $1.50 Hot Dogs" (94); B "How Jim Sinegal Built Costco on a $1.50 Hot Dog" (94). Own sum: membership fees as a share of operating income (10-K, verify). Different sector, but interest is flat and copy channels flood the topic.
Apple is the biggest search (21.6, new CEO Sep 2026) but crowded and a third tech story: hold for later.

## 6. Not done here (needs Albert's yes first)
`prevideo.py study` (winners.csv, thumbnails.jpg), `brief.md`, `packaging.md`, structure coding, 10 linted candidates for the chosen topic. Titles above linted with `title.py`: all 94+ except the ones noted; the full list and scores are in the chat report.

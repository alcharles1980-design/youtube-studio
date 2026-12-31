# Blueprint 1: Company stories (pillar A, a main pillar since 13 Dec 2026; the heading said "about 20% of videos" under the old mix)

R27 -> told through the founder: `channel/STORY_STANDARD.md` (contract_check, test_story_standard)

**Version:** 1 (14 Dec 2026: the first numbered version; the beats below are as written on 12-13 Dec).

## Evidence (14 Dec 2026; the grade and how it moves: `channel/EVIDENCE.md`)
- **Rests on 2 hit video(s)** watched on 12 Dec: Why Costco Went All in on Kirkland — a (The Wall Street Journal); BlackRock: The Conspiracies You Don’t (More Perfect Union). No ordinary videos were compared, and neither is a faceless explainer like ours. **Grade D:** examples, not a comparison.
- Coded twice on 14 Dec (`research/structure/videos.csv`; only fields both coders agreed on): opening big_number 2; order concept_by_concept 1; mechanism step_by_step 2; a fair other side no 2; figures sourced some 1, most 1. How these videos end could not be coded reliably.
- **Open questions to test on our own videos:** does opening on today and rewinding (now_then_back) hold better than telling it in order? Does the money-in, money-out picture before any history keep viewers past 2:00?
- **What is ours for this type** (our own data, our own sum): `channel/VALUE.md` section 2. Where each fact comes from and what may be shown: `data/SOURCES.md`.
- **Next:** the first full study: 18 company-story videos from four faceless channels, 7 breakouts and 11 ordinary (`research/structure/sample_A.csv`), as soon as transcripts can be read (`research/structure/README.md`).
- **21 Dec 2026: the first comparison is done** (`research/structure/findings_A.md`, commit 85e89c9e): 9 breakouts (the 7 above plus the two 12 Dec hits, which have no ordinary videos from their own channels) against 11 ordinary videos, coded twice, 17 of 17 fields reliable in that round (the 14 Dec round failed 4; pooled, 16 of 17: see the correction below). **Caveat:** both coders were the same model reading the same watch notes, so the agreement overstates how reliable the coding is. Five leads, each **grade D** in `channel/EVIDENCE.md` (rows 25-29); none passes its test (Fisher exact for counts, Mann-Whitney for medians; p 0.18 to 1.0), and views depend on topic, title and thumbnail first:
  - Evidence (21 Dec 2026): the hook opens on a big number in 6 of 9 breakouts against 3 of 10 ordinary videos (same four channels only: 4 of 7 against 3 of 10).
  - Evidence (21 Dec 2026): the first number is spoken at a median 3 s in breakouts against 6 s in ordinary videos.
  - Evidence (21 Dec 2026): the question is stated at a median 21 s against 30 s (this blueprint's promise beat is at 0:20).
  - Evidence (21 Dec 2026): a spoken roadmap in 3 of 9 breakouts against 1 of 11 ordinary videos; most videos of both kinds have none (EVIDENCE row 9 leans the other way).
  - Evidence (21 Dec 2026): more chapters, a median 6 against 4 (7 and 9 videos with chapters).
  - **Correction (21 Dec 2026, fresh review):** the chapters lead above is **withdrawn**: chapters failed the 14 Dec round (6/10) and pooled agree 21 of 28 (75%), under the 80% bar. The question-time lead stands (its field passes pooled, 24 of 28). Four leads remain, all D.
  - **Correction 2 (21 Dec 2026, second fresh review):** (a) the question-time field FAILED the 14 Dec round (6 of 10); it passes only pooled (24 of 28), and the stricter any-round rule would withdraw that lead too. (b) By the study's own lead rule (share gap of 30 points or more, or a median gap over twice the agreement tolerance), only the big-number hook is a LEAD; first-number time (3 s gap, tolerance 10 s), question time (9 s, tolerance 15 s) and roadmap (24 points) are DESCRIPTIONS, not leads. All stay grade D. The planned change rests on the big-number hook alone.
  - Not different: the mechanism is explained step by step in almost all (9 of 9, 9 of 11); both end by answering the opening question (7 of 8, 10 of 11); no direct advice and no early sponsor in any.
- **Planned change for the next company-story video (21 Dec 2026; one only):** the first spoken sentence carries the big number, said by 0:03 (the hook beat already opens on a number; this tightens it to the breakouts' median). Record it as `planned_change` in `metadata.json`. The beats and the version are unchanged: these are evidence lines, not new beats. Do not run EVIDENCE row 9's "no roadmap card" change on the same video.

**Goal:** the story behind a company people are talking about: how it got here, what could break it, what to watch next.
**Length:** 12-16 min. **Proven by:** Hedge Fund Explained "Wall Street Is Selling Tech Stocks. Here's Why." (1.3M views,
74x its channel), Crayon Capital "NVIDIA Explained Like You're 5" (2.4M), Casual Finance "The SpaceX IPO... It's Worse Than You Think" (1.7M).

## Picking the topic
- A household name in the news this week, or one everyone uses (Nvidia, Apple, Tesla, Costco, SpaceX, Boeing).
- Has a clear turning point: a crash, a scandal, an IPO, a boss leaving, a giant deal.
- Numbers exist in its filings (revenue, profit, debt, cash).
- Proof: a similar video beat its channel median 5x or more.

## Title formulas
- Ranked formulas and proven titles (13 Dec 2026): channel/CONTENT_GUIDE.md section 3; "Explained Like You're 5" and "The ENTIRE History of X in N Minutes" lead.
- [Company] Explained Like You're 5
- The [Company] IPO... It's Worse Than You Think
- Who Really Wanted [CEO] Out of [Company]
- Why Wall Street Is Selling [Company]. Here's Why.
- How [Company] Actually Makes Money

## Thumbnail
(Since 30 Dec 2026: the film's own look, `channel/PACKAGING.md` section 2; how a person is shown: same section; the look described below is history, the sentence on logos is not.)
Company logo (or its product; **until Albert decides otherwise, draw the name in our lettering or the product, not the logo: `channel/POLICY.md`, third read, point E**) + a drawn character of the boss with a clear emotion, or a bar chart that shocks
("SpaceX $1.75T" vs "Coca-Cola + McDonald's + Disney $0.91T"). Three words: "It's A Trap.", "WHO DID IT?"

## Hook options (first 20 s; example wording, every fact checked before use)
- The shock number now: "In six weeks, chip stocks lost more than 35% of their value."
- The comparison: "This one company is now worth more than Coca-Cola, McDonald's and Disney together."
- The mystery: "The man who built the company just walked away. Nobody has said why."

## Beat sheet (14 min)
| Time | Beat | What's on screen |
|---|---|---|
| 0:00 | Hook: the shock number today | Price chart dropping (only from figures a filing states, or once a price source is cleared: `data/SOURCES.md`; otherwise the number itself), big number |
| 0:20 | Promise: "how it got here, what went wrong, and the two numbers that decide what's next"; credibility ("from its own filings") | Three-item roadmap |
| 0:45 | The company in one picture: what it sells, who pays, how much it keeps | Money-in / money-out diagram |
| 2:00 | Chapter 1, the start: founder, first bet, the year | Drawn founder, timeline bar |
| 5:00 | Chapter 2, the rise: two or three turning points, each with a date and a number | Revenue chart with labels (a share-price chart only under the same condition) |
| 6:30 | Twist: the hidden risk ("Nvidia was partly lending its customers the money") | Loop diagram |
| 8:00 | Chapter 3, now: the problem or opportunity today, in numbers | Comparison bars |
| 11:00 | The other side: the best bull case vs the best bear case, fairly | Split screen |
| 12:30 | History parallel and payoff: who did this before (Cisco 2000) and the answer to the opening question | Past-vs-now chart |
| 13:30 | Two numbers to watch with dates (next earnings, one metric); comment question; disclaimer | Calendar card, end screen |

## Data and sources
SEC filings (10-K, 10-Q, 8-K via EDGAR), earnings releases, price history (lab data), named news reports.
**Since 14 Dec 2026:** pull the company's own yearly figures with `python3 pipeline/facts/facts.py company <TICKER> --out content/<folder>`. The lab's price data is for checking only and is **not shown on screen** until a source is cleared (`data/SOURCES.md`).
**14 Dec 2026.** Albert, 14 Dec 2026: "We can use results from our research lab, but we can also run our own research for the video and use that." Our reading of his answer on prices: a price is shown only when a company's own filing states it. How research results are used (ours, on trial): `data/SOURCES.md`, "Our own research".
Every figure dated; "reportedly" plus the source for anything not in a filing.

## Pitfalls
- Never "buy" or "sell" the stock; explain, don't advise.
- Reported claims (like a CEO's private warnings) must name the source.
- No real photos of executives: drawn characters only.
- Check share counts and splits before any per-share or valuation figure.

## Checklist
- [ ] Company is in the news or a household name, with a clear turning point
- [ ] Hook is a number from the last few weeks
- [ ] Money-in / money-out picture before any history
- [ ] Every turning point has a date and a number
- [ ] Hidden risk revealed as the twist
- [ ] Bull and bear case both stated fairly
- [ ] History parallel with a past-vs-now chart
- [ ] Ends with the next earnings date and one metric to watch
- [ ] All figures from filings or named sources, dated

# What every video must add: the value standard (Albert, 14 Dec 2026)

Albert: "We need to have a framework, a skeleton, but we need to also then add our own personalization and unique
content to make sure that we're adding relevant, verifiable, factual information, such as things that we can retrieve
from our various APIs on data, from the various sources that we have connected or we could have connected, and we need
to ensure that the content is actually very useful and helpful." And: "put this structure in place comprehensively so
that it's followed every time."

So every video has two halves, and neither is optional:
- **The skeleton:** the structure for its type (`channel/STRUCTURE.md`, the blueprint in `channel/blueprints/`). What
  the evidence says viewers of this kind of video stay for. How sure we are of each part: `channel/EVIDENCE.md`.
- **Ours:** the five things below. They are also what YouTube means by original, authentic insight (`channel/POLICY.md`).
This page adds to RULES R3, R4, R5 and R9; it replaces none of them.

## 1. The five things every video carries
| # | What | Where it is written down | How it is checked |
|---|---|---|---|
| 1 | **A promise kept.** Three things the viewer will be able to explain after watching, each one a question a viewer would really ask | `brief.md`, "After watching"; each has its chapter in `outline.md` | the viewer test (section 3) |
| 2 | **Our own data.** At least one chart, table or timeline built from figures we pulled ourselves from a primary source | `research/data/` with a manifest; ledger rows whose `saved` names the file (`data/SOURCES.md`) | `contract_check.py` VALUE; `facts.py check` |
| 3 | **Our own analysis.** At least one sum nobody handed us (a growth rate, a share, a before-and-after), shown step by step on screen and said as ours | `claims.yaml`, a row of `kind: own` with its `calc` | `contract_check.py` works it out again |
| 4 | **The mechanism, properly.** The core "how it works" in steps a newcomer can follow, and two things the top videos on the topic got wrong, skipped or rushed (rule R4) | `research/research.md` section 5; `outline.md` | cold review; the viewer test |
| 5 | **What to watch next.** Two dated things that will show how the story continues, from primary sources | the close; ledger rows with `as_of` and `stale_after` | fact check; the upload-day check (`channel/POLICY.md`, third read, B) |
Always, as before: sources on screen with dates (R3), both sides of anything contested (R5), never advice.
"One of each" is the starting bar (14 Dec 2026). Tune it after videos 2 and 3; never below one.

## 2. Where "ours" comes from, by type
| Type | Our own data usually is | Our own analysis usually is | Pull it with |
|---|---|---|---|
| A. Company story | ten years of the company's own filed figures: sales, profit, cash, debt, buybacks, research spending | how many times it grew and at what yearly rate; what share of sales becomes profit; where the cash went | `python3 pipeline/facts/facts.py company <TICKER> --out content/<folder>` |
| B. Founder or investor | their own letters and filings; what they owned and when (13F holdings are up to 45 days old: say so) | their record as a yearly rate; what one early stake became | EDGAR by hand; `facts.py company` for the companies they built |
| C. Money disaster | the court and regulator record: dates, sums, who lost what | the timeline; the size of the hole against what was claimed; how long the warning signs were public | court and regulator documents by hand (`data/SOURCES.md`) |
| M. Markets explained (extra) | one real series from the agency that makes it | a worked example with made-up people (`kind: example`), every assumption stated | `facts.py series ...` |
| E. Economy news (extra; blocked until a fast lane exists) | the official release itself | the same series, then against now | `facts.py series ...` |
Not yet available to show: share-price and index charts from a market-data service (a price a company's own filing states is fine), and results from Albert's research lab. Both are open
decisions of his (`data/SOURCES.md`).
**14 Dec 2026 (this replaces the sentence above).** Albert's words: on prices, "Can we use only figures a company's own
filing states are cleared?"; on research, "We can use results from our research lab, but we can also run our own
research for the video and use that." Our reading: prices on screen are only figures a company's own filing states;
our own research may be used. **Ours, on trial:** a kept research result (`kind: own` with `study`, `method`, `saved`)
counts as the video's own analysis for any type, and one kept result can be both the video's own data and its own
analysis. How: `data/SOURCES.md`, "Our own research"; `templates/video_study.md`.
**Later on 14 Dec 2026**, asked to confirm or change these handling rules, Albert answered: "Confirmed we can use what I said plus our research lab for specific data and content". They stand.

## 3. The viewer test: is it useful? (`pipeline/qa/value_review_prompt.md`)
A fresh agent that has never seen the video's files gets the spoken script and the brief's three "after watching"
lines, and must, from the script alone:
1. answer each of the three, quoting the lines that taught it;
2. name what in this script is ours (the data we pulled, the sum we did) and whether the script says so;
3. say in one sentence what a viewer would tell a friend afterwards;
4. list anything a careful viewer still could not explain, and anything said that they could not use or check.
**Pass:** all three answered, at least one thing that is ours named, nothing a viewer could mistake for advice. It runs
after the script cold review (gate 4), by the cold-reviewer in a fresh context. It adds a result beside the scorecard;
it does not change the 85 score.

## 4. What the checks enforce (`python3 pipeline/qa/contract_check.py content/<folder>`, VALUE lines)
- `brief.md` has its three "after watching" lines, and they are not placeholders.
- `claims.yaml` has at least one sum of our own: a `kind: own` row whose `calc` rests on sourced rows of the ledger
  (never on itself); in a markets explainer (type M or E in `metadata.json`) a worked example, `kind: example`, built
  from other rows also counts. And at least one row whose `saved` names a kept source: a file in the video's
  `research/sources/`, or a pull in `research/data/` whose manifest still matches it. Our own notes are not a source.
- What a check cannot judge: whether the three lines are good questions, and whether the sum is interesting. That is
  the viewer test's job and Albert's.
- At the script stage these are warnings (the work is still being done); **before a voice job or a render they are
  failures**, like a number with no row.

## 5. What this is not
- Not more facts for their own sake: a figure the viewer cannot use in the story is cut.
- Not advice: we show what happened and how it works; the viewer draws their own conclusion.
- Not data we may not show: a price chart from licensed data stays out until Albert has cleared a source.

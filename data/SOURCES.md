# Where our facts come from: the source catalogue (14 Dec 2026)

Albert, 14 Dec 2026: every video adds "relevant, verifiable, factual information, such as things that we can retrieve
from our various APIs on data, from the various sources that we have connected or we could have connected". This page
says, for each kind of fact, where it comes from, how we pull it, how the pull is kept so it can be checked again, and
**whether we may show it in a public, money-earning video**. The machine-readable list is `data/sources.yaml`.
What each video must do with these: `channel/VALUE.md`.

## The order of trust (rule R9, unchanged)
1. **Primary:** the company's, court's, regulator's or agency's own document or data. Pulled by us where a command exists.
2. **Secondary:** a named book or news report. Only where no primary source exists; the ledger says so.
3. **Never a source:** another channel's video, a wiki page, an AI's memory. They are leads to find the primary source.

## How a pull is kept
- **Data:** `python3 pipeline/facts/facts.py ...` writes a CSV and a manifest (source, link, time pulled, checksum) into
  the video's `research/data/`. A pull is never edited: pull again. `facts.py check content/<folder>` proves nothing changed.
- **A page or document:** its exact words (`quote`), its link (`url`) and the day it was read (`retrieved`) go in the
  ledger row; where this workspace can reach the page, a copy goes in `research/sources/` and the row's `saved` names it.
- The ledger row's `saved` points at the file. `pipeline/qa/contract_check.py` checks the file is there.

## The catalogue
| Kind of fact | Source | How | State (14 Dec 2026) | May we show it? |
|---|---|---|---|---|
| A US-listed company's yearly figures: sales, profit, assets, cash, debt, buybacks, market value | SEC EDGAR, the company's own filings (XBRL "company facts") | `python3 pipeline/facts/facts.py company NVDA --out content/<folder>` | **Built and tested** (NVIDIA, Berkshire): no key | **Yes**, naming the filing. The SEC says its own content and EDGAR public filings are free to access and reuse |
| What a company or its boss wrote: annual reports, shareholder letters, 8-K news, pay (proxy), big investors' holdings (13F, up to 45 days old), insider trades (Form 4), IPO papers (S-1) | SEC EDGAR full-text search and archives; the company's investor pages | read by hand; quote and link in the ledger | Reachable from this workspace; no command yet (build 13F and Form 4 readers when a video first needs them) | Yes, naming the document. Short quotes only |
| Fraud and collapse records: complaints, orders, judgments, indictments, examiner reports | SEC litigation releases, US Department of Justice releases, court dockets (CourtListener is free with a token; PACER is paid) | read by hand; quote and link | Not connected. **Could be connected:** a free CourtListener token | Yes, naming the document and its date. Say "alleged", "charged", "convicted" or "settled" exactly as the record does |
| US federal debt, interest cost, auctions | US Treasury Fiscal Data | `python3 pipeline/facts/facts.py series treasury:debt --out content/<folder>` | **Built and tested**: no key | Yes, crediting the Treasury (US government work) |
| Inflation, jobs, wages | US Bureau of Labor Statistics | `python3 pipeline/facts/facts.py series bls:CUUR0000SA0 ...` | **Built and run** (14 Dec 2026: CPI, 119 monthly rows, Jan 2017 to Nov 2026, no key). Without a key: 10 years a call and a small daily allowance, which ran out once that day. It reads a free key from `BLS_API_KEY` when one exists (20 years a call) and says which years a pull covers | Yes, crediting the BLS (US government work) |
| Interest rates, GDP, money supply and other economic series | The agency that makes each one (Federal Reserve Board, BEA, Census). FRED is the place to **find** them | by hand from the agency; `facts.py series fred:<id>` for finding and checking | FRED pull works, no key | **Check each series.** FRED's terms: some series belong to third parties (for example S&P's index levels) and need the owner's permission for anything but personal use; commercial use must credit FRED and the original source. So: show only a series the agency itself publishes, pulled from or credited to that agency |
| World figures: GDP by country, trade, population | World Bank, IMF, OECD | by hand | Reachable; not built | Check each one's licence before first use |
| What a company said on a date; earnings dates for "what to watch next" | The company's press release or investor page | read by hand; quote and link | Manual | Yes, naming the release |
| Context and colour: who said what, when | Named books and news reports | read by hand; exact quote, page or link | Manual | As a credited short quote. Secondary: the ledger warns |
| **Share prices and index levels** | **14 Dec 2026, Albert: "Can we use only figures a company's own filing states are cleared?" Our reading: yes, only those.** A price in a 10-K, a proxy statement or a prospectus is filing content: use it, naming the filing | filings by hand; the lab's price data for checking only | Our reading: no licensed source for price charts is bought for now (he can say otherwise). The lab's price data (Alpaca, Polygon) is licensed for our own use; their terms restrict passing it on or showing it publicly, as far as we could read them (second-hand, not legal advice). Index levels belong to the index's owner | **A filing's own figures: yes**, naming the filing (the pilot's GEICO chart from the 1995 proxy is this kind). **Vendor prices and index levels: no**, not as a chart and not as a table; use them to check a claim. A price move is said in words, with the filing or release as its source. Results worked out from prices (a count, an average, a percentage) are our own research: next row |
| **Our own research:** results from the quant research lab, and research run for a video | `quant-research-lab` (private); a study in the video's own folder | `python3 pipeline/facts/facts.py keep FILE --out content/<folder> --as research_lab` or `--as video_study` | **Yes (Albert, 14 Dec 2026): "We can use results from our research lab, but we can also run our own research for the video and use that."** It is the most original material we have and nobody can copy it | **Results and our own charts of results: yes.** Never the raw licensed price data behind them, never as advice. The five conditions are in "Our own research" below |
| What rival videos do, what people search for | NexLev (free plan: 50 calls a week across all tools), vidIQ (150 credits a cycle on the current plan; 100 left on 14 Dec 2026, refilled 13 Jan 2027; a transcript costs 5), yt-dlp list pages and Google Trends (free) | `yt-video-research` skill; `pipeline/research/structure_study.py` | Working within those limits | **Never a fact in a video.** Research only (rule R9) |

## Rules that come with the catalogue
1. A number goes on screen only if its catalogue row says we may show it, with the credit that row asks for.
2. A tag is not the truth. A company can file its whole sales under one tag and a part of them under another (Berkshire
   2025: $371.4 billion under one, $247.2 billion under the other), and can change tags between years. The tool takes
   one tag per series (sales: the largest figure filed for the newest year; every other label: the standard tag, so
   profit and equity are the shareholders' own, not the larger figure that also counts minority owners). It joins an
   older tag only where the two match, and prints a NOTE when it does, when two figures for one year differ, and when a
   series has a gap. Per-share figures are not adjusted for later splits. Compare one year with the filing's own statement
   before using a series, and never compare per-share figures across years as pulled.
3. Every pulled series used in a script has rows in `claims.yaml` whose `saved` names the file.
4. A new source gets a row here and in `data/sources.yaml` before its first use (`/new-feed`, `/new-integration`).
5. A deal between two parties is read on both sides (29 Dec 2026: the SpaceX film gave May terms from SpaceX's own
   prospectus; Anthropic's later prospectus of 26 Oct 2026 had new ones). Its row has `counterparty:` and
   `counterparty_checked: "<YYYY-MM-DD> <accession>"` (or `none files: <private, foreign or state body>`), at most 30 days old
   and never past `stale_after`. A finished deal says `counterparty: closed <date>`; a row that is no deal says `counterparty:
   "not a deal: <four words or more>"`, with `reviewed by <name>, <date>` where the fact reads as a deal (contract_check
   COUNTERPARTY: WARN, FAIL at upload for videos dated or fact-reviewed from 29 Dec 2026).

## Read on 14 Dec 2026
- SEC reuse and automated access: https://www.sec.gov/about/webmaster-frequently-asked-questions (10 requests a second at most; a contact in the User-Agent)
- FRED terms: https://fred.stlouisfed.org/legal/terms/ ; https://fred.stlouisfed.org/docs/api/terms_of_use.html
- Alpaca data terms, second-hand reading (a third party's notes on Alpaca's public terms): https://files.alpaca.markets/disclosures/library/TermsAndConditions.pdf is the document to read before any decision

## Our own research (Albert, 14 Dec 2026)
"We can use results from our research lab, but we can also run our own research for the video and use that."
The yes is Albert's. The five conditions below are how we keep it honest and safe; like the other additions of
13-14 Dec they are on trial until he confirms them (`channel/QUALITY_STANDARD.md` section 5).
**Later on 14 Dec 2026**, asked to "confirm or change the handling rules for our own research", Albert answered:
"Confirmed we can use what I said plus our research lab for specific data and content". We take that as his confirmation: the five conditions stand. Our reading of
"specific data": figures and results worked out in the lab. A market-data service's raw price series is still not
shown, because that is the service's licence and not a rule of ours that he can lift (condition 1).
1. **Results, never the raw data.** A count, an average, a percentage, our own chart of results. Not a market-data
   service's price series as a chart or a table (the decision on prices above).
2. **In the ledger.** Each figure is a `kind: own` row with `study` (which research), `method` (in plain words: what was
   counted, on what, over which period, how many cases), `as_of` and `saved`. The result file is kept with
   `python3 pipeline/facts/facts.py keep ...`; a lab result names its experiment (EXP-....) so anyone can find it in
   the lab's register.
3. **Said as what happened.** Past tense, with the period and the number of cases, and what it does not show. Never as
   a rule for the future and never as something the viewer should do (`channel/POLICY.md`: no advice).
4. **The honest verdict travels with it.** A lab result carries the lab's own class (A to E) in the `--source` line it is
   kept with, and the script says it accordingly: a result the lab filed as "no edge" or "inconclusive" is said as
   plainly as one that found something. We do not show half a result. Before 14 Dec this row read "only results the
   lab has graded" and "Albert's decision per use". His yes covers graded results. **A result the lab has not graded
   (much of its older work) still needs his yes for that use:** the tool keeps it only with "not graded (Albert yes
   YYYY-MM-DD)" in `--source`, and the script says it as one test, not as a finding.
5. **Research for a video is written down before it is run.** The question and the method go in the video's
   `research/study.md` (copy `templates/video_study.md`) before any result is looked at; a second agent runs it again
   before the script uses it. The kept result remembers a checksum of the question and method: change them afterwards
   and the contract check fails (a new question is a new study). Research that needs market data runs in the lab under the lab's own protocol and comes
   back as a lab result; research on public data we pulled ourselves (filings, Treasury, BLS) runs in the video's folder.

What a check can and cannot prove here: that a file was kept through `facts.py keep`, has not changed since, and that
its row names a study and a method. It cannot prove that the result came from the lab, that the experiment exists, or
that the figure is in the file. That is the fact-checker's job: open the kept file, find the figure, and read the
lab's register for the experiment.

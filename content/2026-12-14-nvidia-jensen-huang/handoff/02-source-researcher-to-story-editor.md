# Handoff: source-researcher to story-editor (14 Dec 2026)

1. **Done:** `claims.yaml` built for angle (a), title A ("Jensen Huang's Three Bets: How NVIDIA Grew 31 Times"), plus Albert's 03:09 addition (a dated documentary timeline). **169 rows, c01-c169: 140 primary (83%), 29 our own sums (kind: own, each `calc` worked out again by the check), 0 secondary, 0 examples.** Every row has a plain-words `fact:` line, `says: []`, `used_in: [outline]`. 39 rows carry `stale_after`: the 21 November 2026 rows (c142-c148, c150-c163; `sensitive: true`) on 2026-12-28, and 18 latest-year / 10-Q figures on 2027-02-15. The row count is above the 45-70 asked for. About 95 rows are single yearly figures kept so the charts and the ten-year and six-year totals can be worked out again by the check (sales, profit, research, buybacks, data-centre sales). Read the `fact` lines and skip those yearly rows. Kept sources added under `research/sources/` (about 0.7 MB new): the 1999 IPO prospectus (424B4, whole), the fiscal 2000 10-K405 (whole), extracts of the 10-Ks for fiscal 2003, 2007, 2008, 2010, 2012, 2016, 2017, 2019, 2021, 2024 and 2026, the Mellanox 8-K (2019), two NVIDIA blog posts (Denny's 2023; Huang's 2023 NTU speech) and the 2012 ImageNet paper's text. Each extract has the filing URL and accession at the top. `status.md` section 1 "Claims ledger started" is ticked with the counts.
2. **Checks run:** `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script` gave 0 FAIL, 2 WARN. Both warnings come from script.md still being the template: "the ledger covers only ['Hook']" and "0 of 0 spoken numbers". It also gave 29 "worked out again" passes and 3 VALUE passes. `python3 pipeline/facts/facts.py check ...` gave PASS (141 rows, unchanged). My own check found all 102 quotes in their saved copies (the 38 rows from the pull rest on `research/data/edgar_NVDA.csv` itself). The match ignores whitespace, and for six table rows also the cell separators. **The pull was compared with the 10-Ks' own statements** and matched to the million: sales for fiscal 2017 (6,910), 2023 (26,974) and 2026 (215,938); profit for 2017 (1,666), 2023 (4,368) and 2026 (120,067); research for 2017 (1,463) and 2026 (18,497); buybacks for 2017 (739) and 2026 (40,086); operating income for 2022 and 2023. About 31 SEC requests in all.
3. **Open doubts:**
   - **Could not source, so do not use:** the **"$40,000"** starting money. It is not in the prospectus or any NVIDIA page I found. Only press repeats it (Quartr; SCMP 2023), and other press says **"$200"** (Benzinga). This is a conflict with no primary source, so the old working title must not use it. Also unsourced: the month of the Denny's meeting (NVIDIA's blog gives only "1993"; c03); the plaque's removal and return in Nov 2026 (press and Denny's social posts only); **"30 days from going out of business"** (not in the NVIDIA pages read); the CUDA launch press release of 8 Nov 2006 (seen only in press reprints, so I used the fiscal 2007 10-K, c30); the date of the next 10-K (not announced); whether the 10 Dec House hearing happened (c161 is "scheduled" only).
   - **Where sources disagree:**
     - Resignation: the 10-Q says the board accepted it on 11 Nov (c143); the press release is dated 12 Nov (c144).
     - Reinstatement: 22 Nov in the 10-Q (c147); release dated 23 Nov (c148).
     - Committee name: 10-Q "National Security and Export Control Oversight Committee" (c146); 23 Nov release "... Export Control Committee".
     - CUDA date: NVIDIA's blog says the CUDA decision was in "2007"; the fiscal 2007 10-K says seeding began in November 2006. Use the 10-K.
     - Sega: the prospectus never names Sega and calls NV2 "a product designed for a game console platform" (c12). Sega is named only in the 2023 blog (c19).
     - Fiscal 2000 profit was 38.1m as first filed and 41.0m after the 2002 restatement (c87).
     - Money raised in the IPO: the prospectus estimated 37.3m net, and the 10-K reports 43.3m net (48.3m gross) once the extra 525,000 shares were sold (c24).
     - From fiscal 2027 the 10-Q recasts its market platforms (no "Gaming" line). Do not join c80/c81 to the yearly gaming and data-centre series.
   - The 10-Q's investigation paragraph names further personal matters. I gave them **no rows**, on purpose (POLICY third read D; scout note). Do not add them without Albert.
4. **For the next stage:**
   - **Words to use for the November chapter.** Only the filings' own status words: "investigating" (c157), "filed" and "alleges" (c159), a subpoena is not a charge (c158), and "lack of candor" is the board's finding, always said as "the board said" (c143, c151). The White House assurances in c151's note are the board's report of what it was told.
   - **Two dated things to watch.** The board investigation's conclusion (no date; c153) and the fiscal 2027 10-K (no date filed). The 10-Q itself says the figures were not misstated (c156); only the controls opinion was withdrawn (c155).
   - **Strongest story facts:**
     - (i) 1997 echoes 2026: two board makers bought 94% of sales then (c18); one customer bought 22% in fiscal 2026 (c84).
     - (ii) The first chip failed because the industry picked Microsoft's standard over NVIDIA's own (c11-c13). The company lost money every year to 1997 (c13) and owed 17.1m in accumulated losses at the IPO (c17).
     - (iii) CUDA's cost. In fiscal 2007-2012 NVIDIA spent about 2.5 dollars on research for every dollar of profit (c54-c56). It had two loss years (c40, c43). Then in 2012 the ImageNet breakthrough was trained on two NVIDIA GTX 580 cards (c57-c58).
     - (iv) Data centres went from 199m in fiscal 2014 (c60) to 90% of sales in fiscal 2026 (c82) and 93% in the latest quarter (c81). Harvey C. Jones, chair in Nov 2026, was already a director in 1997 (c10).
   - **Timeline in date order (row ids):**
     - **Beginnings:** Apr 1993, incorporated in California (c01); co-founders Huang, Malachowsky and Priem (c02); 1993 Denny's meeting (c03, c04; Huang's first job c05); 1993 Series A, 4.3m shares at $0.50, about 2.15m (c06-c08); Sequoia and Sutter Hill (c09).
     - **Bet 1, graphics chips:** May 1995, NV1 (c11), with 1995 sales of 1.2m and a 6.4m loss (c14, c15); by end 1996 the NV1 had failed and NV2 was dropped (c12; Sega account c19, c20); Aug 1997, RIVA 128 (c21); 1997 sales 29.1m (c16) and 63%/31% from two customers (c18); losses through Q3 1997 (c13); Aug 1997, Jones a director (c10); Oct 1998, accumulated deficit 17.1m (c17); 22 Jan 1999, IPO at $12 (c22, c23), 48.3m raised, 43.3m net (c24); fiscal 1999 sales 158.2m (c26); Aug 1999, GeForce 256, "the world's first GPU" in NVIDIA's own words (c25); fiscal 2000 sales 374.5m (c27); fiscal 2001 735.3m (c85); **fiscal 2002, first year above 1bn: 1.37bn** (c86); 2002-03 restatement (c87); fiscal 2003 1.91bn (c28; about 12x in four years, c29).
     - **Bet 2, CUDA:** Nov 2006, CUDA seeding (c30); fiscal 2007-2012 sales, profit and research (c33-c50; shares and sums c51-c56); fiscal 2008, first public CUDA kit (c31); **fiscal 2009 loss of 30.0m** (c40) and fiscal 2010 loss of 68.0m (c43); sales down 19% from fiscal 2008 to 2010 (c53); Huang on the CUDA years (c32); 2012, ImageNet on NVIDIA GPUs (c57, c58).
     - **Bet 3, data centres:** fiscal 2014 data-centre sales 199m (c60); fiscal 2017 sales 6.91bn (c88), data centres 12% (c61, c83); fiscal 2018 9.71bn (c89); **fiscal 2019, first year above 10bn: 11.72bn** (c90); 10 Mar 2019, Mellanox deal agreed (c73); **fiscal 2020 sales fell 7%** (c91, c131); 27 Apr 2020, Mellanox closed at 7.13bn (c74); fiscal 2021 16.7bn (c92); fiscal 2022 26.9bn, when gaming was still larger than data centres (c93, c71, c66); **fiscal 2023 flat sales and profit down 55%** (c94, c100, c132-c134), the year data centres passed gaming (c67, c72); **28 Jul 2023, public float above 1 trillion on the cover** (c124); fiscal 2024 60.9bn (c95); **fiscal 2025, first year above 100bn: 130.5bn** (c96); 25 Jul 2025, float 4.0tn (c125); Dec 2025, subpoena (c158); **fiscal 2026 215.9bn** (c97), 31x and 47% a year (c126-c128), margins (c129, c130), research and buybacks (c104-c123, c135-c141), data centres 90% (c70, c82), customers (c84), CUDA developers (c59).
     - **The other side:** c164-c168.
     - **Nine months to 25 Oct 2026:** 293.7bn, +99% (c76-c79); quarter 115.8bn and 93% from data centres (c75, c80, c81); supply commitments 390bn (c169).
     - **November 2026:** **8 Nov** investigation (c142); **11/12 Nov** resignation (c143, c144); interim CEO and chair (c145); 17 Nov committee (c146); 19 Nov export rule (c166); **22/23 Nov** reinstatement (c147, c148, c150-c152), 11 days out (c149); investigation ongoing (c153); 3 Dec Senate hearing (c160); 10 Dec House testimony scheduled (c161); 9 Dec 10-Q with material weaknesses (c154-c156, c163); investigations, lawsuits and key-person risk (c157, c159, c162).
5. **Definition of done met:** Yes for the ledger. Every number, date and quote for the planned story (A-G and the timeline) has a row, and 83% of rows are on primary sources. Two limits are open: scope stays `[Hook]` because contract_check refuses `[outline]` (it is not a section of script.md), and `says` stays empty until the script exists. The fact-checker has not yet reviewed it.

## Added for the outline, 14 Dec
41 new rows, **c170-c210**; the ledger now has **210 rows: 172 primary (82%), 38 our own, 0 secondary**. Ids c01-c169 are unchanged. No new SEC requests were needed: every new row comes from documents already fetched. I added the needed paragraphs to the kept extracts for fiscal 2003, 2017 and 2026. All 128 quotes were checked against their saved copies. `contract_check --stage script`: 0 FAIL, 2 WARN (the same two: scope, no script). `facts.py check`: PASS. 52 rows now carry `stale_after`; 22 are sensitive.

**New rows by request:**
1. **What a GPU does:** c170 (parallel processing on tens of thousands of cores, fiscal 2026 10-K); c171 ("excel at parallel workloads"); c172 (NVIDIA's own 2017 claim of 10-75x against CPUs); c173 (CUDA in 2006 opened that to other work). Also c174: NVIDIA's own "Big Bang" words for AlexNet. These are company claims: say "NVIDIA says".
2. **Why GPUs suited the 2012 network, from the paper:** c175 (they wrote their own GPU code for training); c176 (the net was too big for one GPU, so they spread it across two); c177 (size limited by GPU memory and time; "waiting for faster GPUs").
3. **Customers:** c178 ("direct customer" includes board makers, distributors, ODMs, OEMs, cloud providers, AI model makers and system integrators, so c84's 22% and 14% may not be cloud companies); c179 (indirect customers).
4. **What a data-centre buyer pays for:** c180 (rack-scale systems, networking, software, services); c181 (GPUs, CPUs, interconnects, software).
5. **Profit for the missing years:** c182-c187 (fiscal 2018, 2019, 2020, 2021, 2024, 2025, from the pull). With c98-c101 the chart now has all ten years.
6. **Data-centre share of sales:** c189 (fiscal 2014, 4.8%, using c188 for fiscal 2014 total sales of $4.13bn); c190-c197 (fiscal 2018-2025: 19.9, 25.0, 27.3, 40.2, 39.4, 55.6, 78.0, 88.3%). The line dips once: fiscal 2022 (39.4%) is below fiscal 2021 (40.2%).
7. **c149:** now `sensitive: true`, `stale_after: 2026-12-28`.
8. **Fiscal 2027 year end:** c198. The 10-Q gives the rule (a 53-week year ending on the last Sunday in January), and our calendar reading of that rule is Sunday 31 Jan 2027. **No filing gives a date for the fiscal 2027 results or 10-K.** Say "not yet announced". For reference only, not a promise: the fiscal 2026 10-K was filed 25 Feb 2026.
9. **Gross margin:** c199 (fiscal 2017, 58.8%); c200 (fiscal 2026, 71.1%; 75.0% in fiscal 2025).
10. **Risk words on supply commitments:** c201. NVIDIA may be unable to reduce them "in time, at the same rate, or at all". It goes with c169.
11. **How it began:**
    - Huang: c202 (35 at the IPO, ages as of 31 Dec 1998); c203 (AMD 1983-85, LSI Logic 1985-93); c204 (Oregon State BSEE, Stanford MSEE).
    - Malachowsky: c205 (39; VP Engineering; Sun 1987-93, HP 1980-86; co-inventor of Sun's GX graphics; 39 patents).
    - Priem: c206 (39; CTO; Sun 1986-93, architect of the GX products; earlier IBM's Professional Graphics Adapter; 70 patents). The "first" claims are the prospectus's own words.
    - Staff: c207 (184 employees on 25 Oct 1998, 71 a year earlier); c208 (about 42,000 at the end of fiscal 2026).
    - Microsoft: c209 (agreement of 5 Mar 2000; $200m advance due April 2000, against chip purchases). The fiscal 2000 10-K does not name the product. c210 (the fiscal 2003 10-K names the Xbox chipset; the pricing arbitration was settled on 6 Feb 2003).

**Could not source:** a filed date for the fiscal 2027 results or 10-K (none exists yet). Not found in what I read: the ages and degrees of Malachowsky and Priem beyond what the prospectus states (Priem's age is in the table; his only degree listed is a BSEE from Rensselaer). Also not found: the Xbox's name in any filing before fiscal 2003.

**Timeline additions in date order:** 1980-93 the founders' earlier careers (c203, c205, c206); Sep 1997 to Oct 1998, staff from 71 to 184 (c207); 31 Dec 1998, ages 35, 39 and 39 (c202, c205, c206); 5 Mar 2000, the Microsoft agreement (c209); 6 Feb 2003, the Xbox pricing settlement (c210); fiscal 2014-2026, the yearly data-centre share (c189-c197, c83, c82); fiscal 2026, 42,000 staff (c208); 31 Jan 2027, the end of fiscal 2027 (c198).

### Second ask list (items 12-16), 14 Dec: c211-c235
I added 25 rows. The ledger is now **235 rows: 194 primary (83%), 41 our own**. I used 10 more SEC requests (about 41 in all) and one NVIDIA newsroom page. All 150 quotes match their saved copies. `contract_check --stage script`: 0 FAIL, 2 WARN (unchanged: scope, no script). `facts.py check`: PASS.
New kept sources:
- three earnings releases from 2023 (8-K exhibits)
- the Mellanox joint press release (2019)
- the DGX-1 newsroom release (2016)
- a fiscal 2015 10-K extract
- a fiscal 2014 10-K word search
- additions to the fiscal 2017, 2024 and 2026 extracts

**New rows by request:**
- **12. The moment demand showed up:**
  - **24 May 2023:** quarter sales $7.19bn, down 13% (c211); data centres a record $4.28bn (c212); forecast for the next quarter $11.00bn (c213), 53% above the quarter just reported (c214, our sum). Huang: "two simultaneous transitions — accelerated computing and generative AI" (c215); supply raised "to meet surging demand" (c216).
  - **23 Aug 2023:** actual sales $13.51bn (c217), 23% above NVIDIA's own forecast (c218, our sum); data centres $10.32bn, +141% in a quarter (c219). Huang: "A new computing era has begun" (c220); "The race is on to adopt generative AI" (c221). Next forecast $16.00bn (c222).
  - **21 Nov 2023:** $18.12bn (c223); about 2.5 times in two quarters (c224, our sum).
- **13. The cause in NVIDIA's words:**
  - Fiscal 2024: data centres up 217%, driven by enterprise software, consumer internet and several industries (c225).
  - Large cloud providers were more than half of data-centre sales in the last quarter of fiscal 2024; about 40% of the year's data-centre sales were for running trained models (c226).
  - NVIDIA's own caution: "the long-term trajectory is unknown" (c227).
  - Fiscal 2026: up 68%, "accelerated computing and AI" (c228).
- **14. A decision and a person before the boom:**
  - Deep learning first appears by fiscal 2015 in the 10-Ks searched (c229). The fiscal 2014 10-K has none (c230). Fiscal 2009, 2011 and 2013 were not searched, so say "by fiscal 2015".
  - 5 Apr 2016: DGX-1, "the world's first deep learning supercomputer" in NVIDIA's words, on sale in the US from June 2016 (c231). Huang: "Artificial intelligence is the most far-reaching technological advancement in our lifetime" (c232).
  - 11 Mar 2019: Mellanox at $125 a share, about $6.9bn enterprise value (c233), announced in fiscal 2020, the year sales fell 7% (c131). Huang's reason: AI and data science "fueling skyrocketing demand on the world’s datacenters" (c234).
- **15. Huang's role:** c235 (fiscal 2026 10-K: President, CEO and director since 1993). With c02 (1999) and the earnings releases ("founder and CEO", 2023), his own quotes now mark bet three in 2016 (c232), 2019 (c234) and 2023 (c215, c220).
- **16.** The fiscal 2026 headcount is c208 (about 42,000; the IPO figure is c207, 184). The first year above $100bn is fiscal 2025 (c96, with c95 for fiscal 2024 below it, from the pull).

**Best "moment" for bet three:** on 24 May 2023 NVIDIA forecast $11.00bn for a quarter after reporting $7.19bn, and Huang named generative AI. Three months later the quarter came in at $13.51bn, with data centres up 141% in one quarter (c211-c221).

**Could not source:**
- A shareholder letter from Huang (none read).
- The DGX-1's price (not in the release).
- Whether the deep-learning mention in the fiscal 2015 10-K is the very first (three earlier 10-Ks were not searched).
- No filing says which customers drove the 2023 jump by name, and none may be named.

### Third ask list (items 17-19), 14 Dec: c236-c248
Added 13 rows. The ledger now has **248 rows: 204 primary (82%), 44 our own**. That took 4 more SEC requests (about 45 in all). All quotes match their kept copies. `contract_check --stage script`: 0 FAIL, 2 WARN (unchanged). New kept sources: the fiscal 2023 fourth-quarter release (8-K, 22 Feb 2023) and a fiscal 2023 10-K extract; the fiscal 2019 extract gained the cash row.
- **17. Why buyers arrived (NVIDIA's and Huang's own words, dated):**
  - 22 Feb 2023: "AI is at an inflection point" and "accelerated interest in ... generative AI" (c236). "breakthroughs in generative AI and large language models", with the H100 system "in full production" (c237). In the same release the quarter's sales were still down 21% (c238).
  - 24 May 2023: companies "race to apply generative AI into every product" (c239, with c215-c216).
  - Fiscal 2024 10-K: c225-c227.
  - The documents name generative AI, large language models and their own H100. They name no outside product or company as the trigger, so none may be added.
- **18. Why profit fell 55% in fiscal 2023:**
  - The Arm purchase was called off in Feb 2022 over regulatory challenges, and the $1.35bn prepayment was written off in fiscal 2023 (c240).
  - Gaming sales fell 27% to $9.07bn: partners held too much stock, so NVIDIA cut prices and shipped less (c241).
  - $2.17bn of inventory charges (c242) took 7.5 points off gross margin (c243).
  - Gross margin went from 64.9% to 56.9% (c244).
  - Our sum: the Arm write-off was 23% of the fall in operating income (c245).
- **19. How big Mellanox was:**
  - Cash and securities were $7.42bn on 27 Jan 2019 (c246).
  - Our sums: the $6.9bn price was 93% of that cash (c247) and 59% of fiscal 2019 sales (c248).
- **Fix made while adding:** a new row briefly reused an internal name and renumbered c72. It was caught by the check and corrected; c01-c235 are unchanged.
- **Could not source:** any outside product (for example a chatbot) named in NVIDIA's documents as the trigger.

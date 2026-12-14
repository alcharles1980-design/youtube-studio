# Handoff: source-researcher to scriptwriter (14 Dec 2026, ledger work after round 1)

1. **Done:** `claims.yaml` repaired and extended for the round-1 reviews (audits/2026-12-14_scorecard-round1.md, audits/2026-12-14_fact_review_draft1.md). **16 new rows, c249-c264 (15 primary, 1 own); ledger now 264 rows: 219 primary (83% of all rows; 100% of sourced rows), 45 own sums, 0 secondary.** No row deleted or renumbered. New kept copies in `research/sources/`: `nvidia-8k-2020-09-14-arm-agreement.txt`, `nvidia-8k-2020-09-14-arm-pressrelease.txt`, `nvidia-8k-2022-02-08-arm-termination.txt`, `nvidia-10k-fy2023-datacenter-extract.txt` (SEC EDGAR, about 6 requests). Every new quote was checked word for word against its saved copy before the row was written. status.md section 1 box updated with the counts.

   **Repairs**
   - c233 / c234 (Mellanox dates): the notes now say the agreement was **signed 10 Mar 2019** (8-K Item 1.01, c73) and **announced 11 Mar 2019** (release). The two date says ("on 11 March 2019, NVIDIA agreed to buy Mellanox", "Mellanox in 2019") came off c234. They could not go on c233: the check compares every number in a says with the row's value (6.9bn), so "2019" fails there. They now sit on **c263**, a value-less row whose quote is the release's dateline. The first says is draft 1's wrong wording, kept until you rewrite it; refresh it then.
   - "By the last quarter of fiscal 2024" came off c225. For the same reason (c226's value is 40), it sits on **c264**, which has the same quote as c226. "More than half" stays on c226.
   - c168: the note says the clause belongs to the 10-K's **export-controls sentence**. Say it with the export rules, never after Alphabet, Amazon and Microsoft.
   - c170: the says "deep learning, a way of training AI" is added. The note quotes the next sentence of the same paragraph: "This form of AI, in which software writes itself by learning from large amounts of data".
   - c240: precision note. **1.35bn is the charge recorded**, not the prepayment. The 8-K puts the prepayment SoftBank kept at 1.25bn, with a planned charge of 1.36bn. Never say "a 1.35 billion dollar prepayment".

   **New rows (what may be said or quoted)**
   - **c249:** 13 Sep 2020, NVIDIA and SoftBank announced NVIDIA would buy Arm from SoftBank "in a transaction valued at $40 billion" (release, 8-K Ex. 99.1). Say "valued at 40 billion dollars", not "paid". Most of it was to be paid in NVIDIA shares.
   - **c250:** 2 billion dollars cash paid at signing, as an advance and for an Arm licence (8-K Item 1.01).
   - **c251:** 8 Feb 2022, the deal was mutually terminated "because of significant regulatory challenges preventing the consummation of the transaction". SoftBank kept "the $1.25 billion prepaid", NVIDIA kept "its 20-year Arm license", and a 1.36bn charge was planned (8-K Item 1.02). No regulator is named. The write-off: c240 (1.35bn, fiscal 2023).
   - **c252:** fiscal 2023 net income "Down 55%" (4,368 vs 9,752m; 10-K table; the release has the same line). **"Profit fell by more than half" is supported**: c252 is primary and c133 is our own sum (-55.2%). Neither carries a says yet. Put the spoken words on c252.
   - **c253 (own, calc c67 - c72 = 5.938bn):** "data centres passed gaming for the first time in fiscal 2023". Method: every year's market table in the kept 10-Ks, fiscal 2014-2023. Gaming was larger in all nine years from fiscal 2014 to 2022; the closest was fiscal 2021, by 1.06bn. Limit: no data-centre line exists before fiscal 2014 in our copies. "For the first time" is safe only as "since NVIDIA began reporting the two apart". The existing says on c72 stays.
   - **c254:** Mellanox in its own words: "a leading supplier of end-to-end Ethernet and InfiniBand smart interconnect solutions and services for servers and storage" (adapters, switches, software and chips, for data centres). "A maker of the networking equipment that links computers inside a data centre" is a fair gloss.
   - **c255:** the 2012 paper published its code at "http://code.google.com/p/cuda-convnet/". See the "not sourced" list for what this does not support.
   - **c256:** a graphics standard (API), in the 1999 prospectus's words: Direct3D is Microsoft's "application programming interface ("API")" and has "broad developer support, with numerous 3D titles currently using this API". NVIDIA's drivers "translate between the software API and hardware". Any everyday analogy is ours: label it.
   - **c257:** Huang: "I was a dishwasher, I was a busboy, I waited tables" ... "No one can carry more coffee cups than I can." (NVIDIA blog, 2023). His first job, at a Denny's in Portland at 15, is on c05.
   - **c258:** NVIDIA's blog: the contest idea must begin "like NVIDIA — in a Denny's booth". These are the blog writer's words, not Huang's.
   - **c259:** In 1993 Huang "lived nearby at the time with his wife and kids". This is the blog's paraphrase: no quotation marks.
   - **c260:** Huang: "It teaches you humility, it teaches you hard work, it teaches you hospitality." (a first restaurant job). Any link to the Sega "humility" line is ours.
   - **c261:** fiscal 2023 data-centre sales up 41% to 15.01bn. NVIDIA's words for the cause: "hyperscaler and cloud usage of our accelerated computing platforms and networking portfolio" (10-K Item 7).
   - **c262:** in fiscal 2023 NVIDIA "started shipping the first Hopper-based GPU – the flagship H100", which it calls "ideal for accelerating applications such as large language models" (10-K Item 1). Huang's "in full production" is c237. The filing does NOT say the H100 drove fiscal 2023 sales.
   - **c263, c264:** the date-only rows described under Repairs.
   - **The 22 Feb 2023 product and the 21% fall:** the product is c237 (H100 AI supercomputer "in full production", Huang's words). The last quarter was "down 21% from a year ago" (c238, confirmed against the kept 8-K). The year's sales were flat at 26.97bn (c132; c238's fact).
   - **Sega:** no new row. c19 already holds everything the blog says. NVIDIA won a key early contract to help Sega build a console. "Rapid changes in the industry forced NVIDIA to give up the contract in a near-death brush with bankruptcy, which Sega's leadership helped avert" (writer's words). Huang's own words: "Confronting our mistake and, with humility, asking for help saved NVIDIA".

2. **Checks run:**
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL, 2 WARN**. Both WARNs were there before: 6 amounts in words ("three", "two"), and 49 names not yet voiced. The check also gave "QUOTES: 11 quotation(s) ... word for word", "104 of 104 spoken numbers are in the ledger (scope: all); 264 rows, 219 on primary sources", and every own sum worked out again, c253 included.
   - `python3 pipeline/facts/facts.py check content/2026-12-14-nvidia-jensen-huang`: PASS (edgar_NVDA.csv, 141 rows).
   - `yaml.safe_load(claims.yaml)`: loads, 264 rows.

3. **Open doubts. Could NOT be sourced, so do not say:**
   - **Sega:** what Huang asked Sega's chief for, the chief's name, any payment or investment by Sega, and its amount. The kept NVIDIA blog says only that Sega's leadership "helped avert" bankruptcy. The blog is a summary and has no transcript. No NVIDIA-owned full text of the speech was fetched (I was told to use the kept copy). Keep it to "Sega's leaders helped NVIDIA avoid bankruptcy" plus Huang's quote.
   - **CUDA in the 2012 paper:** the paper never says it used CUDA. The word appears only inside the code's web address ("cuda-convnet"). Supported: "they wrote their own GPU code" (c175) and "published it as cuda-convnet" (c255). The link from CUDA to AlexNet is NVIDIA's own claim (c173, c174): attribute it to NVIDIA. Or speak c174's "Big Bang" line, as the reviewer suggested.
   - **GTX 580 as a gaming or consumer card:** neither the paper nor any kept NVIDIA source says so. The fact review lists "graphics cards" as common knowledge needing no row; "gaming card" has no row.
   - **"Data centre passed gaming for the first time"** before fiscal 2014: not covered (c253's limit).
   - **H100 as the cause of fiscal 2023 demand:** not in the filing. Cloud companies' usage is the stated cause (c261).
   - **Denny's:** the booth's location or number, the date or month of the 1993 meeting, and what was eaten in 1993. The food the blog lists is from 2023.

4. **For the next stage:**
   - Rewrite L49 to "announced it had agreed" (c263, c233), then refresh c263's first says.
   - When you speak the Arm story, use c249 → c251 → c240, in that order, and keep the three amounts apart: 1.25bn kept by SoftBank, 1.36bn planned, 1.35bn recorded.
   - Put the spoken "profit fell by more than half" on c252.
   - Name the data-centre product with c262 or c237, and the cause with c261.
   - After the rewrite, the says on c233/c234/c263/c264/c170 need refreshing against the new wording. Rows c249-c262 have `says: []` until then.

5. **Definition of done met:** yes for this ask. Every item in A and B was either given a primary row or listed above as not sourced. Share on primary sources: 219 of 264 rows (83%), the rest our own sums. The fact-checker has not reviewed the new rows yet.

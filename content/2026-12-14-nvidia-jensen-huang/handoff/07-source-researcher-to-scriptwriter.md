# Handoff: source-researcher to scriptwriter (14 Dec 2026, ledger work after round 2)

1. **Done:** `claims.yaml` repaired and extended for audits/2026-12-14_scorecard-round2.md and audits/2026-12-14_fact_review_draft2.md. **6 new rows, c266-c271 (4 primary, 2 own); ledger now 271 rows: 224 primary (83% of all rows; 100% of sourced rows), 47 own sums, 0 secondary.** No row deleted or renumbered. New file in `research/sources/`: `nvidia-chatgpt-openai-search.txt` (a search record, not an extract). SEC requests: about 8 (two full 10-Ks, two CFO commentaries, two filing indexes). Every new quote was checked word for word against its saved copy. status.md section 1 box updated.

   **Repairs**
   - **c240:** the fact field now says 1.35bn is the **acquisition termination charge** recorded in fiscal 2023, "reflecting the write-off of the prepayment". The prepayment SoftBank kept was 1.25bn (c251).
   - **c249:** the note now holds Arm's own words from the release's "About Arm" section: "Our advanced, energy-efficient processor designs have enabled intelligent computing in 180 billion chips". "Processor designer" is our gloss of those words.
   - **c81:** the note now quotes the 10-Q: "In the first quarter of fiscal year 2027, we changed our presentation of revenue by market platform, and the comparable periods were recast." So the 93% is not on the same basis as the fiscal 2017-26 shares. Show it as a separate dated bar. If it is spoken, say "on NVIDIA's new grouping".
   - **c251:** the note now carries the wording "SoftBank kept part of the money NVIDIA had paid up front" and "NVIDIA kept its licence to use Arm's designs". **They are NOT in the says list.** The check fails any says the script does not hold word for word, and L54 still reads "SoftBank kept the money NVIDIA had paid up front". Once you change L54, copy both phrases into c251's says. Neither has a number, so the value check will not object.

   **New rows (what may be said or quoted)**
   - **c266 (own, calc c213 / c211 = 1.530):** on 24 May 2023 NVIDIA forecast 11.00bn against the 7.19bn quarter it had just reported. Say it as **"half as much again"**. The same comparison as a percentage is c214 (+53%). To speak "the 7.2 billion it had just reported", put that phrase on **c211** (value 7.19bn), not on c266: c266's value is 1.53, so any number in its says fails the check.
   - **c267 (own, calc c217 / c211 = 1.879):** the actual 13.51bn against that 7.19bn. Say it as **"almost double"**. NVIDIA's own release agrees ("up 88% from the previous quarter", c217's quote).
   - **c268 (Mellanox release, 11 Mar 2019):** "Datacenters in the future will be architected as giant compute engines with tens of thousands of compute nodes, designed holistically with their interconnects for optimal performance." Our plain gloss of "compute nodes" is "computers".
   - **c269 (Huang, same release; the sentence after c234):** "Addressing this demand will require holistic architectures that connect vast numbers of fast computing nodes over intelligent networking fabrics to form a giant datacenter-scale compute engine." Short quote you may use: "connect vast numbers of fast computing nodes over intelligent networking fabrics".
   - **c270 (10-K fiscal 2021):** "Mellanox is a supplier of high-performance interconnect products for computing, storage and communications applications. We acquired Mellanox to optimize data center workloads to scale across the entire computing, networking, and storage stack."
   - **c271 (10-K fiscal 2026):** "Our acquisition of Mellanox in 2020 expanded our offerings to include networking, enabled our platforms to be data center scale, ..."
   - **Mechanism, as far as the sources go:** NVIDIA's filings say data-centre computing joins very many computers through networking and interconnects (c268-c271, c181). They do **not** say that one AI training job is split across many GPUs. The AlexNet split across two cards comes from the 2012 paper (c176). A line that sets the two side by side is ours: no "because", and no "so NVIDIA bought".
   - All of c266-c271 have `says: []` (used_in: outline) until the script carries their words.

2. **Checks run:**
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL, 2 WARN**. Both WARNs were there before: 7 amounts written in words ("three" and "two"), and names the voice has not said yet. "c266 worked out again: 1.53", "c267 worked out again: 1.879".
   - `python3 pipeline/facts/facts.py check content/2026-12-14-nvidia-jensen-huang`: PASS (edgar_NVDA.csv, 141 rows).
   - `yaml.safe_load(claims.yaml)`: loads, 271 rows.

3. **Could NOT be sourced, so do not say:**
   - **ChatGPT / OpenAI in 2022-23:** NVIDIA's own documents never name either one. I searched the full 10-Ks for fiscal 2023 and fiscal 2024, both CFO commentaries (22 Feb and 24 May 2023), the kept results releases (22 Feb, 24 May and 23 Aug 2023) and the kept 10-K extracts. The count is 0 every time (`research/sources/nvidia-chatgpt-openai-search.txt`). What NVIDIA itself said at the time is already in the ledger:
     - "AI is at an inflection point" (22 Feb 2023, c236; its says is already in the script);
     - "generative AI and large language models" (22 Feb 2023, c237);
     - "two simultaneous transitions — accelerated computing and generative AI" (24 May 2023, c215);
     - "The race is on to adopt generative AI" (23 Aug 2023, c221).

     Name the 2023 moment in those words, as dates. The first NVIDIA filing we hold that names OpenAI is the 10-Q for the quarter to 25 Oct 2026, about lease guarantees, which has nothing to do with 2023.
   - **First DGX-1 to OpenAI:** not sourced. The kept DGX-1 release (5 Apr 2016) names no buyer. I tried an NVIDIA blog URL from 2016 with curl. It redirected to an unrelated host, so I did not follow it or read it. No Sutskever-OpenAI callback.
   - **Sega:** I re-read the kept 26 May 2023 blog. It says only that Sega's leadership "helped avert" a "near-death brush with bankruptcy", and it quotes Huang: "Confronting our mistake and, with humility, asking for help saved NVIDIA". It does not say what Sega did (no payment, investment or amount). c19 already holds all of it, so I made no new row.

4. **For the next stage:**
   - Change L54 as in the fact review, then add both phrases to c251's says.
   - Add says for the climax: c266 ("half as much again"), c267 ("almost double"), and c211 for any spoken "7.2 billion".
   - For the Mellanox mechanism, quote c269 (Huang) or paraphrase c268 or c270, and attribute it to NVIDIA.
   - If the 93% is spoken, follow c81's note.

5. **Definition of done met:** yes for this ask. Each of the five items either has a primary or own row or is listed above as not sourced. Share on primary sources: **224 of 271 rows (83%)**; the rest are our own sums. The fact-checker has not yet reviewed c266-c271.

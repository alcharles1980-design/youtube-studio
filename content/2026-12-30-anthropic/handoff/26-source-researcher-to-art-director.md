# Handoff: source-researcher to art-director (30 Dec 2026; archive documents for rule R18b, and the draft 9 ledger)

1. **Done:** documents found for R18b (tables below); `claims.yaml`: draft 9 `says` applied, group labels swept.

**What the rule asks.** `archive_sources.py`: at least one archive item in each chapter whose scenes show a real subject. A painted portrait or a listed person's name counts. Not one in every chapter. Each item needs a row in `visuals/sources.yaml` with a licence from `channel/licences_allowed.yaml`. Today it fails for the paragraphs with portraits: 3 (hook), 15 (chapter 2), 18 (chapter 3), 24 (chapter 4), 38 (chapter 6) and 46 (payoff). `chapter:` takes `Hook`, `Payoff` or a number. While the plan has no chapter names it wants `paragraph 15` and so on. SpaceX v7 met it with 68 NASA photos and 4 public-domain maps, no documents; `kind: document` is allowed by the schema.

**Government documents, opened by me on 30 Dec 2026.** Licence for every row: `US government public domain` (17 USC 105: no copyright in a work of the US government).

| Chapter | Document and PDF page | Address | Author and credit line | What to show |
|---|---|---|---|---|
| Hook | A. CRS report R48646, 26 Aug 2025, PDF page 1 | https://www.congress.gov/crs_external_products/R/PDF/R48646/R48646.3.pdf | Congressional Research Service. "Document: Congressional Research Service, R48646" | Title only, "Data Centers and Their Energy Consumption". Fits the line on computers, not the portrait. Weak fit |
| 1 (not required) | B. Bartz v. Anthropic, order on fair use, 23 Jun 2025, PDF page 3 of 32, lines 13 to 15 | https://storage.courtlistener.com/recap/gov.uscourts.cand.434709/gov.uscourts.cand.434709.231.0_4.pdf | US District Court, Northern District of California. "Document: US District Court, N.D. California" | "Anthropic thereby pirated over seven million copies of books" (c302). Keep THE COMPANY DISPUTES ANY WRONGDOING in the frame |
| 2 | C. Senate hearing 118-108, 25 Jul 2023, PDF page 1 | https://www.govinfo.gov/content/pkg/CHRG-118shrg53503/pdf/CHRG-118shrg53503.pdf | US Senate Committee on the Judiciary. "Document: US Senate, S. Hrg. 118-108" | Cover: title, HEARING, July 25, 2023 |
| 2 | D. The same file, PDF page 18 (printed page 14), top three lines | as C | as C | "They don't control any board seats, but yes, Google is an investor in Anthropic." (c13) |
| 2 (spare) | E. Justice Department release on the sentence, 28 Mar 2024, PDF page 1 of 5 | https://business.cch.com/srd/samuel-bankman-fried-sentenced-25-years-his-orchestration-multiple-fraudulent-schemes.pdf | US Department of Justice. "Document: US Department of Justice" | Headline and date (c198, c199). A saved print on a publisher's site; justice.gov gave me only a waiting page |
| 3 | F. CRS In Focus IF12899, version 4, 16 Nov 2026, PDF page 1 | https://www.congress.gov/crs_external_products/IF/PDF/IF12899/IF12899.4.pdf | Congressional Research Service. "Document: Congressional Research Service, IF12899" | Title, and the sentence that explains cloud computing. For "Amazon could", the cloud |
| 4 | G. CRS report R48646, PDF page 8, first paragraph | as A | as A | Data centres under construction. If the 6,350 MW can be read, ask me for a row first |
| 6 | H. Anthropic v. Department of War, D.C. Circuit No. 26-1049, 25 Sep 2026, PDF page 1 of 51 | https://media.cadc.uscourts.gov/opinions/docs/2026/09/26-1049-2194984.pdf | US Court of Appeals, D.C. Circuit. "Document: US Court of Appeals, D.C. Circuit" | Case name and date |
| 6 | I. The same file, PDF page 4 | as H | as H | "leaving the Department uncertain whether Claude would perform as needed and intended" (c248). Show the California ruling with equal weight |
| Payoff | J. Senate file, PDF page 18, the answer in the middle of the page | as C | as C | "this investment came with a commitment to spend on the cloud" (c14). Another crop than D |

Make a picture: `pdftoppm -f 18 -l 18 -r 300 -png CHRG-118shrg53503.pdf senate_p14`. The Senate file is 27 MB. I committed no PDF.
sha256, first 12: A and G 0e72034140fd; B 458c54b9ae7e; C, D and J 2350cd8a1803; E 7a612ae4c1fe; F 7ce0b45c2021; H and I ede67c3674f3.

**Rights, in plain words.**
- Crop out the Congressional Research Service and Justice Department emblems and the GPO stamp. R18b bans NASA's; leaving these out too is my advice.
- CRS says its reports are not subject to copyright in the United States, but third-party material inside may be. A, F and G are text only.
- GPO warns that a government publication can hold copyrighted material. Amodei's answers at the hearing are his words: show the quoted lines, not whole pages of testimony. The judges and the senator spoke as officials.
- Section 105 speaks of US copyright only.

**The company's filings: draw them yourself, no archive row.** The prospectus, the 8-K, the founders' letter and its letters to the SEC are Anthropic's work, not the government's. No licence on our list covers a picture of their pages. Draw a plain page in our own type with the exact words and the source line; mark it OUR DRAWING OF THE PAGE'S WORDS. It does not count for R18b.

| Chapter | Filing page to redraw | Rows |
|---|---|---|
| 5 | 8-K of 25 Nov 2026, Item 3.02: the seven buyers | c115 |
| 5 | 424B4, page 299: each founder's shares sold | c112, c349 |
| 3 | 424B4, page 79: Amazon, Google and Microsoft in four roles | c136 |
| 1 | Letter to the SEC, 10 Aug 2026: two unnamed clouds | c216, c217 |

**Refused by the network.** sec.gov: 403 for the prospectus page, two staff comment letters (26 Jun and 28 Jul 2026) and the SEC's own notice that made the listing effective (18 Nov 2026, accession 9999999995-26-003574). It asks automated callers for contact details; I sent none. The notice and the staff letters are government work and would suit chapter 5 if someone opens them in a browser. ftc.gov: 404 for the staff report on cloud and AI partnerships (January 2025), the best fit for chapter 3: https://www.ftc.gov/system/files/ftc_gov/pdf/p246201_aipartnerships6breport_redacted.pdf. I have not read either, so neither has a row.

**Your seven planned building photos** (SEC, Capitol, San Francisco street, Manhattan court, Pentagon, two courthouses): not searched. The documents above could replace those in chapters 2 and 6.

2. **Checks run:** `contract_check.py --stage script`: 0 FAIL, 41 WARN. `quote_ground.py`: 0 FAIL, 2 WARN (c199 and c302, numbers in words). `evidence_check.py --stamp`: nothing new to stamp. Primary sources: 266 of 349 rows; 49 more are our own sums.
3. **Open doubts:** script line 60 says "some of its own subscribers are suing it"; the filing says only "putative class action complaints" about how the plans were sold, so "subscribers" is our reading (note on c159). Documents A and G fit their lines loosely.
4. **For the next stage:** the sweep. c115 now lists the seven buyers and calls none a supplier. Words cut to what the source shows: c79, c154, c159, c251 (Qatar taken out of the February 2026 round), c322. Quote widened to name every member: c38, c57, c121, c122, c126, c127, c131, c136, c157, c220, c228, c316, c322, c323. New: c348 (from draft 9) and c349 (all seven sellers). No figure changed. The fact-checker re-opens these. The Sources section of `script.md` still shows the shorter quotes; they are true, and I left the script's sha alone. `sources.yaml` is yours to write; every credit line must also be in the package description.
5. **Definition of done met:** yes for the ledger; for R18b the documents are named, not yet built.
6. **Suggestion:** NEW: `contract_check` should warn when a row's `fact` gives a count or a group label ("seven", "both", "suppliers") and its quote does not name that many members (c115, c228 and c251 had this).

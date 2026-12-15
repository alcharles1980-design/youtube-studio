# Handoff 11: scriptwriter to cold-reviewer and fact-checker (14 Dec 2026, script draft 5, the documentary-flow pass)

Albert, 14 Dec 2026: "the presentation still feels like sentences being spoken and not joined up in a smooth delivery" and
"we need a smooth presentation, documentary style delivery that is natural and not AI." Brief: handoff/10 (the sweep's
rewrites, draft 4b line numbers), SCRIPT_FLAWS F29 and V13, RULES R10 and R13.

1. **Done:**
   - `script.md` is draft 5. Draft 4c (the script before this pass) is kept unchanged in `drafts/script_draft4c_2026-12-14.md`.
   - Length: **2,130 spoken words** (visual notes, headings and Sources left out), about 14.2 minutes at 150 words a minute. That is 81 fewer than draft 4c (2,211). The hook is the same, word for word.
   - Every item in handoff/10 was applied or adapted (table below). After that came a read-aloud pass for flat runs, label-then-list lines, repeated words, date-led openers and glossary asides.
   - `claims.yaml`: **only `says` changed**, on 50 rows: c13, c18, c25, c29, c30, c32, c54, c55, c56, c58, c76, c82, c84, c130, c131, c139, c140, c142, c143, c147, c154, c163, c168, c170, c171, c176, c189, c198, c209, c215, c231, c232, c233, c235, c236, c237, c241, c249, c253, c254, c255, c256, c259, c262, c263, c264, c265, c268, c269, c272. Checked by comparing the parsed ledger field by field against the copy taken before the edit: every field other than `says` is identical. Two `says` were removed outright:
     - c176's AlexNet callback (the line is cut);
     - c198's "the year still has a quarter to run".
     c269 no longer has a quoted `says`, because the line is now a paraphrase.
   - Sources section: every spoken change has its own wording and row in its chapter's line. The Quotes list no longer has c269.
   - Visual notes: updated wherever their sentence changed, as follows.
     - NV1 and its STANDARD card are now one scene.
     - cuda-convnet and the paper quote card are now one scene.
     - Ch.3's opening pie has the tag FIRST FULL YEAR AFTER ALEXNET'S WIN.
     - The Mellanox design line: "no quotation marks on screen"; the NODES/FABRICS card stays.
     - The data-centre share is drawn as ten bars, not a line ("those bars climb").
     - Ch.1's listing bars have the tag FOUR YEARS AFTER LISTING.
     - Every "fiscal" label stays on screen only.
   - `audits/2026-12-14_fact_diff_draft5.txt`: draft 4c against draft 5, run last.

   **handoff/10 items and how each was handled**

   | # | Item | Draft 5 |
   |---|---|---|
   | 1.1 | Payoff year end said twice; "no end date" twice | "In the nine months to October 2026, NVIDIA's sales reached 293.7 billion dollars, already more than in the whole of the year before. Its financial year ends on 31 January 2027, so the first thing to watch is the annual report that covers it, and the second is the board's investigation." The year end is said once. "the year still has a quarter to run" is cut. "no filing gives a date for its end" is said only in ch.7. ("Its financial year", not "Its year", so that "year" is clear.) |
   | 1.2 | "Three months later, on 24 May 2023" | "Three months later, Huang said..." The date stays on the card. |
   | 1.3 | Year repeated on every November date | After "In November 2026": "On the 8th", "on the 11th", "Then, on the 22nd", "signed on 9 December 2026". Adapted: "8 November" without a year trips ai_tells N10 (MONTH WITHOUT A YEAR), so the days are said as ordinals inside the named month. December is a new month, so it keeps its year once. The cards keep the full dates. |
   | 1.4 | "From fiscal 1999, the year NVIDIA listed, to fiscal 2003" | "In the four years after it listed, NVIDIA's sales grew about 12 times, and the first bet had paid." This is c29's own fact ("the four fiscal years after the IPO"). |
   | 1.5 | Body dates in the viewer's terms | "over the six years to January 2012" (c56); "which go back to the year to January 2014" (c272); "By the three months to January 2024" (c264); "It covers the ten years to January 2026" (c139); "in the last of those years NVIDIA kept 56 cents" (c130); "In the year to January 2026, two direct customers..." (c84); "in the year to January 2026, 90 percent of their company's sales" (c82). Ch.3: "In the first full year after AlexNet's win" (fiscal 2014: AlexNet won in 2012, inside fiscal 2013). The one "fiscal" left in the voice is "in the fiscal year the deal was announced" (handoff/10 item 11's own wording). It carries no number: c131's value check cannot carry a year. |
   | 1.6 | Huang's name and title restated | "Huang said that day, 'Artificial intelligence is...'" The name card reads JENSEN HUANG, CO-FOUNDER AND CEO. |
   | 1.7 | "which means a turning point" | Cut from the voice. The INFLECTION POINT = A TURNING POINT card stays. |
   | 1.8 | Nodes/fabrics dictionary read | "Meeting that demand, he said, would take designs that connect vast numbers of fast computers over intelligent networks." This is a paraphrase with no quotation marks; "computers" and "networks" are c268's plain gloss. "Nodes are computers, and fabrics are networks" is cut. The card stays. |
   | 1.9 | "buy back" three times | "NVIDIA has also handed money back to its shareholders by buying its own shares from them, which is called a buyback." Then: "Over the same ten years, those buybacks added up to 96.6 billion dollars." ("added up to", not "came to": "came to ... billion dollars" is already the hook's phrase.) |
   | 1.10 | AlexNet two-card echo in ch.3 | Cut, along with its c176 `says`. |
   | 2.1 | Promise as three "The first/second/third" sentences | "The first bet was a chip for games. The second, CUDA, let programmers use that chip for far more than games, and the third was the data centre, a building full of computers." |
   | 2.2 | Names then a separate "Huang lived nearby" | "They were Jensen Huang, Chris Malachowsky and Curtis Priem, and Huang lived nearby, with his wife and children." |
   | 2.3 | "he later recalled / And, he added / he said" | "'I was a dishwasher...,' he later recalled, before adding, 'No one can carry more coffee cups than I can'." Then "The place suited them because, as he put it, 'It had all the coffee...'" This keeps draft 4's "The place" (the source is about the Denny's, not the booth). |
   | 2.4 | "It didn't work out that way" points at the gloss | The gloss joins the NV1 sentence: "...would become the industry's standard, the set of software instructions that games are written for." The next line opens "It didn't work out that way." |
   | 2.5 | "it had to give that contract up" ("it" = the industry?) | "But as the industry changed fast, NVIDIA had to give that contract up, and it came close to bankruptcy, which Sega's leaders helped it avoid." |
   | 2.6 | Ch.1 joins | Losses line: "By then" was proposed, but it echoed "Back then" in the line before, so it is "All this time, the company had lost money every year since it started...". "Its shares began trading on 22 January 1999, and later that year came the GeForce 256..." is adapted: "that August" trips N10, and August 1999 is on the card. "Then Microsoft, whose standard had beaten NVIDIA's, became a customer. On 5 March 2000, it agreed to pay NVIDIA..." |
   | 2.7 | Parallel processing in two sentences | "NVIDIA calls that parallel processing, and plenty of jobs besides games can be split up the same way, if programmers can get at the chip." |
   | 2.8 | L37 CUDA line | "Huang was still chief executive in November 2006, when NVIDIA brought out its GeForce 8 chip together with CUDA. For the first time, the company said, programmers could write programs for its graphics chips in the C language." |
   | 2.9 | AlexNet code and paper; error rate | Adapted to keep breath length: "They wrote their own code for the training and published it as cuda-convnet. In their paper, they said the results could improve 'by waiting for faster GPUs and bigger datasets to become available'." Also "AlexNet won that year's ImageNet contest with an error rate of 15.3 percent, against 26.2 percent for the next best entry." |
   | 2.10 | DGX-1 | "Then, on 5 April 2016, NVIDIA unveiled the DGX-1, which it billed as 'the world's first deep learning supercomputer', built for AI that learns from large amounts of data." ("billed as", because "which NVIDIA called 'the world's first GPU'" is in ch.1.) |
   | 2.11 | Mellanox in two sentences; sales fell | "In March 2019, NVIDIA announced that it had agreed to buy Mellanox, which made the networking equipment that links computers inside a data centre." The day is on the card. Then: "The price came to 93 percent of all the cash and securities NVIDIA had at its last year-end. And in the fiscal year the deal was announced, NVIDIA's sales fell." This stays as two sentences: joined, it ran to 30 words. "Huang gave his reason in the announcement" became "Huang explained the purchase at the time" ("announced" had come three times in three lines). |
   | 2.12 | Seven sentences open on a date | Five of the seven are gone. Ch.1: GeForce now joins the listing date (2.6). Ch.3: Mellanox opens on "In March 2019" (no day). "NVIDIA then went after something far bigger than Mellanox. On 13 September 2020, it agreed to buy the processor designer Arm..." Arm's end: "It never went through. The two sides called it off on 8 February 2022, 'because of significant regulatory challenges'." Ch.4: "NVIDIA reported that year's results on 22 February 2023...". Ch.7: the dates sit inside the sentences. Two short lead sentences were added before date sentences, to vary the rhythm. |
   | 2.13 | Ch.3 five flat sentences | "NVIDIA counted the money it lost on the deal as a cost in the year to January 2023, when its old business was sagging too. As the economy changed, the partners who sell its gaming cards were left with too much stock, so NVIDIA offered them special pricing and shipped them fewer chips." Then "Its profit for the year fell by more than half." Then "Yet in the same year, for the first time in NVIDIA's market figures, which go back to the year to January 2014, data centres outsold gaming." "special pricing" checked against c241's note: "We introduced pricing programs for our channel partners". |
   | 2.14 | H100 | "...and said NVIDIA's AI supercomputer, built around the H100, its new flagship chip, was in full production." ("NVIDIA's", not "its": "its" could mean Huang's.) |
   | 2.15 | Training | "Training an AI is the same work of many small sums at once that graphics chips were built for." |
   | 2.16 | "Two things helped." label | "It helped that NVIDIA now keeps more of each sale after the cost of making its chips. And its research spending, which once ran far ahead of its profit, has grown more slowly than its sales." "Helped" is kept: these are not the only two reasons. "partly ... partly" was not used, because it implies they are the whole cause. |
   | 2.17 | "that line climbs" (the picture is bars) | "...what share of sales came from data centres, and those bars climb almost to the top." The visual note now says ten share bars. |
   | 2.18 | Shareholders aside | "Back in the CUDA years, when, as Huang said, shareholders were skeptical, NVIDIA's research bill was about two and a half times its profit. Over these ten years, NVIDIA spent about one and a half times as much on buybacks as on research." This also clears a same-length run. |
   | 2.19 | Ch.6 label; "Then there's trade" | "NVIDIA still depends on a few big buyers, though far less than in 1997, when two board makers bought almost everything it sold." "On top of that, NVIDIA has faced three years of..." "The company says those rules have already harmed its position." |
   | 2.20 | 10-Q glossary sentence | "On the 8th, NVIDIA's board began an independent investigation. In the quarterly report NVIDIA later filed with the US regulator, it says the investigation concerns Huang's relationship with a former executive of a customer, and whether it broke U.S. law or NVIDIA's own policies." Then "That same report, signed on 9 December 2026, also reported weaknesses in NVIDIA's financial controls." Chapter 7 keeps "U.S. law or NVIDIA's own policies", the status words (not finished; also investigating; claims, not findings) and no judgement. Only Huang and Kress are named. |
   | 2.21 | Payoff spine | "Whatever the investigation finds, the three bets are already in the filings, and each time NVIDIA paid first, for a buyer who had not yet arrived." |
   | 2.22 | Clipped closing pair | "In 1993, three friends sat in a Denny's booth and planned a graphics chip for personal computers, and in the year to January 2026, 90 percent of their company's sales came from data centres." This is one sentence (34 words), kept long on purpose as the closing cadence. |
   | 2.23 | Cosmetic: "research bill" five times; "said that day" twice | "research bill" is now said once (ch.5 callback). Elsewhere: "what it spent on research", "research spending", "Those figures". "said that day" is said once (DGX-1). The 23 Aug quote is now "Huang said as the figures came out". |

   **Sentences whose sourced wording changed (for the fact-checker; each against its row)**
   - Promise: "The second, CUDA, let programmers use that chip for far more than games" (c30, c173).
   - Ch.1:
     - "and Huang lived nearby, with his wife and children" (c259)
     - "he later recalled, before adding" (c257: the order of the two quotes)
     - "The place suited them because, as he put it, 'It had all the coffee...'" (c259, c04)
     - "the industry's standard, the set of software instructions that games are written for" (c12, c256)
     - "But as the industry changed fast, NVIDIA had to give that contract up" (c19)
     - "All this time, the company had lost money every year since it started" (c13)
     - "later that year came the GeForce 256" (c25: August 1999)
     - "Then Microsoft, whose standard had beaten NVIDIA's, became a customer. On 5 March 2000, it agreed..." (c12, c209)
     - "In the four years after it listed, NVIDIA's sales grew about 12 times" (c29, c26, c28)
   - Ch.2:
     - "Huang was still chief executive in November 2006, when NVIDIA brought out its GeForce 8 chip together with CUDA" (c235, c30)
     - "For the first time, the company said, programmers could write programs for its graphics chips in the C language" (c30)
     - "what it spent on research ran far ahead of its profit" (c54)
     - "over the six years to January 2012 ... and then its profit over the same years" (c56, c55: fiscal 2007-2012; fiscal 2012 ended in January 2012)
     - "Those figures cover all of the company's research" (c55 note)
     - "published it as cuda-convnet. In their paper, they said the results could improve" (c255, c177)
     - "won that year's ImageNet contest with an error rate of 15.3 percent" (c58)
   - Ch.3:
     - "In the first full year after AlexNet's win" (c189, c272: fiscal 2014)
     - "which it billed as 'the world's first deep learning supercomputer', built for AI that learns from large amounts of data" (c231, c170)
     - "Huang said that day" (c232)
     - "In March 2019, NVIDIA announced that it had agreed to buy Mellanox, which made the networking equipment..." (c263, c233, c254)
     - "And in the fiscal year the deal was announced, NVIDIA's sales fell" (c131)
     - "Huang explained the purchase at the time" (c234)
     - **"Meeting that demand, he said, would take designs that connect vast numbers of fast computers over intelligent networks"** (c269, c268; was a quote, now a paraphrase: check it is faithful)
     - "NVIDIA then went after something far bigger than Mellanox. On 13 September 2020, it agreed..." (c249)
     - "It never went through. The two sides called it off on 8 February 2022" (c265)
     - "as a cost in the year to January 2023, when its old business was sagging too. As the economy changed, the partners who sell its gaming cards were left with too much stock, so..." (c240, c262, c241)
     - "Yet in the same year, for the first time in NVIDIA's market figures, which go back to the year to January 2014" (c253, c272)
   - Ch.4:
     - "NVIDIA reported that year's results on 22 February 2023" (c236)
     - "said NVIDIA's AI supercomputer, built around the H100, its new flagship chip, was in full production" (c237, c262)
     - "Three months later, Huang said..." (c215: 22 Feb to 24 May 2023)
     - "Huang said as the figures came out" (c221: the 23 Aug 2023 release)
     - "the same work of many small sums at once" (c171)
     - "By the three months to January 2024" (c264: the quarter to 28 Jan 2024)
   - Ch.5:
     - "It covers the ten years to January 2026" (c139: fiscal 2017-2026)
     - "in the last of those years NVIDIA kept 56 cents" (c130)
     - "It helped that ... And its research spending ... has grown more slowly than its sales" (c199, c200, c135, c136: no row in `says`, no number spoken)
     - "those bars climb almost to the top" (c82, c83)
     - "handed money back to its shareholders by buying its own shares from them, which is called a buyback"
     - "Over the same ten years, those buybacks added up to 96.6 billion dollars" (c139)
     - "when, as Huang said, shareholders were skeptical" (c32)
     - "NVIDIA spent about one and a half times as much on buybacks as on research" (c140)
   - Ch.6:
     - "though far less than in 1997, when two board makers bought almost everything it sold" (c18)
     - "In the year to January 2026, two direct customers..." (c84)
     - "The company says those rules have already harmed its position" (c168)
   - Ch.7:
     - "On the 8th" (c142)
     - "In the quarterly report NVIDIA later filed with the US regulator, it says the investigation concerns..." (c142, c163)
     - "on the 11th" (c143)
     - "Then, on the 22nd, the board voted unanimously to reinstate him" (c147)
     - "That same report, signed on 9 December 2026, also reported weaknesses in NVIDIA's financial controls" (c163, c154)
   - Payoff:
     - "each time NVIDIA paid first, for a buyer who had not yet arrived" (c13, c56, c247)
     - "In the nine months to October 2026 ... already more than in the whole of the year before" (c76, c97)
     - "Its financial year ends on 31 January 2027" (c198)
     - "in the year to January 2026, 90 percent of their company's sales came from data centres" (c82)
   - No number, date or quote changed its value. Quotes are word for word: 17 in quotation marks, all in their rows' `quote`. The one quote removed is c269, now a paraphrase.

2. **Checks run:**
   - `python3 pipeline/qa/ai_tells.py script.md`: these lists are all empty:
     - R10 FRAGMENTS, FILLER / LABELS, CHANNEL-CONTEXT
     - TIME RUNS BACKWARDS, MONTH WITHOUT A YEAR, KNOWN-WRONG
     - PHRASE HITS, NOT-X-BUT-Y, SAME OPENER, SAME-LENGTH RUNS, UNUSUAL WORD REPEATED

     These lists still have entries:
     - TRIPLETS: only lists of names: the two sets of three people and "Alphabet, Amazon, Microsoft and others". Draft 4c had the same entries.
     - F20: "several cases", which is the filing's own list.

     Rhythm against draft 4c (the tool counts the header line too):

     | Measure | Draft 4c | Draft 5 |
     |---|---|---|
     | CV | 0.36 | 0.35 |
     | Longest flat run | 4 | 3 |
     | Distinct first words | 0.38 | 0.44 |
     | Over 25 words | 2 | 16 |

     The over-25 count rose because sentences were joined. My own count of spoken sentences over 25 words is 14, the longest being the closing line at 34.
   - `say.py --check script.md`: exit 0 (a read-back list). It passes "8th", "11th" and "22nd" through unchanged.
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL, 2 WARN**. The two WARNs are the same kinds as before:
     - five word-amounts, all turns of phrase;
     - 26 names not yet voiced.

     80 of 80 spoken numbers are in the ledger. 17 quotations are word for word. VALUE and SOURCES pass.
   - `pipeline/qa/fact_diff.py drafts/script_draft4c_2026-12-14.md script.md` (run last) -> `audits/2026-12-14_fact_diff_draft5.txt`: 41 mentions gone and 15 new. All of them are intended:
     - "fiscal" years became "the year to January ...";
     - the 10-Q is no longer named aloud;
     - years dropped from the November dates;
     - 24 May, 11 March and August 1999 moved to the cards;
     - c269 changed from a quote to a paraphrase.

     No value changed.

3. **Open doubts:**
   - The ch.3 Mellanox paraphrase (c269) is new. Fact-checker: confirm it is faithful. It leaves out "holistic" and "to form a giant datacenter-scale compute engine" and adds nothing.
   - "In the first full year after AlexNet's win" for fiscal 2014: AlexNet's 2012 win falls in fiscal 2013, so fiscal 2014 is the first full fiscal year after it. Please confirm the reading.
   - "the quarterly report NVIDIA later filed": c163 has the signing date (9 Dec 2026) and the late-filing notice. The filing day itself is implied by the accession number, not stated.
   - Ordinals "the 8th / 11th / 22nd": voice-producer, listen that they are read as "eighth", "eleventh", "twenty-second".
   - Sentence length went up: 14 spoken sentences are over 25 words. Most break at a comma. Cold-reviewer: flag any that will not go in one breath.

4. **For the next stage:**
   - Voice (voice/ was not touched): every line from ch.1 to the payoff changed wording. The hook's five lines did not change. Read passages in one generation (V13).
   - Pictures (art-director), cards to change:
     - ch.4: the 24 May date card now carries the date alone;
     - ch.3: the Mellanox design card shows no quotation marks;
     - ch.5: the data-centre share is shown as ten bars;
     - ch.1: tag FOUR YEARS AFTER LISTING;
     - ch.3: the opening pie tag;
     - ch.3: the DGX-1 Huang name card should read CO-FOUNDER AND CEO.

     Check spec.py and hook_page.py for the old wording (P6, P6b).
   - status.md was not edited (outside this pass's files). Showrunner: note draft 5 against gates 2-3.

5. **Definition of done met:** yes for the script stage:
   - length 2,130 words, within 2,000-2,250;
   - linters clean as above;
   - the ledger changed in `says` only;
   - fact diff saved.

   The cold review and fact check of draft 5 are still to come.

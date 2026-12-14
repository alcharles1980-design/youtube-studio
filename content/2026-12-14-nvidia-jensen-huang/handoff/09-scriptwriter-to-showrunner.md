# Handoff: scriptwriter to showrunner (14 Dec 2026, script draft 4, fixes after round 3)

1. **Done:**
   - `script.md` draft 4 is written. Draft 3 is kept unchanged in `drafts/script_draft3_2026-12-14.md`.
   - Length: **2,183 spoken words** (visual notes, headings and Sources left out), about 14.6 minutes at 150 words a minute. The hook is unchanged at 73 words, so its question ends near 0:29.
   - `claims.yaml`: **only `says` changed**, on 28 rows: c02, c03, c12, c19, c30, c54, c56, c58, c126, c128, c130, c131, c139, c140, c168, c211, c217, c218, c231, c232, c235, c253, c256, c258, c266, c267, c268, c272. I parsed the ledger and compared it field by field with the copy taken before the edit: every field except `says` is identical. c272 now says "which go back to fiscal 2014". c211's says is now empty (the 7.2bn is on screen only; the row keeps `used_in`).
   - `audits/2026-12-14_fact_diff_draft4.txt` compares draft 3 with draft 4. It was run last.
   - status.md section 3: draft-4 notes added to three boxes. No box is ticked.

   **Round-3 findings and how each was handled**

   | Finding | What it said | Handled in draft 4 |
   |---|---|---|
   | Cold 1 | Huang, the title's main character, never acts | Title kept. Huang is named as chief executive at each bet, using sourced words only. The actions stay NVIDIA's, as the sources have them. Ch.1: "From the first day, Huang ran the company as its chief executive" (c02), then "Back then, with Huang in charge, NVIDIA switched to the standard that had beaten it" (c02). Ch.2: "In November 2006, with Huang still its chief executive, NVIDIA brought out its GeForce 8 chip..." (c235, c30), and his "We suffered many years..." quote stays (c32). Ch.3 DGX-1: "Huang, its co-founder and chief executive, said that day, 'Artificial intelligence...'" (c232). Ch.3 Mellanox: "Huang gave his reason in the announcement" (c234), then c269. Ch.4: his 2023 quotes (c236, c215, c221). The ch.3 title card is now "Bet three, Huang's NVIDIA goes into the data centre", so card and voice agree: no "Huang buys". No thoughts, motives or private acts are given to him. |
   | Cold 2 | "that order has turned around" compares different pairs | Both ratios are said plainly, side by side, with no "turned around": "Back in the CUDA years, NVIDIA's research bill was about two and a half times its profit. Shareholders, Huang said, were skeptical. From fiscal 2017 to 2026, the money it spent on buybacks was about one and a half times its research bill." (c56 2.45; c32; c140 1.48, with its years on c139). "On our chart" is gone. |
   | Cold 3 | "The harm will grow" may overstate c168's modal | I re-read the kept 10-K (research/sources/nvidia-10k-fy2026-extract.txt, lines 15 and 23). It says "will be further harmed, over the long term, if...". The filing's own word is "will", so "will" stays. I added the filing's "over the long term": "Over the long term, it warns, the harm will grow in several cases, among them..." This also removes the "It says... It warns" same-opener pair. **Reviewer's guess not borne out; please tell the fact-checker.** |
   | Cold 4 | "in a year when NVIDIA's own sales fell" sounds like fiscal 2019 | "And in the fiscal year the deal was announced, NVIDIA's own sales fell." The 7% is **on screen only**: c131's value is -6.8, and contract_check compares the sign, so a spoken "7 percent" fails. A positive row (or a `rounding` field) from the source-researcher would let it be spoken. |
   | Cold 5 | The "So" seam after ch.7 | The Payoff now opens: "Whatever the investigation finds, the three bets are already in the filings. Three times, NVIDIA paid first for a buyer who had not arrived yet." |
   | Cold 6 | The climax number is never spoken, and "that quarter" is ambiguous | "When the real figure came out on 23 August 2023, sales for those three months were 13.5 billion dollars. That was almost double the quarter before, and more than even NVIDIA had forecast." (c217, c267, c218). Ch.4 speaks three figures: 11bn, 13.5bn and "almost double". The forecast line is now "...far above the quarter it had just reported" (c266). The 7.19bn, 1.53x and +23% are on screen. |
   | Cold 7 | Ear: "to make its own way of drawing 3D the industry's standard" | "NVIDIA built it so that its own way of drawing 3D would become the industry's standard." (c12) |
   | Cold 8 | The company's founding at the booth is never said | I re-read c03 and c258 in the kept blog. The blog says NVIDIA "got its start at the 24-hour diner chain", that the founders "hatched their idea" there, and that a contest idea must originate "like NVIDIA, in a Denny's booth". Line now: "NVIDIA began in 1993 in a Denny's booth, where three friends planned..." (c03, c258). It is the blog's account. The legal founding date (April 1993, c02) is not said. |
   | Cold 9 | "So NVIDIA switched" after the flash-forward; "went on to win" | "Back then, with Huang in charge, NVIDIA switched..." I wrote "Back then", not the reviewer's "Back in 1997": the prospectus puts the start of RIVA 128 work in 1996 (c12), and only the shipping in August 1997. "AlexNet won that year's ImageNet contest." |
   | Cold 10 | "rivals too" implies they are the big buyers | "NVIDIA's own list of competitors includes the in-house chip teams of Alphabet, Amazon, Microsoft and others." (c167) |
   | Fact 1 (REAL) | "since fiscal 2014" rests on the wrong row | "That same year, data centres outsold gaming for the first time in NVIDIA's market figures, which go back to fiscal 2014." (c253 + c272). Screen tag: "(THEY GO BACK TO FISCAL 2014)". |
   | Showrunner | Ch.5 start (click-away point) | Ch.5 opens on its own question: "With that much money coming in, where does it all go?" The 31x is on the chart's step card only, and is spoken in the Hook and Payoff. So the Promise no longer says "we'll work out the 31 times ourselves". It now says "Along the way, we'll do the sums ourselves, from NVIDIA's own filings". The ch.2 research-to-profit sum is still worked aloud step by step. |
   | Showrunner | "A good part of the money" has no row | Cut. Now: "NVIDIA has also paid money back to its shareholders through buybacks." It carries no amount; the 96.6bn follows. |
   | Showrunner | Ch.7 unchanged in substance | Ch.7 is word for word as in draft 3. |

   Cosmetics also applied:
   - "here means" is gone everywhere. "In graphics, a standard is the set of software instructions that games are written for"; "Nodes are computers, and fabrics are networks"; "which means a turning point" stays, once.
   - "Divide" is said once now (ch.2's worked sum).
   - "Yet" is said once now (hook): ch.3's became "That same year...", and ch.4's became "In the same release, though, Huang said...".
   - "paid for before it paid" is cut.
   - Sega line: "NVIDIA's own blog calls that" is dropped. The line now reads "...it had to give that contract up, and it came close to bankruptcy, which Sega's leaders helped it avoid." (c19)
   - "Training an AI is the same many-sums-at-once work..." moved up, straight after the CUDA / DGX-1 / Mellanox line. Ch.4 now ends on the cloud providers, which leads into ch.5's question.
   - "most of them are" became "most of them come from" (Close).
   - Fact cosmetics: the L59 screen card is now "SOFTBANK KEEPS THE $1.25B PREPAID (OF $2B PAID AT SIGNING)". "On our chart" is gone.
   - The 32-word Mellanox sentence and the 28-word chart sentence are each split in two. "Shareholders, Huang said, were skeptical." is now its own sentence, which breaks a flat run of 5.

   Sources were edited to match every change above (N6). The Sources lines that changed: Promise, Ch.1, Ch.2, Ch.3, Ch.4, Ch.5, Ch.6 and Payoff. Each one names the row, and where the wording moved, the filing's own words.

2. **Checks run** (repo root):
   - `python3 pipeline/qa/ai_tells.py content/2026-12-14-nvidia-jensen-huang/script.md`:
     - first line `sentences 140, words 2254` (the count includes the header paragraph);
     - PHRASE HITS, R10 FRAGMENTS, FILLER / LABELS, SAME OPENER, CHANNEL-CONTEXT, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS and **KNOWN-WRONG are all empty**;
     - RHYTHM: CV 0.36, longest flat run 4, 2 spoken sentences over 25 words (the ch.6 export-rules sentence at 27, and ch.7's, which is unchanged), distinct first words 0.39.
   - `python3 .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-14-nvidia-jensen-huang/script.md`: exit 0. "fiscal twenty fourteen", "13.5 billion dollars" and every date read right.
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL** (exit 0).
     - `PASS CLAIMS: 101 of 101 spoken numbers are in the ledger (scope: all); 272 rows, 225 on primary sources`
     - `PASS QUOTES: 18 quotation(s)`
     - VALUE: 3 PASS.
     - WARNs: amounts in words that are turns of phrase ("three bets", "two companies", "Two things helped", "those two", "the three bets", "Three times"), and names not yet voiced.
   - `python3 pipeline/qa/fact_diff.py drafts/script_draft3_2026-12-14.md script.md > audits/2026-12-14_fact_diff_draft4.txt`, run last: 7 mentions gone and 5 new, all intended.
     - Gone: the ch.5 31x pair, the 7.2bn, one DGX-1 ("the year the DGX-1 went on sale"), and words removed with "Every bet so far" and "The first sum".
     - New: 13.5bn; Huang named twice more; "NVIDIA's own filings" in the Promise.

3. **Open doubts:**
   - **"Huang's NVIDIA" on the ch.3 title card** is our phrase for "the company Huang ran" (c02, c235). If it reads as ownership, use "Bet three, the data centre" instead. The voice still has Huang speak at each step either way.
   - **"with Huang in charge" / "with Huang still its chief executive"** stand on his title only (c02, c235). They say who led, not who decided. No source we hold says Huang personally made each decision. The NTU blog calls CUDA "the decision in 2007", but it has no row and gives no decider.
   - **The 7% fall in fiscal 2020** is on screen only (see Cold 4). Source-researcher: a positive row, or `rounding`/sign handling on c131, would let it be spoken.
   - **The ch.6 export-rules sentence is 27 words.** It reads in one breath, but a reviewer may want it shorter. Dropping "if buyers turn to competitors or" would cut it to 20 words.
   - **Distinct first words: 0.39** (flagged below 0.6; draft 3 had 0.37).
   - **New flaws for channel/SCRIPT_FLAWS.md and known_wrong.tsv** (the reviewer suggested them; I was asked to touch only the video folder, so they are left for the showrunner to add):
     - the title's main character never acts;
     - a comparison "turned around" across two different pairs;
     - the climax number shown on screen only.

4. **For the next stage:**
   - Spoken figures by chapter:
     - Hook: 215.9bn, 31x;
     - Ch.1: age 15, 63/31%, $200m, 12x;
     - Ch.2: about $2.50 per $1, 15.3/26.2%;
     - Ch.3: 93%, $40bn, "more than half";
     - Ch.4: $11bn, $13.5bn, "almost double";
     - Ch.5: 56 cents, 96.6bn, "two and a half times", "one and a half times";
     - Ch.6: 22/14%, three years;
     - Ch.7: dates only;
     - Payoff: 31x, 293.7bn, 90%.
   - Art-director, later (P6): these visual notes changed:
     - the Promise card ("OUR SUMS");
     - the Sega stamp ("CLOSE TO BANKRUPTCY");
     - the GeForce 8 card (Huang's name card added);
     - the ch.3 title card;
     - the Mellanox quote card ("CEO");
     - the SoftBank side card;
     - the market-figures tag;
     - the ch.4 order: the training callback now comes before the cloud providers;
     - ch.5: the fork scene gets incoming coins, and the 31x step card moves onto the chart scene;
     - the buyback card (the 1.5 to 1 tag is gone);
     - the ch.5 callback card (both ratios, 2.45x and 1.48x).
   - If the showrunner wants one more cold read, the lines to re-hear are: the ch.1 "Back then" line, the ch.4 climax pair, the ch.5 opening, ch.5's last three sentences, and the Payoff's first line.

5. **Definition of done met:** Yes.
   - Length: 2,183 words, inside 2,000-2,200.
   - Hook question by about 0:29.
   - Every linter is clean: ai_tells' must-be-empty lists are empty, say.py exits 0, and contract_check shows 0 FAIL.
   - fact_diff was run last and shows only intended changes.
   - Every round-3 REAL finding is handled as in the table. Two were handled differently from the reviewer's wording, for source reasons: Cold 3 (the filing says "will") and Cold 9 ("Back then", not "Back in 1997").

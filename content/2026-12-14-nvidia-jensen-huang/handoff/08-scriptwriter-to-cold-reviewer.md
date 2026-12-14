# Handoff: scriptwriter to cold-reviewer and fact-checker (14 Dec 2026, script draft 3, the last review round)

1. **Done:**
   - `script.md` draft 3 is written. Draft 2 is kept unchanged in `drafts/script_draft2_2026-12-14.md`.
   - Length: **2,199 spoken words** (visual notes and Sources excluded), about 14.7 minutes at 150 words a minute. The hook is 73 words, so its question ends near 0:29.
   - `claims.yaml`: **only `says` changed**, on 38 rows (c13, c30, c32, c54, c57, c138, c139, c140, c153, c168, c174, c175, c176, c180, c181, c198, c210, c211, c213, c215, c217, c218, c221, c225, c226, c230, c236, c238, c240, c241, c249, c251, c253, c259, c262, c266, c267, c268, c269). Checked: comparing the parsed ledger field by field against the copy taken before the edit, every field except `says` is identical. c251 now carries both phrases from its note. c266, c267, c268 and c269 have their first says.
   - `audits/2026-12-14_fact_diff_draft3.txt`: draft 2 against draft 3.
   - status.md section 3: notes added to three boxes. No box is ticked.

   **Round-2 findings and how each was handled**

   | Finding | What it said | Handled in draft 3 |
   |---|---|---|
   | Cold 1 | The 2023 moment is unnamed | Named in NVIDIA's own words, in date order, with no "because" and no outside product. 22 Feb 2023: "AI is at an inflection point", generative AI and large language models, the H100 machine in full production (c236, c237, c262). 24 May 2023: Huang says the industry is going through "two simultaneous transitions", accelerated computing and generative AI (c215). 23 Aug 2023: "The race is on to adopt generative AI," Huang said that day (c221). ChatGPT and OpenAI are not said, and there is no Sutskever callback (handoff/07). |
   | Cold 2 | Why buy a networking company is never said | After Huang's reason (c234), his next sentence from the same release: meeting that demand "would take designs that 'connect vast numbers of fast computing nodes over intelligent networking fabrics'" (c269). Then our gloss: "Nodes here means computers, and fabrics means networks" (c268 note; labelled ours on screen). Then a separate fact, as an echo: "Back in 2012, AlexNet had been too big for one graphics card, and its makers had split it across two" (c176). No word links the two facts: no "because" and no "so NVIDIA bought". |
   | Cold 3 | The three bets are never named aloud | Promise: "The first bet was a chip for games. The second was CUDA, a way for programmers to use that chip for far more than games. The third was the data centre, a building full of computers." Ch.2 opens "The second bet grew out of what made a graphics chip fast." Ch.3 opens "The third bet was the data centre, and at first it barely showed." |
   | Cold 4 | "a company whose first chip failed to sales that big" can be misheard | "So how did three bets take that company from a failed first chip to sales that big, and what did each one cost?" |
   | Cold 5 | The 1997 turn is told backwards | Now in order: the switch to Direct3D and the RIVA 128 (August 1997), then "The company had lost money every year since it started, and that run of losses ended only in the last months of 1997" (c13: losses to the first three quarters of 1997). |
   | Cold 6 | The climax numbers stay on screen | Spoken: "The same day, NVIDIA forecast 11 billion dollars of sales for its next quarter. That was half as much again as the 7.2 billion it had just reported." (c213; c266 = 1.53; "the 7.2 billion it had just reported" sits on c211, value 7.19bn). Then "When the real figure came out on 23 August 2023, sales were almost double that quarter. It beat even NVIDIA's own forecast." (c267 = 1.88; c218). The 13.51bn, +53% and +23% are on screen. To keep ch.4 at three spoken figures, the 21% and "about 6 billion" moved to screen; the voice says "down on a year earlier". |
   | Cold 7 | Attribution run in ch.6; "names it" in ch.1 | Ch.1: "The chips were for a product Microsoft was still developing, the Xbox games console." Ch.6 now has one spoken "It says" and one "it warns", and both belong to the export-rules sentence (N17). The other lines carry no attribution: "A direct customer can also be... so the report alone can't tell us who those two are"; "Some of the biggest names in tech are rivals too. The in-house chip teams of Alphabet, Amazon, Microsoft and others are on NVIDIA's own list of competitors"; "Then there's trade. NVIDIA has faced three years of shifting and expanding export rules..." |
   | Cold 8 | Ch.5 ends on two numbers with no meaning | The 65.1bn moved to screen, so ch.5 speaks three figures (31x, 56 cents, 96.6bn). The new close, with ch.2's ledger card called back on screen: "Back in the CUDA years, research ran far ahead of profit, and shareholders, Huang said, were skeptical. On our chart, that order has turned around. The money going back to shareholders now runs ahead of research." Rows: c54, c56, c32, c140 (1.48). |
   | Cold 9 | "its founder's own words" against "co-founder" | That Promise sentence is cut. The Close says where the figures come from. This also clears the fact cosmetic "told from NVIDIA's own reports" (the 2012 paper is used too). |
   | Cold 10 | "began handing programmers its GeForce 8 chip" sounds free | "In November 2006, NVIDIA brought out its GeForce 8 chip with something called CUDA. NVIDIA said it let programmers, for the first time, write programs in the C language for its graphics chips." (c30: "began seeding the industry"). |
   | Cold 11 | "built a network" | "Then, in 2012, three researchers at the University of Toronto built a neural network, a program that learns to recognise images from examples. They were Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton, and their network is now known as AlexNet." The gloss is ours (Sources, ch.2). |
   | Fact 1 | L54 "SoftBank kept the money..." goes further than the 8-K | "SoftBank kept part of the money NVIDIA had paid up front, and NVIDIA kept its licence to use Arm's designs." (c251; the screen card says $1.25B OF THE PREPAYMENT). |
   | Fact 2 | "There are two reasons" | "Two things helped profit grow faster than sales." The Sources line notes they are not the only two. |
   | Showrunner | Click-away after the climax | The buyer and industry list is now one line: "By the last quarter of fiscal 2024, the biggest buyers were large cloud providers, which use the computing power themselves and rent it out" (c226, c264). Cut: the industries line (c225) and the rack-scale lines (c180, c181). Ch.4 still ends on the chapter-2 callback, "Training an AI is the same many-sums-at-once work...". |
   | Showrunner | Ch.7 | The status line now comes after all the dates, last in the chapter. "That investigation" became "The board's investigation", because the line moved away from the sentence that introduces it. No other word changed. |

   Cosmetics and safe-but-noted items, also applied:
   - L17 is split: "...and Curtis Priem. Huang lived nearby with his wife and children."
   - L19: "The place suited them, he said, because 'It had all the coffee...'", with the capital "It" (c04, c259).
   - L21 is split: "...the industry's standard. A standard here means the software instructions that games are written for."
   - L55: "took a charge" became "NVIDIA counted the money it lost on the deal as a cost in its fiscal 2023..." (c240). "cut prices" became "offered them special pricing" (the 10-K's "pricing programs").
   - L57 now reads "for the first time in the market figures NVIDIA has published since fiscal 2014" (c253).
   - L83: "unnamed" is said once.
   - L85: "whom" became "who".
   - "nine years" against "ten years": ch.5 now says "Add up every year from fiscal 2017 to 2026".
   - L41: "every step of the training" became "their own code for the training" (c175).
   - The 93% is on screen only, as a separate dated bar labelled "ON NVIDIA'S NEW GROUPING" (c81 note).
   - Payoff: "to 31 January 2027" moved to screen only, to save words.
   - Two same-opener pairs are fixed. Ch.3 now reads "went after a deal far bigger than Mellanox", because the AlexNet echo line now sits between Mellanox and Arm.

   Not changed:
   - **Sega's rescue** stays untold. The only source we hold says that Sega's leadership "helped avert" the brush with bankruptcy, and nothing about how (handoff/07).
   - **Ch.7** is kept word for word, as asked. The safe-but-noted items there are still open: "whether it broke" against the 10-Q's "resulted in any violation", and naming the government bodies.

2. **Checks run** (repo root):
   - `python3 pipeline/qa/ai_tells.py content/2026-12-14-nvidia-jensen-huang/script.md`:
     - first line `sentences 145, words 2265, mean 15.6, sd 5.5, short(<=5) 3, long(>=25) 1` (the count includes the header line);
     - PHRASE HITS, R10 FRAGMENTS, FILLER / LABELS, SAME OPENER, CHANNEL-CONTEXT, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS and **KNOWN-WRONG are all empty**;
     - RHYTHM: CV 0.35, longest flat run 4, 1 spoken sentence over 25 words (ch.7, unchanged), distinct first words 0.37 (draft 2: 0.39);
     - the repeated 4-word phrases are deliberate echoes: "ran far ahead of its profit", "too big for one", "in a Denny's booth", "who the money comes from".
   - `say.py --check`: exit 0. Every year reads right: "two thousand six", "twenty twelve", "twenty fourteen", "twenty twenty-three".
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL, 2 WARN**.
     - `PASS CLAIMS: 104 of 104 spoken numbers are in the ledger (scope: all); 271 rows, 224 on primary sources`
     - `PASS QUOTES: 18 quotation(s) ... word for word`
     - c266 worked out again (1.53) and c267 (1.879).
     - VALUE: 3 PASS.
     - The WARNs: 6 word amounts that are turns of phrase ("three bets", "two companies", "two things", "those two", "three times", "three bets"); and names the voice has not said yet.
   - `python3 pipeline/facts/facts.py check`: PASS.
   - `python3 pipeline/qa/fact_diff.py drafts/script_draft2_2026-12-14.md script.md`: 14 mentions gone and 20 new, all intended, saved in `audits/2026-12-14_fact_diff_draft3.txt`. It was run last.
     - Gone: 13.51bn, 21% and about 6bn (now on screen); 65.1bn (now on screen); "names it" with fiscal 2003; "to 31 January 2027"; one "fiscal 2026" (the rack-scale line was cut); the lower-case coffee quote; the Promise's "NVIDIA's own reports" line.
     - New: 7.2bn, "since fiscal 2014", and the AlexNet echo's 2012. Also new: the quotes c215, c221 and c269, and the coffee quote with its capital "It".

3. **Open doubts:**
   - **Rows used to carry a date, because a row that has a value can't hold a year in its says.** Each is the same document or the same filing, but a cleaner fix is a row with no value for each date. That is for the source-researcher.
     - "When the real figure came out on 23 August 2023" is on **c221** (same release).
     - "its sales for the last three months were down on a year earlier" is on **c236** (same release as c238).
     - "in its fiscal 2023, the year to January 2023" is on **c262** (10-K fiscal 2023).
     - **"since fiscal 2014" is on c230** (the fiscal 2014 10-K row). This one is the weakest fit: c230's fact is about the AI words in that 10-K, not about market tables.
   - **Glosses that are ours:**
     - "a building full of computers" (data centre);
     - "a program that learns to recognise images from examples" (neural network);
     - "Nodes here means computers, and fabrics means networks" (c268 note);
     - "Some of the biggest names in tech are rivals too" (our framing of c167's list).
   - **"The money going back to shareholders now runs ahead of research"** reads the fiscal 2017-26 total (c140, 1.48) as a turn against fiscal 2007-12 (c56, research 2.45 times profit). Those are two different ratios set side by side. We give no cause for the change.
   - **Ch.4 "almost double that quarter":** "that quarter" points back to "the 7.2 billion it had just reported". Please read it aloud.
   - **Distinct first words** fell to 0.37 (flag below 0.6; draft 2 had 0.39).

4. **For the next stage:**
   - Cold-reviewer: work from `pipeline/qa/cold_review_prompt.md` on `script.md` only. This is round 3 of 3: any findings still open after it go to Albert.
   - Fact-checker: re-check the lines in the table above and in the fact_diff, and c266-c271 in their first use.
   - Spoken figures by chapter:
     - Hook: 215.9bn, 31x;
     - Ch.1: 63/31%, $200m, 12x (and the age 15);
     - Ch.2: about $2.50 per $1, 15.3/26.2% (two cards);
     - Ch.3: 93%, $40bn, "more than half";
     - Ch.4: $11bn, 7.2bn, "half as much again", "almost double";
     - Ch.5: 31x, 56 cents, 96.6bn;
     - Ch.6: 22/14%, three years;
     - Ch.7: dates only;
     - Payoff: 31x, 293.7bn, 90%.
   - Art-director, later (P6): these visual notes changed:
     - the Promise cards;
     - the RIVA and loss bars (the 1997 bar is red for three quarters only);
     - the AlexNet name cards;
     - the Mellanox second quote card, the nodes card and the AlexNet callback;
     - the Arm termination card;
     - "COST OF THE ENDED ARM DEAL";
     - the market-figures tag;
     - the 24 May quote card, and the forecast and actual bars (1.53x, 1.88x);
     - the 23 Aug quote card;
     - the 93% bar ("NEW GROUPING");
     - the ch.5 callback card.

     The rack-scale cabinet scene is gone. `visuals/spec.py` is still the template.
   - Voice gate 5: test lines for H100, ImageNet, AlexNet, cuda-convnet, Mellanox, SoftBank, Arm and "U.S.", plus draft 2's list.

5. **Definition of done met:** Yes.
   - Length: 2,199 words, inside the 2,000-2,200 target.
   - Linters: ai_tells' must-be-empty lists are empty; say.py reads right; contract_check shows 0 FAIL; fact_diff, run last, shows only intended changes.
   - Every round-2 REAL finding is handled as above.
   - Not done: Sega's rescue (no source) and ch.7's safe-but-noted wording (kept unchanged on purpose).

# Handoff: scriptwriter to cold-reviewer and fact-checker (14 Dec 2026, script draft 2)

1. **Done:**
   - `script.md` draft 2 is written. Draft 1 is kept unchanged in `drafts/script_draft1_2026-12-14.md`.
   - Length: **2,116 spoken words** (visual notes and Sources excluded), about 14.1 minutes at 150 words a minute. The hook is about 70 words, so its question ends near 0:28.
   - Structure change, by the showrunner's call: the November 2026 chapter now comes **after** "Who the money comes from" and just before the payoff. The chapters are renumbered:
     - ch.6 = Who the money comes from;
     - ch.7 = November 2026, a dated report.

     Ch.7 is still one removable block. Only Huang and Kress are named in it, there is no quoted judgement, and no November word appears anywhere else.
   - `claims.yaml`: **only the `says` lists changed** (the showrunner allowed it). They were rebuilt from scratch for draft 2: 89 rows now carry says, and every other row has `says: []` with its `used_in`. Checked: a diff of every field except `says` against the pre-edit copy is empty. c263's wrong draft-1 says is replaced.
   - `audits/2026-12-14_fact_diff_draft2.txt`: draft 1 against draft 2.
   - status.md section 3: notes added to three boxes. No box is ticked.

   **Round-1 findings and how each was handled**

   | Finding | What it said | Handled in draft 2 |
   |---|---|---|
   | Cold 1 | L82 "satisfied with his ability to lead" has no row | Cut. Ch.7 now ends that beat on "...voted unanimously to reinstate him" (c147, c148). |
   | Cold 2 | Investigation not introduced; "10-Q" not explained | Ch.7 now opens with "On 8 November 2026, NVIDIA's board began an independent investigation" (c142). Next line: "NVIDIA's 10-Q is its quarterly report to the US regulator." This explanation comes at the first mention of "10-Q". |
   | Cold 3 | Ch.6 splits ch.5's question from its answer | Moved after "Who the money comes from" (showrunner's decision). Ch.5 asks the question and ch.6 answers its second half straight away. |
   | Cold 4 | Arm told only as a write-off | Told as a story beat, in this order: c249 → c251 → c240. Agreed 13 Sep 2020, "valued at 40 billion dollars" (spoken). Called off 8 Feb 2022 "because of significant regulatory challenges" (quoted). SoftBank kept "the 1.25 billion dollars NVIDIA had prepaid" (spoken). "NVIDIA took a charge for the ended deal in its fiscal 2023" ($1.35bn on screen only, kept apart from the 1.25bn). Then "Its profit for the year fell by more than half" (c252). |
   | Cold 5 | CUDA never meets its payoff | Ch.2 now says the team "published it under the name cuda-convnet" (c255, said as a fact). The link to CUDA is attributed to NVIDIA: its annual report calls the win the "Big Bang" moment of AI (c174) and says CUDA, launched in 2006, opened up the chips' parallel power, "paving the way for the emergence of modern AI" (c173). The network is named AlexNet (c174), which also fixes the cosmetic "network alone". |
   | Cold 6 | The near-failure is told secondhand | Told as a beat with what c19 supports: the key early Sega contract, given up as the industry changed fast; the blog's "near-death brush with bankruptcy" (attributed); Sega's leaders helped avoid it; then the Taipei quote. The mistake itself and what was asked for are **not** sourced (handoff/05), so they are not said. Huang is now a character in ch.1 through his own sourced words and details: he lived nearby with his wife and children (c259, paraphrase, no quote marks); his first job at a Denny's in Portland at 15 (c05); "I was a dishwasher, I was a busboy, I waited tables" and "No one can carry more coffee cups than I can" (c257); then the coffee line (c04). |
   | Cold 7 | 2023 boom has no named trigger or product; 21% screen only | Spoken: the last quarter of fiscal 2023 "had fallen 21 percent from a year earlier, to about 6 billion dollars" (c238), then "AI is at an inflection point" (c236). Then generative AI and LLMs, the AI supercomputer in full production, "built around the H100, NVIDIA's new flagship chip" (c237, c262). It is not said that the H100 drove sales. No outside product is named. |
   | Cold 8 | "by our arithmetic" said six times; attribution tic | "by our arithmetic" is gone. Our own work is spoken only where it is truly worked: ch.2 ("We added up... Divide one by the other..."), the Promise ("we'll work out the 31 times ourselves") and ch.5 ("we built our own chart"; "The first sum is the one in our title"; "We also worked out, year by year..."). Routine attribution has moved to the on-screen source lines ("our sum" tags). Spoken "NVIDIA says/calls" now covers only NVIDIA's own boasts, quotes and the risk paragraphs. |
   | Cold 9 / Fact 3 | Payoff "grew 31 times because..." | No "because". The line is now: "So, three times, NVIDIA paid first for a buyer who had not arrived yet. When data-centre customers finally came, NVIDIA's sales beat even its own forecast, and over nine years they grew 31 times." This is the fact-checker's wording, with the M18 fix "data-centre customers" in place of "the data centre". |
   | Cold 10 | 1997: "as it did" then "nowhere near" | Now one line of thought with no turn back: "NVIDIA still depends on a few big buyers, though far less than in 1997. Back then, two board makers bought almost everything it sold. In fiscal 2026, two direct customers bought 22 and 14 percent..." The screen tags the comparison as ours (fact cosmetic). |
   | Cold 11 | Racks (fiscal 2026) then back to "the quarter" | Ch.4 runs in date order: Feb 2023, May, Aug, then the overnight correction, then the fiscal 2024 buyers, then the fiscal 2026 racks, ending on the chapter-2 callback. |
   | Cold 12 | "That bet came with a bill" vs all research | "While NVIDIA was building CUDA, its research bill ran far ahead of its profit." Then the sum, then "That bill covers all of the company's research, not CUDA alone, and in two of those years NVIDIA lost money" (amounts screen only; no causal link to CUDA). The callback in ch.5: "the research bill that once ran far ahead of its profit has grown more slowly than its sales". |
   | Cold 13 | "a licence to its technology" (whose?) | "a licence to NVIDIA's technology" (c209: "licensing our technology"). |
   | Fact 1 | Mellanox "agreed on 11 March" | "on 11 March 2019, NVIDIA announced it had agreed to buy Mellanox. Mellanox made the networking equipment that links computers inside a data centre." (c263, c254). The lettering reads "ANNOUNCED 11 MARCH 2019 (AGREEMENT SIGNED 10 MARCH)". |
   | Fact 2 | c168 quote placed after the named companies | Ch.6 order: competitors line (c167); then export rules (c164); then "NVIDIA says those rules have already harmed its position. It warns that the harm will grow if, among other things, buyers turn to competitors or 'if customers develop their own internal solution'." This keeps the 10-K's export-controls sentence (c168 note; Item 1A: "Our competitive position has been harmed by export controls, and ... will be further harmed ... if customers purchase product from competitors, if customers develop their own internal solution"). |
   | Fact 4 | "any law or company policy" | "...concerns Huang's relationship with a former executive of a customer, and whether it broke U.S. law or NVIDIA's own policies." This is the showrunner's wording, with "Huang's" for "his" so the pronoun is clear (M2). |
   | Fact 5 | "usually buying whole cabinets" | "By fiscal 2026, NVIDIA typically delivered its data-centre products as whole cabinets of computers, or as parts of them, along with software." (c180) |
   | Fact 6 | "Huang launched the DGX-1" | "NVIDIA unveiled the DGX-1" (c231). |

   Also applied from the safe-but-noted and cosmetic lists:
   - "Behind those sales was demand"; "it came after" (not "rested on"); "two reasons" profit grew faster; "stepped down" (not "left").
   - The deep-learning gloss is now c170's own wording ("the kind of AI that learns from large amounts of data").
   - "first time since NVIDIA began reporting the two apart" (c253's limit).
   - The buyback definition now follows a lead-in line.
   - The "built for" repeat is gone.
   - The bookkeeping lines L48 and L83 are cut or merged.
   - The outlook last sentence of the payoff is now a plain fact: "the year still has a quarter to run, to 31 January 2027".
   - The end card names no next video.
   - The "But" chapter openers were cut from four to two.
   - The Promise now says "own reports and its founder's own words", not "filings" alone.

2. **Checks run** (repo root):
   - `python3 pipeline/qa/ai_tells.py content/2026-12-14-nvidia-jensen-huang/script.md`:
     - first line `sentences 137, words 2181, mean 15.9, sd 5.6, short(<=5) 3, long(>=25) 3` (the count includes the header line);
     - PHRASE HITS, R10 FRAGMENTS, FILLER / LABELS, SAME OPENER, CHANNEL-CONTEXT, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS and **KNOWN-WRONG are all empty**;
     - RHYTHM: CV 0.35, longest flat run 3, 2 spoken sentences over 25 words, distinct first words 0.39 (draft 1: 0.39; pilot 0.42);
     - the repeated 4-word phrases are deliberate echoes: "a Denny's booth", "ran far ahead of its profit", "sales came from data centres", "who the money comes from".
   - `python3 .claude/skills/capital-unwrapped-brand/scripts/say.py --check .../script.md`: every year reads right ("nineteen ninety-three", "two thousand six", "twenty twenty-seven").
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`: **0 FAIL, 2 WARN**:
     - `PASS CLAIMS: 110 of 110 spoken numbers are in the ledger (scope: all); 264 rows, 219 on primary sources`;
     - `PASS QUOTES: 15 quotation(s) ... word for word`;
     - every own sum worked out again;
     - VALUE: 3 PASS.
     - The WARNs: 7 word amounts that are turns of phrase ("three bets", "two companies", "two reasons", "three times"); and 55 names not yet voiced.
   - `python3 pipeline/qa/fact_diff.py drafts/script_draft1_2026-12-14.md script.md`: 18 gone, 42 new, all intended. Saved in `audits/2026-12-14_fact_diff_draft2.txt`.
     - Gone: the spoken 5% and 27% (now screen only), June 2016 and "the quarter to October 2026".
     - New: Arm's dates and amounts, the 21% and about 6 billion, the H100, the age 15 and Portland, the new quotes.

3. **Open doubts:**
   - **Ch.3 speaks four figures** (93%, $40bn, $1.25bn, "more than half"); the limit is three. The 1.25bn is spoken because the ledger check compares every number in a row's says with its value. c251 has a value of 1.25bn, so its date says ("On 8 February 2022") needs that figure in the same row's says. Two ways out:
     - the source-researcher adds a value-less date row for 8 Feb 2022 (like c263 and c264), and the voice then says "SoftBank kept the money NVIDIA had prepaid";
     - or the 93% goes to screen only ("nearly all the cash and securities").

     The showrunner to choose.
   - **Says on a neighbouring row, for the same value-check reason:**
     - "in its fiscal 2023, the year to January 2023" sits on **c238** (same release, quarter ended 29 Jan 2023), not on c240.
     - "It covers every fiscal year from 2017 to 2026" sits on **c139** (as in draft 1).

     A value-less period row would be cleaner.
   - **Glosses that are ours and need a note:**
     - "the processor designer Arm" comes from Arm's own words in the kept release ("Our advanced, energy-efficient processor designs", About Arm, `research/sources/nvidia-8k-2020-09-14-arm-pressrelease.txt`). Please add it to c249's note.
     - "He knew the chain from the inside" is our inference from c05.
     - "a standard ... meaning the software instructions that games are written for" is labelled ours on screen (c256).
   - **Quote wording:**
     - The coffee quote is spoken mid-sentence with a lower-case "it had all the coffee..." The words are identical to c04.
     - "Sega's leaders" stands for the blog's "Sega's leadership".
   - **Hook (R2):** there is still no felt comparison for $215.9bn by 0:10. A per-day sum would need a new own row (for example c97 / 364, fiscal 2026 being 52 weeks). The scriptwriter may not add rows.
   - **Not done, outside the video folder:** `channel/SCRIPT_FLAWS.md` and `pipeline/qa/known_wrong.tsv` still lack the round-1 new flaws:
     - setbacks under-told;
     - the "by our arithmetic" attribution tic;
     - a "because" that no source makes for a measured span;
     - a quote moved out of its source sentence's context.

     They are for the showrunner (R11, same session).

4. **For the next stage:**
   - Cold-reviewer: work from `pipeline/qa/cold_review_prompt.md` on `script.md` only. The chapter numbers have changed (ch.6 and ch.7 swapped).
   - Fact-checker: re-check the lines changed since draft 1. Each is listed in the table above and in the fact_diff. The Sources section gives row ids, and its last line lists all 15 quotes word for word.
   - Spoken figures by chapter:
     - Hook: 215.9bn, 31x;
     - ch.1: 63/31%, $200m, 12x (plus the age 15);
     - ch.2: about $2.50 per $1, two cards, 15.3/26.2%;
     - ch.3: 93%, $40bn, $1.25bn, more than half;
     - ch.4: 21% to about 6bn, $11bn, $13.51bn;
     - ch.5: 31x, 56 cents, 96.6bn / 65.1bn;
     - ch.6: 22/14%, three years;
     - ch.7: dates only;
     - Payoff: 31x, 293.7bn, 90%.
   - Art-director, later (R12/P6): the visual notes changed in many places. `metadata.json` and `visuals/spec.py` still describe the old chapter order, and the old Arm, Mellanox and DGX-1 cards.
   - Voice gate 5: new names need test lines: AlexNet, cuda-convnet, H100, SoftBank, Arm, Sega, Portland, Taipei, "U.S.", plus draft 1's list (DGX-1, NV1, 10-Q, RIVA 128, GeForce 256, Direct3D, SGI, OpenGL, CUDA, GPU, AMD, PC).
   - Ch.7's rows go stale on 28 Dec 2026, and the payoff's nine-month figure on 15 Feb 2027.

5. **Definition of done met:** Yes, with the one open choice on ch.3's fourth spoken figure. The draft is at length, every linter is clean (ai_tells' required lists empty, say.py reads right, contract_check 0 FAIL), fact_diff shows only intended changes, and every round-1 REAL finding is handled as above.

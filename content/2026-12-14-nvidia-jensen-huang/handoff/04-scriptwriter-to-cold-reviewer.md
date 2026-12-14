# Handoff: scriptwriter to cold-reviewer and fact-checker (14 Dec 2026)

1. **Done:**
   - `script.md` draft 1 is written from outline.md revision 4. It has a Hook, a Promise, chapters 1-7, a Payoff, a Close and Sources.
   - Length: 1,971 spoken words, about 13.1 minutes at 150 words a minute.
   - Spoken figures per chapter are exactly those in handoff 03. Every other figure is screen-only (in the visual notes, with a source line).
   - Chapter 6 is one removable block:
     - Albert's investigation line is kept word for word.
     - The status words sit beside it.
     - Only Huang (as "the man who made the three bets") and Colette Kress are named.
     - It has no adjective of ours.
     - No November-2026 word appears anywhere else.
   - Our own data and sums are said as ours, with where they came from:
     - ch.2: the research-to-profit ratio, worked step by step;
     - ch.3: the 5% data-centre share and the 93% Mellanox ratio;
     - ch.5: our EDGAR pull; 31x worked out in words; 56 cents of profit; the data-centre share line; buybacks against research;
     - Payoff: the 90% data-centre share.
   - The three "After watching" lines are taught:
     - line 1: ch.4 (who buys and what) and ch.5 (the share line);
     - line 2: ch.1-3 and ch.5 (why profit grew faster);
     - line 3: ch.6, plus the Payoff's dated line (fiscal 2027 ends 31 Jan 2027).
   - First pass kept in `drafts/script_draft1a_2026-12-14.md`. Changes since then: long sentences split; quote marks now close before the full stop; "fiscal" defined in the hook; five meaning slips fixed:
     - Xbox "had a name" -> "NVIDIA's report for fiscal 2003 names it";
     - the unclear "it" for CUDA;
     - "a reason" followed by two reasons;
     - "Then" before the undated Sega contract;
     - the inflection-point gloss.
   - Also in drafts/: `fact_diff_draft1a_to_draft1.md` and `says_map_for_source_researcher.yaml`.
   - `claims.yaml` is **not changed**.

2. **Checks run** (from the repo root):
   - `python3 pipeline/qa/ai_tells.py content/2026-12-14-nvidia-jensen-huang/script.md`:
     - first line: `sentences 129, words 2006, mean 15.6, sd 5.6, short(<=5) 3, long(>=25) 5` (word count includes the header line);
     - R10 FRAGMENTS, FILLER / LABELS, CHANNEL-CONTEXT, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS and KNOWN-WRONG: all empty;
     - RHYTHM: CV 0.36; longest flat run 4; 1 sentence over 25 words;
     - distinct first words 0.39, under the 0.6 flag (the pilot is 0.42);
     - repeated 4-word phrases are deliberate echoes: "two NVIDIA graphics cards", "bought 63 and 31 / 22 and 14 percent", "billion dollars of sales".
   - `python3 .claude/skills/capital-unwrapped-brand/scripts/say.py --check .../script.md`: every year reads right ("nineteen ninety-three", "two thousand six", "twenty twenty-six"). These read literally and need a test line at gate 5: DGX-1, NV1, 10-Q, RIVA 128, GeForce 256, Direct3D, SGI, OpenGL, CUDA, GPU(s), AMD, PC.
   - `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script`, on the real ledger: **`5 FAIL, 3 WARN`**.
     - The cause: every row still has `says: []` and `scope: [Hook]`, so the 4 hook numbers have no covering row ("215.9 billion", "2026", "31", "2023").
     - Both are ledger fields. The scriptwriter may not edit `claims.yaml`.
   - The same check on a scratch copy in /tmp, with `drafts/says_map_for_source_researcher.yaml` applied and `scope: all`:
     - `0 FAIL, 2 WARN`;
     - `PASS CLAIMS: 104 of 104 spoken numbers are in the ledger (scope: all)`;
     - `PASS QUOTES: 11 quotation(s) in the script are in the ledger, word for word`;
     - VALUE: 3 PASS lines.
     - The WARNs: words such as "three bets" and "two board makers", which are turns of phrase or counts, not figures; and 49 names the voice has not said yet (gate 5).
   - `python3 pipeline/qa/safety_check.py content/2026-12-14-nvidia-jensen-huang`: `0 FAIL, 2 WARN`. The WARNs are no description yet and no captions.srt yet; both belong to later gates.
   - `python3 pipeline/qa/fact_diff.py drafts/script_draft1a_2026-12-14.md script.md`: 17 gone, 15 new. All intended: the quote punctuation, "fiscal 2026" in the hook, "fiscal 2027" in the payoff, and sentence splits. Saved in drafts/.

3. **Open doubts:**
   - **Ledger work is needed before this gate can pass** (source-researcher). Copy `drafts/says_map_for_source_researcher.yaml` into the rows' `says`, then set `scope: all`. Two mappings are loose and want a better row:
     - The date "11 March 2019" / "Mellanox in 2019" sits on c234, Huang's quote row with the same release and date, because c233 carries a 6.9bn value that the spoken words do not say.
     - "fiscal 2024" sits on c225 for the same reason (c226's value is 40).
   - **Spoken without an exact row:**
     - The script says "two NVIDIA graphics cards" (c57: "GTX 580 GPUs"). The outline's "game cards" was not said, because no row says a GTX 580 is a gaming card. A row that does would let the ch.2 flip say "game cards".
     - "short for graphics processing unit" (ch.1) has no row.
     - "deep learning, a way of training AI" (ch.3) is our gloss.
   - **Ch.6 line kept verbatim at Albert's request:** "whether any law or company policy was broken". The 10-Q (c142) says "any violation of U.S. law or our policies". For the fact-checker to weigh; it is not changed.
   - **Ch.6 reinstatement:** the script says "satisfied with his ability to lead NVIDIA", as the outline does. The filing says "with respect to his candor and his ability to lead"; "candor" is left out on purpose, by the outline's ban.
   - **Departures from the outline** (deliberate; please judge them):
     - Ch.4 is told in date order, so it ends on the "overnight success" correction, not on the $13.51bn line. The result line comes third, and the buyers (fiscal 2024) come after August 2023.
     - Ch.7 ends on the c168 quote as the outline asks, but the risks come in the order governments, then own chips.
     - The c166 date (new US rules, 19 Nov 2026) is dropped from ch.7, because the brief allows no November word outside ch.6.
     - The 63% / 31% of 1997 is not repeated aloud in ch.7, so it stays within three spoken figures; the pies show it.
   - **Close / end card:** the next video is undecided (the pilot is not yet public; the board says Albert picks the next topic). The end card names no video. Its first sentence points to our sources instead, and the next-video line needs Albert.
   - The chapter count is 7, above the template's 3-6. The outline chose this.

4. **For the next stage:**
   - The cold-reviewer works from `pipeline/qa/cold_review_prompt.md`. The fact-checker reads the Sources section: each line gives row ids. The quotes are listed word for word at the end.
   - Spoken figures by chapter:
     - Hook: 215.9bn, 31x;
     - ch.1: 63/31%, $200m, 12x;
     - ch.2: about $2.50 per $1, two cards, 15.3/26.2%;
     - ch.3: about 5%, 93%, 27%;
     - ch.4: $11bn, $13.51bn, more than half;
     - ch.5: 31x, 56 cents, $96.6bn / $65.1bn;
     - ch.6: dates only;
     - ch.7: 22/14%, three years;
     - Payoff: 31x, $293.7bn, 90%.
   - Our sums said aloud as ours: c29, c56, c189, c247, c126, c130, c139/c138, c82.
   - The rows in ch.6 go stale on 28 Dec 2026. Only that block is re-read and re-recorded.
   - Status.md section 3 boxes are not ticked; that is for the showrunner after checking.

5. **Definition of done met:** No, for one reason only. The script is at length, ai_tells' mandatory lists are empty, say.py reads right, safety_check shows 0 FAIL and fact_diff shows only intended changes. But `contract_check --stage script` is not 0 FAIL on the real ledger until the source-researcher fills `says` (map provided and tested) and sets `scope: all`. Handed over so that ledger step and the reviews can proceed in parallel; the cold review should not be scored as final until that check is re-run clean.

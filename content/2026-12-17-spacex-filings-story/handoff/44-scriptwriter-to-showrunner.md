# Handoff: scriptwriter to showrunner (19 Dec 2026, draft 3v, after Albert's notes on the full video v1, R15 and R16; for the source-researcher, then a fresh cold review and fact review)

1. **Done:** I wrote draft 3v in `drafts/script_draft3v.md` (Script sha 10b960d7743e). It is not yet in script.md, which is still 3u, so the voice and pictures are unaffected. To land it: `cp drafts/script_draft3v.md script.md`. The title line, line 3 and the Changes entry all name 3v. The plan Albert saw is `drafts/ch5_6_plan_3v.md`.
   - **Hook, paragraph 3:** "with records from NASA and the FAA". At 0:20 Albert heard "nasa's".
   - **Chapter 1, paragraphs 9-10 (1:20):** the first failure is now dated, "the one that failed in March 2006", and the NASA deal is tied to it with "Later that same year, on 18 August 2006". It no longer reads as months after the 2002 incorporation.
   - **Chapters 5-6 (9:20 onward), rebuilt around one question:** where is the money going, and can the business pay its own way? In order:
     - the bonds are said as borrowing;
     - the pile of about $100bn at 30 June (c156) is the starting point;
     - "building" is defined as things that last for years: data centres with AI computers, rockets and launch sites, and satellites (c153, c154);
     - the cash the business brought in is spoken, $9.6bn (c76);
     - the investments are named: almost all government bonds (c155);
     - AI's $2.18 is spoken beside Starlink's 29 cents and the rockets' 91 cents (new rows c158, c159);
     - the backlog is about four quarters of sales (c157);
     - the computer lease is explained as rent over about five years;
     - Starlink's building is named: satellites and ground stations;
     - one closing line says where the money goes.

     Cut from the voice: the dish kits, the Q2 cloud and Starshield card, and the word "nameplate". The paragraph count is unchanged at 62, so later paragraphs keep their picture steps.
   - **R16 across the whole script:** I added 16 summary sentences:
     - hook p1, promise p6
     - chapter 1: p10, p12
     - chapter 2: p19
     - chapter 3: p26, p27
     - chapter 4: p34, p35, p36
     - chapter 5: p45
     - chapter 6: p46, p47, p50
     - chapter 7: p52, p53

     24 picture notes now carry a "MEANS: ..." line.
   - **Picture notes for chapters 5-6** describe the infographics to draw:
     - a ROCKETS | STARLINK | AI table that gains one row per step (sales, operating result, building spend, building per $1 of sales);
     - a gauge for the pile of money;
     - bars of cash coming in against building going out, with the gap shaded;
     - a recap table of what each business builds.
   - **claims.yaml:** I filled `says` on c153-c157 only, as allowed (each phrase moved from `says_planned` into the matching sentence; `used_in` set to [script]; c156's says is lowercased "by the end of June..."). No other row was changed.
   - **Proposals for the source-researcher:**
     - `drafts/says_proposed_draft3v.yaml`: says for c03, c50, c68, c76, c83, c89, c94, c141, c158 and c159.
     - `drafts/claims_proposed_draft3v.yaml`: new rows c158 (Starlink 1,543 / 5,248 = 29.4 cents) and c159 (rockets 1,606 / 1,767 = 90.9 cents). Both are own sums already in c73's note.
2. **Checks run** (all in `audits/2026-12-19_scriptwriter_checks_draft3v.txt`, on a check copy that has since been deleted):
   - **contract_check --stage script, with the proposals applied:** 0 FAIL, 3 WARN. The WARNs are words-as-numbers, names and no fact review yet; none is a new kind. On the ledger as it stands: 11 FAIL, each cleared by the proposed says and rows.
   - **check_quotes:** exit 0.
   - **ai_tells:** KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR shows the same 2 anchored lines as 3u. One self-answered question, as in 3u. Distinct first words 0.61.
   - **say.py --check:** exit 0. "0.6" is read as "point six" and "2006" as "two thousand six".
   - **fact_diff 3u -> 3v:** 0 facts gone, 42 new, all intended. It also flags two spec.py cards that still hold deleted words: "across those nine" and "a different matter".
   - **join_check:** exit 0. Joins were not measured because there is no hook.wav.
   - **note_screen:** 3 FAIL, 4 WARN, all in paragraphs 37-48. Each is spec.py still drawing 3u's pictures (the Q2 card, the 60 on the Starship step) or 3v's notes naming pictures not yet drawn ($100B, $705M, 60 on the Louisiana step). These clear when the art-director rebuilds chapters 5-6.
3. **Open doubts:**
   - **Length.** The spoken words went from 2,363 to 2,925, about 19.5 minutes at 150 words a minute, against the brief's 14 minutes. Chapter 5 went from 318 to about 560 words and chapter 6 from 297 to about 450, because R15 and R16 add context. If Albert wants it shorter, the candidates are the Moon contract line, the sales-lines list in paragraph 39 and the Anthropic sentence. All three carry R14 items.
   - **Hook p1** now has a summary sentence ("Spending was running ahead of what its customers paid it."). That changes the opening Albert approved, so it needs a new opening pace check.
   - **Our readings, for the fact-checker to weigh:** "Much of next year's sales is already signed, then" (67% of $63bn against Q3 sales); "so less comes out of the cash pile straight away" (the lease); "With that many, he alone could decide any vote of the shareholders" (82.3%); "If that one customer left, about a third of the company's sales would go with it" (34.5%).
4. **For the next stage:**
   - **Source-researcher:** apply the two proposal files with `drafts/apply_says.py`, then run contract_check on script.md once it is landed.
   - **Art-director:** rebuild chapters 5-6 from the picture notes, and add each "MEANS:" line to its card or chart (R16). Remove the two leftover spec.py cards that fact_diff flags.
   - **Voice:** re-voice the hook (the NASA line and the new summary sentence), chapter 1 paragraphs 9-10, and every paragraph with a new sentence.
   - **Reviews:** a fresh cold review and a fact review against the landed sha.
5. **Definition of done met:** no.
   - The draft is written, and every linter is clean with the proposals applied.
   - The ledger as it stands has 11 FAILs until the source-researcher applies the proposals.
   - note_screen fails until the pictures are rebuilt.
   - The length is about 5.5 minutes over the brief.
6. **Suggestion:** NEW. A check that a financial-number sentence is followed within the paragraph by a summary sentence (R16) and that the matching picture note has a "MEANS:" line. ai_tells could flag a paragraph whose last money figure is in its last sentence. In 3u that pattern would have caught p26, p34, p36 and p45, four of the 16 sentences added here by hand.

Boxes for the showrunner to tick (status.md section 3), each with its evidence:
- **Script draft written:** drafts/script_draft3v.md, Changes entry "Draft 3v".
- **Linters clean with the proposals applied:** audits/2026-12-19_scriptwriter_checks_draft3v.txt.
- **Albert's 0:20 and 1:20 notes fixed:** hook p3 and paragraphs 9-10.
- **Not tickable yet:** ledger 0 FAIL (waiting on the source-researcher) and note_screen 0 FAIL (waiting on the art-director).

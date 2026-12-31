# Handoff: source-researcher to scriptwriter, then cold-reviewer and fact-checker (31 Dec 2026, script draft 1)
1. **Done:** says of draft 1 checked row by row and applied where the source holds them; 14 of the 15 proposed rows applied (c238 rebuilt on the events page); owed rows added: c229, c230, c238, c239 (no split of sales by product); also c240 to c249. The ledger is now 248 rows: 151 primary, 54 secondary, 43 our own sums; 151 of the 205 sourced rows (74 percent) are primary. `script.md` untouched. Boxes for the showrunner to tick: none beyond handoff 03.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL; `quote_ground`, `xbrl_match`, `evidence_check` 0 FAIL; `safety_check.py` 0 FAIL; `claims_sweep.py` 8 sentences to read, answered below; `scripts/precheck.py --stage script` is run on the commit that carries this note, and its result is in the hand-back.
3. **Open doubts:** **a PASS does not mean the draft is right: no check can see the lines in the table below. Lines 1 to 5 are wrong and must change before the reviews.** No recording has been heard.
4. **For the next stage:** at the redraft, name c239 beside c137, c246 beside c12, and c240 to c245 where used, in Sources (the words on c137 and c12 today rest on those rows). Add c249 to the $28.4M card.
5. **Definition of done met:** for the ledger, yes. The script needs the changes below.
6. **Suggestion:** NEW: before a script says "we found nothing", search the WHOLE source, not our saved excerpt. Evidence: Credo's own page lists the causes of dropped links (c240); our excerpt had left that passage out, and the draft said no Credo paper explains it. Second time in two days (Customers E and F, handoff 03).

## Sent back, by row
| # | Row | The draft says | Why not | Wording the source supports |
|---|---|---|---|---|
| 1 | c240 | Ch. 1: "We found nothing from xAI that explains why those links dropped, and nothing in the Credo papers we read." Card: WHY DO THEY DROP? NO EXPLANATION FOUND FROM XAI OR CREDO | **False.** Credo's own page, the one quoted two lines later, lists causes | "We found nothing from xAI that explains why its links dropped. But Credo's own site lists many possible causes for links of light: heat, faulty parts, damage while fitting them, even software." Card: MANY CAUSES: HEAT, FAULTY PARTS, DAMAGE WHEN FITTED, SOFTWARE (c240) |
| 2 | c101, c231, c242 to c244 | Ch. 4: "The filings we read don't say whether it was Customer D, or the customer that cut back in 2023." Card: CUSTOMER D? | **Wrong for D.** The older filings match it: 33 and 42 percent in 2024, 42 and 38 percent in 2025, 63 percent for the year | "By our matching, it was Customer D, the one that has since shrunk. The filings we read don't say whether it was also the customer that cut back in 2023." Card: CUSTOMER D, OUR MATCHING |
| 3 | c206, c245 | Ch. 6: "From then on, Credo would be making parts for both kinds of link." | **Wrong.** The same release says Credo already had light parts | "Credo already sold some parts for light. Now it would own the maker of the light chips too." |
| 4 | c18, c63 | Close: "What xAI asked Brennan for was a purple copper cable" | No source says xAI asked for purple; Brennan says not all his cables are purple | "What xAI asked Brennan for was a copper cable, seven metres long." |
| 5 | c75, c241 | Ch. 5: "it probably goes from seven down to five", left alone | Superseded: on 9 December 2026 he spoke of a "7 m or 6-m reach" at that speed, by transcript | Add: "By December 2026 he was putting it at six or seven." Card: 5 M, SEPTEMBER 2025; 6 OR 7 M, DECEMBER 2026 |
| 6 | c166, c168 | Ch. 4: "Still, nothing ties those customers down." | Too strong: the filing says "generally" | "Still, little ties those customers down." |
| 7 | c209 | Ch. 4: "Brennan believed it would bring Credo many customers" | He wrote "multiple" | "...would bring growth from several customers" |
| 8 | c131, c233 | Ch. 6: "another buyer of light turned up"; "for 249 million dollars" | SpaceX had agreed the deal in May; it paid in its own shares | "Less than six weeks later, another purchase of light was completed"; "for 249 million dollars in its own shares" |
| 9 | c16 | Ch. 1: "This wasn't Colossus, xAI's giant data centre in Memphis, but an earlier site." | He says only "another data center", before xAI moved into its own; the name is our reading | "By his account that row stood in another data centre, before xAI moved into its own." |
| 10 | c75 | Ch. 1: "by Brennan's rule of thumb"; stamp HIS RULE OF THUMB | He gave one estimate, not a rule | "going by what Brennan says of the next speed up, a faster signal means a shorter copper cable"; stamp HIS ESTIMATE |
| 11 | c220, c222 | Ch. 1 and 2: "had made cables up to seven metres"; "had been making them for about six years" | The filing says "created" and "developing", not selling | "had developed"; "had been working on them for about six years" |
| 12 | c207, c230 | Ch. 3: "the companies that own the biggest data centres" | Some lease | "that run" |
| 13 | c21 | Card: MEANS: UP TO A THIRD OF THE WORKING TIME GONE | The top figure is 30 percent, under a third | MEANS: UP TO 30 OF EVERY 100 HOURS LOST |

## The script may not say
That light links drop for unknown reasons (1); that the 63 percent buyer cannot be matched to D (2); that Credo was a copper-only company before April 2026 (3); that the 7-metre cable was Credo's first of that length (c220); any sales figure for the cables, or for the 7-metre one (c239: none exists).

## claims_sweep, each line answered
"doesn't say how much": c239, whole filing searched. "doesn't name" (website): c22 note. "first approach": c90 "initially". "might never have existed": c91 "maybe the product category doesn't exist". "first of these cables": c237 "we created AECs, a new category". "didn't say who it was": c101 note. "don't say whether it was Customer D": **sent back, line 2.** "SpaceX's filing doesn't say": c131 note. The $28.4M card: c249.

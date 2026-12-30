# Handoff: source-researcher to scriptwriter (30 Dec 2026, for script draft 4)

1. **Done:** every correction asked for after round 3 is in `claims.yaml` (324 rows; new: c311 to c324); the Senate exchange and Scherer's two paragraphs are saved whole; Sources of draft 3 rebuilt with the right pointers; no spoken word changed. Checks after the changes: `contract_check.py --stage script` 0 FAIL, 42 WARN (draft 3 text); `quote_ground.py` 0 FAIL; `evidence_check.py` 0 FAIL; `own_sums.py` 46 sums, 0 differ.
2. **For the next stage: facts and words ready for speech**

| Topic | What may be said | Rows |
|---|---|---|
| Pentagon case, California | "A California court ruled largely in its favour, and the government has appealed." It appealed the injunction AND the final judgment (page 251) | c160 |
| The 2026 results | "results for the whole of 2026, on a day not yet announced". Never "first full-year results"; never "then" against March 2027 | c223 |
| Has each computer supplier's payment been split out? | No. I searched the prospectus and the two SEC letters for every supplier's name and found no amount paid. "It says what it has promised each of them, not what it has paid each of them so far." | c320 |
| Leases not yet started | "mostly for computing", never "all"; the filing says "primarily related to compute and infrastructure capacity". "About nine times as much" in nine months | c206, c319, c324 |
| Why it lists, in his words | Dimon asked why list now. Amodei: "the more cash we have on hand, the more buffer we have". PRESS-ONLY, and by ear before the voice. Gloss: spare cash if fewer customers come than it ordered computers for | c36, c313, c314 |
| The 6.6 billion | "After paying its day-to-day bills, it was left with 6.6 billion dollars of cash." | c70, c315 |
| What the 6.6 billion is not | Not sales, not profit, and not after buying equipment (0.9bn) or prepaying leased equipment (2.0bn). Part is timing: unpaid bills added 4.4bn. The filing expects significant cash use ahead | c70, c315, c317, c318 |
| Scherer's 582 billion | "Critic Matt Scherer counts at least 582 billion that can't be cancelled." Always his count and his name; five companies, from an earlier draft of the prospectus. His "effectively debts" is about these promises, not all 900 billion. If the name does not fit, strike the figure | c150, c311 |
| Senate, July 2023 | Hawley put 300 million and at least 10 percent to him; Amodei: "That sounds broadly correct." The cloud commitment comes a few questions later: "later in the same exchange" | c312 |
| Authors' settlement | "The company disputes any wrongdoing": its words are on page 250. The publishers', subscribers' and Reddit cases have their own rows | c155, c322, c323 |
| The 26 billion private sale | The split IS given (my notes on c105 and c115 were wrong): Google 10, NVIDIA 10, AMD 2.5, Broadcom 1, Micron 1, Microsoft 1, TSMC 0.5. "20 of the 26 billion came from Google and NVIDIA" | c115, c316 |
| Rule-breaking customers | 5 to 7 percent of sales; it expects the share to fall and calls the effect uncertain | c54, c321 |
| "The money goes round in a circle" | The saved worry is about the whole AI sector, not Anthropic alone: say so | c220 |

3. **Pointers when the Sources are rebuilt:** "isn't expected to be spent until after 2030" = c225 with c209, not c224; "short deals at higher prices" = c63 with c309, not c225. c224 (leases as half of the promises) needs a phrase of its own if spoken: send me the line.
4. **Open doubts:** by ear before the voice: c24, c25, c36, c313. The results date: check weekly. `drafts/script_draft4.md` was being written while I worked; I read only its Dimon line: the source joins the two quotes with "He added that", so say "he added", not "because".
5. **Definition of done met:** yes for what draft 4 asked; its new `says` follow when it is saved. Rows on primary sources: 244 of 324 (75%; 46 are our own sums).
6. **Suggestion:** none.

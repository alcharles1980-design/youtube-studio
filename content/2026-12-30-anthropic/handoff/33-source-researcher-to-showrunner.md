# Handoff: source-researcher to showrunner (30 Dec 2026; sensitive rows, draft 10 says, safety_check answers)

1. **Done:** `claims.yaml` only. 52 rows now say `sensitive: true`: the seven named, plus the Senate exchange, FTX and Bankman-Fried, the authors', publishers', Reddit, subscription and four-state cases, the FTC demand, the Pentagon dispute, the "dictators" note, his words on OpenAI's leaders, and Scherer. 15 of them had no re-check date and got one: 5 Jan 2027 for the Pentagon rows, publishers and Reddit; 20 Jan 2027 for the authors' case and the Bankman-Fried conviction. Fixed records (the hearing, dated letters and articles) have none: POLICY third read, B, asks for a date only where a later report can replace the row. Draft 10 `says` applied to c155, draft 11 `says` to c157 and c159. No fact, value or quote changed.
2. **Checks run:** on the real folder, draft 11: `safety_check.py` 0 FAIL, 38 WARN (answers below); `contract_check.py --stage script` 0 FAIL, 41 WARN; `evidence_check.py` 0 FAIL; `quote_ground.py` 0 FAIL, 2 WARN (c199, c302: numbers in words). Primary sources: 266 of 349 rows, 49 more are our own sums.
3. **Open doubts:** (a) CLOSED by draft 11: the script no longer says subscribers are suing (c159). (b) W30: the four states' complaint was not read, only NPR's report (c163). (c) W31: c221 covers only the states' case; the other denials are c322 and c323, which have no `says`. The compliance officer should read (b) and (c). (d) I left out c54, c321 and c165 (customers breaking its rules; its models' harmful actions): the company's own disclosures, accusing no named party.
4. **For the next stage:** the script changed (drafts 10 and 11), so the last fact review is out of date. On 5 Jan 2027 the live rows fall due: the upload check fails from then until each is read again and `rechecked` is written; the voice and render stages warn already. The answers below are proposals for status.md, "Answers to MEDIUM and WARN items". They do not replace the compliance review.

| No. | WARN (first words) | Proposed answer |
|---|---|---|
| W1 | weak: "There's no force on earth ..." | Accepted. "Bankrupt" is his own word about a supposed case, set up as one in the line before (c28). |
| W2 | weak: "That included 1.5 billion to settle ..." | Accepted. Settled is the filing's status (c155); the company's denial follows at once. |
| W3 | weak: "FTX went bankrupt ..." | Accepted. The sale is in FTX's bankruptcy court notice (c201); the total is credited to The Block (c204). |
| W4 | 4 sentences with accusation words | Accepted. Each has a sensitive row: W6 c155, W7 c13, W12 c198 and c199, W30 c157, c159 and c163. |
| W5 | "That included 1.5 billion ..." | Accepted. Court order read (c302). "A judge wrote", not "was found liable": there was no trial. The fair use ruling is on screen (c303). |
| W6 | "In its prospectus, the company says ..." | Accepted. Page 250: "Though we dispute any allegation of wrongdoing" (c155). |
| W7 | "Amodei was under oath ..." | Accepted. The record says the witnesses were sworn in (c13). It describes the setting and accuses nobody. |
| W8 | "They don't control any board seats ..." | Accepted. Exact words, official transcript (c13). |
| W9 | "Senator Josh Hawley said the press ..." | Accepted. The senator's figure, credited to the press; Amodei: "That sounds broadly correct." (c15, c312). |
| W10 | "This investment came with a commitment ..." | Accepted. Exact words, official transcript (c14). |
| W11 | "One big funding round ..." | Accepted. Anthropic's own announcement (c11); the conviction follows in the next sentence. |
| W12 | "He was later convicted of fraud ..." | Accepted. Justice Department release: found guilty, 25 years (c198, c199). Failed appeal on screen (c200). Nothing says Anthropic's money was stolen. |
| W13 | "FTX went bankrupt ..." | Accepted, as W3. |
| W14 | "Amodei wrote to his staff ..." | Accepted. Second-hand; the script says WIRED got the note and that we have not seen it in full (c22). |
| W15 | "This is a real downside ..." | Accepted. Exact words as WIRED printed them (c23). |
| W16 | "Unfortunately, I think ..." | Accepted. As W15 (c22). The script names no leader as a dictator. |
| W17 | "One critic, Matt Scherer, argues ..." | Accepted. His opinion, under his name, limited to promises that cannot be cancelled (c150). |
| W18 | "Amodei met the Secretary of War ..." | Accepted. Appeals court opinion, printed page 10 (c247). |
| W19 | "Hegseth praised Claude ..." | Accepted. The same passage; praise and demand are both told (c247). |
| W20 | "Amodei held on to two limits ..." | Accepted. The prospectus gives both (c245). |
| W21 | "His answer came two days later." | Accepted. Meeting 24 Feb, statement 26 Feb 2026 (c247, c32). |
| W22 | "We cannot in good conscience ..." | Accepted. Exact words, his published statement (c32). |
| W23 | "A dispute over those limits ..." | Accepted. The government's side, in the court's words (c248). |
| W24 | "Hegseth directed it in February 2026 ..." | Accepted. The prospectus says he directed it; the letters came on 4 March (c246). |
| W25 | "In March 2026 it ordered Claude off ..." | Accepted. Court opinion; the bar is limited to work for the department (c264, c328). |
| W26 | "A California court ruled ..." | Accepted. Said with the government's appeal (c160). Re-check 5 Jan. |
| W27 | "In Washington, an appeals court ..." | Accepted. The loss is said straight after the win, with the request for a rehearing (c161, c222). Re-check 5 Jan. |
| W28 | "The week he met Hegseth ..." | Accepted. His view, from CBS's transcript (c33); the prospectus warning follows it. |
| W29 | "Yet the company's prospectus ..." | Accepted. Exact words of the filing (c218). |
| W30 | "The company is being sued over how it sells ..." (draft 11) | Accepted, with doubt (b). It says what each case is or who sues, as the filing and NPR do (c157, c158, c159, c163), and the denial follows. |
| W31 | "Anthropic disputes the claims ..." | Accepted, with doubt (c). Denials: c221, c322, c323. Re-check 5 Jan that "unproven" still holds. |
| W32 | "Before the listing, he wrote ..." | Accepted. Opinion under Scherer's name, with its condition "if Anthropic went public" (c149). |
| W33 | "He also says Anthropic and six ..." | Accepted. His opinion (c220). The company's letter and another analyst's opposite view follow. |
| W34 | "Amodei half answered that ..." | Accepted. Exact words, official transcript (c14). |
| W35 | "It was reported to be 300 million ..." | Accepted. Said as reported (c15). |
| W36 | "In that Senate room in 2023 ..." | Accepted. Our image for the commitment he described (c14), with no new fact. |
| W37 | political words (conservative) | Accepted. His own word for careful planning (c25), not politics. The Pentagon dispute gives both sides (W23 to W27). |
| W38 | captions.srt missing | Not due yet: it is made after the voice step. |

5. **Definition of done met:** yes for the ledger.
6. **Suggestion:** NEW: `rules.py find "sensitive"` finds no rule on when a sensitive row needs `stale_after`, and `content/_template/claims.yaml` does not describe the `sensitive` field at all. Add one line to the template.

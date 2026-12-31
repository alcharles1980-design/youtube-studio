# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026), script draft 4

1. **Done:** `script.md` is draft 4 (copy: `drafts/script_draft4.md`): about 2,730 words, about 16:50 at v7's 162 words a minute (draft 3: 2,656; outline 16:08). `drafts/says_proposed_draft4.yaml`: says for 64 rows, four new rows (c286, c288, c289 helpers; c287, the US rule, a saved line of the 10-Q) and the withdrawn phrases of c121, c123 and c129. `drafts/changes_log.md`: every changed sentence with its source line. `claims.yaml` untouched. "Line" is draft 3's.

## The REAL findings, before and after
| Finding | Line | Before | After |
|---|---|---|---|
| Fact 1 | 62 card | LEASES LEFT OUT, BOTH YEARS | 1991: DEBT AS THE FILING LISTS IT, A FEW EQUIPMENT LEASES INCLUDED; NOW: BORROWINGS ONLY, LEASES LEFT OUT. The voice: "it leaves out today's leases" |
| Fact 2, cold 1 | 51 to 53 | It took two days to turn that into a bet; DAY ONE, DAY TWO; a signed page | July: the agreement behind the 300 billion. 22 September: Ellison's statement, set beside his 2008 "gibberish". 23 September: OpenAI made public how big July's agreement was. No link between the two September facts is claimed |
| Fact 3 | 6, 8, 11, 12, 53, 55, 67, 75, voice and cards | has promised Oracle the money; OpenAI's promise; put its price on the deal | "its partnership with Oracle was worth more than 300 billion dollars over five years", OpenAI's statement; "The terms aren't public, so we can't say how much of that 300 billion OpenAI has to pay"; 60 billion a year is "by our sum". The word "promise" is gone from voice and cards |
| Fact 4, cold 2 | 29, 32 | 1986, then the hurricane; Nobody could control it, as he put it, and in 1990 | The hurricane, "Then, in 1986"; "Four years later, in 1990" |
| Fact 5 | 79 | a dated source shown on screen | a source named on screen, or is our own sum |
| Cold 3 | 37 | Asked what had kept him going, he said | "I had no choice," he said, because otherwise there wouldn't be any Oracle left |
| Cold 4, 5 | 75, 76 | The danger ... sales it has been promised; we can't tell yet | One verdict: no; what is the same, what is different (the 1991 side now matches chapter 3: sales taken back, a loss, banks pulling back); three things that could change it |
| Cold 6 | 60 | ends on 143 dollars | adds "the building alone cost more than everything it sold" and 29.8 billion more out than in |
| Cold 7 | 61 | no amount | investors put in 39.7 billion; the dearest bonds cost 8.65 percent |
| Cold 8 | 6 | the sum first, turned inside out | plain order, with the comparison to a year of Oracle's sales right after |
| Cold 9 | 11 to 14 | seven figures | one new figure, 38.2 percent, with "more than a third"; 67.4 on the card; 77 percent and 18.1 billion moved to chapter 5 |
| Cold 10 | chapter 3 | 1990, 1993, 1991, 2007 ... 1991 | profit taken back, cash, bankruptcy talk, firings ("In 1990, the managers were still"), loss and the Forbes line, rescue, the 1993 settlement |
| Cold 11 | throughout | by a 2007 report (twice), By Oracle's own account, By our sum (profit), anywhere we could find | on the cards; one "we haven't found" left |
| Cold 12 | 27, 28, 36, 37, 43, 71, 74 | he said in 1997; Ellison said in 2016 | the interview and the speech are introduced once, then leaned on; 1997 is spoken three times |
| Cold 13 | 71 | two quotes joined by "And" | the 1997 quote moved to chapter 6; chapter 7 ends on CRN's report of his words |
| Cold 14 | 50 | at the front door, at the White House | Oracle came in by the front door. On 21 January 2025, Ellison stood at the White House |
| Viewer 1 | 69 | a new US rule | A US rule of November 2026 restricts some advanced computing services for customers based in certain places |
| Viewer 2 | 42 | the next year Oracle was making money again | In the year to May 1994, it made a profit of 283.7 million dollars |

Also taken: fact notes 6, 8, 9, 10, 11 and 12; cold 16, 17, 19, 20, 22, 23, 24; the 1991 loan terms are now spoken.

2. **Checks run:** `contract_check.py --stage script` with the says: 0 FAIL, FIX-QUOTES PASS; without them: 114 FAIL, all awaiting the says. `ai_tells.py`: must-be-empty lists empty except two FILLER words inside his quotes and five months whose year stands in the sentence before. `claims_sweep.py` with the says: 14 sentences, plain words ("first wife", "build first") or full searches already in the rows' notes (c122, c124, c133). `safety_check.py` with the says: 0 FAIL, no advice wording. `say.py --check` read. SCOPE on c150: "took some contracts out" covers both the cancelled ones and those it doesn't expect to serve.
3. **Open doubts:** (a) length: about 40 seconds over the outline; the additions the reviewers asked for did it. (b) His words in chapter 7 (c238) are CRN's report, not heard: only the unbroken part stands in quotation marks. (c) The date of the firings: his own "in 1990" about changing the management is in the saved interview but in no row's quote; the voice dates only the managers (c275). (d) "OpenAI is the customer that pays to use them" rests on c123, with no amount.
4. **For the next stage:** please correct the notes of c163, c268, c131 and c132 as the says file lists. Wanted, not written: the date of the firings; what a lender may do if pledged shares fall; anything to set 8.65 percent beside; the interviewer's question before "I had no choice".
5. **Definition of done met:** yes for the draft; the contract check closes when the says are applied.
6. **Suggestion:** NEW: `contract_check.py` could list every noun we put on a sourced sum ("promise", "price", "deal") beside its row's own noun ("partnership"): fact finding 3 passed three drafts that way.

Boxes for the showrunner: none new.

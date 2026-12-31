# Handoff: source-researcher to scriptwriter, then cold-reviewer and fact-checker (31 Dec 2026, script draft 2)
1. **Done:** draft 2's says checked against each row's source: 211 proposed, 205 applied whole, 6 cut back to the words the source holds (three sentences, below). Six rows added, c250 to c255, that show why. The ledger is now 254 rows. `script.md` untouched.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 59 WARN; `safety_check.py` 0 FAIL; `claims_sweep.py` 10 sentences, each answered in handoff 07 and agreed. `precheck.py --stage script`: run on the commit that carries this note; the result is in the hand-back.
3. **Open doubts:** **a PASS does not clear lines 46, 47 and 52: the says there cover only part of the sentence.** No recording has been heard.
4. **For the next stage:** change the lines below before the reviews. xAI as Customer A is marked as our reading each time it is spoken (lines 7, 44, 67). The 18 and 78 percent appear only together, on the card of line 46.
5. **Definition of done met:** ledger yes; script, after the changes below.
6. **Suggestion:** NEW: a says cut to a fragment lets a wrong sentence pass; the check could WARN when a row covers under half of a sentence that holds a number. Evidence: c55, line 46.

## Refused (sentence not supported as spoken)
| `script.md` line | Row | The draft says | Why not | Wording the source supports |
|---|---|---|---|---|
| 46 | c55, c250 to c252 | "Customer A's smallest of the six we can trace" | We can trace a seventh: about 10 million dollars in the quarter to 2 November 2024, smaller still | "The quarter it starts from was the smallest of Customer A's latest six, at about 43 million dollars." |
| 47 | c231, c243, c244, c253 to c255 | "it was Customer D, the one that has since shrunk. When it did, ..." | **My wording in handoff 06, and wrong here.** After that 63 percent year D bought more, about 441 against 275 million dollars. It shrank in the latest quarter | "By our matching, it was Customer D, the same one that shrank in our comparison. This time, Customer A more than made up for it." |
| 52 | c62, c74 | "If anything slows a buyer like Customer A, the cable's reach could be the reason" | No source links the two; a buyer may simply have finished building | "One thing that could slow a buyer like Customer A is the cable's reach, by our reading, because it only wins while the distance stays short." |

## Not refused, but change
| Line | What | Wording |
|---|---|---|
| 35, card | "WE WILL ACHIEVE AT LEAST $200 MILLION" cuts his "continue to expect", so an expectation reads as a promise | "WE CONTINUE TO EXPECT WE WILL ACHIEVE AT LEAST $200 MILLION IN REVENUE" (c208) |
| 42, card | "OUR GROWTH WILL BE LED BY MULTIPLE CUSTOMERS" cuts "We believe" | "WE BELIEVE OUR GROWTH WILL BE LED BY MULTIPLE CUSTOMERS" (c209) |
| 52, voice and card | "six or seven": the transcript's "7 m or 6-m reach for 1.6T" may mean 7 today and 6 at the next speed (my wording, handoff 06) | "about six"; card: ABOUT 6 M, DECEMBER 2026 (c241) |
| 54 | "even where copper does reach, not everyone insists on it": Tan spoke of links between racks in general, not of copper's reach | "And between racks, not everyone insists on copper." |

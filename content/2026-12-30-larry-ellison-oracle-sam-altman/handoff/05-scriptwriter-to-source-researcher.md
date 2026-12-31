# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026), script draft 2

1. **Done:** `script.md` is draft 2 (copy: `drafts/script_draft2.md`; draft 1: `drafts/script_draft1.md`): 2,656 words, about 16:24 at v7's 162 words a minute (draft 1: 2,803, 17:18; outline 16:08). `drafts/says_proposed_draft2.yaml`: the whole new says of 59 rows. `claims.yaml` untouched. Line numbers below are draft 1's; from line 48 on, draft 2 is one line shorter (line 47 folded into 62).

## A. Every correction of handoff 04, before and after
| Line | Before | After |
|---|---|---|
| 6 | OpenAI, the artificial intelligence company, says its deal ... is worth | OpenAI, the company that makes ChatGPT, said in September 2025 its deal ... was worth |
| 8 | a customer has promised Oracle the money | Kept as our reading; c123 now stands beside it in Sources, the call of 14 Dec 2026 on the picture |
| 27 | What they wanted most was to beat IBM | What the four men wanted was to beat IBM |
| 29 | In 1986 ... Ellison later said he'd found himself | In 1986 ... Looking back on those years, Ellison said he'd found himself |
| 32 | Nobody was in control | Nobody could control it, as he put it |
| 33 | It alleged no fraud | By Oracle's own account, it alleged no fraud |
| 34 (cut c59) | just when it needed them most, its banks cut one of its credit lines by more than half | its banks cut its line of credit by more than half (card adds that they eased its loan terms) |
| 35 | No filing we've seen uses that word | No Oracle filing we've seen uses that word about those years (1990 and 1991; no digit, so no row is needed) |
| 38 (cut c258) | its first losing year | Kept, now on c274 |
| 44 | by 2012 he had stopped fighting the word | by 2012 he had stopped fighting the word, TechCrunch reported |
| 45 | In the autumn of 2026, it brought in about 10 billion. That's the business he had laughed at. | Both cut from the voice. The pair stays on the card with "what Oracle counts in this line has changed"; the voice says "still small, at 138 million" (c269) |
| 46 | From the wall to 2017 | From the year to May 1991 to the year to May 2017 |
| 50 | Those models are the software behind today's artificial intelligence. | That's the kind of software behind ChatGPT, trained on large amounts of text. |
| 54 (cut c127) | a pace of just over 20 billion dollars a year | a pace of more than 20 billion dollars a year |
| 54 (cut c132) | was up to three times that | was about three times that |
| 55 | You won't find that number in Oracle's filings. | You won't find the 300 billion in the Oracle filings we searched. |
| 59 (cut c01) | why, at 81, he would start building on this scale | why, in his eighties, he would build on this scale |
| 60 | most of the money is still years away | most of the money is more than a year away |
| 62 | and for the rest, Oracle went to investors | and Oracle also went to investors |
| 68 | guests who have signed for far fewer | guests who have signed for fewer |
| 69 (refused c126) | And if a customer leaves, it says, others will take the machines. | Cut from the voice; Oracle's own words "deploy it for other customers" are on the card. The Microsoft example carries it |
| 69 | It doesn't live off OpenAI today, because no single customer ... in any of the three years to May 2026 | It wasn't living off OpenAI in the year to May 2026, because no single customer made up a tenth of its sales |
| 70 | Took out contracts it has cancelled ... It gives no figure. So an order can leave the pile ... | It took out some contracts because of a new US rule, and its finance chief said most of their value was replaced within those three months, and the rest in early December (c267). Our "about 46 billion" (c266) is on the card as our rough sum |
| 76 | In 1991, Oracle was losing money, and in 2026 it was making it. | In the year to May 1991, Oracle was losing money. In the six months to November 2026, it was making it. |
| 80 | comes from a dated source shown on screen | ... or is our own sum from one |

## B. Other changes of substance
- Hook (7): "He came close to losing that company" is now "By his own account, Ellison had nearly lost that company once before" (c254; c74 has his 1997 words that there wouldn't be any Oracle left, now told in line 37).
- The bet as a turn (53, 54): "It took two days to turn that into a bet" opens it; "and that was the bet" closes it on the price.
- The sum (63, 64): "about nine times as much for each dollar of sales" (c268); "already owed well over half that much before OpenAI used its computers" (c272: 86.9 of 134.9 billion) replaces "most of it a year earlier".
- Line 12: the comparison is now about sales only (c131). Line 36's managers rest on c275.
- Cut for length: the buyback paragraph (47; its figure is on the card of 62, the voice says "after years of buying back its own shares"), his technical jobs, the first losing quarter, the three unnamed customers, "an order isn't a sale", and repeated lines. No quote paragraph and no attribution was cut.

2. **Checks run:** `contract_check.py --stage script --says drafts/says_proposed_draft2.yaml`: 0 FAIL, 114 of 114 numbers, 29 of 29 quotations; STORY 19 quote moments, first at word 50. Without the says: 75 FAIL, all awaiting them. `ai_tells.py`: must-be-empty lists empty except FILLER (two words inside his own quotes) and MONTH WITHOUT A YEAR ("From June to November 2026" and "early December", each beside its year). `say.py --check` read. `safety_check.py` with the says applied: 0 FAIL, no advice wording; each flagged sentence read again. `claims_sweep.py` with the says: 13 sentences, all plain words ("first wife", "build first", "never come") or answered in handoffs 03 and 04. `fact_diff.py` against draft 1: only the changes above. `number_meaning.py` read (advice only). `precheck.py`: 5 of 6 PASS; the contract row FAILs on the says (75) and passes with them.
3. **Open doubts:** (a) length is about 16 seconds over the outline; next to go would be line 56, then "Demand hasn't stopped, either". (b) Quote paragraphs resting on press only: 7 (c253) and 43 (c85). (c) Chapter 4 now ends on "coming late to the cloud", not on the buybacks: the story-editor may want to know. (d) "We haven't found" (59, 67) is true of what was read; the calls of December 2025, March and June 2026 were not.
4. **For the next stage:** apply the says; six rows go back to unspoken (c19, c56, c90, c157, c236, c242). Facts wanted with no row: none is spoken. For the pictures: sales by year 1992 to 1994 and 2018 to 2025.
5. **Definition of done met:** yes for the draft; the contract check closes when the says are applied.
6. **Suggestion:** NEW: `contract_check.py` fails a says that holds a year but not the row's own value ("that January" passed, "In January 1991" failed), which pushes the writer to drop a clear date. It should ignore years when it compares values.

Boxes for the showrunner: section 3, the script written from the outline, the channel's own view, and the ai_tells box (evidence in line 2).

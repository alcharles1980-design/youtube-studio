Script sha: 5bb7cc6befa1
Claims sha: 6b34cdae5de5
Revision: fd8ecc7c
Claims blob: c3a278e7c5db8395e83750e4c746c104131f3e68
Spoken sha: f993eba79e01
Screen sha: none
Scope: full

Fact integrity: PASS

No REAL finding. How it was checked: the hook (lines 6 to 8) was read word by word against its rows and saved sources. From line 10 to the Sources, the script is identical to draft 12 (sha b590eac54fac, last fact review PASS), by a line-by-line comparison. I read the later $300 billion lines, the bill chapter and the hook's callbacks again, but did not re-read every later line against its source. Every row named in the Sources section was still tested: quotes against the saved files, sums worked again.

## Findings

1. **Safe-but-noted. Line 7, "how he'd nearly lost Oracle, when he "drove the company into a brick wall..."".** "Reporters heard" is no longer spoken, and "nearly lost" is our paraphrase of the reporter's "took blame for Oracle's near-demise in 1991". It is still told as his own account, and the quote is exact. But only the card now says it is a press report, so AS REPORTED BY NETWORK WORLD must be up for the whole sentence. The hook also gives only the year of the talk, not of the trouble. Optional small print: ABOUT THE TROUBLE OF 1991.
2. **Safe-but-noted. Line 6, second sentence.** "By our sum" covers the division, but "an average, not a schedule" and "terms not public" are on the card only. Both must be up as the sentence starts and stay to its end. The voice says the terms aren't public at line 11, in the next section.
3. **Safe-but-noted. Line 8, "Now OpenAI is the customer".** Oracle's release lists OpenAI among several large customers. After line 6 the sentence is heard as being about this partnership, and line 11 says so ("In that partnership"). If the line is ever used alone, in a Short or trailer, say "the customer in this deal".
4. **Cosmetic. Line 6 card, "$60B A YEAR".** OpenAI says "exceeds $300 billion", so the average is a floor. Optional: $60B+ A YEAR (OUR SUM: 300+ / 5).
5. **Cosmetic (N6). Sources, line 85.** The average-year sentence names c130, c131 and c288, but not c129 (the division) or c121 (the 300 billion). c131's sum contains both, so nothing is unsourced. Add c129 and c121.

Findings: 5
REAL: 0

## Items

### The hook, sentence by sentence

| Line | Claim | Source opened | Mark |
|---|---|---|---|
| 6 | September 2025; OpenAI "said"; more than 300 billion; five years | OpenAI, 23 Sep 2025: "a partnership that exceeds $300 billion between the two companies over the next five years" | SOURCED |
| 6 | ChatGPT's maker, OpenAI | NCSC, 14 Mar 2023: "developed by OpenAI" | SOURCED |
| 6 | Average year, by our sum | 300 / 5 = 60 (c129); marked as ours in voice and card | SOURCED |
| 6 | "nearly matches Oracle's last full year of sales" | 10-K, 22 Jun 2026: total revenues 67,357 million, year to 31 May 2026. 60 / 67.357 = 0.891, so 11% short: "nearly" holds. It is the last completed fiscal year today and until 31 May 2027 | SOURCED |
| 6 card | YEAR TO 31 MAY 2026: $67.4B; source line names the 10-K and our sum | Same page; the period moved from the voice is there in full | SOURCED |
| 7 | 2007 conference; nearly lost Oracle | Network World, Nov 2007: "near-demise in 1991"; finance chief said it "teetered on bankruptcy". New Zealand Herald, same talk: "It was a disaster" | SOURCED |
| 7 | "drove the company into a brick wall at 150 miles per hour" | Network World, word for word; the Herald has "had driven ... at 150mph" | SOURCED |
| 7 card | Name, conference, city, month; AS REPORTED BY NETWORK WORLD | Kept; source line names both papers | SOURCED |
| 8 | OpenAI is the customer | Oracle, 1 Feb 2026, names it among its largest cloud customers; call, 14 Dec 2026: "providing the compute that we are to them" | SOURCED |
| 8 | Oracle builds first | Oracle, 1 Feb 2026: raising money "to build additional capacity to meet the contracted demand". Softer than draft 12's "has to build first"; no claim that customers pay nothing early | SOURCED |
| 8 | "Is Ellison heading for the same wall?" | A question; the payoff answers it: "On this record, our answer is no" | No fact claimed |

### The $300 billion, each hook sentence on its own

| Test | Result |
|---|---|
| Attributed? | Yes: OpenAI "said" it; the second sentence is "by our sum" |
| Sum owed, paid, promised or received? | None claimed. "Nearly matches" compares sizes; it does not call the average Oracle's sales |
| Bet by Ellison? | Not in the hook. "Bet" is marked as our word at line 52 |
| Misled before "terms not public"? | No, if the card is timed as in finding 2: it shares the picture with the average |
| Agrees with later lines? | Yes: line 52 gives the same 60 billion and says what the figure is; line 54 says it is not in the filings searched |

### The other lines

| Lines | Check | Mark |
|---|---|---|
| 10 to 81 | Identical to draft 12. Callbacks still work: "that 2007 conference" (33), "that wall" (34), "the same wall" (payoff) | Marks of the draft 12 review stand |
| Rows in Sources | 172 rows: 165 quotes and sums agree with the saved files; the other 7 are data-pull rows without a quote, covered by facts_check | SOURCED |

## Tool runs

- fact_diff: 6 gone, 3 new, all in the hook, all intended. "May 2026" is on the card; "Larry Ellison" and "OpenAI" are still named in line 6.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE lists empty.
- contract_script: 0 FAIL, 59 WARN. The eight LEDGER-CHANGED rows (c121, c123, c130, c131, c253, c254, c265, c288) were opened again: only their `says` and notes changed, no value, quote or source. c297 and c299 still lack `counterparty_checked`, which fails at upload.
- facts_check: PASS, 121 rows.

Handoff note:
Result: Facts: PASS, 0 REAL.
Open: card timing in findings 1 and 2 goes to the picture plan; 3 to 5 are optional.
Also open: c297 and c299 before upload; the draft 12 review's optional points are unchanged.
Next: showrunner runs `review.py save fact`.
Suggestion: when a qualifier moves from the voice to a card, have contract_check list it with its sentence, and have the pictures check confirm the card is up for that whole sentence.

# Handoff: source-researcher to scriptwriter (31 Dec 2026), on script draft 5

1. **Done:** the says of draft 5 were read against their sources and applied for c16, c45, c121, c123, c132, c262, c275 and c286. One is REFUSED (line 50, c236). Rows c292 and c293 are new. `script.md` was not touched.

## A. REFUSED: line 50, "It didn't name the customers behind the jump."
- True of the release of 9 September 2025 (read in full: it names no customer for the jump). Not true of what Oracle told investors that day, which is what the line says. On the results call, Safra Catz, then chief executive, said: "We have signed significant cloud contracts with the who's who of AI, including OpenAI, xAI, Meta, NVIDIA, AMD, and many others." She gave the 455 billion straight after (c293).
- Supported: "On a call that day, its chief executive named OpenAI among the customers it had signed, but not how much of the jump was OpenAI's." (c293)
- Or cut the sentence. Either way the card THREE CUSTOMERS, NOT NAMED needs "IN THE RELEASE" (c236).
- c293 is a third party's transcript, not heard: tell it, do not voice it as a quotation.
- **The precheck does not catch this:** the sentence has no number, so it passes with the sentence still in the script. It must be fixed before the next review.

## B. Line 11, part by part: the words stand
| Words | Row | What the source says |
|---|---|---|
| "Ellison's side is to build. Oracle builds the data centres" | c292 (new), c123 | OpenAI, 23 Sep 2025: "The new Stargate sites being developed by Oracle". Oracle, 1 Feb 2026: raising money "in order to build additional capacity" |
| "OpenAI ... is the customer that pays to use them" | c123, c124, c293 | Oracle lists OpenAI in "the contracted demand from our largest" cloud customers; its finance chief counts it in "our audited RPO" (signed orders). "Pays" is our word for that. No sum or date |
| "which Sam Altman runs" | c292's saved page | "Sam Altman, CEO of OpenAI" |
| "The terms aren't public, so we can't say who pays how much, or when" | c122, c121, c128 | The filings we searched never name OpenAI; OpenAI gives a size and a length only; its S-1 is confidential |

- Limits: Oracle does not build alone (one site is "in partnership with Vantage") and it rents many data centres. "Builds" is fair; "owns" is not.
- Press reports of terms exist: TechCrunch, 10 September 2025, citing the Wall Street Journal, has OpenAI buying 300 billion dollars of computing over about five years, starting in 2027. Neither company has published that, so "aren't public" stands, but a viewer may raise it.

## C. The 300 billion in the ledger
Every says was read: none speaks of OpenAI promising, owing, paying or handing it. The words remain only in notes that forbid them. `outline.md` still says "promised" (its lines 42 and 52); it is not the ledger.

## D. For the packager: the second title, "$300 Billion on Sam Altman"
NOT supported as it reads. c121 gives the size of a partnership between two companies. No row has Ellison or Oracle putting 300 billion dollars on Altman, and OpenAI is the customer. "Bet" is our word, and this title drops it. The lead title's "$300 Billion Bet" has the number (c121) and our word. Albert decides titles; `metadata.json` was not edited.

2. **Checks run:** `precheck.py --stage script`: PASS, 6 of 6. `claims_sweep.py`: 14 sentences, as in handoff 10. Ledger: 293 rows, 206 primary (70 percent). The saved OpenAI page of 23 September gained three passages and was stamped again.
3. **Open doubts:** c293 was not heard and Oracle's own transcript was not found. The 14 sweep sentences were not answered again.
4. **For the next stage:** fix line 50 and its card, then rebuild Sources so line 11 names c292 and c122. c292 has no says yet, only because Sources does not name it and the check would fail: add "In that partnership, Ellison's side is to build" and "Oracle builds the data centres" then. "The terms aren't public" sits on c123 for the same reason.
5. **Definition of done met:** no: line 50 holds a sentence the sources contradict.
6. **Suggestion:** NEW: a "didn't name", "never said" or "doesn't mention" sentence should name the document searched, and the call of the same day should be read too. `claims_sweep.py` listed line 50; it was not followed up on the call.

Boxes for the showrunner: none to tick from this pass.

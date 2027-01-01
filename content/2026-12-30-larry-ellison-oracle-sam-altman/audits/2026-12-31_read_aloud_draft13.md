# Read-through for the ear and SCRIPT_FLAWS A/B/C check, script draft 13 (31 Dec 2026, scriptwriter)

**What this is:** the 2,702 spoken words (script sha 5bb7cc6befa1) read end to end as one passage, as written and as `prep_lines.py` turns them into words for the voice (175 lines, made in a temporary folder). An agent has no ear: nobody has heard it. The voice listen-back and Albert's ear come later.
**Result:** no line that cannot be spoken. The A/B/C check is NOT clean: the 8 REAL line findings of the cold review of draft 12 (84) all stand, because draft 13 changed only the hook and Albert accepted the script as it stands (31 Dec 2026). No new REAL found; five small new ones below. Three number forms come out wrong from the tool, not from the script.

## A. Spoken style
- Clean: F1, F2, F3 (both tool hits are inside his quotes), F4, F6, F7, F8, F11, F13, F15 (one, allowed), F16 to F19, F21, F22 (repeats are deliberate), F23, F25, F26, F29 (tool list empty; cold 16, "the same wall again", went with the new hook), F30.
- F14: length variation 0.42 and longest flat run 4 pass; distinct first words 0.39 is under the 0.6 flag (too many lines open on "Oracle", "Its", "In"). Known from the cold review.
- F10: 14 sentences over 25 words; the longest is 35 (chapter 7, "On that same call in September 2025..."), with commas to breathe at. Cold 13.
- F12 and F27: the teller thins in chapter 7, eight attributions. Cold 8 (REAL). F28: the 39.7 billion is never spoken. Cold 7 (REAL). F20: "several times over". Cold 12.
- F9 and M19: chapters open on a link, except into chapter 5, where the turn from "gibberish" to supplier is missing. Cold 3 (REAL).
- F5, cosmetic, NEW with draft 13: "nearly matches", then "nearly lost", in neighbouring hook sentences. Also "stood a pile", then "the pile stood" (chapter 6).
- F24: most lines stand alone; "it averages 60 billion" leans on the line before.

## B. Meaning
- Clean: M1, M3, M5, M6, M8, M9, M11, M14 (jumps back are marked), M16, M17, M18, M20 (apart from cold 3), M21, M22.
- M12 and M7: "So an order can leave the pile..." (cold 1), "not the money Stargate intends to invest" (cold 5). M4: the first of the "three things" (cold 2). M15: "the building" heard as one building, three places (cold 4). M10: the promise repeats the hook, and the new hook's words are closer still (cold 6). All REAL.
- M2: cold 9 and 12; M13: cold 14. Cosmetic, NEW: "It got so close..." (chapter 3) does not say close to what until the end of the sentence.
- M15, cosmetic, NEW: "he had stopped fighting the word cloud" (chapter 4) can be heard as "a word-cloud". A voice matter: a small pause, then stress "cloud".

## C. Facts
- N1 to N20: no contradiction, undated month or unsourced "because" found in this read. `contract_check.py --stage script`: 0 FAIL, 57 WARN; 102 of 102 spoken numbers in the ledger, 30 quotations word for word, our sums worked out again. Fact review of this same text: PASS, 0 REAL. This read did not open the sources again.
- N10, safe-but-noted, NEW: the hook's "last full year of sales" has no year in the voice (the card has it); true until Oracle's year ends on 31 May 2027.

## Spoken forms to correct in `voice/lines.json` (`say` only; the script stays)
| Line | The tool makes | It should say |
|---|---|---|
| "He put in 1,200 dollars" (ch. 1) | "a thousand, two hundred dollars" | "twelve hundred dollars" |
| "for every 100 dollars of sales" (ch. 6) | "for every a hundred dollars" | "for every hundred dollars" |
| "about 36 of every 100" (ch. 7) | "of every a hundred" | "of every hundred" |

Tried on a temporary copy with all three corrected: `contract_check.py --stage voice` LINES and DATES PASS. The hook has none of them.
For the voice: the splitter keeps a short quote with the sentence after it in three places ("So I decided to stop trying." / "And in fact we did." / "...all over the place."; none in the hook), so plan picture steps by line.

## Other tools
- `ai_tells.py`: must-be-empty lists empty, except the two FILLER hits inside Ellison's quotes. MONTH WITHOUT A YEAR lists 7 lines; each has its year in the same sentence or just before it.
- `number_meaning.py` (advice, not a gate): 43 numbers, 26 FAIL, 2 WARN. They were not each answered here; by my read, "42 billion" and "638 billion" are the two a listener is most likely to stop at. Not changed: the script is frozen.

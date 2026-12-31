# Read-through for the ear and SCRIPT_FLAWS A/B/C check, script draft 14 (31 Dec 2026, scriptwriter)

**What this is:** the 2,810 spoken words read end to end as one passage, twice: as written, and as `prep_lines.py` turns them into words for the voice (172 lines, made in a temporary folder). An agent has no ear: nobody has heard it. The voice listen-back and Albert's ear come later.
**Result:** no line that cannot be spoken. The A/B/C check is NOT clean: it meets the same line edits as the cold review (83, 11 REAL), which stand in the frozen script because Albert accepted draft 14 as it stands (31 Dec 2026). No new REAL found in the script. Three lines come out wrong from the number tool, not from the script (below).

## A. Spoken style
- Clean: F1, F3 (one label, "In plain words", cosmetic), F5, F6, F7, F8, F9 at chapter starts, F11, F13, F14 (variation 0.37, flag under 0.35; longest flat run 4), F15 (one, allowed), F16 to F23, F25, F26, F28, F30.
- F10: 9 sentences over 25 words by ai_tells; the longest is 33 ("As for how safe Credo is..."), with commas to breathe at.
- F29: tool list empty; no period is said twice in one sentence. Two date set-ups are heavy (chapter 6: "On 13 April 2026, months before that day on stage"; "Less than six weeks later", then "On 6 July 2026"). Cold finding 2.
- F12: the chapters lean on each other; the dry stretches are chapter 5 at Broadcom and Barclays, and the dates of chapter 6. Cold findings 2, 5, 6.
- F2 and F27: six quotes come in on the same colon set-up. Cold finding 3. F22: the hook's 2023 sentence comes back in the payoff. Cold finding 11. F24: "in the comparison just now". Cold finding 9.

## B. Meaning
- Clean: M1, M3, M4, M6 to M9, M11, M14 (jumps back are marked), M16 to M20, M21 (Brennan acts at each turn), M22.
- M2: "It was moving into a data centre of its own" (it = the row). Cold finding 7. M12: "the turning point", "either". Cold findings 5, 10. M13: seven metres, three metres, then seven again. Cold finding 4. M10: payoff recap. Cold finding 11.
- M5: the hook's "his largest customer" in 2023, straight after xAI, can be heard as xAI. Cold finding 1; the one to know about before the opening is voiced.
- M15, cosmetic, new: "the next speed up" (chapter 5, twice) can be heard as "speed-up". A voice matter: stress "speed", then "up".

## C. Facts
- N1 to N20: `contract_check.py --stage script` 0 FAIL, 60 WARN: 82 of 82 spoken numbers in the ledger, 13 quotations word for word, our sums worked out again. Fact review of this same text: PASS, 0 REAL. No contradiction, undated month or unsourced "because" found in this read.

## Spoken forms to correct in `voice/lines.json` at section 5 (`say` only; the script stays)
| Line | The tool makes | It should say |
|---|---|---|
| "about 20 to 30% of their productivity" (ch. 1) | "twenty to thirty% of" | "twenty to thirty percent of" |
| "30 hours of every 100 gone" (ch. 1) | "of every a hundred gone" | "of every hundred gone" |
| "at least $200 million in revenue" (ch. 3) | "at least $two hundred million in revenue" | "at least two hundred million dollars in revenue" |

Tried on a temporary copy with all three corrected: `contract_check.py --stage voice` LINES and DATES PASS. The hook has none of them.
Two more for the voice: "we read in transcripts" (Close) is the past tense, "red". And the splitter does not break before a small "xAI", so "...during fitting. xAI wasn't..." and "...seven-metre cables. xAI changed over..." are one line each (172 lines for 174 sentences): plan picture steps by line.

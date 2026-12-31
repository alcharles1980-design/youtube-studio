# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 5)
1. **Done:** draft 5 (`drafts/script_draft5.md`, 2,734 words): all 12 REAL findings of the cold review and both of the fact review fixed, and five patterns swept through the whole script. 91 of 160 spoken sentences are new or reworded, each with its source line in `drafts/changes_log.md`.
2. **Checks run:** `contract_check.py --stage script` with the proposed says 0 FAIL (`audits/2026-12-31_contract_check_draft5_with_says.txt`), 172 FAIL without them (old says of reworded lines), `fix_quotes` PASS (91 sentences), all run on a copy with draft 5 as `script.md`; `ai_tells` must-be-empty lists empty (`audits/2026-12-31_ai_tells_draft5.txt`); `story_check` 9 quote moments, longest stretch 739 words; `say.py --check` read; `fact_diff` read, only intended changes.
3. **Open doubts:** none blocks. Three lines use rows no earlier draft spoke: c05 (call: "approximately 50%"), c09 ("fully deployed"), c127's second figure (9 metres at 1.6T).
4. **For the next stage:** showrunner: `script.md` is still draft 4, because the viewer test of draft 4 is launched and not saved, and a changed script would make its save a rejected round. Once it is saved or dropped: `python3 drafts/build_draft.py --land` from the video folder. Then source-researcher: check and apply `drafts/says_proposed_draft5.yaml`, and correct the note on c244 ("the letters differ in every filing": D and E keep theirs). Save the two passages the fact review calls thin (who Steve Manley is; the analyst's question on the 1 Dec call). Then `precheck.py`, then both reviews.
5. **Definition of done met:** yes, once the says are applied.
6. **Suggestion:** NEW: `contract_check` could match a says to the script by row and sentence number, so a reworded line shows as one FAIL, not one per old wording.

## Cold review, REAL findings (before -> after)
| # | Before | After |
|---|---|---|
| 1 | "Joining them is our reading." / "That's the seller talking." / "By our matching" / "by our reading" (twice) / seven "a conference" | Said once each: "so we read Customer A as xAI" (hook), "so weigh it that way" (hook), "so the matching is ours" (ch. 4). The rest cut or left on the card |
| 2 | "When his largest customer cut its forecast in 2023, sales were flat for a year." | "...sales fell by about two fifths in a single quarter, and sales for the whole next year came in hardly higher than the year before." |
| 3 | "Brennan has an answer to that." | "Brennan has an answer for swings like these." |
| 4 | "Oracle came to him wanting the same cure, Brennan said at that same conference a year later." | "Brennan also tells of Oracle, which came to Credo wanting its own dropping links cured." (date on the card) |
| 5 | "The older choices, in Credo's words, are plain copper, short and thick, and light, which costs more..." | "There are two older choices, as Credo tells it. One is a plain copper cable, short and thick. The other sends the signal as light, which costs more and uses more power." |
| 6 | "another purchase of light was completed" / "had already bought a maker of light" / "had both bought makers of light" | "the other side of this story bought into light as well" / "had already made a second bet, and this one was on light" / "had both bought into light" |
| 7 | "One customer bought about 275 million dollars' worth from a company called Credo..., by our sum." | "In the three months to October 2026, one customer bought about 275 million dollars' worth of equipment from Credo, a company whose trademark is a purple copper cable." |
| 8 | "One is that single buyer, which we read as xAI, though no filing names it, slowing down." / "Hock Tan, who runs Broadcom, a rival on Credo's own list, said..." | "One is Credo's biggest buyer slowing down, and he's been there before." / "Broadcom is on Credo's own list of rivals, and in March 2026 its chief, Hock Tan, said..." |
| 9 | "By that matching, its orders nearly halved, then nearly quadrupled, then drifted down for two quarters, and then doubled." | "Over those six quarters, that buyer's orders nearly halved, and later they doubled in a single quarter. So part of that 85 percent is a buyer bouncing back from a weak quarter, and a buyer that swings up this fast can swing down again." |
| 10 | "Credo's filing doesn't say how much of the 275 million was this cable." | "...how much of the 275 million came from it, but cables of this kind, at every length, brought in over 90 percent of the company's growth on the year before." (c137) |
| 11 | "xAI said that with one that long, it could build a group of machines whose links don't drop." and "began with a customer whose links kept dropping" | First line moved to chapter 1, where xAI asks for the cable; second: "began with a customer who came to Credo very frustrated" |
| 12 | "His finance chief said to expect several big customers in the coming quarters." | "...to expect three to five customers, each worth more than a tenth of sales, in the coming quarters." |

## Fact review, REAL findings
| # | Before | After |
|---|---|---|
| 1 | "We found no source that says how much of xAI's computing runs on these cables, and no words from Musk about them at all." | "In June 2026 he said xAI was the only customer he could call fully deployed." (c09), then "We found no figure for how much of xAI runs on these cables, and no words from Musk about them at all." Card changed too |
| 2 | "Credo's filings change the letters each time, so the matching is ours." | "Credo's filings don't always use the same letter for the same customer, so the matching is ours." |

## Patterns swept (instances fixed)
- **a, stacked caveats: 15** (30 caveat phrases before, 15 now, by a word count). The doubt about the seller is said in the hook and the payoff; "read in transcripts" moved from chapter 1 to the close.
- **b, conference set-ups: 5** (7 before, 2 now: the Barclays stage in December 2025 and again in December 2026).
- **c, pointer words: 17**: "Its filing", "Joining them", "it's going the other way", "those three months", "change all that", "its approach... they", "That, and the wider economy", "where he thought it was going", "That wave", "That jump", "an answer to that", "the same cure" with "that same conference", "putting it at", "That's the very job", "So far it's", "If it's true", "Then they grew".
- **d, summaries against the script's own figures: 3**: the payoff's 2023 line; chapter 3's "hardly grew for a whole year" (now a whole year's sales against the year before); 1.3 billion as "nearly as much" as a year's sales (the sum is about 94 to 101%, now "about as much").
- **e, Brennan present and the bet as a turn: 5**: chapter 2 (his team's bet, what was at stake for xAI's cable), chapter 4 (his own "about half" opens the sums), chapter 5 (back on the Barclays stage the day after Marvell), chapter 6 (the second bet), payoff ("he's been there before").

## Safe-but-noted and cosmetic
Taken: cold 13, 14, 15, 16, 17, 20; fact 5 (card: AS WE READ IT), 6, 7, 8, 9, 10. Left: cold 18 ("six or seven": the ledger's note prefers "about six"); cold 19 (below); fact 3 and 4 are the researcher's.

## Wanted, no row
- "Unit economics" as a second reason customers swapped light for copper (Brennan, Barclays, 9 Dec 2026: in the saved excerpt, not in the ledger). Not written. c120's note could hold it, so the fact-checker sees it was weighed.

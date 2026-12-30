# Handoff: scriptwriter to voice-producer and art-director (29 Dec 2026, draft 6d: the Anthropic terms)

Conflict, read first: I am Claude, made by Anthropic, the company these lines are about. Wording kept neutral and to the saved passages; the fact-checker should re-read c238, c240 and c245, best a model that is not Anthropic's.

1. **Done:** `script.md` is draft 6d (copy: `drafts/script_draft6d.md`). Only p39, p51 and p56 changed; the other 59 paragraphs are byte-identical to 6c. Sources rebuilt with `drafts/build_sources.py`. `claims.yaml`, `visuals/` and `voice/` untouched. The name is spoken in p51 as a report: that Bloomberg reported it, from one person it did not name, is well evidenced (c245); that it is true is not, so the source's weakness is said in the same sentence. Hiding a widely carried report would also look like favour to Anthropic.
   | | Old (words) | New (words) |
   |---|---|---|
   | p39 | "Anthropic alone agreed to pay 1.25 billion dollars a month." (10) | "By November 2026, Anthropic had agreed it would pay about 3.1 billion dollars a month once all the computing power was delivered." (22) |
   | p39 | "Over a full year, that would be about 15 billion, though after the first three months, either side may walk away." (21) | "From early 2027, either side may cancel on 90 days' notice." (11) |
   | p51 | "The filing doesn't name it, so any name would be a guess." (12) | "The filing doesn't name it. In October 2026, Bloomberg, citing one anonymous source, reported that it was Anthropic." (5 + 13) |
   | p56 | "Who is that one customer?" (5) | "Will SpaceX itself name that one customer?" (7) |
   The yearly sum (37 billion, c241) is left out: with it the passage ran to about 44 words against 31.
2. **Checks run** (`audits/2026-12-29_scriptwriter_checks_draft6d.txt`): `ai_tells.py` exit 0, KNOWN-WRONG empty; `say.py --check` exit 0; `fact_diff.py` only the changes above. `scripts/precheck.py --stage script` (there is no `pipeline/qa/precheck.py`): **FAIL, 1 of 6**: `contract_check.py` 8 FAIL, all because the ledger's `says` still hold the old words. On a copy with `drafts/says_proposed_draft6d.yaml` applied: 0 FAIL, 19 WARN, 105 of 105 spoken numbers in the ledger. `note_screen.py`: 4 FAIL (p25 and p33 as before; p39 twice, the old $1.25bn and $15bn still on screen).
3. **Open doubts:** the Bloomberg page itself was never opened (read in Investing.com's report). No filing says all the capacity has been delivered; re-check on upload day. p39's rows go stale on 29 Jan 2027. No fact review of 6d yet: get it before paying for a take.
4. **For the next stage:**
   **Source-researcher, first:** apply `drafts/says_proposed_draft6d.yaml`; set c174 back to `used_in: [outline]`; set `rechecked` on c141, c168 and c174.
   **Voice-producer:** three passages of `voice/v6_joined_lines.json` need a new take, each whole: 51 (p39, "Cursor helped too ... notice.", 45 words, was 43), 73 (p51, "The filings also set out ... Anthropic.", 45, was 39), 79 (p56, 26, was 24). Every other passage keeps its take, including 50 (p39, first half) and 74 (p51, "But if that one customer left ..."). There is one more sentence, so `idx` moves by one after p51. Rebuild lines.json, the joined lines, the direction and the captions. "Bloomberg" is a new name: test it first. Stress "would pay" and "once all"; no pause before "once". Say the p51 report level, with no reveal.
   **Art-director** (`visuals/SCENES.yaml` and `visuals/v5/graphics.yaml` feed v6; the old modules listed in handoff 82 do not):
   | Element | Now | New words |
   |---|---|---|
   | p39.3 headline | Anthropic agreed to pay $1.25bn monthly | Anthropic: agreed price at full delivery |
   | p39.3 picture 1 text | Anthropic deal: $1.25bn a month | About $3.1bn a month, once all is delivered (arrives on "3.1 billion") |
   | p39.3 picture 2 text | If it runs: $15bn a year | Agreed by November 2026 (or drop this picture; its words "Over a full" are gone) |
   | p39.3.1 sum in graphics.yaml | $1.25bn x 12 = $15bn | remove; or two items: "About $3.1bn" / "a month", then "Once all" / "computing power is delivered" |
   | p39.3 picture 3 text | After three months, either side may leave on 90 days' notice | From early 2027, either side may cancel: 90 days' notice (arrives on "cancel") |
   | p39.3 source line | SpaceX Q3 2026 release; 424B4 ... | Anthropic 424B4 (18 Nov 2026), p. 180 |
   | p39.3 link_to_next | either side may leave: which business pays? | either side may cancel: which business pays? |
   | p51.2 picture 1 text | Any name would be a guess | Not named in the filing (arrives on "name it") |
   | p51.2 filing page, line 2 | Not named, on "guess" | Not named, on "name it"; the note "Not named: our words" stays |
   | p51.2 new card or picture, on "Bloomberg" | none | Bloomberg report, 29 October 2026: it was Anthropic. Small print: From one anonymous source. Never on the filing's page; no logos |
   | p51.2 source line | SpaceX 10-Q Q3 2026, Concentration of risk. | add: Bloomberg, 29 Oct 2026, as reported by Investing.com |
   | p56.1 list, item 1 | Who is that one customer? | Will SpaceX name that customer? |
   Unchanged and still right: "Customers such as Anthropic" (p39.1), the 34.5% ring "from one AI customer" (p51.1), "Customer B", "About a third" (p51.2). Never put Anthropic's name on the 34.5% ring, and no paid, received or progress-bar picture for the 3.1bn.
5. **Definition of done met:** no: precheck fails until the `says` are applied, and the fact review is still due. Text, Sources, notes and other linters: yes.
6. **Suggestion:** NEW: `precheck.py` could take a proposed-says file, so a scriptwriter who may not touch the ledger can prove a pass without making a copy by hand.

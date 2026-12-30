Script sha: 65a067100d46
Claims sha: 3f0aa75c36a0
Revision: 1f9c5bf5
Claims blob: a4e5965672d7c2c41ff6dc5b2cef4ff2e0db6117
Spoken sha: de8bce9eb8f0
Screen sha: c26e3163f978
Scope: changed-lines of 2026-12-29_fact_review_draft6d.md

Fact integrity: PASS

Facts: PASS. The one changed sentence (p60) is right, and SpaceX's own 10-Q supports it as well as EchoStar's. No REAL finding. The voice job can go ahead.

**Conflict:** I am Claude, made by Anthropic, which p39 and p51 name. Those lines did not change in this draft; a person or a non-Anthropic model should still read them.

## Limits
- EchoStar's 10-Q: I tried the SEC page once and was refused (HTTP 403, automated tools). I read the repo's saved excerpt, made by the source-researcher, not the filing itself.
- The brief's scope let me see the draft 6d reviews, so I am not blind to their findings.
- Unchanged paragraphs were read, but their rows were not each re-argued. Pictures and the render were not opened.

## Findings

1. **Safe-but-noted (old wording left behind, p60).** "Mostly" survives in four files that the voice and the current screens do not use:
   - `takeaways.md`, point 7: "one paid mostly in new shares". Change to "partly".
   - `captions.srt`, line 1353: "One will be paid for mostly in new". These are the old voice's captions; they must be rebuilt from the new voice before upload.
   - `visuals/panels.py`, line 540, and `visuals/r18_body.py`, line 336: "MOSTLY IN SPACEX SHARES, NOT CASH". The v7 page is built from `SCENES.yaml`, which is already right, so this would show only if an old panel were reused.
2. **Safe-but-noted, THIN (p60; c142).** The Sources line and the row quote only the $11.1 billion and $8.5 billion split. The reason for "partly" is also in SpaceX's own 10-Q, in the next sentence (saved file, line 1846): "The allocation of cash and equity consideration is subject to certain adjustments based on the amount of EchoStar debt satisfied at or prior to closing." Add it to c142.
3. **Safe-but-noted (p60 picture note; c142).** The note's tag says "IN SPACEX SHARES: ABOUT $11.1B". That is SpaceX's figure, but EchoStar says "up to $ 11 billion". If the tag is ever drawn, write "UP TO ABOUT $11.1B". The v7 scenes do not draw it.
4. **Safe-but-noted (c129, wording of the exemption).** A private share sale is a transaction with buyers, so "not a deal" is loose. The rest of the reason holds: the buyers cannot be read. Better: "no identifiable counterparty: a 2002 paper notice, contents not online".
5. **Safe-but-noted (carried over from draft 6d, not re-checked).** Before upload a person should open page 180 of Anthropic's final prospectus (p39), and the Crypto Briefing headline that SpaceX named Anthropic (p56). The ledger now records the researcher's reading of page 180, but no second reader's.

Findings: 5
REAL: 0

## Items

**The changed sentence (p60): "One will be paid for partly in new SpaceX shares, not only cash."**

| Part | Source | Mark |
|---|---|---|
| "partly in new SpaceX shares" | SpaceX 10-Q, 22 Oct 2026: about $11.1 billion "payable through the issuance of approximately 261.8 million shares" (c142) | SOURCED |
| "partly", not "mostly" | EchoStar 10-Q, 3 Nov 2026 (excerpt): shares "up to $ 11 billion", cut "dollar-for-dollar" if the debt payoff passes $8.5 billion and EchoStar does not pay the excess; that debt was $9.821 billion at 30 Sep 2026 | SOURCED |
| "not only cash" | SpaceX 10-Q (saved line 1172): commitments under the deal "are payable in cash and in the Company's Class A common stock" | SOURCED |
| "Once again, its shares would be paying for the next step" (unchanged) | Follows from the above; "would" keeps it conditional. Still true with "partly" | SOURCED |
| "During 2027 ... plans to close two purchases" (unchanged) | c95, c143; EchoStar still targets 30 Nov 2027, Grain's sale needs FCC approval. "Plans" is fair | SOURCED |

Why "partly" cannot fail easily: $2.6 billion of the price, for the AWS-3 licences, is "all" in shares by EchoStar's account.

**Screen, p60.2:** "Paid with new shares", small line "partly, not only cash", headline "SpaceX shares would pay again". They match the voice. The contract check's warning that the screen lacks "partly" is a false alarm: the word is in the small line.

**The three "not a deal" rows (showrunner's question)**

| Row | Do I agree? | Why |
|---|---|---|
| c123 | Yes | NASA's history says Musk used "his own resources" and his Silicon Valley network for later funding rounds. It names no investor there and gives no terms, so there is no other party's filing to read. |
| c202 | Yes | One remark by Rep. Rohrabacher on 24 July 2003, that Musk put his own money into "a space venture". No second party, no terms. |
| c129 | Yes to the exemption, not to the label | The row rests on one line of the SEC's index (19 Aug 2002, a paper notice). It was a share sale, so a deal of a kind, but its buyers cannot be read. See finding 4. |

**Other new counterparty notes in the ledger:** I read the saved excerpts for Cursor, Apollo, Grain, T-Mobile, NASA (crew flights, cargo flight 20) and ispace. None contradicts a spoken line. Apollo's release gives about $44 billion of notes; the script's "up to about 51.3 billion dollars" is the equipment limit in SpaceX's 8-K, a different figure, so there is no clash.

**Unchanged lines**
- The scenes' spoken words equal the script's, by script.
- Quotes: 116 spoken rows with a saved source were matched to the saved file. 112 match by script; the other four (c26, c30, c38, c193) are table rows broken over lines, and I found their key figures by hand.
- "First" and "largest" claims (N20) keep their level and speaker.
- No UNSOURCED item and no OVERCLAIM found.

## Tool runs
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **fact_diff:** 0 gone, 1 new: "only", listed beside the p16 line "only a few months later", which did not change; the new "only" is in p60's "not only cash". One Sources line changed, the p60 one, and its source supports it.
- **contract_script:** 0 FAIL, 20 WARN. 105 of 105 spoken numbers are in the ledger. LEDGER-CHANGED names c142: re-opened, above. The 16 counterparty exceptions were read.
- **facts_check:** no saved data pulls.

Handoff
1. Done: fact review of draft 6e; this file only.
2. Checks run: attached outputs read; quotes and scene words compared by script; the p60 source passages read.
3. Open doubts: EchoStar's filing not opened at the SEC by me; finding 5.
4. For the next stage: voice p60 as written; rebuild the captions; change "mostly" in takeaways.md.
5. Definition of done met: no: the EchoStar filing was read only as an excerpt, and unchanged rows were not each re-opened.
6. Suggestion below.

Suggestion: when a rewrite drops a word (here "mostly"), have fact_diff search takeaways.md, captions.srt, panels.py and r18_body.py for the old sentence's words, not only spec.py and hook_page.py.

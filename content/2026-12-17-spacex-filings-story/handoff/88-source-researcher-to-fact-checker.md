# Handoff: source-researcher to fact-checker (29 Dec 2026, the other side of each deal)

Conflict: I am Claude, made by Anthropic, one of the parties. A checker that is not an Anthropic model would be better for c140, c141, c238, c240, c242, c243, c244.

1. **Done:** `counterparty` fields on 28 of 29 rows in `claims.yaml` (no other field changed); 10 excerpts in `research/sources/`, their sha256 lines added to `research/evidence.sha256` by hand (the stamp tool only takes files a row names in `saved`).
2. **Checks run:** `contract_check.py --stage upload`: COUNTERPARTY 29 FAIL before, 4 now (c142, and c123, c129, c202, which wait for a reviewer's name). The other 33 FAIL lines were there before. `evidence_check.py`: 0 FAIL.
3. **Open doubts:** c142 is left open on purpose. The film says the EchoStar purchase will be paid "mostly in new SpaceX shares rather than cash". EchoStar's 10-Q (0001104659-26-121675) says "up to" $11 billion in shares, cut "dollar-for-dollar" if its debt payoff passes $8.5 billion and it does not pay the excess; that debt was $9.821 billion at 30 Sep 2026. Our sum: 19.6 - 9.821 = about 9.8, half of the price, and lower if settling the convertible notes costs more than their face value. SpaceX's 10-Q also says the split "is subject to certain adjustments".
4. **For the next stage:** decide c142; the words are also on screen (`visuals/SCENES.yaml` paragraph 60). Sign c123, c129, c202 or refuse them. Not matched or not read: the customer of the Moon order, the Space Force side (c150), the other carriers (c146). jpl.nasa.gov and issnationallab.org refused the fetch (403); the nasa.gov pages that search listed were used.
5. **Definition of done met:** no: c142 needs a decision and three rows a reviewer.
6. **Suggestion:** NEW: let `evidence_check.py --stamp` also stamp files named in `counterparty_checked`.

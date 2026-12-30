# What the fact reviews found, by kind (29 Dec 2026, builder)

About 80 REAL findings in the fact reviews of SpaceX (about 63), NVIDIA (14) and Buffett (3). Sorted by hand, quickly; a finding that fits two
kinds is counted once, so read each count as good to within a few.

| Kind | About | Could a program catch it? | What holds it now |
|---|---|---|---|
| A limit dropped or a claim widened ("help", "some", "typically", "operating") | 25 | Partly: only where the voice keeps the word | CLAIM-WORDS (spoken) and, new, SCREEN |
| A card's label, figure or heading says something its row does not (status, date, comparison) | 17 | Little: it needs meaning | not built |
| A picture shows the wrong thing, time or place, or invents it | 16 | Only the invented person beside a speaker | new, PEOPLE; scene_events (older films) |
| "First", "never", "nobody", "already" wider than the source | 7 | Tried, mostly wrong | check_first_claims (N20) only |
| Source line names the wrong document | 7 | Yes | card_sources.py, built 20 Dec |
| Our words shown as a document's | 1 | Yes | docpage_quotes.py, built 20 Dec |
| A newer filing replaced the fact (and today's Anthropic miss, not in the count) | 2 | Yes, by asking for the look | new, COUNTERPARTY |
| A new detail or cause no row holds | 3 | Tried: 55 of 194 sentences of v7 hold no row | not built |
| Other | 2 | | |

## Tried on real text (SpaceX v7 screens; `reviewed` is the scene file before the 6c r2 fixes, commit 38bbc8ee^)

| Check | On the reviewed text | On v7 now |
|---|---|---|
| SCREEN (dropped limit) | 4 lines: 2 are review findings (p06.3, p22.1); 2 no review reported (p50.1, p60.2), true drops by the builder's reading | the same 2 (p50.1, p60.2) |
| PEOPLE (one made person beside a named speaker) | 1 line, the review finding p13.2 | none |
| COUNTERPARTY (deal row guess, after review: verb forms, spoken or shown rows only) | | 29 rows; about 5 are not deals (c123, c129, c132, c171, c202). NVIDIA 12 rows, 2 to 4 not deals (c178, c254; c18 and c84 are customer shares); Buffett none |

The limits "about" and "could" were tried and left out: nearly every line was a rounded figure or a kept "help". A screen "first / biggest /
already" check was tried and dropped: it caught none of the findings (p05.3 is word for word what the voice says).

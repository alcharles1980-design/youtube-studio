Script sha: 6ba9e60146b3
Claims sha: 5887f177c000
Revision: 94d91c31
Claims blob: b6609d69cc7df4875c450d38d3dd017529603d2e
Spoken sha: 7aecf65cd801
Screen sha: 134bb20f4622
Scope: full

Fact integrity: PASS

Facts: PASS. No spoken line or on-screen note in script.md is unsourced or says more than its source. The hook's scene plan is out of date (finding 1).

## Findings

1. **Safe-but-noted: the hook's scene plan is the old film.** `visuals/SCENES.yaml` and `visuals/parts/00_hook.yaml` still carry the cards of the last hook: "One quarter beat three years", "More than 2023, 2024 and 2025 together", "Two awkward facts", "Most did not serve paying customers", "Sold shares of his own three times", "We're buying a lot", and shop pictures. Every figure on them is true and has its row, so this is not a fact error. But paragraphs 0 to 5 now say other things: "Now, the spending / About $900bn" sits on "who ends up with it?", and the 103 cents, 1.1 billion shares, $119.5B and $280M have no card. Rebuild it from the new notes, then have the cards fact-read again. This PASS does not cover the hook cards still to be made.

2. **Safe-but-noted: hook, "about 900 billion, nearly all on computers", then "a trillion dollars of computers a year".** The two are close together and not alike. The prospectus spreads the 900.9 over years to 2045, about half of it after 2030 (c85, c209). Amodei's trillion is for each year. The voice says "a year" and the screen says PROMISED OVER MANY YEARS, so nothing is false, but a listener not looking could hear him warn against what the company then did. Optional: "But Anthropic has promised to spend far more over the years ahead, about 900 billion, nearly all on computers."

3. **Safe-but-noted: hook, "why he wouldn't order a trillion dollars of computers a year".** His sentence has a date in it: "I can't buy $1 trillion a year of compute in 2027" (c335). The short form is fair. Optional: add IN 2027 to that card's small print.

4. **Cosmetic: row c112 quotes the "Total" line of the holders' table.** That line also counts shares he only votes by proxy, and it does not hold his name. His own line just above gives the same 3,378,378 (and a dash for the proxy shares), so "of his own" is right. Quote his line in the row.

Findings: 4
REAL: 0

## Items

New opening, each line against the saved source:

| Line or card | Source, as read | Mark |
|---|---|---|
| 17 billion in three months to September 2026; exact $16.956B | 424B4 p.165, c48 | SOURCED |
| "in subscriptions and usage fees" | c49 + c50 = 26,306 + 6,936 = 33,242, all sales of the nine months; no quarterly split is claimed | SOURCED |
| Loss on day-to-day running, $567M; before the re-valuing of notes | Operating loss, p.165, c66. The card keeps it apart from the net loss | SOURCED |
| About 103 cents | (9,863 + 1,711 + 2,361 + 3,588) / 16,956 = 103.3; the gap equals the 567 loss, so "because" is arithmetic | SOURCED |
| "Investors put in even more than customers did" | 119.5 against 17; also true in total: 137.3 before the listing against 38.3 of sales since 2023 (c43 to c46, c240) | SOURCED |
| About 1.1 billion shares x $83 | 8-K: 1,103,351,354 sold by the company, 23,648,646 by holders, $83.00 | SOURCED |
| "With a private sale and the founders' shares, that raised almost 120 billion" | 8-K: about $119.5bn, both parts included. Redone: 1,440,253,007 shares x 83 = 119.54bn. Private sale 26.0; holders' shares 1.96, all seven founders | SOURCED |
| Amodei, about 3.4 million of his own, 280 million dollars; before fee and tax | 424B4 p.299: 3,378,378; x 83 = 280.4m | SOURCED |
| About 900 billion, nearly all on computers; "COMMITTED SPEND" | 424B4 p.178: $900.9bn, "substantially all" compute and infrastructure; "aggregate committed spend" is its phrase | SOURCED |
| The supposed case: a trillion a year, sales of 800 billion | Dwarkesh transcript, 13 Feb 2026, c28, c335 | SOURCED |
| "there's no force on earth ... that much compute" | Word for word; said after its own condition, so the quote travels with its sentence (N17) | SOURCED |

Chapters, payoff and close (wording unchanged):

| Group | Mark |
|---|---|
| Sales, profit and cost figures, cents per dollar, the quarter of computers serving customers | SOURCED; sums redone |
| Filing's two reasons for the Q3 loss (p.143, "primarily driven by") | SOURCED |
| Amazon 18bn in, 239bn on its books, 110bn promised; Google 121bn; Broadcom; SpaceX, with "up to" and 90 days' notice | SOURCED; other side's filings on the rows |
| Leases 50 to 451bn; half after 2030; a fifth endable; 71bn against 68bn | SOURCED |
| Listing, notes, 104bn loss, 6.6bn cash, three founder sales, pledge, votes | SOURCED |
| Fees of about a third: our sum, said as such, limits on screen | SOURCED |
| Bankman-Fried: convicted, sentenced (Justice Department) | SOURCED |
| Authors: settled, wrongdoing disputed, "a judge wrote" | SOURCED |
| Pentagon: both courts, appeal and rehearing request | SOURCED; outcome as of 30 Dec 2026, look again before upload |
| WIRED note, analysts, Scherer | SOURCED, second-hand, said so |
| Words-only claims ("couldn't meet the demand", "the same faces") | SOURCED (c268, c136) |
| "Our reading" lines | Labelled as ours |

Relative dates (two weeks, six weeks, six days, three days) fit.

## Tool runs

- **ai_tells:** KNOWN-WRONG empty; SAME FACT TWICE empty; FRAGMENTS empty. F12: the new hook reads as one teller.
- **fact_diff:** 8 gone, 11 new, all in the hook and all intended.
- **contract_check:** 0 FAIL, 42 WARN. I reopened the 18 rows on its LEDGER-CHANGED list. The two Broadcom cards it flags (c4e) are each true alone, and the script's small print says part of the leases has passed to financing firms.
- **facts_check:** no saved pulls, so nothing to compare.
- **My own checks:** a throwaway script outside the repo looked for every ledger quote in its saved source: 335 pieces, 0 missing. The script's quotes were found there too. No web page was opened, as the prompt orders.

## Handoff note

1. Done: full fact review of draft 14, round 23; this file only.
2. Checks run: the four attached outputs read; quotes matched; hook sums redone. contract_check and facts.py: the launcher's runs, as the brief orders.
3. Open doubts: none on facts in the script; the hook's scene plan is out of date (finding 1).
4. For the next stage: rebuild `visuals/parts/00_hook.yaml` from the new notes before filming; SpaceX's first fixed period ends in January 2027, so recheck that and the rehearing before upload.
5. Definition of done met: yes, for the script.
6. Suggestion: the last line below.

Suggestion: NEW: have contract_check warn when a scene's stored `spoken` text or a picture's `from_words` is no longer in script.md; it passed a hook plan that matches none of the new opening.

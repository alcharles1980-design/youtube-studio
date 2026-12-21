Script sha: f5277baf9362
Claims sha: 7037fa30d580
Revision: 86eecb81
Claims blob: 84113694cb7e152617daca2dc9685b151807bc58
Spoken sha: ffa225f5754f
Screen sha: 99183a2a5e03
Scope: changed-lines of 2026-12-20_fact_review_draft4_r5.md

# Fact review, 2026-12-17-spacex-filings-story, draft 4, round 45 (r16)

Fact integrity: PASS

Read from the frozen copy /tmp/review/2026-12-17-spacex-filings-story_2026-12-21_fact_4/. Lesson card `learning/agents/fact-checker.md` read first. Scope (per the brief and contract_check LEDGER-CHANGED): the four new ledger rows c184-c187, which back on-screen numbers only (three NASA photo years and the 65.5% split card). Every row was opened against its saved source in research/sources/ (and the raw .json saved beside each NASA record); c187 was worked out again by hand.

## Findings

No REAL findings. Two minor notes:

1. cosmetic - claims.yaml c184-c187 `used_in`: each is a YAML flow list holding a caption with a comma inside quotes, e.g. `[screen p19 caption "DRAGON CARGO CRAFT, 2016"]`. YAML parses this as two items (`screen p19 caption "DRAGON CARGO CRAFT` and `2016"`), so the caption text is split. The facts are not affected, but any tool that matches `used_in` text against the card would see fragments. Fix: write each one as a single quoted scalar, e.g. `['screen p19 caption "DRAGON CARGO CRAFT, 2016"']`.
2. safe-but-noted - p19 caption "CREW DRAGON, 2022 (NOT THE FIRST CREW FLIGHT)" (visuals/r18_body.py line 185) makes a claim in words, "not the first". c186 gives only the photo's date. The "not the first" part rests on the existing row at claims.yaml line 214 (424B4: "Since 2020, our Dragon spacecraft has safely flown 78 crewmembers"; first crew flight 2020), and 12 Apr 2022 is later than that. The claim is supported. Citing that row in c186's note would make the link explicit.

Findings: 2
REAL: 0

## Items

| Item (on screen) | Row | Saved source and what it says | Mark |
|---|---|---|---|
| p19 "DRAGON CARGO CRAFT, 2016" | c184 | nasa-image-iss047e050792.txt line 7 `date_created: 2016-04-10`; line 8 description "ISS047e050792 (04/10/2016) --- The SpaceX Dragon cargo craft approaches to be grappled..." matches the quote word for word; the .json agrees; title SPX-8 | SOURCED |
| p53 "ARCHIVE PHOTO: FALCON HEAVY, FEB 2018" | c185 | nasa-image-ksc-20180206-ph-kls02-0042.txt line 7 `date_created: 2018-02-06T00:00:00Z` (= quote); line 8 "Falcon Heavy rocket begins its demonstration flight with liftoff"; title "SpaceX Falcon Heavy Demo Flight - Liftoff". The caption says "ARCHIVE PHOTO", so it is not shown as a Q3 2026 launch | SOURCED |
| p19 "CREW DRAGON, 2022 (NOT THE FIRST CREW FLIGHT)" | c186 (+ line-214 row for "not the first") | nasa-image-iss067e014471.txt line 6 `date_created: 2022-04-12`; line 7 matches the quote word for word ("Dragon Endurance crew ship is pictured from a window aboard the SpaceX Dragon Endeavour crew ship") | SOURCED (see finding 2) |
| p51 "65.5%" "ALL OTHER SALES, Q3 2026 (OUR SUM)" | c187 (own, calc 100 - c152) | c152 re-opened: spacex-2026-10-22-10q-q3.txt line 593 "Customer B 34.5 %" (three months to 30 Sep 2026), line 596 "revenue from Customer B relates to the SI segment", line 503 SI = the AI segment, renamed. 100 - 34.5 = 65.5, my own sum; contract_check agrees. The caption says "sales", not "other customers each small", so it holds even though Customer A's 16.6% is inside the 65.5%. It is labelled OUR SUM | SOURCED |
| p51 "34.5%" "ONE CUSTOMER OF THE AI BUSINESS (NOT NAMED)" | c152 | as above; the filing names no customer, and none is named on screen | SOURCED |

Fiscal dates: Q3 2026 = the three months to 30 Sep 2026 (SpaceX's fiscal year ends 31 Dec), and the caption matches. N17/N19/N20: no quote, paraphrase or first/record claim in scope is spoken. The one "first" wording (finding 2) was checked against its row.

## Tool runs

- contract_check (round 45): 0 FAIL, 4 WARN. c187 worked out again as 65.5 (PASS). 3 quotations matched word for word. 98 of 98 spoken numbers are in the ledger. LEDGER-CHANGED names c184-c187, and all four were re-opened above. REVIEWED-VERSION WARN: the ledger changed since r15 (463c45bccbc1 -> 7037fa30d580); this review covers it. The words-as-amounts WARNs ("three", "two") are counts of businesses, months and questions, not figures. NAMES WARN is for the voice stage.
- fact_diff (round 45): 0 gone, 2 new (93.5 billion and 6.5 billion), measured against the older pictures-review baseline, not r5. These are outside this round's scope, but I checked them anyway: c78 quotes the Q2 10-Q balance sheet, "Cash and cash equivalents $ 93,522 ... Marketable securities 6,487". Both figures are sourced. No on-screen text is left behind and no Sources quote goes unspoken.
- ai_tells (round 45): the KNOWN-WRONG list is empty and the SAME FACT TWICE list is empty. It flags three months without a year ("on 18 August", "third quarter, July to September", "in August"); each one sits in a sentence or section that already gives the year. This was carried from earlier rounds and is not in scope.
- facts_check (round 45): "no saved pulls in research/data". No row in scope rests on a data pull; all four rows rest on saved pages in research/sources/, which were opened.

Suggestion: have contract_check parse `used_in` and warn when a flow-list item starts or ends inside an unclosed quote (a comma inside a caption splits it), so the c184-c187 kind of split cannot reach the ledger.

Script sha: d1334e1da33d
Claims sha: 369c825ee570
Revision: cecb5d77
Claims blob: f5ec9473f13e47f70db843a052bd6bb1726bd29b
Spoken sha: c3d6e5237d68
Screen sha: 56360026f954
Scope: full

Fact integrity: FAIL

The spoken script holds to its sources. The opening's figures are all right. Two opening screens say something the sources do not: a date, and who is in a picture. Both are quick fixes. The other six notes do not block.

Opening screens read from `visuals/SCENES.yaml`, `visuals/hook_page.py` and the built page (`/tmp/credo_hook/hook.html`, 02:35 ET), with stills.

## Findings

1. **REAL, overclaim. Scene h02, 20.0 to 22.7 s: "14 FEB / Customer cuts".** 14 February 2023 is the day Credo filed the news, not the day the customer cut. The 8-K says the customer "has reduced its demand forecast" and gives no date for it (c101). The script keeps the two apart (line 33). The card also omits what was cut: a forecast, not orders. Rewrite: "14 Feb / Credo reports forecast cut". c101's fact line and `happened_on` carry the same slip.
2. **REAL, a claim made by picture. Scene h02, 18.1 to 20.0 s: "CREDO CHIEF BILL BRENNAN" beside an AI-made, photo-like man on the phone at dusk.** The name label says this is him. No row records such a call. The script's own note for this line says "No drawn person (R6)". `channel/POLICY.md` ("Likeness") bars an AI picture of a real person "that could pass for a photograph". Only the end of the video says pictures are AI-made. Rewrite: keep the name card and put it over the empty office or the desk telephone (`cr_p02_desk` has nobody in it).
3. **Safe-but-noted. Scene h02 headline "2023: SALES FALL".** True of the quarter drawn, but the headline drops "in a quarter" and stands alone for about five seconds before the bars. Credo's financial year 2023, which ended with that same quarter, was up 73% ($106.5M to $184.2M, c213 and the 31 May 2023 release). Rewrite: "Early 2023: sales drop" or "2023: one bad quarter".
4. **Safe-but-noted. Scene h02, 23.9 to 26.2 s: "WEAK ECONOMY TOO".** Supported, but it is Credo's own reason for its lower forecast (c227); the card puts it under actual sales in our voice. Rewrite: "Credo blamed the economy too".
5. **Safe-but-noted. Scene h00, 7.8 to 9.6 s: "MORE THAN ALL".** The row says more than all of Credo's sales in the same quarter a year before (c46). Only the small bar label carries that. Half a second later the next card says "ABOUT HALF", so a quick reader meets "more than all" and then "half". Rewrite: "More than all of 2025's quarter".
6. **Safe-but-noted. Scene h00 headline "CREDO: $275M, ONE CUSTOMER".** Our sum runs from about $273M to $278M because the filing rounds the 51% (c45). The voice and the bar say "about"; the headline, up for 12 seconds, does not. Rewrite: "Credo: about $275m, one customer".
7. **Safe-but-noted. Scene h01, 12.3 to 14.9 s: "Customer A: 51%".** No "of sales", and no source line until the next picture at 15.0 s. Add "of sales" and show the source from the scene's first picture.
8. **Cosmetic, records only.** (a) The Brennan card cites c84 (his Marvell years); his post as chief executive is c83. (b) "Credo sells cables for data centres" cites no row; it is true, and c60 and c62 fit. (c) Scene h03 relies on Brennan's word: make the source line "Bill Brennan, Credo earnings call, ...". (d) `NUMBER_HOLDS` names cards the page does not draw ("No name", "Largest customer cuts its forecast", "How safe is Credo?").

Findings: 8
REAL: 2

**Asked for specially**
- **Founder:** nothing in the opening hints that Brennan founded Credo; "Credo chief" is right. But do not write "he is not a founder" either: the 2022 IPO prospectus lists him among "our founders" (c260). Safe: chief executive since December 2013.
- **xAI as the buyer:** reads as ours. The card says "Our reading", the source line says "the name is our reading", and "Which customer?" is a question. No earlier screen names xAI.

## Items

| Where | What was checked | Mark |
|---|---|---|
| h00 | August to October 2026 (quarter to 31 Oct) | SOURCED (c26, c37) |
| h00 | About $275M = 51% of $540.2M; $268M; bars to scale | SOURCED, sum redone (c26, c37, c38, c45) |
| h00 | "More than all" | SOURCED (c46); note 5 |
| h00 | 51%, "About half"; ring | SOURCED (c26) |
| h00 | "Credo sells cables for data centres" | THIN; note 8 |
| h01 | Customer A, 51%, no name given | SOURCED (c26); note 7 |
| h01 | "Our reading: xAI, Elon Musk's AI company" | Marked ours (c26, c04) |
| h02 | "Credo chief Bill Brennan", the words | SOURCED (c83) |
| h02 | The same words on the AI-made man | OVERCLAIM; finding 2 |
| h02 | 14 Feb, customer cuts | OVERCLAIM; finding 1 |
| h02 | 29 Apr, quarter ends | SOURCED (c227) |
| h02 | $54.3M to $32.1M, down 40.9%; bars to scale | SOURCED, sum redone (c105 to c107) |
| h02 | Headline; weak economy | SOURCED; notes 3 and 4 |
| h03 | From light to copper; Out / In | SOURCED as Brennan's account (c06) |
| Source lines | 10-Q of 2 Dec 2026; 8-Ks of 14 Feb and 31 May 2023; call of 1 Dec 2026 | Right documents and dates |
| Lines 6 to 71, spoken | Figures, names, quotations, "never", "largest", "smallest" | SOURCED; limits below |
| Deals: Mesh, DustPhotonics, xAI | Wording against the saved rows | SOURCED (c131, c142, c04, c06) |

## Tool runs

Read from the launcher, not run again:
- contract_script: 0 FAIL, 61 WARN. Mostly third-party transcripts, which the script discloses. SCREEN-CHANGED is the reason for this round. The 13 counterparty exceptions were read: closed, or not deals. QUOTE-GROUND's one item, c136, is the midpoint of a range printed in its quote.
- fact_diff: 4 gone, 7 new, all intended. Its base is draft 12, not the last fact review.
- facts_check: PASS, 75 rows.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE both empty.

My own read-only checks: the quote of all 210 ledger rows that have a saved text file is in that file, letter for letter (capitals and punctuation aside). I opened the saved sources behind every opening figure.

**Limits:** the script and ledger have the same sha as the fact review that passed on 31 Dec. I read the narration in full and matched its quotes by text, but did not rework every body sum or reopen every body source by eye. Saved excerpts were used, not live pages. No film of this version exists yet.

## Handoff note

1. Done: this review only.
2. Checks: see Tool runs.
3. Open: findings 1 and 2 must be fixed; 3 to 7 are worth taking in the same edit.
4. Next: art-director edits `visuals/SCENES.yaml`; the spoken script needs no change. Then a short fact round on the screens.
5. Definition of done met: no. Facts: Fix first
Suggestion: have card_sources.py warn when a dated timeline point cites a row whose date is only the filing's date, and when a real person's name card sits on a picture marked `people: true`.

Script sha: c8aafff98fad
Claims sha: 369c825ee570
Revision: 2a853954
Claims blob: f5ec9473f13e47f70db843a052bd6bb1726bd29b
Spoken sha: ba3d22e42b68
Screen sha: 50b8117c8894
Scope: the opening's on-screen words only (film v6, 37.8 s); the spoken script was not re-reviewed

# Fact check of the opening's screens, draft 15, film v6

Facts: PASS

No screen states something wrong, unsupported or misleading. The script and the claims ledger have not changed since the draft 15 fact review (commit 0ad0d01f); only the screens have. I compared `SCENES.yaml` and `visuals/v5/` with that commit, opened the saved source behind each row, redid the sums, and read 16 stills from `WORK/credo/opening-test.mp4`.

## Screens changed since that review

| Time | Screen words now | Was | Source | Verdict |
|---|---|---|---|---|
| 3-5 s | Credo sells cables that link servers | ...cables for data centres | c64's source, annual report (10-K, 15 Jun 2026) | True; findings 1 and 2 |
| 5-10 s | More than year-earlier sales | More than all year-earlier sales | c46: $275.5M / $268.0M = 1.03 | True; still holds if 51% was rounded up from 50.5% ($272.8M) |
| 5-10 s | All Credo sales, Aug-Oct 2025: $268M | All sales, ... | c38: $268,027 thousand, quarter to 1 Nov 2025 | True, and clearer |
| 21-23 s | Reported 14 Feb: Biggest customer cuts its forecast | 14 Feb: Credo reports customer's cut | c101: 8-K dated and filed 14 Feb 2023 | True; finding 3 |
| 23-27 s | January quarter $54.3M; April quarter $32.1M | Quarter to January; Quarter to April | c105, c106: quarters ended 28 Jan and 29 Apr 2023 | True; finding 4 |
| 27-38 s | Light to copper | From light to copper | c06: "from optics to copper" | True, as Brennan's account; the source line names him |
| 31-38 s | 1 Why copper cables? 2 How safe is Credo? | Why copper? How safe? | Questions | No fact stated |
| 35-38 s | 3 What could bring light back? | new | Question; answered in the film, per the draft 15 review | No fact stated |

No headline except "Light to copper" changed, and no source line changed.

## The rest of the opening

| Screen words | Source | Verdict |
|---|---|---|
| Credo: about $275m, one customer | c45: 51% of $540.189M = $275.5M | True; called "our sum" on screen |
| August-October 2026 | Quarter to 31 Oct 2026 | True; the right period for that headline |
| One buyer, Aug-Oct 2026: about $275M | c45 | True; the two bars are drawn to scale |
| 51% of sales, Aug-Oct 2026 | c26 | True |
| Customer A: 51% of sales; No name | c26 | True; the customer table uses letters only |
| Our reading: xAI, Elon Musk's AI company. Argued in chapter 4 | c04, c26 | Called ours, twice on screen |
| Credo 10-Q, 2 December 2026 | Accession 0001628280-26-076748 | Right form and date |
| Early 2023: sales drop | c105, c106: down 41% (c107) | True; the lower quarter ran from late January to 29 April 2023 |
| Credo chief Bill Brennan | c83; also the 31 May 2023 release | True then and now |
| Credo blamed economy too | c227: "this reduction and macroeconomic headwinds" | True; finding 5 |
| Credo Forms 8-K, 14 February and 31 May 2023 | Accessions 0001628280-23-003504 and -020320 | Right form and dates; the first carries the cut, the second both sales figures |
| Out: light-carrying cables; In: Brennan's copper cables | c06 | True, as his account; source line says it is a third party's transcript |

## Findings

1. **Safe-but-noted: "link servers".** c64's quotation alone is thin: it speaks of an AI chip to a network switch. The same saved paragraph settles it: the uses "can be categorized into Servers-TOR Racks and Leaf-Spine-Router Racks" (`credo-2026-06-15-10k-fy26-excerpt.txt`, line 9; TOR = the switch at the top of a rack). So the cables join servers to the network, and servers to each other through switches. Fair plain wording, and it does not claim a direct server-to-server cable. Optional: save that sentence as a ledger row and list it under the picture, which now lists c60 and c62.
2. **Safe-but-noted: the source line on that card.** It says "Credo 10-Q, 2 December 2026", but the servers wording rests on the annual report. The 10-Q supports the figures and says Credo sells these cables. Optional: add "10-K, 15 June 2026".
3. **Safe-but-noted: scope of the cut.** The filing says the forecast was cut "for certain Credo products". The card and the voice drop that; the body says "some Credo products". It does not change the meaning here.
4. **Safe-but-noted: "January quarter".** A viewer could take it as January to March. It is the three months ended 28 January 2023. The old "Quarter to January" and "Quarter to April" were clearer. Optional: put them back.
5. **Safe-but-noted: "Credo blamed economy too".** Credo gave that reason for its lowered forecast ($30-32 million), not in the later results. Sales came in at $32.1 million, so the card is fair.
6. **Safe-but-noted: the plugs in the pictures.** They look like ordinary office network plugs, and the glowing light cable has one too. The picture notes asked for a flat module plug, "not an ethernet jack". No words claim the picture is Credo's product, but no "illustration" label was visible in the stills. Someone in the trade may object.

Findings: 6
REAL: 0

## Not checked

Sound, and the live web pages (saved copies only). contract_check, script stage: 0 FAIL; it still shows SCREEN-CHANGED because this report is not a full fact review filed through `review.py`. facts.py check: PASS, 75 rows.

Handoff note:
1. Done: every opening screen of film v6 checked. Facts: PASS.
2. Checks: contract_check 0 FAIL; facts.py PASS; sums redone.
3. Open doubts: none that block; findings 1, 2 and 4 are easy improvements.
4. Next stage: showrunner.
5. Definition of done met: yes, for the screens only.
6. Suggestion: have contract_check warn when a card's key noun (here "servers") appears in none of the rows its picture lists.

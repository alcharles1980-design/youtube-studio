Area: coach's second pass: scene facts, scraps, credits, lesson rows
REAL findings: 4
Reviewed: 6070519393278e3baf2acd6c6558dc159ac0303a (change = origin/main..60705193)

| id | label | finding | proof |
|---|---|---|---|
| F1 | REAL | SCENE-FACTS stops a right film. The quiet end line required by P32 is a `src` element with no `cr` on the last made picture (`build_scenes.py` line 486), so it is read as a photo credit. Every new scene film with that line FAILs at render. | Page built with the v7 builder (blank stand-in pictures, its picture-file check bypassed), folder named 2026-12-29-zz: all "Facts:" lines pass, then `FAIL SCENE-FACTS: p61.1.1 ... "Most pictures in this video are illustrations made with AI." (start it "Facts:")`. |
| F2 | REAL | SCENE-VALUES ignores signs, so a loss drawn as a profit passes. i594 asked for sums "from its claims rows and signs" and is closed as built. | `+$3.3bn` on c61 (-3,295m) and `-$5.2bn` on a +5,211m row: no finding. `+$5.2bn, +$4.5bn, $705m` and `$10bn, -$4bn, = $14bn` "work out". On zz, with the AI loss and the -$4.5bn term flipped to plus, scene_facts gives 0 FAIL. contract_check adds only "screen changed, review again". |
| F3 | REAL | i061 (his note P22) is closed by a frame-edge test, but its other half, "to scale", is unheld. The art-director's 28 Dec note on the row asks for it. Bar height is `value` and the label is `shown`; I found nothing that compares them. | zz p00.3.0: Sales `value: 14.6` changed to `5`, label still $14.6bn. No new finding from scene_facts, scene_check or contract_check except "screen changed". |
| F4 | REAL | SCRAPS passes a report that covers only the body. The opening, where Albert heard the scraps, can go unmeasured. | zz's timings in a folder dated 2026-12-30: `sentences.json` has 193 rows, `body_sentences.json` 188 (starts at paragraph 4). A PASS report stamped with the body file's sha gives `PASS SCRAPS: ... is of the current voice timings`. |
| N1 | safe-but-noted | Any figure in a row's quote is accepted, so a wrong row or period can pass. | v6 p40.1.1 `-$1.2bn` cites c59 (Connectivity) and passes on that quote's 1,190, a different figure. The -$3.3bn bar beside it is caught; v7 has fixed both rows. |
| N2 | safe-but-noted | i132 is dropped because SCENE-VOICE covers it. That check reads `arrives_on` only, not a number its sentence never says. The 28 Dec note had reopened the row for this. | Read `voice()`; NUMBERS checks only script, Sources or ledger. |
| N3 | cosmetic | `scene_facts.py` run by hand on a video with no scene file ends in a traceback. contract_check and plan_gate handle it. | NVIDIA, Buffett. |

**Real videos**
- **SpaceX (17 Dec):** warnings only. The v6 page's 57 SCENE-FACTS lines include its own end line.
- **SpaceX as zz:** strict side runs. It catches p40.1.1; v7's plan passes SCENE-VALUES and SCENE-VOICE.
- **NVIDIA, Buffett:** only a SCRAPS warning, no crash.
- **Photo credits:** right on SpaceX; a photo with no source row is warned about.

**Lesson rows**
- I read all 36 dropped and 38 duplicate rows with their targets, and the reasons on the moved rows.
- I checked i017, i153 and i625 against the files, and closed rows i026, i061, i594, i617 and i634.
- Apart from F2, F3 and N2, I found no rule, money, safety, rights or fact lesson lost.

**`test_money_messages.py`:** not caused by this change. It passes in a clean checkout of this commit and of main. It fails in both once a `WORK/` folder exists (`WORK/cloud_run.json`), and the coach2 copy has one.

**Tests:** the four changed test files pass, as do the scrap, plan-gate, v5, scene, contract, inbox and rules tests I ran. I did not run the full suite.

My copies are removed; the work copy is unchanged.

Verdict: FIX FIRST

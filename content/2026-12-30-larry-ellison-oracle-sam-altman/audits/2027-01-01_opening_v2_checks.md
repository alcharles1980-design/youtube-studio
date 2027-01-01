# Opening v2: checks as they stand (art-director, 1 Jan 2027). Not a review.
Film WORK/oracle/opening-test.mp4, sha256 8e0c29c2ca5b5db465e3645314fa059cdf3aeaacd5fd7efe7a81b86834370e76.

## What changed after audits/2027-01-01_opening_review_draft13.md (FIX FIRST, 3 REAL)
| finding | done |
|---|---|
| 1 flashed office | the h02.0 reframe is deleted; the office holds from about 18.7 to 20.8 s with no return to the stage |
| 2 bar label | "Partnership, average year"; tag "$300bn ÷ 5: an average, not a schedule" |
| 3 timing | "More than $300bn" stays to about 11.0 s; chart starts about 11.1 s; $67.4bn arrives about 14.4 s and holds to 17.0 s. The $60bn bar is up at about 11.9 s, not 12.5 s: the builder's rule lights a chart's first figure within 1 s so no empty chart stands |
| 4 invented man (caller: not optional) | both pictures of a man remade whole: a lectern before a conference audience with "Larry Ellison, 2007"; the red brick wall alone, headline "The open question", "The same wall?" |
| 5 cosmetic | office tag "Nearly losing Oracle, 1991" (c254: Network World) |
| 8 cosmetic | "Partner: Larry Ellison's Oracle" now about 5.25-7.05 s |
| 11 cosmetic | gone with the man |
| 6, 7, 9, 10 | not done (6 and 7 cost a new picture; 9 weakens the partner line's picture; 10 would put an unchecked claim on screen) |

## Checks
| check | result |
|---|---|
| opening_check | PASS: 33.5 s; 25 visible changes, 44.8 a minute; longest still 3.6 s; -16.2 LUFS; number holds 2/2; tail 1.49 s |
| scene_check plan | PASS, 0 FAIL, 0 WARN |
| legibility --plan, card_sweep, near_copy, ocr_check | PASS / 0 FAIL |
| note_match | 0 FAIL, 1 WARN |
| card_sources | FAIL 2, as in v1 (c121 and c253 are the right rows; the checker matches 10-Q rows) |
| shot_kind | FAIL 3: two name or year cards now count as number steps with no number_style; the quote's two pictures share one style; 4 styles, 6 needed (whole-video count) |
| scene_similarity | FAIL 2: 11 scene types, 12 needed; one type 17%, 15% allowed (the quote's two wall pictures) |
| contract_check (stage render) | 21 FAIL, 66 WARN: body not built, no pictures pack, the three checks above, DISCLOSURE (ai_disclosure unset), SCREEN-CHANGED (screen words not fact-read) |
| chart_complete | not measured |
| second opening review | not done |
| listened to | by nobody |

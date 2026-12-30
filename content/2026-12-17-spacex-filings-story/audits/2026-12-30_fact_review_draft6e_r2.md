Script sha: 65a067100d46
Claims sha: 3f0aa75c36a0
Revision: 88a16324
Claims blob: a4e5965672d7c2c41ff6dc5b2cef4ff2e0db6117
Spoken sha: de8bce9eb8f0
Screen sha: a6bbbef22dc8
Scope: changed-lines of 2026-12-29_fact_review_draft6d.md

Fact integrity: PASS

Facts: PASS. Since round 65 (commit 1f9c5bf5) the screens changed in times only, and every label from p58 to the end still arrives on its own words. No REAL finding.

**Conflict:** I am Claude, made by Anthropic, which p39 and p51 name. Those lines did not change; a person or a non-Anthropic model should still read them.

## Limits
- There is no v7 render, so I checked the plan (`SCENES.yaml`) against the word times in `voice/narration_words.json`, not frames of the film. I did not listen to the audio.
- I read three of the pictures from p60 to the end (`v5_p60_01`, `v5_p60_02`, `v5_p61_02`). For the p60.2 and p61.1 backgrounds I read only their notes.
- EchoStar's 10-Q was read as the repo's saved excerpt, not at the SEC.
- Unchanged paragraphs outside p57 to p61 were not re-argued row by row.
- I saw the round 65 review, so I am not blind to its findings.

## Findings

1. **Safe-but-noted (`UPLOAD.md`, line 3; not in the text to copy to YouTube).** It still says "script draft 6d" and "one correction in three passages". Film v7 is now draft 6e, with a second correction, in p60. Write: "script draft 6e ... two corrections in four passages (the Anthropic agreement and the unnamed customer; how the EchoStar airwaves are paid for)".
2. **Safe-but-noted (carried over).** `visuals/panels.py` and `visuals/r18_body.py` still hold the old "mostly in" wording. The v7 page is built from `SCENES.yaml`, which is right, so it shows only if an old panel is reused.
3. **Safe-but-noted, THIN (carried over; p60, c142).** The Sources line gives the $11.1 billion and $8.5 billion split but not the reason for "partly". It is the next sentence of SpaceX's 10-Q (saved line 1846): "The allocation of cash and equity consideration is subject to certain adjustments based on the amount of EchoStar debt satisfied at or prior to closing." Add it to c142.
4. **Safe-but-noted (carried over, not re-checked).** Before upload a person should open page 180 of Anthropic's final prospectus (p39) and the report that names the customer (p56).

Findings: 4
REAL: 0

## Items

**What changed since round 65**

| File | Change | Result |
|---|---|---|
| `script.md`, `claims.yaml` | none | same as round 65 |
| `SCENES.yaml` | 14 values: `t0`, `dur`, `seconds`, `at_about_s`, in p60.1, p60.2 and p61.1 | no word, picture, card, cue or source line changed (every field compared) |
| Other files in `visuals/` | none | same |
| `takeaways.md`, point 7 | "mostly" to "partly" | right; agrees with c142 |
| `captions.srt` | p60 sentence, and times from p59 on | all 288 captions match the script word for word |
| `UPLOAD.md` | end times | right, see below |

**Labels against the voice, p58 to the end (seconds)**

| Scene | Label or card | Set or cued at | Words heard at | Mark |
|---|---|---|---|---|
| p58.1 | next results | 989.3 | "quarterly results" 989.3 | right |
| p59.1 | 12 June 2027 | 995.7 | caption for the sentence 994.7 to 998.2 | right |
| p59.1 | kept from sale | 1000.8 | "being sold" 1000.8 | right |
| p59.1 | money goes to him, not SpaceX | 1006.9 | "not to SpaceX" 1006.9 | right |
| p60.1 | 3. Two purchases of airwaves | 1011.0 | "plans" 1011.0, "two purchases" 1011.7 | right |
| p60.1 | Radio frequencies to reach ordinary phones | 1015.8 | "ordinary phones" 1015.8 | right |
| p60.2 | Airwaves, for phones | on "One will" | 1017.1 | right |
| p60.2 | Paid with new shares; partly, not only cash | on "not only cash" | 1020.1 | right |
| p60.2 | Its shares would pay again | 1023.6 | "next step" 1023.6 | right |
| p61.1 | Every figure: a dated source | 1026.9 | "dated source" 1026.9 | right |
| p61.1 | Education only | on "This video" | 1031.2 | right |
| p61.1 | Who will pay for SpaceX's next step? | 1036.7 | "next step" 1036.7 | right |

- p60.2 starts at 1016.9, before "One" (1017.1), so the payment card never sits over the "two purchases" sentence. p61.1 starts at 1024.8, after "next step" and before "Every" (1025.1), so the share card is gone before the sources line.
- The two p60.1 pictures show a radio mast and antenna panels, which fit airwaves.
- The whole film was tested the same way: no gap between scenes, and no timed label more than 1 second from its words among those that could be matched. 34 of 320 cues could not be matched by script, mostly because numbers and dates are written differently in the transcript; none is in a changed scene.

**Facts in p57 to p61**

| Item | Source | Mark |
|---|---|---|
| 12 June 2027; all Musk's shares | 424B4, saved lines 12739 to 12742 (c43, c201) | SOURCED |
| Two airwaves purchases in 2027 | Q3 release: 800 MHz, "first half of 2027"; 10-Q: "assuming" 30 November 2027 (c95, c143). "Plans" is fair | SOURCED |
| "partly in new SpaceX shares, not only cash" | SpaceX 10-Q (c142); EchoStar excerpt: "up to" $11 billion in shares, which can be cut "dollar-for-dollar" | SOURCED (reason THIN, finding 3) |

**End times in `UPLOAD.md`**
- The voice ends at 1037.7 s, which is 17:17.7. With the 8 s hold the film ends at 17:25.7.
- The closing question leaves, and the AI line appears, 1.5 s after the last word: 17:19.2. The sheet says 17:19.
- Every chapter starts before p60, so the chapter times are not affected.

**Quotes in the ledger:** 116 spoken rows with a saved source were tested by script and 115 match. The other, c205, joins two sentences with "..."; the second is in the saved file. The spoken "targeted for 2029" is SpaceX's own wording in the Q3 release (c91).

No UNSOURCED item and no OVERCLAIM found in scope.

## Tool runs
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **fact_diff:** 0 gone, 1 new ("only"), against draft 6d. It is the p60 change already passed in round 65.
- **contract_script:** 0 FAIL, 19 WARN. 105 of 105 spoken numbers are in the ledger. SCREEN-CHANGED is what this review answers. The p60.2 warning that "partly" is not on screen is a false alarm: it is in the card's small line. The p50.1 warning ("Starlink profit" beside a spoken "operating profit") concerns an unchanged scene; I did not reopen it.
- **facts_check:** no saved data pulls.

Handoff
1. Done: fact review of draft 6e, round 66; this file only.
2. Checks run: attached outputs read; old and new `SCENES.yaml` compared field by field; labels compared with the word times; captions and scene words compared with the script; p57 to p61 sources read.
3. Open doubts: finding 4; the timings are not yet proved on a rendered film.
4. For the next stage: the screens may be rendered; fix `UPLOAD.md` line 3; look at p60 to the end in the render.
5. Definition of done met: no: unchanged rows were not each re-opened, and EchoStar's filing was read only as an excerpt.
6. Suggestion below.

Suggestion: when the only screen change is in times, have the launcher attach a field-by-field comparison of `SCENES.yaml` and a table of each label's time against its spoken words, so the reviewer need not write one.

Area: coach inbox (ops/lessons-dec31), second look at the fixes of L1, L2, L3 and the register test only
REAL findings: 0
Reviewed: 4b6dab28a6fefdfb2d05d38bb02e4b396499d89a (change = 1860825e..4b6dab28)

| id | label | finding | proof |
|---|---|---|---|
| L1 | fixed | Both R16 lines name ai_tells. No other pointer has a wrong check name. | `python3 tests/test_one_record.py`: exit 0, "all good" (it reads every pointer on these pages) |
| L2 | fixed | Every text the SpaceX film draws from its two plan files is read. The known-wrong sentence was put into every kind of text field in the real files (55 kinds in SCENES.yaml, 44 in v5/graphics.yaml). It is caught in chart title, bar label, shown value, card (big and small), document text, map name and pin note, timeline, list, payers, panels and screens. The kinds not read are ids, spoken cues, claim ids, colours, places, file names and modes. No false alarm: the list is empty on the film and on the three videos here. | one planted copy per kind; the skipped keys compared with the film's build_scenes.py, which uses them to choose or place things and never prints them; `ai_tells.py` on youtube-studio-v5-build, read only |
| L3 | fixed | i175 and i132 are open, due 2027-01-06, each with its own lesson written out. `inbox move` refuses a missing reason, name or date, a date of today and an unknown id, and then leaves the file as it was. It always leaves the row open. A bar or a line break in the reason cannot break the table or close the row. No row was lost and no id, date, source, agent or lesson text changed; memory/CORRECTIONS.md is untouched. | moves on i503, i504 (his corrections), i467 (check) and i456 (dropped) in a scratch copy; 435 rows and the first five columns compared before and after; `tests/test_learn_flow.py` and `tests/test_append_only.py` pass |
| N1 | fixed | The register test still refuses invented statuses and now accepts the film branch's WORKING and DONE. That branch still shows P64 and P65, the two malformed rows this change repairs. | INVENTED, "in progress", DONEISH, "working", "tools maybe", FIXEDUP: all red; `problems()` on five branches |
| M1 | safe-but-noted | ops/kb will still turn this test red when it takes in main: P37 and P39 start with CHECKLIST, which is not an allowed word. | `problems()` on ops/kb |
| M2 | safe-but-noted | The help says the old status stays in "seen". For a reopened check or dropped row only the word "check" or "dropped" stays; the test id, or the reason and who decided, is left to git history. Duplicates keep the full status. | i467 and i456 in the scratch copy: "reopened, it was check", "reopened, it was dropped" |
| M3 | safe-but-noted | `inbox move` sets no upper limit on the date: 2099 is accepted. The row stays open, counted and listed, with the old date and the name of who moved it, so it is visible but would not fall due. | i504 moved to 2099-01-01 in the scratch copy |

Not reached: the full suite and the cloud run for this commit. Text written straight into the film's page or its build script, outside the two plan files, is not read by this check.

Verdict: PASS

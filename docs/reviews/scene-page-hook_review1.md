# Review 1: scene page check and archive check (ops/scene-page-hook)

Area: pictures
Reviewed commit: 6d8480b6093758b37eb98aff128714f7f6aa82f4 (compared with main 7e9684a9). READY FOR REVIEW was on record for it.

| id | label | where | what |
|---|---|---|---|
| sp-1 | safe-but-noted | `scene_plan.shown_names` | A person who is shown is missed, and the chapter gets a NOTE where main said FAIL, when the picture's only clue is a first name ("Elon at a desk"), a misspelling ("Elon Musc"), a file name with no separator (`elonmusk.jpg`), or there is no picture note. No such picture exists in Marvell, Credo, Oracle or SpaceX; the NOTE reaches the gate as a WARN asking someone to look. |
| sp-2 | safe-but-noted | `scene_plan.held_card` | The held card's words are taken off every kind of lost word of that picture, not only the quotation. A panel figure missing from the second picture would be hidden if the card holds the same figure. Found by reading; no case in the three films. The check already treated the headline's words this way. |
| sp-3 | safe-but-noted | `scene_plan.standing_source`, `held_card` | They read end times, not what lies on top. A graphic drawn over the line would not be seen. Main could not see it either, and none of the 21 pictures looked at has it. |

REAL findings: 0

## Evidence
**Real films, main against this commit** (Marvell pack 22c7c834, Oracle 2ca0039b; Credo 230c2d98 read on a copy of the film at that commit, because the film has moved on since):

| film | SCENE-PAGE lines, main | now | ARCHIVE FAIL, main | now |
|---|---|---|---|---|
| Marvell | 8 | 0 | 0 | 0 |
| Credo | 6 | 0 | 2 | 0 (2 NOTE) |
| Oracle | 7 | 0 | 0 | 0 |

- All 21 page lines are false alarms. I drew every one of those pictures from its built page with the page's own renderer, 0.5 s after it starts and 0.12 s before it ends (42 stills; the backgrounds were not loaded, the words were). The source line or the quotation is readable in all 42.
- Credo's two ARCHIVE lines are false alarms. The pictures whose words name Musk are a server aisle (cr_p01_hall) and an empty microphone before empty chairs (cr_p14_02). Nobody is in them.

**Damage done to the real pages** (each held source line and each held card, 23 in all: 15 lines, 8 cards). Each was removed, ended with its first picture, ended 0.5 s early, moved to another scene, and given a wrong number or word: 115 of 115 gave a new FAIL.

**ARCHIVE.** Still FAIL: painted portrait credit in any case, note or file name with the surname, `portrait: true`, sheet words, sources row, payer picture, real_subjects tag, unreadable or misshapen notes. SpaceX with its sources rows emptied: the same six FAIL lines on main and here.

**Callers.** `people()` is called only by `plan()` and is unchanged. Apart from the new `named_only` key, `plan()` is byte-identical on Marvell, Credo, Oracle and SpaceX. Portrait, disclosure and all the documentary-imagery rule (18) tests pass.

**Older videos.** SpaceX, Nvidia and Buffett: same output as main. Limit: no built page of these exists on this machine, so SCENE-PAGE itself could only say "no built page" for SpaceX, on both sides; Nvidia and Buffett have no scene file.

**Guards broken: six, all noticed by tests/test_scene_page_hook.py.** End time of the source line (3 BAD), end time of the card (1), unreadable files (the test stops with an error), `portrait: true` (1), the tag (1), shown subjects in ARCHIVE (12).

**Not run:** tests/test_scene_shared.py (needs the heavy lock; the session file lists it as still to do) and the full suite.

Verdict: PASS

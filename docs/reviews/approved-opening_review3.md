# Review 3: the approved opening film is pinned

Area: pictures
Branch: ops/approved-opening
Commit reviewed: 1ad12c203c4c485831db4bd0f16416dea0ffda97 (against main 7e9684a9)
Reviewer: fresh reviewer (reviewer-approved-opening-3), 2 Jan 2027. All runs were in clones under /tmp/ra3 with copies of the four films, this commit merged into each film's branch. The Hugging Face upload was stubbed, and the 6 GB disk floor was lowered in the clones because the disk had 4.5 to 5.6 GB free. The worktree was not changed except for this file.

(Labels only changed by the main chat: real-1..3 and note-1..6 were the short ids with R and N, which our tools read as rule numbers. No finding or verdict was touched.)

## Findings

| id | label | where | what |
|---|---|---|---|
| note-1 | safe-but-noted | opening_pin.py `PHONE`, `full_film()`; docs/PICTURE_CHECKS.md | The phone copy comes back byte for byte only with the same number of CPUs, because the command names no x264 thread count. With another count a true film is refused, and the message gives the wrong reason ("these are not the parts of that film"). It fails closed. Marvell and Anthropic are named by their phone copy, so pin them on this machine. |
| note-2 | safe-but-noted | opening_pin.py `record_of()` in `Pin.__init__`; pre_albert.py saves one opening record a day | New this round: if `pre_albert.py --opening` runs again on the day of the approved film's record and fails, or names another film, it replaces the record the pin needs. The pin then stops (checks strict, render refuses) with a clear message. The old record is in git once committed. |
| note-3 | safe-but-noted | opening_pin.py `pin()`, the `rec.is_file()` test | When the film's `.inputs.json` is not in the folder, its finished-sound setting is not checked, nothing says so, and today's setting is stored as his. All four films have the file and it agrees. Also no test holds this check. |
| note-4 | safe-but-noted | opening_pin.py `cut()` | The frame-for-frame check of the cut can be removed with all 54 tests passing. It works today. |
| note-5 | safe-but-noted | opening_pin.py `place()` with `--draft` | A draft films the whole pinned page, so Oracle's and Anthropic's drafts would still have the 1.17 s and 0.75 s hold the full film no longer has. Read, not run. A draft is never delivered. |
| note-6 | safe-but-noted | render_video.py, hook_page.py step | Known from review 2 (note-5): today's hook is still built before it is replaced. On the Credo copy that build failed, and the render stopped with a traceback. |

REAL findings: 0

## Evidence

### real-1: gone
- Decoded frames must now be equal, all of them. On the real Credo film, a take with one 40 x 20 pixel patch on two frames is refused.
- A hook_v.mp4 cut short at 300 frames is refused too.
- The test suite covers the harder case: a new take with its own full film beside his old phone copy. It is refused, and the test fails when the phone comparison is removed.
- **Is the phone comparison reliable?** I made Oracle's phone copy again with the render's own command:

| CPUs or threads | same bytes as the phone copy |
|---|---|
| 2 CPUs (this machine) | yes |
| 1 CPU | no |
| 4 threads | no |
| 6 threads | no |

- The real `pin` of Marvell held to one CPU is refused and leaves the pin already there untouched. On this machine the true films named by phone copy (Marvell, Anthropic) are accepted.
- The cloud does not make this comparison. It gets the finished hook_v.mp4 by sha256 (read in cloud_tail.py, not run on Hugging Face).

### real-2: gone
- Credo's record set to 18:00 on the day of his yes: "that film passed at 18:00 ET, not before his yes (15:35 ET): he did not see it".
- The earliest "H:MM ET" in his row is used, which can only be stricter. Anthropic's row names 23:43 ET and 18:49 ET. The film passed at 18:43, so it is accepted correctly.
- A row with no time needs `--answered` (tests run).

### real-3: gone
I ran the real full render (`--path local`) on copies of Oracle, Anthropic and Marvell, with the body shortened to 200 frames and the plan gates stubbed. The join, sound, master and final_check were the real ones.

| film | approved frames | frames in the full film | hook ends | narration ends | body late by |
|---|---|---|---|---|---|
| Oracle | 1,004 | 970 | 32.333 s | 32.295 s | 0.04 s |
| Anthropic | 2,384 | 2,364 | 78.800 s | 78.720 s | 0.08 s |
| Marvell | 1,763 | 1,763 (not cut) | 58.767 s | 58.775 s | none |

- **Frames:** in each master the first frames equal his film one for one, and the rest equal the filmed body one for one. Every frame step is 1/30 s. So no frame is repeated, dropped or wrong at the join.
- **Looked at:** the six frames before and after the join of Oracle and Anthropic. The last hook picture stands still, then a clean cut to the first body picture.
- **Sound:** it is joined at the real length of the cut film, so picture and sound do not drift. The silence at the join is 0.81 s (Oracle) and 0.85 s (Anthropic). Review 2 measured 1.94 s with the old pin and 0.74 s without a pin.
- **Captions:** body captions come 0.04 s and 0.08 s before the words. This is one fixed offset that does not grow, and it cannot be noticed.
- **Credo:** the whole render could not run (note-6). The pin step alone puts his hook_v.mp4 in WORK unchanged, with the same sha256 as in /home/claude/keep.

### Normal path, four films
- All four pin from their real WORK folders in 27 to 76 s. hook_v.mp4 and hook.html equal the ones in /home/claude/keep.
- `contract_check.py --stage render`, before and after the pin. The cloud packs count as old in the clones, so MOTION and UNIQUE were run on the packs' own pages directly.

| film | FAIL to NOTE |
|---|---|
| Marvell | 2 MOTION, 8 UNIQUE |
| Oracle | 5 MOTION, 6 UNIQUE, 2 SHOTS |
| Credo | 1 SHOTS |
| Anthropic | none (no pack on disk) |

- Every one names hook pictures or hook paragraphs alone. No other line changed, except that Oracle's h04.0 "replaced after 1.82 s" goes away, because the film he watched does not have that fault.

### note-1 to note-4 of review 2
- **note-1 and note-2 closed:** a film number no record names, and a later no followed by the same words, both end the pin (tests run, and they fail when the guard is removed).
- **note-3 closed:** all three guards now have a test that fails without them.
- **note-4 closed:** the docs say a pack made before the pin is old.

### Without a pin
SpaceX and Nvidia: `contract_check.py --stage render`, unique_images, variety_check, shot_kind and scene_drawn give the same 587 lines on main and here. Only line numbers inside one existing traceback differ.

### Broken guards
54 tests pass. Eleven guards broken, one at a time. Nine were caught: phone copy made again, equal frames, time of his yes, the cut, the full render not filming the hook, the record naming the film, the same yes, a push past the hook's end, and the finished sound at the render. Two were not: the finished sound at pin time (note-3) and the frame check of the cut (note-4).

Verdict: PASS

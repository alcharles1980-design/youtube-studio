# Review 2: the approved opening film is pinned

Area: pictures
Branch: ops/approved-opening
Commit reviewed: e13a49c9a5400394fdb9983d60e0c73a42054fc1 (against main 7e9684a9)
Reviewer: fresh reviewer (reviewer-approved-opening-2), 2 Jan 2027. All runs were in clones under /tmp/ra2 with copies of the four films; the worktree was not changed except for this file.

## Findings

| id | label | where | what |
|---|---|---|---|
| R1 | REAL | pipeline/qa/opening_pin.py `same_pictures()`, `SSIM_MIN = 0.90` | The test that hook_v.mp4 is the film he watched lets a later take with changed words or figures through. Credo's hook filmed again with "About $475m" in place of "About $275m" is pinned as his approved film. |
| R2 | REAL | opening_pin.py `pin()`, the `day > ...` test | F2 of review 1 is not fully gone. "He did not see it" compares days only. A film that passed at 18:00 is pinned on his yes of 10:35 ET the same day. |
| N1 | safe-but-noted | opening_pin.py `Pin.__init__` | A pin.json edited by hand is used: any film number, any hook.html with its hash put in. The film is not looked up in audits/. It has to be done on purpose. `approve.py check` still exits 0. |
| N2 | safe-but-noted | opening_pin.py `Pin`, `(date, words)` | From the code, not run: yes, no, then the same words again on the same day for a new film bring the old pin back, because only date and words are compared. The film in the end is then the old one. |
| N3 | safe-but-noted | tests/test_opening_pin.py | Three guards can be removed with all 38 tests passing: the full render not filming the hook (`PINNED and not DRAFT` in render_video.py; only --opening is tested), his yes being the one the pin was made from, and `at < ok.end` in scene_drawn.py. All three work today. |
| N4 | safe-but-noted | docs/PICTURE_CHECKS.md | Committing visuals/opening_pin/ changes `visuals`, which packs.py counts as an input, so a cloud pack built before the pin is stale and a new one is needed. Correct, but not said. Found by reading packs.py. |
| N5 | safe-but-noted | render_video.py, hook_page.py step | The render still builds today's hook before it is replaced. If that build fails, a pinned film stops with a traceback (seen on the Credo copy, where a body picture was missing). It fails closed. |

REAL findings: 2

## Evidence

### R1: another take is pinned as the approved film
1. Copied Credo's hook.html and changed one card, "About $275m" to "About $475m". Filmed the whole hook with shoot.py (1,134 frames).
2. Lowest frame match against his film: 0.968 (opening-test.mp4) and 0.932 (phone copy). The limit is 0.90. The true hook_v.mp4 gives 1.000 and 0.944, so no single limit separates the two on the phone copy.
3. Put his film 9c9a1456 (saved as v6-opening-test.mp4) beside the new hook_v.mp4, hook.html and key, and ran the real `pin` on a copy of Credo, with only the upload stubbed: `pinned: film 9c9a1456f105 (his yes of 1 Jan 2027)`, exit 0. The pinned hook.html holds "$475m".

The film would then open with a figure he never saw, and every check would say "opening approved by Albert, film 9c9a1456f105". If the plan was changed in the same round, no check objects. The setting is normal here: Credo's WORK folder holds six rounds, each older film saved under its own name beside the newest hook_v.mp4. Credo's own rounds v2 to v5 differ more (0.47 to 0.58) and are refused.

The four true films are right today. Each was pinned from its real WORK folder and its hook.html hash equals the one in /home/claude/keep.

Suggested fix: opening-test.mp4 is a stream copy, so its first video packets must equal hook_v.mp4's packets exactly (true for Marvell, 1,763 of 1,763). For a phone copy, require the full-size film of the same run beside it and check that, or compare small blocks of each frame, not the mean of the frame. Add a test with one changed word.

### R2: a film made after his yes, same day
In the test repo:
1. Film A passes, and his yes is recorded with source "main chat, 10:35 ET, about the opening film sent 10:10 ET".
2. The hook is changed (push 3 times), filmed again, and passes at 18:00 ET.
3. `pin --film B` prints `pinned: film fbd082bff825 (his yes of 2 Jan 2027)`, and the 3-times push becomes `NOTE opening approved by Albert`.

- The docs send a person this way: the sha is "as its PASS record names it", and there is one record file a day, so film B's record replaces film A's.
- Both times were on disk. The other-day case is refused correctly.
- All four real films passed before his answer, so none is wrong today.

Suggested fix: compare the record's "HH:MM ET" with the time of his yes. When his row has no readable time and the film is of the same day, refuse and ask for the time he answered. Write the time into the row at `approve.py record`.

### 1. F1 to F4 of review 1
- F1 gone: with Oracle pinned, its checks read the film's own page. h04.0 "replaced after 1.82 s" is no longer reported, and h03.0 reads 2.28 s, not 2.00 s. A hook.html changed in the pack has no effect (test passes, and fails when the line is removed).
- F2 partly gone: nothing picks a film by itself now, but see R2.
- F3 gone: yes, not yet, the same yes with --again can be pinned (test run).
- F4 gone: a wrong hook count gives strict findings, not a stop (test run).

### 2. The render
- **Real Marvell, `render_video.py --opening` with the pin:** all 1,763 video packets equal opening-test.mp4 and the decoded sound is identical (largest difference 0).
- **Full render, local, in the test repo, with another hook_v.mp4, key and page already in WORK:** the hook is not filmed, and the first 60 frames of the master are the pinned ones. The gates and the sound step were stubbed.
- **Cloud path, jobs stubbed:** the hook film, sound and page handed to the tail are the pinned ones. In the job the hook file is checked by sha256 (read, not run on Hugging Face).
- **Refused with a clear line and nothing filmed:** hook_v.mp4 missing or changed, another voice, other timings, a later no. Missing hook_v.mp4 was also run on the cloud path.
- **Body start:** hook_v.mp4 has 1,763 / 1,134 / 1,004 / 2,384 frames (Marvell, Credo, Oracle, Anthropic), which fit 58.775 / 37.805 / 32.295 / 78.72 s, less than one frame off for the first two and within one picture crossfade for none beyond 1.2 s: see the note below.
- A draft films the pinned page again, with today's picture files. A draft is never delivered.

### 3. Writing a pin
Refused: no yes, a topic-message yes, another video's yes, words on the page alone or in the ledger alone, a film with no PASS record. Exceptions: R1, R2, N1. When he takes his yes back, the NOTEs go, the checks are strict and the render refuses. A new yes in other words does not bring the old pin back.

### 4. Softened findings
contract_check --stage render on copies, with and without the pin. Only these lines changed, and each names hook pictures or hook paragraphs alone:

| film | FAIL to NOTE |
|---|---|
| Marvell, pack 81d16d2f | MOTION h01.0, h02.1; UNIQUE h00.0, h03.2, h04.0, h04b.1, h04b.2, h05.0, h05c.0, h05c.1 |
| Oracle, pack 2ca0039b | MOTION h00.0, h00.1, h00.2, h01.0, h04.0; UNIQUE h00.1, h02.0, h02.1, h02.2, h03.0, h03.1; SHOTS number style (2 lines) |
| Credo, pack 597df441 | SHOTS cut P1 to P2 (its folder was being edited, so MOTION and UNIQUE were not measured) |
| Anthropic, no pack on disk | none |

- Join findings, a picture used again in the body, and flashing stay FAIL (tests run). No 3D, text or fact line changed.
- **Screen words:** with Oracle pinned I changed the plan's hook words ("$300bn" to "$500bn", "$67.4bn" to "$99.9bn", "maker: OpenAI" to "owner: Anthropic"). Each time the page check fails with "words of the plan that the built page does not show". So a plan that differs from the pinned page is caught.

### 5. Videos without a pin
contract_check --stage render gives the same lines on main and on this branch for Marvell, Credo, Oracle, Anthropic and SpaceX. unique_images, variety_check, shot_kind and scene_drawn give the same output for SpaceX and Nvidia (only line numbers inside one existing traceback differ).

### 6. Broken guards
38 tests pass. Nine guards broken: five caught (hook sound, frame match, made after his yes, the pinned page, a stay past the hook). Not caught: the three in N3, and the removal of `hook_v.html.last`, which only matters after an unpin.

### 7. The builder's own limits
None is wrong for the four films today.
- **Upload stubbed:** a failed upload stops `pin` before pin.json is written, and `fetch` checks the sha256. The real upload was not run here either.
- **Stills use today's picture files:** all 85 hook pictures of the four films match those in the WORK folder that made the film.
- **Later sound change:** all four films record sound setting 19526b78126b, which is today's. A change of it would alter the opening's sound and nothing would say so. The setting could be stored in pin.json and compared.

Verdict: FAIL

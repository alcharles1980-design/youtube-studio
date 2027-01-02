# Review 1 of the large picture sheets, looked at by ourselves before a pictures review (review_sheets.py)

Area: review-gates
Reviewer: reviewer-sheets (fresh context)
Reviewed: 89ff0b0a46c4299f37626f8ccb0d06498b5f953d (branch ops/review-sheets). Run in scratch repos, a clone and a film copy under /tmp.

REAL findings: 1

| id | Label | Where | Finding and failure path | Fix |
|---|---|---|---|---|
| sheets-1 | REAL | pipeline/qa/review_sheets.py: `read_record` and `check` (only the text above "Pictures shown" is searched for rows, and only lines whose first character is a bar); `seen` (rewrites everything below that heading) | An open serious fault passes, and is then deleted. The template ends with the list of pictures (258 lines on Oracle), so a row added at the end of the file (`cat >>`, the usual way for an agent) lands below the heading. Tried: a filled record plus `\| p2 \| word2 \| six fingers \| serious \| open \|` at the end: "SHEETS CHECK PASS ... no serious fault open", so the pictures review is launched and a round is spent on a fault we had already written down. Then `--seen p2` rewrites the list and the row is gone from the file without a word. The same row in the right place but with one space before it also passes. | Read rows from the whole file, with leading spaces stripped. In `check`, report any line below the heading that is neither blank nor a picture line (and name it). In `seen`, refuse or keep such lines, never drop them. Add tests: a row at the end of the file, an indented row, and `--seen` with a row below the list. |
| sheets-2 | safe-but-noted | `check`, "Screen sha" line | The sha is only checked for its shape, never compared. Two pictures swapped under each other's words still pass, because every picture file is unchanged. Picture against words is one of the faults the look is for. The fresh reviewer still gets new sheets with the present words. Comparing the whole sha would be wrong: it changes with every card edit and would refuse films that are right. | Keep the scene (or a short sha of the words) beside each picture in the list and ask again only for pictures whose words changed; or say in the docstring that only the picture files are covered. |
| sheets-3 | safe-but-noted | `check`, the last column | "fixed? not yet" counts as fixed. "fixed" is also accepted when the picture's file never changed since the fault was seen (it may have been mended by a crop or a card, so this cannot be a refusal). | Accept "fixed" only when followed by the end, a comma, a colon or a full stop; print a note when the picture itself is unchanged. |
| sheets-4 | cosmetic | `plan`, the refusal for missing pictures | It names `python3 pipeline/imagery/media_sync.py`, which alone exits 1 and prints its help. The needed command is `python3 pipeline/imagery/media_sync.py fetch content/<folder>`. Fetching also restores a picture with a wrong sha, which is right here. | Print the whole command with the folder. |
| sheets-5 | cosmetic | `plan`, each file once | A picture used in two places is shown once, with the words of its first place. | Add "also at <scene>" to the caption. |
| sheets-6 | cosmetic | .claude/agents/art-director.md | The card says "Writes: `visuals/` only"; the new line has the art-director write `audits/sheets_selfcheck.md`. | Name the record in the Writes line. |

## What I ran

- Untouched template: refused ("Sheets seen" names no sheet). Second `--template`: refused, nothing overwritten. A missing sheet, a changed picture, an added picture, a removed picture, an open serious row in its place, an empty last column: each refused, each naming what is wrong.
- Record of another film or an older version: covered by file name and picture sha, so only pictures that are the same file with the same content count as seen (reading the code; the swap in sheets-2 is the one gap I found).
- Endless loop: none. From 8 pictures to 7 to 14 across a sheet boundary, following the printed commands each time ended in PASS. Filling, `--seen` and committing the record do not change what it checks: the record is in audits/, which is in neither the screen sha nor the files whose uncommitted change stops a launch.
- Refused launch: no row in the gate log, no record and no file in the film folder. The allowed launch: one row, sheets built in the review's own /tmp folder and named in the brief, our faults list absent from the frozen copy.
- Real films, read only: Anthropic 288, Credo 293, Marvell 264, Oracle 258 pictures; every picture file named in SCENES.yaml is on the sheets and every one has words. Oracle copy: 43 sheets in 6.6 s, 20 MB; `--check` 0.5 s.
- Fresh clone without pictures (SpaceX film, and a launch in a scratch repo with one picture gone): refused in one line, exit 2, no traceback, no round counted. No workflow on GitHub launches a pictures review.
- tests/test_review_sheets.py: passes at the commit, and in a fresh clone. With main's scripts/review.py put back it fails in four places, the refused launch among them. Review flow, screens by kind, cut frames, frozen copy, no git identity, tool reads, structure and early accept tests: all pass, so the opening review and films without SCENES.yaml work as before.
- Left behind by me: WORK/review_sheets/2026-12-30-larry-ellison-oracle-sam-altman in this worktree (ignored by git).

Verdict: FAIL

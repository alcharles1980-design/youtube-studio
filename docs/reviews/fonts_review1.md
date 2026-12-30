Reviewed: 9a9b4bb48da0df4fc9e8de1f9d6e3ddf3af12288
Verdict: PASS
REAL findings: 0

| Finding | Label | Where | What |
|---|---|---|---|
| finding 1 | safe-but-noted | pipeline/qa/card_sweep.py (CUT, months(), SAME) | Its FAILs are not all "sure", as the docstring and README say. Shown false FAILs: "The first round: Series A", "Berkshire, Class A" and the headline "What a dollar of sales is made of" (cut-off ending); card "November to January" with "the three months to January" (the year wraps: -1 to 1 against 11 to 1); card "August to October 2026" with "fiscal third quarter" (period); "Opened at $420, closed at $421.50" and "$200bn from one, $199.5bn from the other" (two forms of one figure). No gate reads it, and both real plans give 0 FAIL today, so nothing is wrong now. But the art-director card says to mend what the sweep finds, so a right card could be changed. Fix: leave out "Series/Class/Grade A", make "of" a WARN, wrap months at 12, skip "fiscal", compare only figures where one is the rounding of the other; or say WARN. |
| finding 2 | safe-but-noted | pipeline/render/engine/pagefonts.py | A page whose fonts/fonts.css is missing declares no Inter or Anton face, so nothing is "bad" and it is shot in a fallback font with exit 0 (shown on the Anthropic page without fonts.css, and on a page with no fonts folder whose fonts come only from that css). The docstring says nothing is filmed in a fallback. The builders and render_video.py install the folder first, so it should not happen in a normal run, and the old code did the same. Fix: also stop when a page links fonts/fonts.css and has fewer faces than that file declares. |
| finding 3 | safe-but-noted | pipeline/qa/early_look.py, look() | If making the check copy fails (script lines cannot be prepared), `copy` is still None and content/zz-<folder>-early stays behind (shown; about 21 MB, git-ignored, replaced by the next run). |
| finding 4 | safe-but-noted | pipeline/qa/early_look.py, look() | An existing folder named OUT_DIR_work is deleted without asking, whatever is in it (shown with a file of mine). |
| finding 5 | safe-but-noted | .claude/skills/capital-unwrapped-brand/scripts/brand.py line 59; content/2026-12-17-spacex-filings-story/visuals/v5/stills.py line 20 | Two page openers still use document.fonts.ready and are not named with a reason. Neither films, and brand.py sets a fixed page whose text is there from the start. One line in pagefonts.py would say so. |

## Checks
A. Fonts
- Fault on aa9e4ab6: its shoot.py and docfit.py under the new test give 6 failures (the first frame drawn before the fonts were loaded, red pixel; a missing font filmed with exit 0). On the Anthropic page, 22 sampled frames: 0 fonts loaded before the first draw with the old wait, 6 with the new; sizes differed old against new in 22 of 22, new against new in 0.
- Openers: every .goto and set_content in the repo was listed. The film, stills, probe, text_fit, legibility, docfit and the old Buffett filmer are covered; the rest are tests and finding 5.
- Missing or damaged font file: stops at once with "FONT FAIL", names the font, exit 1, no traceback, no hang. All fonts are local files (the repo test forbids network fonts), so no wait on a network. The call itself has no time limit.
- Cloud: a real bundle for one part was unpacked in an empty folder and shoot.py run the way the job runs it: 3 frames, byte-identical to the local film. Without pagefonts.py in the bundle it fails, so the added file is needed.
- Keys: pagefonts.py and shoot.py are both in the part, hook and opening keys, so parts filmed the old way are never joined with new ones. A finished film is touched by nothing at merge; only a new render of it would film again, all parts. A pictures pack made in the cloud before the merge is no longer read, as with any change to those programs.
B. Early reads (copy of the Anthropic folder with pretend recorded voice files)
- card_sweep: 615 texts, 0 FAIL, 14 WARN, as the README says; SpaceX: 0 FAIL (5 WARN here, the README says 2). It writes nothing.
- early_look: 283 pictures, 24 sheets, 84 s. The voice files, media.json and every other file had the same hash before and after; git status clean; copy and work folder removed; about 230 MB used while running, 7.5 MB of sheets left; heavy lock taken and released, and it does not start under 6 GB free. The stand-in voice exists only in the check copy, which carries no media.json or status.md. One sheet was looked at: pictures and labels match.
C. Join: origin/main is an ancestor; no conflict marks; the logs, evals and cost files are identical to main's, so main's rows are intact and first.
D. Tests passing here: page_fonts, card_sweep, early_look, chunks_key, cloud_render, heavy_lock, heavy_wiring, legibility_lock, legibility, scene_shared, no_external_fonts. page_fonts fails without the change. The other two test new files.

Not run: a full film, a real cloud job, the whole test suite. Free disk moved between 5.7 and 6.2 GB (MiB/1000) because another early_look was running here at the same time; some tests were refused for that reason and passed when run again.
Left behind: possibly /tmp/ys_cloudtest_nucoii3l (49 MB) from a cloud test I timed out at about 10:10; nothing in it names my clone, so I did not delete it.

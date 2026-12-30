Reviewed: e5d7502fcb8e7da82046823916ddb39e77352a18
Verdict: PASS
REAL findings: 0

| Finding | Label | Where | What |
|---|---|---|---|
| finding 1 | safe-but-noted | pipeline/render/engine/shoot.py line 37 (`document.fonts.ready`), not touched by this diff | A font is loaded only when a text first uses it, and fit() can measure that first frame before the font is there. Shown on the shared page: 0 fonts loaded when a document's first frame was measured, 3 one frame later; in one case the title was 95 px in one run and 100 px in another. So the same part filmed twice can differ in the first frame or so of a text. It is no fault of the keys. Suggested follow-up: load every font of the page before filming. |
| finding 2 | safe-but-noted | tests/test_chunks_key.py | The Anthropic page's hash has no guard test (the page is on another branch). If that page is edited, its films go back to re-filming every part: slow, never stale. Its section has the known hash today (c4cad6630c20075b). |

## Checks
1. Diff 98139fa2..e5d7502f read in full: 4 files, two hashes added, no change to how a key is computed. Both hashes match the pages. The Anthropic section differs from the shared one by the headline sort and one comment, as the code says; the sort is stable and reads only the element's kind, so the key's list still fixes the drawing order.
2. Original fault: with chunks.py of 98139fa2, a changed last element re-keys parts 0, 1, 2, 3; now part 3 only. The two new tests that cover it fail on the old code and pass now; the whole file passes.
3. Stale film: random scene films were changed in one place and both versions drawn in Chromium, a fresh page for each part. Whenever a key did not move, the drawn page (pictures, texts, sizes after shrinking) had to be the same on the sampled frames. Changes tried: a text, a picture swap, transition, framing and screen text, an element's end, added or removed or reordered elements, a headline that draws last, a longer document title that shrinks, a moved picture.
   - All fonts loaded first: shared page 128 kept parts, 0 stale; Anthropic page 134 kept parts, 0 stale.
   - Fonts not loaded first: 1 of 293 and 2 of 326 differed. Those cases gave no difference when drawn again, and none with the fonts loaded (finding 1).
   - Control: with the picture before a part left out of the key, the same test reported 13 stale parts, so it can see the fault.
   - Drawing code changed (shared page): all parts re-key (the repo's own test). For any page, its code outside the data is hashed whole.
4. Guard: `DOC_MIN=40` changed to 41 in the shared page2.html makes test_chunks_key.py fail in 3 tests, one with the instructions. An edit above the draw section does not fail it, by design: every part re-keys.
5. Append-only logs: ops/fix_rounds.csv and sessions/costs.csv begin with main's file (b393b77d) byte for byte; fix_rounds.csv adds two rows of this branch, costs.csv none. The new row's hash equals the saved review 3 file.

Not run: a full film render, the full test suite. Pictures were compared by name and page, not by filmed pixels.
Note: one `git fetch -q` was run in the work copy by mistake, against the brief. origin/main did not move (still b393b77d), and no tracked file was written.

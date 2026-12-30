"""pagefonts.py: load every font face a page declares BEFORE its first frame is measured or shot (30 Dec 2026, scene-builder review 4 finding 1).
A browser loads a font only when a text first uses it, and document.fonts.ready does not wait for one nothing has used yet: fit() could measure a text's
first frame with a fallback font (a title came out 95 px in one run and 100 px in another). Every opener of a film page calls this right after goto():
  pagefonts.load(pg, page)                 playwright sync API
  await pagefonts.load_async(pg, page)     playwright async API
A declared face that does not load stops the run with a plain message: nothing is filmed or measured in a fallback font."""
import sys

JS = """async () => { const bad = []; await Promise.all([...document.fonts].map(f => f.load().catch(() => bad.push(f.family + ' ' + f.weight + ' ' + f.style))));
return {faces: document.fonts.size, bad: bad.sort()} }"""


def _check(r, page):
    if r and r.get('bad'):
        sys.exit(f"FONT FAIL: {page}: {len(r['bad'])} of {r['faces']} declared font(s) did not load ({', '.join(r['bad'])}): nothing was filmed or measured. "
                 "Check the files in the fonts/ folder beside the page (python3 pipeline/render/engine/fonts.py install <work folder>) and run again.")


def load(pg, page): _check(pg.evaluate(JS), page)


async def load_async(pg, page): _check(await pg.evaluate(JS), page)

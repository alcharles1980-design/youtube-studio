"""pagefonts.py: load every font face a page declares BEFORE its first frame is measured or shot (30 Dec 2026, scene-builder review 4 finding 1).
A browser loads a font only when a text first uses it, and document.fonts.ready does not wait for one nothing has used yet: fit() could measure a text's
first frame with a fallback font (a title came out 95 px in one run and 100 px in another). Every opener of a film page calls this right after goto():
  pagefonts.load(pg, page)                 playwright sync API
  await pagefonts.load_async(pg, page)     playwright async API
A declared face that does not load, or a linked stylesheet that is missing (fonts/fonts.css: its faces would never be declared), stops the run with a
plain message: nothing is filmed or measured in a fallback font. (brand.py and the SpaceX v5 stills.py wait on document.fonts.ready only: neither films.)"""
import pathlib, sys, urllib.parse, urllib.request

JS = """async () => { const bad = []; await Promise.all([...document.fonts].map(f => f.load().catch(() => bad.push(f.family + ' ' + f.weight + ' ' + f.style))));
return {faces: document.fonts.size, bad: bad.sort(), sheets: [...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.href)} }"""


def _missing(url):
    """a linked local stylesheet that is not there (Chromium still gives such a link an empty sheet, so the page itself cannot tell)"""
    u = urllib.parse.urlparse(url)
    return u.scheme == 'file' and not pathlib.Path(urllib.request.url2pathname(u.path)).is_file()


def _check(r, page):
    gone = [s for s in (r or {}).get('sheets', []) if _missing(s)]
    if gone:
        sys.exit(f"FONT FAIL: {page}: the stylesheet it links is missing ({', '.join(gone)}): nothing was filmed or measured, it would have used a fallback font. "
                 "Install the fonts beside the page (python3 pipeline/render/engine/fonts.py install <work folder>) and run again.")
    if r and r.get('bad'):
        sys.exit(f"FONT FAIL: {page}: {len(r['bad'])} of {r['faces']} declared font(s) did not load ({', '.join(r['bad'])}): nothing was filmed or measured. "
                 "Check the files in the fonts/ folder beside the page (python3 pipeline/render/engine/fonts.py install <work folder>) and run again.")


def load(pg, page): _check(pg.evaluate(JS), page)


async def load_async(pg, page): _check(await pg.evaluate(JS), page)

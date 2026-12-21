"""No page loads a font from the network (PILOT_LESSONS 210 for glyph coverage); the bundled fonts cover every glyph the templates draw (PILOT_LESSONS 205).
(a) static: no fonts.googleapis / fonts.gstatic / http @font-face in pipeline/, content/*/visuals/, env/ (brand.py thumbnails are a named exception);
(b) runtime (skipped without Chromium): a page that links fonts/fonts.css loads Anton and Inter 800 with every non-file request blocked;
(c) glyph coverage: every non-ASCII character in the page template and hook pages is in the bundled fonts' cmaps; so is every character of a built page given to check_page().
Run: python3 tests/test_no_external_fonts.py"""
import asyncio, glob, pathlib, re, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import fonts
EXCEPTIONS = {'.claude/skills/capital-unwrapped-brand/scripts/brand.py'}      # thumbnails: made once, outside the render
BAD = re.compile(r'fonts\.googleapis|fonts\.gstatic|@font-face[^}]*url\(\s*["\']?https?:', re.I)

def test_static_no_external_fonts():
    hits = []
    for pat in ('pipeline/**/*.py', 'pipeline/**/*.html', 'pipeline/**/*.css', 'content/*/visuals/**/*.py', 'content/_template/visuals/**/*.py', 'env/**/*.css'):
        for f in ROOT.glob(pat):
            if str(f.relative_to(ROOT)) in EXCEPTIONS or f.name == 'test_no_external_fonts.py': continue
            if BAD.search(f.read_text(errors='ignore')): hits.append(str(f.relative_to(ROOT)))
    assert not hits, f'a page loads a font from the network: {hits}; link fonts/fonts.css instead'

def test_pages_link_the_bundled_css():
    for p in ['pipeline/render/engine/page_tmpl.html', 'content/_template/visuals/hook_page.py', 'pipeline/render/buffett_hook/page.py'] + sorted(glob.glob(str(ROOT / 'content/*/visuals/hook_page.py'))):
        t = (ROOT / p if not pathlib.Path(p).is_absolute() else pathlib.Path(p)).read_text()
        assert 'fonts/fonts.css' in t, f'{p} does not link fonts/fonts.css'

sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import glyphs
covered = glyphs.covered
check_page = glyphs.check_page

def test_built_page_script_text_is_checked():
    ok = '<script>const BEATS=[{"t":"caf\u00e9 \u2192 \u25cf"}];</script>'; assert not check_page(ok)
    assert check_page('<script>const X="\u2603\u4e2d";</script>') == ['\u2603', '\u4e2d']
    f = pathlib.Path(tempfile.mkdtemp()) / 'page.html'; f.write_text('x \u2603 y')
    try: glyphs.check_file(f)
    except SystemExit as e: assert 'U+2603' in str(e)
    else: assert False, 'a missing glyph must stop the build'
    assert 'glyphs.check_file' in (ROOT / 'pipeline/render/engine/build.py').read_text()

def test_escaped_script_text_is_decoded_and_checked():
    import json as _j
    tpl = (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()
    blk = lambda t: tpl.replace('__BEATS__', _j.dumps([dict(para=0, t0=0, add=[dict(k='card', t=t)])])).replace('__PARAS__', '[]').replace('__FACES__', '{}').replace('__LOGO__', '""').replace('__TOTAL__', '1')   # the way build.py writes it: json.dumps escapes
    f = pathlib.Path(tempfile.mkdtemp()) / 'page.html'; f.write_text(blk('Musk said \u4e2d\u56fd \u2713 \U0001F680')); assert '\\u4e2d' in f.read_text(), 'the fixture must be escaped'
    try: glyphs.check_file(f)
    except SystemExit as e: assert 'U+4E2D' in str(e) and 'U+1F680' in str(e), str(e)
    else: assert False, 'an escaped character no bundled font has must stop the build'
    f.write_text(blk('caf\u00e9 \u2192 \u25cf')); assert glyphs.check_file(f)

def test_glyph_coverage_of_templates():
    for p in ['pipeline/render/engine/page_tmpl.html', 'content/_template/visuals/hook_page.py', 'pipeline/render/buffett_hook/page.py'] + sorted(str(f.relative_to(ROOT)) for f in ROOT.glob('content/*/visuals/hook_page.py')):
        miss = check_page((ROOT / p).read_text()); assert not miss, f'{p}: no bundled font has {miss}: bundle an OFL fallback (e.g. Noto Sans Symbols 2) as the last family'
    assert '\u2192' in ''.join(map(chr, covered())) and '\u25cf' in ''.join(map(chr, covered())), 'arrow and bullet must be covered'

def test_licences_and_hashes_recorded():
    for n in ('OFL-Anton.txt', 'OFL-Inter.txt', 'fonts.css'): assert (ROOT / 'env/fonts' / n).exists(), n
    import json; env = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text()); assert env['fonts'] == fonts.hashes(), 'render_env.json font hashes are out of date: run the snippet in fonts.py'

def test_runtime_fonts_load_offline():
    try: from playwright.async_api import async_playwright
    except ImportError: print('skip runtime: no playwright'); return
    w = pathlib.Path(tempfile.mkdtemp()); fonts.install(w)
    (w / 'p.html').write_text('<html><head><link href="fonts/fonts.css" rel="stylesheet"></head><body><p style="font:800 40px Inter">Inter \u2192 \u25cf</p><p style="font:400 40px Anton">ANTON</p></body></html>')
    async def go():
        async with async_playwright() as p:
            try: b = await p.chromium.launch()
            except Exception as e: print('skip runtime: no Chromium', str(e)[:60]); return None
            pg = await b.new_page(); blocked = []
            async def route(r):
                if r.request.url.startswith('file:'): await r.continue_()
                else: blocked.append(r.request.url); await r.abort()
            await pg.route('**/*', route); await pg.goto((w / 'p.html').as_uri()); await pg.evaluate('document.fonts.ready')
            ok = await pg.evaluate("Promise.all([document.fonts.load('800 40px Inter'), document.fonts.load('40px Anton')]).then(a=>a.every(x=>x.length>0))")
            await b.close(); return ok, blocked
    r = asyncio.run(go())
    if r: assert r[0] and not r[1], f'fonts loaded={r[0]}, network requests blocked={r[1]}'

def test_html_entities_are_decoded_and_checked():          # hf_rev3_P4
    import glyphs, tempfile, pathlib
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'; f.write_text('<p>&#x4E2D; ok</p>')
    try: glyphs.check_file(f); raise AssertionError('entity not checked')
    except SystemExit as e: assert 'U+4E2D' in str(e)

def test_css_escapes_are_decoded_and_checked():          # hf_rev4_P4
    import glyphs, tempfile, pathlib
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'; f.write_text("<style>a:before{content:'\\4E2D'}</style><p>ok</p>")
    try: glyphs.check_file(f); raise AssertionError('css escape not checked')
    except SystemExit as e: assert 'U+4E2D' in str(e)

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'no external fonts test: all good'); sys.exit(1 if fails else 0)

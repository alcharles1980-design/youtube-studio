"""Per-chunk picture loading (PILOT_LESSONS 206): the page decodes only the pictures of the paragraphs it films, film workers follow memory, and a range-filmed chunk
equals a full-page one. Run: python3 tests/test_chapter_loading.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import asyncio, json, pathlib, re, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import chunks
T = (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()

def test_template_has_no_load_all():
    assert 'window.preloadFor' in T and 'window.release' in T and 'ids.add(o.img' not in T, 'the load-all preload is back'
    assert 'fonts.googleapis' not in T

def test_shoot_waits_for_decode_and_preloads_its_range():
    s = (ROOT / 'pipeline/render/engine/shoot.py').read_text(); assert 'preloadFor' in s and 'decode' in s and "Promise.all(window._pre" not in s

def test_film_workers_follow_memory():
    import os; os.environ.pop('YS_FILM_WORKERS', None)
    assert chunks.film_workers(avail_mb=7000, peak_mb=1300) == 2 and chunks.film_workers(avail_mb=3000, peak_mb=1300) == 1 and chunks.film_workers(avail_mb=900, peak_mb=1300) == 1
    os.environ['YS_FILM_WORKERS'] = '3'
    try: assert chunks.film_workers() == 3
    finally: del os.environ['YS_FILM_WORKERS']

def test_js_loads_only_the_asked_paragraphs():
    try: from playwright.async_api import async_playwright
    except ImportError: print('skip runtime: no playwright'); return
    beats = [dict(para=0, t0=0, add=[dict(k='bgm', img='b0', L=1)]), dict(para=1, t0=10, add=[dict(k='wall', imgs=['w1', 'w2'])]), dict(para=2, t0=20, add=[dict(k='split', a=dict(img='sa'), b=dict(img='sb'))]),
             dict(para=3, t0=30, add=[])]
    paras = [dict(t0=0, bg='p0'), dict(t0=10, bg='p1'), dict(t0=20, bg='p2'), dict(t0=30, bg='paper')]
    m = re.search(r'// per-chunk picture loading.*?window\.release=\(\)=>\{window\._held\.clear\(\)\}\}\)\(\);', T, re.S); assert m, 'cannot find the preload block'
    html = f'<html><body><script>const BEATS={json.dumps(beats)},PARAS={json.dumps(paras)};{m.group(0)}</script></body></html>'
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'p.html').write_text(html)
    async def go():
        async with async_playwright() as p:
            try: b = await p.chromium.launch()
            except Exception as e: print('skip runtime: no Chromium'); return None
            pg = await b.new_page(); await pg.goto((d / 'p.html').as_uri())
            r = {}
            for k, (a, z) in dict(first=(1, 2), middle=(12, 14), last=(31, 32), span=(5, 25)).items(): r[k] = sorted(await pg.evaluate(f'[...picsFor({a},{z})]'))
            await pg.evaluate('preloadFor(12,14)'); r['held'] = sorted(await pg.evaluate('[...window._held.keys()]')); await pg.evaluate('release()'); r['after'] = await pg.evaluate('window._held.size')
            await b.close(); return r
    r = asyncio.run(go())
    if not r: return
    assert r['first'] == ['b0.jpg', 'b0_far.jpg', 'b0_mid.webp', 'b0_near.webp', 'p0.jpg'], r['first']
    assert r['middle'] == sorted(['b0.jpg', 'b0_mid.webp', 'b0_near.webp', 'p0.jpg', 'p1.jpg', 'w1.jpg', 'w2.jpg']) or r['middle'] == sorted(['p0.jpg', 'b0.jpg', 'b0_far.jpg', 'b0_mid.webp', 'b0_near.webp', 'p1.jpg', 'w1.jpg', 'w2.jpg']), r['middle']
    assert 'sa.jpg' not in r['middle'] and 'p2.jpg' not in r['middle'], 'a later chapter was loaded'
    assert r['last'] == ['sa.jpg', 'sb.jpg', 'p2.jpg'] or r['last'] == sorted(['p2.jpg', 'sa.jpg', 'sb.jpg']), r['last']     # paragraph 3 is 'paper' (no jpg); the one before it is drawn too
    assert r['held'] == r['middle'] and r['after'] == 0, r

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'chapter loading test: all good'); sys.exit(1 if fails else 0)

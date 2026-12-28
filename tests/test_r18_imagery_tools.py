"""R18 build tools (20 Dec 2026): archive_pull filters and accept/reject, gpu_images prompts and the cost cap, depth_motion layers, cloud_render split, the v4 plan derive and the new page layouts (pytest; no network)."""
import io, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('pipeline/imagery', 'pipeline/render', 'pipeline/qa', 'scripts'): sys.path.insert(0, str(ROOT / d))
import pytest
import archive_pull as ap, gpu_images as gi, depth_motion as dm, cloud_render as cr, imagery_plan as ip


def test_skip_reasons():
    ok = {'title': 'Falcon Heavy liftoff', 'photographer': 'NASA/Kim Shiflett', 'description': 'A rocket lifts off.'}
    assert ap.skip_reason(ok) == ''
    assert 'third party' in ap.skip_reason(dict(ok, photographer='Photo courtesy SpaceX'))
    assert 'third party' in ap.skip_reason(dict(ok, description='Credit: SpaceX'))
    assert 'logo' in ap.skip_reason(dict(ok, title='NASA meatball logo'))
    assert 'logo' in ap.skip_reason(dict(ok, keywords=['Insignia']))
    assert 'concept' in ap.skip_reason(dict(ok, title="Artist's Concept of a lander"))


def test_best_file_prefers_large_and_never_thumbs():
    assert ap.best_file(['a~thumb.jpg', 'a~small.jpg', 'a~large.jpg', 'a~orig.jpg']) == 'a~large.jpg'
    assert ap.best_file(['a~thumb.jpg', 'a.json']) == ''


def test_pull_accept_reject(tmp_path):
    from PIL import Image
    buf = io.BytesIO(); Image.new('RGB', (3000, 2000), 'blue').save(buf, 'JPEG')
    items = {'collection': {'items': [
        {'href': 'https://x/c1.json', 'data': [{'nasa_id': 'KSC-1', 'title': 'Pad 39A', 'photographer': 'NASA/Joel Kowsky', 'media_type': 'image'}], 'links': []},
        {'href': 'https://x/c2.json', 'data': [{'nasa_id': 'KSC-2', 'title': 'Dragon', 'photographer': 'Photo courtesy SpaceX', 'media_type': 'image'}], 'links': []}]}}
    fetch = lambda u: items if 'search' in u else ['https://x/KSC-1~large.jpg']
    v = tmp_path / 'content/v'; (v / 'visuals').mkdir(parents=True)
    rows, skipped = ap.pull('pad', v, 5, 2000, fetch=fetch, get=lambda u: buf.getvalue())
    assert [r['id'] for r in rows] == ['nasa_ksc_1'] and skipped[0][0] == 'KSC-2'
    assert max(Image.open(v / rows[0]['file']).size) <= 2000
    with pytest.raises(SystemExit): ap.accept('nasa_ksc_1', v, '6', looked='')           # accepting needs a look
    ap.accept('nasa_ksc_1', v, '6', looked='a pad, no people')
    d = ip.load_yaml(v / 'visuals/sources.yaml')['items'][0]
    assert d['licence'] == 'NASA public domain' and d['chapter'] == '6' and (v / 'visuals/archive/nasa_ksc_1.jpg').exists()


def test_gpu_prompt_house_style_and_cap(tmp_path):
    p = gi.prompt({'note': 'A calm crane.'})
    assert p.startswith('Storybook editorial illustration') and 'No text' in p and 'A calm crane.' in p
    assert gi.seed('a') == gi.seed('a') != gi.seed('b')
    assert gi.hj.worst_cost('a100-large', 1200) == pytest.approx(0.83, abs=0.01)
    (tmp_path / 'visuals/backgrounds').mkdir(parents=True); (tmp_path / 'visuals/backgrounds/p1a.jpg').write_bytes(b'x')
    (tmp_path / 'visuals/image_notes.yaml').write_text('images:\n  p1a: {p: 1, note: x}\n  p1b: {p: 1, note: y}\n  p9a: {p: 9, note: z}\n')
    assert [i['id'] for i in gi.todo(tmp_path, (1, 3))] == ['p1b']                       # made already / outside the paragraphs: skipped


def test_layers_are_three_and_far_plate_has_no_ghost():
    import numpy as np
    from PIL import Image
    img = Image.new('RGB', (400, 225), (200, 200, 200)); a = np.asarray(img).copy(); a[60:160, 100:300] = (200, 0, 0); img = Image.fromarray(a)
    d = np.zeros((225, 400), 'uint8'); d[60:160, 100:300] = 255
    far, mid, near, info = dm.make_layers(img, Image.fromarray(d))
    assert far.size == mid.size == near.size and far.width == 2112 and mid.mode == near.mode == 'RGBA' and not info['fake_depth']
    c = np.asarray(far)[far.height // 2, far.width // 2]
    assert c[0] < 215 and c[1] > 150                                                     # the near red block is filled from its surroundings in the far plate
    assert np.asarray(near)[near.height // 2, near.width // 2, 3] > 200                  # and kept opaque in the near layer
    assert dm.make_layers(img, None)[3]['fake_depth']
    d[:] = 255; d[:, :12] = 0                                                            # PILOT_LESSONS 162: a near object that fills the frame leaves no black hole in the far plate
    g = np.asarray(img).copy(); g[:, 12:] = (180, 170, 160); far = np.asarray(dm.make_layers(Image.fromarray(g), Image.fromarray(d))[0]); assert far.min() > 100, far.min()


def test_cloud_split_balances_by_frames():
    ch = [{'i': i, 'n': n} for i, n in enumerate([900, 100, 800, 200, 700, 300])]
    jobs = cr.split(ch, 3)
    assert sorted(c['i'] for j in jobs for c in j) == [0, 1, 2, 3, 4, 5] and all(sum(c['n'] for c in j) == 1000 for j in jobs)
    assert all(j == sorted(j, key=lambda c: c['i']) for j in jobs) and len(cr.split(ch[:2], 5)) == 2 and cr.estimate(jobs)[0] < 0.1


def test_v4_plan_layouts_and_pictures():
    steps, layouts = [], []
    e = {'v4': True, 'bg': 'a', 'steps': [[{'k': 'bgm', 'img': 'a'}, {'k': 'chart2', 'frac': 0.1}, {'k': 'bgm', 'img': 'b', 'frac': 0.5}],
                                          [{'k': 'clear'}, {'k': 'split', 'a': {'img': 'c'}, 'b': {'img': 'd'}}], [{'k': 'clear'}, {'k': 'kin'}]]}
    rows = {(5, j): {'t0': 10.0 * j, 'dur': 10.0} for j in range(3)}
    ip.v4_entry(e, 5, e['steps'], rows, {}, steps, layouts, None)
    assert [(s['t0'], s['images']) for s in steps] == [(0.0, ['a']), (5.0, ['b']), (10.0, ['c', 'd']), (20.0, ['b'])]
    assert [l['type'] for l in layouts] == ['chart', 'split-screen', 'full-bleed photo']


def test_page_layouts_render_and_fit():
    """The new page modes draw, and fitAll keeps text inside its box (real browser)."""
    try: from playwright.sync_api import sync_playwright
    except ImportError: return      # CI installs no browser library (tests/optional_imports.txt); the film check runs where playwright is installed
    html = (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()
    for k, v in {'__BEATS__': '[]', '__PARAS__': '[{"bg":"paper","cam":[1,1,0,0],"t0":0,"t1":9}]', '__FACES__': '{}', '__LOGO__': '""', '__TOTAL__': '9'}.items(): html = html.replace(k, v)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.set_content(html)
        r = pg.evaluate("""() => { const o = {chart2: chart2({kind:'bars', title:'T', items:[['A VERY LONG LABEL THAT CANNOT FIT THE BOX AT FULL SIZE', 5, '$5']], max: 6}, 3),
              tl: tl({title:'T', items:[['X','y'],['Z','w']]}, 3), docz: docz({title:'D', hl:'A LONG PHRASE '.repeat(8), src:'S'}, 3),
              split: split({a:{img:'x', big:'1', cap:'c'}, b:{img:'y', big:'2', cap:'d'}}, 3), wall: wall({imgs:['a','b','c','d','e','f'], t:'W'}, 3), map: mapl({img:'m', pins:[{x:.5,y:.5,l:'P'}]}, 3)};
            document.getElementById('s').innerHTML = o.chart2; fitAll(); const el = document.querySelector('[data-fit]'); const ok = el.scrollWidth <= el.clientWidth + 1;
            return [Object.values(o).every(h => h.length > 50), ok]; }""")
        b.close()
    assert r == [True, True]


def test_preload_wired_in_page_and_both_browsers():
    """PL161: the page preloads its new pictures and both the film (shoot.py) and the text measurement wait for them."""
    assert 'window._pre=' in (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()
    assert "preloadFor" in (ROOT / 'pipeline/render/engine/shoot.py').read_text() and 'window._pre' in (ROOT / 'pipeline/qa/text_fit.py').read_text()


def test_media_sync_manifest_and_gitignore(tmp_path):
    import media_sync as ms
    v = tmp_path / 'content/v'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/depth').mkdir(); (v / 'visuals/archive').mkdir()
    (v / 'visuals/image_notes.yaml').write_text('images:\n  p1a: {p: 1, note: x}\n'); (v / 'visuals/backgrounds/p1a.jpg').write_bytes(b'jpg'); (v / 'visuals/backgrounds/old.jpg').write_bytes(b'old')
    (v / 'visuals/depth/p1a.png').write_bytes(b'png'); (v / 'visuals/archive/n.jpg').write_bytes(b'n')
    assert sorted(f.name for _, f in ms.wanted(v)) == ['n.jpg', 'p1a.jpg', 'p1a.png']          # only the new pictures; old tracked backgrounds are not touched
    (v / 'visuals/media_manifest.json').write_text(json.dumps({'repo': ms.REPO, 'files': [{'path': 'visuals/depth/gone.png', 'sha256': 'x', 'hf_path': 'h'}]}))
    assert ms.check(v) == 1
    gi = (ROOT / '.gitignore').read_text()
    assert 'spacex-filings-story/visuals/depth/' in gi and 'visuals/backgrounds/p4[5-9][a-z]*.jpg' in gi


if __name__ == "__main__":
    # check_repo runs test files as scripts: run every test_ function, giving tmp_path a fresh folder (20 Dec 2026).
    import inspect, pathlib as _pl, tempfile as _tf, traceback as _tb
    _fails = 0
    for _n, _f in sorted(globals().items()):
        if _n.startswith("test_") and callable(_f):
            try:
                if "tmp_path" in inspect.signature(_f).parameters:
                    with _tf.TemporaryDirectory() as _d:
                        _f(tmp_path=_pl.Path(_d))
                else:
                    _f()
            except Exception:
                _fails += 1
                print(f"FAIL {_n}")
                _tb.print_exc()
    print(f"{__file__}: {_fails} failure(s)" if _fails else f"{__file__}: all good")
    raise SystemExit(1 if _fails else 0)

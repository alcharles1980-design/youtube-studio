"""Review 7 rows 1 and 3 (21 Dec 2026): the local render's real code runs. A real hook page (Buffett) is built by its own hook_page.py and FILMED by shoot.py
for a few frames and one still (before: ReferenceError preloadFor, every hook film died); the hook key follows its pictures, fonts and noise."""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')
import subprocess, sys, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent; ENG = ROOT / 'pipeline/render/engine'
sys.path.insert(0, str(ENG)); import fingerprint, fonts
sys.path.insert(0, str(ROOT / 'tests'))
VIDEO = ROOT / 'content/2026-12-12-buffett-real-engine'

def _hook_work():
    w = pathlib.Path(_tf.mkdtemp(prefix='hooksmoke')); fonts.install(w)
    r = subprocess.run([sys.executable, str(VIDEO / 'visuals/hook_page.py'), str(VIDEO), str(w)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-400:]
    return w

def test_every_hook_page_film_runs():
    py = fingerprint.render_python()
    if not py: print('skip: no render python (bash scripts/setup_render_env.sh)'); return
    w = _hook_work()
    try:
        r = subprocess.run([py, str(ENG / 'shoot.py'), str(w / 'hook.html'), str(w / 'h.mp4'), '--range', '0', '3'], capture_output=True, text=True)
        assert r.returncode == 0 and (w / 'h.mp4').exists(), 'hook film: ' + r.stderr[-500:]
        n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(w / 'h.mp4')], capture_output=True, text=True).stdout.strip()
        assert n == '3', n
        r = subprocess.run([py, str(ENG / 'shoot.py'), str(w / 'hook.html'), str(w / 'st'), '--stills', '2'], capture_output=True, text=True)
        assert r.returncode == 0 and list((w / 'st').glob('still_*.jpg')), 'hook still: ' + r.stderr[-500:]
    finally: shutil.rmtree(w, ignore_errors=True)

def test_hook_key_follows_its_inputs():
    w = _hook_work()
    try:
        k0 = fingerprint.hook_fingerprint(w); assert k0 == fingerprint.hook_fingerprint(w)
        pic = sorted(w.glob('bg/*.jpg'))[0]; named = [n for n in __import__('re').findall(r'bg/(\w+\.jpg)', (w / 'hook.html').read_text()) if (w / 'bg' / n).exists()][0]
        (w / 'bg' / named).write_bytes((w / 'bg' / named).read_bytes() + b'x'); k1 = fingerprint.hook_fingerprint(w); assert k1 != k0, 'a changed hook picture must re-film the hook'
        (w / 'noise.png').write_bytes(b'other'); assert fingerprint.hook_fingerprint(w) != k1, 'noise.png is an input'
        f = next((w / 'fonts').glob('*.ttf'), None) or next((w / 'fonts').glob('*'))
        svg = w / 'bg/nvidia_wordmark.svg'; svg.write_text('<svg/>'); h = (w / 'hook.html'); h.write_text(h.read_text() + '<img src="bg/nvidia_wordmark.svg">')      # review 8 row B
        k3 = fingerprint.hook_fingerprint(w); svg.write_text('<svg>other</svg>'); assert fingerprint.hook_fingerprint(w) != k3, 'an svg picture is an input'
        k2 = fingerprint.hook_fingerprint(w); f.write_bytes(f.read_bytes() + b'x'); assert fingerprint.hook_fingerprint(w) != k2, 'a font is an input'
    finally: shutil.rmtree(w, ignore_errors=True)

def test_hook_key_names_the_filming_python():
    """review 8 row A: the key carries the playwright of the python that films (a fake env, so the test does not depend on what is installed); render_video films with film_py"""
    w = _hook_work(); real = fingerprint.env_actual
    try:
        fingerprint.env_actual = lambda py=None: {'playwright': 'v-' + str(py)}
        assert fingerprint.hook_fingerprint(w, '', '/a/python') != fingerprint.hook_fingerprint(w, '', '/b/python'), 'a different filming python must give a different key'
    finally: fingerprint.env_actual = real; shutil.rmtree(w, ignore_errors=True)
    src = (ENG / 'render_video.py').read_text(); assert "run(py, HERE / 'shoot.py'" not in src and 'Popen([py, HERE' not in src, 'every film uses film_py'

def test_chunk_key_covers_svg_in_a_beat():
    import test_chunks_key as t
    B, P = t.paras(); B[1]['add'].append(dict(k='cover', html='<img src="bg/logo_mark.svg">'))
    assert 'logo_mark.svg' in fingerprint.beat_images(B, P, 1)

def test_hook_key_covers_js_built_paths_and_every_folder():
    """review 9 K: a hook that builds `bg/${img}.jpg` in JS (SpaceX, the template) names no picture in its text; the key hashes every file of every folder beside it"""
    w = pathlib.Path(_tf.mkdtemp(prefix='hookkey')); (w / 'bg').mkdir(); (w / 'fonts').mkdir(); (w / 'assets').mkdir()
    try:
        (w / 'hook.html').write_text("<script>const img='spacex_pad_dawn';const u=`bg/${img}.jpg`;</script>")
        (w / 'bg/spacex_pad_dawn.jpg').write_bytes(b'one'); (w / 'bg/other.jpg').write_bytes(b'two'); (w / 'assets/map.json').write_bytes(b'{}'); (w / 'fonts/a.ttf').write_bytes(b'f')
        k0 = fingerprint.hook_fingerprint(w)
        (w / 'bg/spacex_pad_dawn.jpg').write_bytes(b'ONE'); k1 = fingerprint.hook_fingerprint(w); assert k1 != k0, 'replacing spacex_pad_dawn.jpg must change the key'
        (w / 'bg/brand_new.svg').write_bytes(b'<svg/>'); k2 = fingerprint.hook_fingerprint(w); assert k2 != k1, 'a new file in bg/ is an input'
        (w / 'assets/map.json').write_bytes(b'{"a":1}'); k3 = fingerprint.hook_fingerprint(w); assert k3 != k2, 'an assets folder is an input'
        (w / 'fonts/a.ttf').write_bytes(b'g'); assert fingerprint.hook_fingerprint(w) != k3, 'fonts are an input'
        assert fingerprint.hook_fingerprint(w) == fingerprint.hook_fingerprint(w)
        (w / 'page.html').write_text('p'); b0 = fingerprint.body_film_key(w, 100); (w / 'bg/other.jpg').write_bytes(b'2b'); assert fingerprint.body_film_key(w, 100) != b0, 'the opening body film key covers the pictures (review 9 L)'
    finally: shutil.rmtree(w, ignore_errors=True)

def test_chunk_falls_back_to_the_whole_bg_folder_when_a_path_is_built_in_js():
    import test_chunks_key as t, json
    B, P = t.paras(); B[1]['add'].append(dict(k='cover', html='<script>document.write(`<img src="bg/${name}.jpg">`)</script>'))
    assert fingerprint.builds_paths_in_js(B, P, 1, set()) and fingerprint.builds_paths_in_js(B, P, 2, set()) and not fingerprint.builds_paths_in_js(B, P, 4, set())
    f = t.make_work(B, P); k0 = [c['key'] for c in __import__('chunks').chunk_plan(f)]
    (f.parent / 'bg/never_named_anywhere.jpg').write_bytes(b'new'); k1 = [c['key'] for c in __import__('chunks').chunk_plan(f)]
    assert k0[1] != k1[1] and k0[4] == k1[4], 'only the chunk whose page builds a path in JS re-keys on any bg/ change'

def test_render_outputs_and_other_folders_do_not_change_the_key():
    """review 10, first row: a render or opening test writes contact sheets, *.inputs.json, chapters.json, chunks.json, final_check.json, stills and other folders into WORK; none is an input"""
    w = _hook_work()
    try:
        k0 = fingerprint.hook_fingerprint(w); b0 = (w / 'page.html').write_text('p') and fingerprint.body_film_key(w, 10)
        for name in ('opening-test-contact.jpg', 'opening-test.mp4.inputs.json', 'chapters.json', 'chunks.json', 'final_check.json', 'master-1080p.mp4.inputs.json', 'hook_v.mp4', 'PROGRESS.json', 'x.png'): (w / name).write_bytes(b'output ' + name.encode())
        for d in ('pictures_v10', 'preview_v5', 'cloud', 'gpu_x', 'stills', 'full_v4'): (w / d).mkdir(); (w / d / 'a.jpg').write_bytes(b'pack'); (w / d / 'b.json').write_bytes(b'{}')
        assert fingerprint.hook_fingerprint(w) == k0, 'render outputs and other folders must not re-key the hook'
        assert fingerprint.body_film_key(w, 10) == b0, 'nor the opening body film'
        (w / 'bg').joinpath(sorted(p.name for p in (w / 'bg').glob('*.jpg'))[0]).write_bytes(b'changed input'); assert fingerprint.hook_fingerprint(w) != k0
    finally: shutil.rmtree(w, ignore_errors=True)

def test_keying_a_real_hook_is_fast():
    """review 10, first row: the real SpaceX hook page (its bg/ as on disk), keyed in under 2 s"""
    import time
    v = ROOT / 'content/2026-12-17-spacex-filings-story'; w = pathlib.Path(_tf.mkdtemp(prefix='spacexkey')); fonts.install(w)
    try:
        r = subprocess.run([sys.executable, str(v / 'visuals/hook_page.py'), str(v), str(w)], capture_output=True, text=True)
        if r.returncode != 0 or not (w / 'hook.html').exists(): print('skip: the SpaceX hook does not build here:', r.stderr[-120:]); return
        t = time.time(); k = fingerprint.hook_fingerprint(w); dt = time.time() - t
        files = sum(1 for _ in (w / 'bg').rglob('*')); print(f'SpaceX hook key: {dt:.2f} s, {files} files in bg/')
        assert dt < 2.0, f'keying took {dt:.1f} s'
    finally: shutil.rmtree(w, ignore_errors=True)

if __name__ == '__main__':
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'local render smoke test: all good'); sys.exit(1 if fails else 0)

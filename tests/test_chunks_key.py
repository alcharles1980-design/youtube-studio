"""PILOT_LESSONS 204 (the content fingerprint) and PILOT_LESSONS 213 (the pinned render env); chunks.py cache keys cover what a paragraph's frames read (cross-fade from the previous paragraph; 19 Dec 2026)."""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import json, sys, pathlib, copy, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline/render/engine'))
import chunks, fingerprint

def paras():
    P = [dict(t0=0.0, bg='a', cam=[1, 1.1, 0, 0]), dict(t0=10.0, bg='a', cam=[1, 1.1, 0, 0]),
         dict(t0=20.0, bg='a', cam=[1, 1.1, 0, 0], chapter=['1', 'Next']), dict(t0=30.0, bg='a', cam=[1, 1.1, 0, 0]),
         dict(t0=40.0, bg='a', cam=[1, 1.1, 0, 0])]
    B = [dict(para=i, t0=P[i]['t0'] + 2.0, add=[dict(k='stamp', t='x', x=1, y=1)]) for i in range(5)]
    B += [dict(para=3, t0=39.8, add=[dict(k='stamp', t='late', x=1, y=1)])]
    return B, P

def make_work(B, P, shift=0.0, work=None, files=None, face='{}', logo='"logo"'):
    """a built page in a work folder with its bg/ pictures, noise.png and fonts/ (what build.py makes); -> page path"""
    B = copy.deepcopy(B); P = copy.deepcopy(P)
    for b in B: b['t0'] += shift
    for p in P: p['t0'] += shift
    w = pathlib.Path(work or tempfile.mkdtemp()); (w / 'bg').mkdir(parents=True, exist_ok=True); (w / 'fonts').mkdir(exist_ok=True)
    names = set()
    for i in range(len(P)): names.update(fingerprint.beat_images(B, P, i))
    for n in names:
        if not (w / 'bg' / n).exists(): (w / 'bg' / n).write_bytes(('pixels of ' + n).encode())
    for n, data in (files or {}).items(): (w / n).parent.mkdir(parents=True, exist_ok=True); (w / n).write_bytes(data)
    if not (w / 'noise.png').exists(): (w / 'noise.png').write_bytes(b'noise')
    if not (w / 'fonts/Anton.ttf').exists(): (w / 'fonts/Anton.ttf').write_bytes(b'anton')
    html = 'x const BEATS=%s, PARAS=%s, FACE=%s, LOGO=%s; window.TOTAL=%s; z' % (json.dumps(B), json.dumps(P), face, logo, 50.0 + shift)
    f = w / 'page.html'; f.write_text(html); return f

def keys(B, P, shift=0.0, **kw):
    f = make_work(B, P, shift, **kw); return [c['key'] for c in chunks.chunk_plan(f)]

def test_overlay_before_chapter_start_changes_key():
    B, P = paras(); k0 = keys(B, P)
    B[1]['add'][0]['t'] = 'changed'          # overlay in paragraph 1, chapter starts at 2
    k1 = keys(B, P)
    assert k0[2] != k1[2]
    assert k0[0] == k1[0] and k0[4] == k1[4]

def test_own_beat_changes_own_key():
    B, P = paras(); k0 = keys(B, P)
    B[3]['t0'] += 1.0
    assert keys(B, P)[3] != k0[3]

def test_two_before_non_chapter_unchanged():
    B, P = paras(); k0 = keys(B, P)
    B[1]['add'][0]['t'] = 'changed'          # para 1; para 3 is non-chapter two places later
    assert keys(B, P)[3] == k0[3]

def test_previous_beat_in_pulse_window_changes_key():
    B, P = paras(); k0 = keys(B, P)
    # the late beat of para 3 (39.8) pulses into para 4's cross-fade: its timing is read, so moving it moves the key
    B[-1]['t0'] = 39.9
    assert keys(B, P)[4] != k0[4]

def test_timeline_shift_leaves_keys():
    B, P = paras(); k0 = keys(B, P)
    assert keys(B, P, 0.004) == k0

def test_key_version_tag():
    assert chunks.KEY_VERSION

def with_pictures():
    B, P = paras(); B[1]['add'] = [dict(k='bgm', img='aa', L=1, mv='lr'), dict(k='wall', imgs=['w1', 'w2']), dict(k='split', a=dict(img='sa'), b=dict(img='sb'))]
    B[2]['add'] = [dict(k='map', img='mp')]; return B, P

def changed(files=None, **kw):
    B, P = with_pictures(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w); k1 = keys(B, P, work=w, files=files, **kw); return k0, k1

def test_bgm_picture_bytes_change_key():
    k0, k1 = changed({'bg/aa.jpg': b'new pixels'}); assert k0[1] != k1[1] and k0[2] != k1[2] and k0[0] == k1[0] and k0[4] == k1[4], 'paragraph 1 and its follower (cross-fade) re-film; others do not'

def test_depth_layer_bytes_change_key():
    for layer in ('bg/aa_far.jpg', 'bg/aa_mid.webp', 'bg/aa_near.webp'):
        k0, k1 = changed({layer: b'new depth'}); assert k0[1] != k1[1], layer

def test_split_wall_map_pictures_change_key():
    for f, i in (('bg/sa.jpg', 1), ('bg/w2.jpg', 1), ('bg/mp.jpg', 2)):
        k0, k1 = changed({f: b'changed'}); assert k0[i] != k1[i], f

def test_archive_picture_bytes_change_key():
    B, P = paras(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w); k1 = keys(B, P, work=w, files={'bg/a.jpg': b'an archive picture, new bytes'}); assert k0 != k1 and all(x != y for x, y in zip(k0, k1))

def test_face_logo_noise_font_shoot_change_key():
    B, P = paras(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w)
    assert keys(B, P, work=w, face='{"x":1}') != k0, 'face'
    assert keys(B, P, work=w, logo='"other logo"') != k0, 'logo'
    assert keys(B, P, work=w, files={'noise.png': b'other noise'}) != k0, 'noise'
    assert keys(B, P, work=w, files={'fonts/Anton.ttf': b'other font'}) != k0, 'font file'
    s = chunks.fingerprint.HERE / 'shoot.py'; orig = s.read_bytes()
    try: s.write_bytes(orig + b'\n# changed'); assert keys(B, P, work=w) != k0, 'shoot.py'
    finally: s.write_bytes(orig)

def test_missing_picture_raises_not_hashes_as_missing():
    B, P = with_pictures(); f = make_work(B, P); (f.parent / 'bg/mp.jpg').unlink()
    try: chunks.chunk_plan(f)
    except FileNotFoundError as e: assert 'mp.jpg' in str(e)
    else: assert False, 'a missing picture must raise'

def test_rename_without_new_bytes_same_key_only_by_name():
    B, P = paras(); k0 = keys(B, P); assert keys(B, P) == k0, 'the same content in a fresh folder gives the same keys'

def test_two_work_folders_same_keys():
    B, P = with_pictures(); assert keys(B, P) == keys(B, P)

def test_same_name_new_mtime_same_bytes_same_key():
    B, P = with_pictures(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w); import os, time; time.sleep(0.01)
    for f in (pathlib.Path(w) / 'bg').iterdir(): os.utime(f, None)
    assert keys(B, P, work=w) == k0

def test_memo_follows_content_not_path():
    B, P = with_pictures(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w); f = pathlib.Path(w) / 'bg/aa.jpg'; f.write_bytes(b'x' * 40)     # same path, different size
    assert keys(B, P, work=w) != k0

def test_draft_mode_in_key():
    import os; B, P = paras(); k0 = keys(B, P); os.environ['YS_DRAFT'] = 'dsf'
    try: assert keys(B, P) != k0
    finally: del os.environ['YS_DRAFT']


def test_actual_playwright_and_chromium_are_in_the_key():
    B, P = paras(); w = tempfile.mkdtemp(); k0 = keys(B, P, work=w); old = fingerprint.env_actual
    try:
        fingerprint.env_actual = lambda py=None: {'playwright': '1.63.0', 'chromium': '1200'}; assert keys(B, P, work=w) != k0, 'another Playwright must not share a cache with the pinned one'
    finally: fingerprint.env_actual = old

def test_missing_or_wrong_render_python_fails_clearly_never_falls_back():
    import os; old = os.environ.get('YS_RENDER_PYTHON'); oe = fingerprint.env_actual; orp = fingerprint.render_python
    try:
        fingerprint.render_python = lambda: None
        try: fingerprint.require_render_env()
        except SystemExit as e: assert 'setup_render_env.sh' in str(e) and 'no render python' in str(e)
        else: assert False, 'a missing render python must stop the film'
        fingerprint.render_python = lambda: '/x/py'; fingerprint.env_actual = lambda py=None: {'playwright': '1.63.0'}
        try: fingerprint.require_render_env()
        except SystemExit as e: assert '1.63.0' in str(e) and '1.66.1' in str(e)
        else: assert False, 'a wrong playwright must stop the film'
        os.environ['YS_DRAFT'] = 'dsf'; assert fingerprint.require_render_env() == '/x/py', 'only a draft may go on'
    finally:
        fingerprint.env_actual = oe; fingerprint.render_python = orp; os.environ.pop('YS_DRAFT', None)

def test_page_without_face_logo_block_raises():
    try: fingerprint.data_parts('no data block here')
    except ValueError: pass
    else: assert False

def test_setup_script_and_requirements_exist():
    r = pathlib.Path(__file__).resolve().parent.parent; assert 'playwright==1.66.1' in (r / 'requirements-render.txt').read_text() and (r / 'scripts/setup_render_env.sh').exists()

def test_raw_img_in_a_beat_is_keyed():
    """review 7 row 2: a NVIDIA RESEARCH_PROFIT-style beat holds a raw <img src="bg/x.jpg"> in its HTML: its bytes are in the key of that paragraph and the next"""
    B, P = paras(); raw = '<img src="bg/chart_research_profit.jpg" style="display:block">'
    B[1]['add'].append(dict(k='cover', html=raw))
    assert 'chart_research_profit.jpg' in fingerprint.beat_images(B, P, 1)
    f = make_work(B, P); k0 = [c['key'] for c in chunks.chunk_plan(f)]
    (f.parent / 'bg/chart_research_profit.jpg').write_bytes(b'a different picture under the same name')
    k1 = [c['key'] for c in chunks.chunk_plan(f)]
    assert k0 != k1 and k0[0] == k1[0], 'replacing a raw-img picture must re-film its paragraph'

if __name__ == '__main__':
    # tests/check_repo.py runs every test file as a script (19 Dec 2026: this file had no runner, so it passed without running)
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'chunks key test: all good'); sys.exit(1 if fails else 0)

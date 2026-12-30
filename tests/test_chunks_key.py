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
    html = 'x const BEATS=%s, PARAS=%s, FACE=%s, LOGO=%s; window.TOTAL=%s; z function scene(pi,t){}' % (json.dumps(B), json.dumps(P), face, logo, 50.0 + shift)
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

# --- P113: the key holds what a part really draws ---
def test_engine_previous_documentary_picture_framing_changes_key():
    """page_tmpl.html's cross-fade draws the previous paragraph's last bgm picture with ITS framing, however long ago it started (beyond the 0.6 s pulse)"""
    B, P = paras(); B[0]['add'] = [dict(k='bgm', img='doc', z=1.1)]; w = tempfile.mkdtemp(); k0 = keys(B, P, work=w)
    B[0]['add'][0]['z'] = 1.3; k1 = keys(B, P, work=w)
    assert k0[1] != k1[1], 'the next part draws that framing'; assert k0[3] == k1[3]

def test_engine_previous_paragraph_length_changes_key():
    """the previous background's zoom in the cross-fade is (t - its start) / (its length)"""
    B, P = paras(); k0 = keys(B, P); P[0] = dict(P[0], t0=-3.0)
    assert keys(B, P)[1] != k0[1]

PAGE2 = pathlib.Path(__file__).resolve().parent.parent / 'content/2026-12-17-spacex-filings-story/visuals/v5/page2.html'

def scene_film():
    """three paragraphs of a scene page: two pictures each, a headline, and a transition into each"""
    B = []; P = [dict(bg='paper', p=i, t0=i * 10.0, t1=i * 10.0 + 10, chapter=None) for i in range(4)]
    for i in range(4):
        for j in range(2):
            t = i * 10.0 + j * 5
            add = [dict(k='bgm', img=f'p{i}_{j}', t0=t, tr='slide' if not j else 'dis'), dict(k='tag', t=f'words {i} {j}', t0=t + 0.5, t1=t + 4.98)]
            B.append(dict(t0=t, dur=5.0, para=i, add=add, id=f'{i}.{j}'))
    return B, P

def scene_keys(B, P, w, edit=lambda h: h, page=PAGE2, **files):
    for i in range(len(P)):
        for o in (o for b in B for o in b['add']):
            if o.get('img') and not (w / f"bg/{o['img']}.jpg").exists(): (w / 'bg').mkdir(parents=True, exist_ok=True); (w / f"bg/{o['img']}.jpg").write_bytes(o['img'].encode())
    for n, data in files.items(): (w / f'bg/{n}.jpg').write_bytes(data)
    h = page.read_text()
    for name, v in (('BEATS', B), ('PARAS', P), ('FACES', {}), ('LOGO', ''), ('MAP', {}), ('TOTAL', 40.0)): h = h.replace(f'__{name}__', json.dumps(v))
    (w / 'page.html').write_text(edit(h)); (w / 'noise.png').write_bytes(b'noise')
    return [c['key'] for c in chunks.chunk_plan(w / 'page.html')]

def rekeyed(change, **kw):
    """-> the parts whose key moves after change(B, P)"""
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); k0 = scene_keys(B, P, w); change(B, P); k1 = scene_keys(B, P, w, **kw)
    return [i for i, (a, b) in enumerate(zip(k0, k1)) if a != b]

def shot(B, i, j=0): return B[i * 2 + j]['add'][0]

def test_scene_page_of_the_repo_is_known():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); scene_keys(B, P, w)
    assert chunks.page_kind(w / 'page.html') == 'scene', 'page2.html changed its draw rule: teach scene_drawn() and add the hash to SCENE_DRAW'

# --- the shared builder's page (scene_builder_review3 finding 1): an unknown draw rule silently re-films every part of every video made with it ---
SHARED = pathlib.Path(__file__).resolve().parent.parent / 'pipeline/render/scene/page2.html'
UNKNOWN_SHARED = ('pipeline/render/scene/page2.html has a draw section chunks.py does not know, so every change re-films every part. Before adding its hash to SCENE_DRAW, read the section '
                  '(`const ALLI=` to </script>) and every O.* renderer you changed, and check that (1) a frame draws nothing but what scene_drawn() lists: the shot, the one before it during '
                  'the transition, the elements on screen; no other part\'s data, clock, random number or DOM state left from an earlier frame; (2) every picture it loads is in '
                  'scene_pictures() (img, a.img, b.img, a literal bg/ name, or inline data); (3) the order it draws in follows only from the data. If not, teach scene_drawn() first.')

def test_shared_scene_page_of_the_repo_is_known():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); scene_keys(B, P, w, page=SHARED)
    assert chunks.page_kind(w / 'page.html') == 'scene', UNKNOWN_SHARED

def test_on_the_shared_page_a_change_rekeys_only_its_part_and_true_neighbours():
    for change, want in ((lambda B: B[7]['add'][1].update(t='late words'), [3]),                # the last element of the film
                         (lambda B: B[3]['add'][1].update(t='late words'), [1]),                # an element is not drawn next door
                         (lambda B: B[3]['add'][0].update(z=1.2), [1, 2])):                     # the last picture of part 1 is: part 2 fades from it
        w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); k0 = scene_keys(B, P, w, page=SHARED); change(B); k1 = scene_keys(B, P, w, page=SHARED)
        got = [i for i in range(4) if k0[i] != k1[i]]
        assert got == want, f'{got}, want {want}'

def test_on_the_shared_page_a_change_of_drawing_code_rekeys_everything():
    for old, new in (('const DOC_MIN=40', 'const DOC_MIN=41'), ('O.head=(o,a)=>', 'O.head=(o,a)=>/* new */'), ('function render(t){', 'function render(t){ /* new */')):
        assert old in SHARED.read_text(), old
        w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); k0 = scene_keys(B, P, w, page=SHARED); k1 = scene_keys(B, P, w, page=SHARED, edit=lambda h: h.replace(old, new, 1))
        assert all(a != b for a, b in zip(k0, k1)), old

def test_engine_page_of_the_repo_is_known():
    assert chunks.page_kind(chunks.HERE / 'page_tmpl.html') == 'engine'

def test_previous_pictures_framing_and_screen_text_rekey_the_next_part():
    for name, value in (('z', 1.2), ('ty', 60), ('oy', 30), ('screen', [dict(t='NEW', box=[0, 0, 9, 9])])):
        got = rekeyed(lambda B, P: shot(B, 1, 1).update({name: value}))
        assert got == [1, 2], f'{name} of the last picture of part 1: {got}'

def test_a_picture_that_is_not_drawn_next_door_rekeys_only_its_part():
    assert rekeyed(lambda B, P: shot(B, 1, 0).update(z=1.2)) == [1]
    assert rekeyed(lambda B, P: B[2]['add'][1].update(t='other words')) == [1]
    assert rekeyed(lambda B, P: None, p1_0=b'new pixels') == [1], 'only the previous LAST picture is drawn next door'
    assert rekeyed(lambda B, P: None, p1_1=b'new pixels') == [1, 2]

def test_the_way_in_of_the_previous_picture_is_not_drawn_again():
    assert rekeyed(lambda B, P: shot(B, 1, 1).update(tr='wipe')) == [1]

def test_a_cut_draws_no_earlier_picture():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); shot(B, 2)['tr'] = 'cut'; k0 = scene_keys(B, P, w)
    shot(B, 1, 1)['z'] = 1.2
    assert scene_keys(B, P, w)[2] == k0[2]

def test_previous_picture_start_rekeys_the_next_part():
    assert rekeyed(lambda B, P: shot(B, 1, 1).update(t0=14.0)) == [1, 2]

def test_an_added_picture_rekeys_every_later_part_because_the_camera_counts_pictures():
    got = rekeyed(lambda B, P: B[0]['add'].insert(1, dict(k='bgm', img='extra', t0=2.5, tr='dis')))
    assert got == [0, 1, 2, 3], got

def test_an_element_that_runs_on_from_an_earlier_part_is_in_the_key():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); B[1]['add'].append(dict(k='src', t='facts', t0=6.0, t1=25.0)); k0 = scene_keys(B, P, w)
    B[1]['add'][-1]['t'] = 'other facts'; k1 = scene_keys(B, P, w)
    assert [i for i in range(4) if k0[i] != k1[i]] == [0, 1, 2]

def test_a_shift_of_the_whole_clock_keeps_scene_keys():
    def move(B, P):
        for o in [o for b in B for o in b['add']]: o.update({k: o[k] + 0.001 for k in ('t0', 't1') if k in o})
        for p in P: p['t0'] += 0.001
    assert rekeyed(move) == []

def test_an_unknown_draw_rule_rekeys_everything():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); odd = lambda h: h.replace('function render(t){', 'function render(t){ /* new */', 1)
    k0 = scene_keys(B, P, w, edit=odd); assert chunks.page_kind(w / 'page.html') == 'unknown'
    B[0]['add'][1]['t'] = 'changed'
    assert all(a != b for a, b in zip(k0, scene_keys(B, P, w, edit=odd)))
    helper = lambda h: h.replace('const ALLI=', 'const whole=()=>PARAS.length;\nconst ALLI=', 1)
    scene_keys(B, P, w, edit=helper); assert chunks.page_kind(w / 'page.html') == 'unknown', 'a helper that reads the whole film'

def test_a_picture_the_page_code_names_is_in_the_key_by_content():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); named = lambda h: h.replace('<style>', '<style>\n#grain{border-image:url(bg/frame.jpg)}', 1)
    scene_keys(B, P, w, edit=named); (w / 'bg/frame.jpg').write_bytes(b'one'); k0 = scene_keys(B, P, w, edit=named); (w / 'bg/frame.jpg').write_bytes(b'two')
    assert all(a != b for a, b in zip(k0, scene_keys(B, P, w, edit=named)))

def test_an_inline_picture_that_spells_bg_by_chance_does_not_key_the_whole_folder():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); B[1]['add'][1]['mask'] = 'data:image/png;base64,iVBOR+abg/zz9='; scene_keys(B, P, w)
    k0 = scene_keys(B, P, w); (w / 'bg/unused.jpg').write_bytes(b'x')
    assert scene_keys(B, P, w) == k0

def test_the_start_of_the_picture_after_a_part_is_in_its_key_because_it_sets_the_camera_speed():
    assert 1 in rekeyed(lambda B, P: shot(B, 2).update(t0=20.5))

def test_a_scene_object_that_builds_a_path_in_js_keys_the_whole_folder():
    w = pathlib.Path(tempfile.mkdtemp()); B, P = scene_film(); B[2]['add'][1]['html'] = '<img src="bg/${name}.jpg">'; scene_keys(B, P, w); k0 = scene_keys(B, P, w)
    (w / 'bg/built.jpg').write_bytes(b'x'); k1 = scene_keys(B, P, w)
    assert [i for i in range(4) if k0[i] != k1[i]] == [1]

def test_an_unknown_page_keys_every_picture_in_its_folder():
    B, P = paras(); w = pathlib.Path(tempfile.mkdtemp()); f = make_work(B, P, work=w); f.write_text(f.read_text().replace(' function scene(pi,t){}', ''))
    k0 = [c['key'] for c in chunks.chunk_plan(f)]; (w / 'bg/extra.jpg').write_bytes(b'x')
    assert all(a != c['key'] for a, c in zip(k0, chunks.chunk_plan(f)))

def test_the_two_draft_modes_do_not_share_chunks():
    import os; B, P = paras(); w = tempfile.mkdtemp(); got = []
    for mode in ('dsf', 'scale'):
        os.environ['YS_DRAFT'] = mode
        try: got.append(keys(B, P, work=w))
        finally: del os.environ['YS_DRAFT']
    assert got[0] != got[1]

if __name__ == '__main__':
    # tests/check_repo.py runs every test file as a script (19 Dec 2026: this file had no runner, so it passed without running)
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'chunks key test: all good'); sys.exit(1 if fails else 0)

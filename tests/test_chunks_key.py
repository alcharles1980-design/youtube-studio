"""chunks.py cache keys cover what a paragraph's frames read (cross-fade from the previous paragraph; 19 Dec 2026)."""
import json, sys, pathlib, copy, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline/render/engine'))
import chunks

def paras():
    P = [dict(t0=0.0, bg='a', cam=[1, 1.1, 0, 0]), dict(t0=10.0, bg='a', cam=[1, 1.1, 0, 0]),
         dict(t0=20.0, bg='a', cam=[1, 1.1, 0, 0], chapter=['1', 'Next']), dict(t0=30.0, bg='a', cam=[1, 1.1, 0, 0]),
         dict(t0=40.0, bg='a', cam=[1, 1.1, 0, 0])]
    B = [dict(para=i, t0=P[i]['t0'] + 2.0, add=[dict(k='stamp', t='x', x=1, y=1)]) for i in range(5)]
    B += [dict(para=3, t0=39.8, add=[dict(k='stamp', t='late', x=1, y=1)])]
    return B, P

def keys(B, P, shift=0.0):
    B = copy.deepcopy(B); P = copy.deepcopy(P)
    for b in B: b['t0'] += shift
    for p in P: p['t0'] += shift
    html = 'x const BEATS=%s, PARAS=%s, FACE={} y window.TOTAL=%s; z' % (json.dumps(B), json.dumps(P), 50.0 + shift)
    d = tempfile.mkdtemp(); f = pathlib.Path(d, 'page.html'); f.write_text(html)
    return [c['key'] for c in chunks.chunk_plan(f, d)]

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


if __name__ == '__main__':
    # tests/check_repo.py runs every test file as a script (19 Dec 2026: this file had no runner, so it passed without running)
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'chunks key test: all good'); sys.exit(1 if fails else 0)

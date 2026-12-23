"""Every claim row has its evidence file on disk with a matching sha256 (PILOT_LESSONS 219). Run: python3 tests/test_evidence_check.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import evidence_check as C
import contract_check as cc, precheck

def video(root, rows, date='2026-12-22', script='## Hook\n[note] Nothing to quote here.\n', files=None):
    v = pathlib.Path(root) / f'content/{date}-fixture'; (v / 'research/sources').mkdir(parents=True); (v / 'research/data').mkdir()
    (v / 'script.md').write_text(script); (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=rows)))      # JSON is YAML
    for name, text in (files or {}).items(): (v / name).parent.mkdir(parents=True, exist_ok=True); (v / name).write_text(text)
    return v

def sev(res, s): return [m for x, m in res if x == s]

def wired(v, label):
    out = []; cc.check_text_evidence(v, lambda l, m: out.append((l, m))); return [(l, m) for l, m in out if m.startswith(label)]

FILES = {'research/sources/a.txt': 'words\n'}

def row(**kw): return dict(dict(id='c1', kind='primary', saved='research/sources/a.txt'), **kw)

def test_stamp_then_pass_then_change_fails(tmp):
    v = video(tmp, [row(), dict(id='c2', kind='own', calc='c1'), dict(id='c3', kind='example')], files=FILES)
    f = sev(C.check(v), 'FAIL'); assert f and 'no recorded sha256' in f[0], f
    assert C.stamp(v) == (['research/sources/a.txt'], []) and not sev(C.check(v), 'FAIL')
    (v / 'research/sources/a.txt').write_text('other words\n')
    assert 'changed since it was saved' in sev(C.check(v), 'FAIL')[0] and wired(v, 'EVIDENCE')[0][0] == 'FAIL'
    assert C.stamp(v) == ([], ['research/sources/a.txt']) and sev(C.check(v), 'FAIL')      # a stamp never rewrites a recorded line
    C.stamp(v, ['research/sources/a.txt']); assert not sev(C.check(v), 'FAIL')

def test_a_stamp_never_approves_a_change_to_a_rows_saved_sha256(tmp):
    import hashlib
    v = video(tmp, [row(saved_sha256=hashlib.sha256(b'words\n').hexdigest()), row(id='c2')], files=FILES)      # c2 shares the file and records nothing
    (v / 'research/sources/a.txt').write_text('other words\n'); assert sev(C.check(v), 'FAIL')
    assert C.stamp(v) == ([], ['research/sources/a.txt']), 'the row\'s saved_sha256 is a recorded line'
    assert any('changed since it was saved' in m for m in sev(C.check(v), 'FAIL')) and not (v / C.RECORD).exists()
    assert C.stamp(v, ['research/sources/a.txt']) == (['research/sources/a.txt'], []) and not sev(C.check(v), 'FAIL')      # --restamp names it

def test_missing_file_no_file_and_outside(tmp):
    v = video(tmp, [row(id='c1', saved='research/sources/gone.txt'), dict(id='c2', kind='primary', url='u', quote='q'), row(id='c3', saved='script.md')], files=FILES)
    f = sev(C.check(v), 'FAIL'); assert len(f) == 3 and 'gone.txt' in f[0] and 'names no saved file' in f[1] and 'not under' in f[2], f

def test_data_manifest_is_the_record(tmp):
    import hashlib
    man = json.dumps(dict(file='d.csv', sha256=hashlib.sha256(b'a\n').hexdigest()))
    v = video(tmp, [row(saved='research/data/d.csv')], files={'research/data/d.csv': 'a\n', 'research/data/d.manifest.json': man})
    assert not sev(C.check(v), 'FAIL'); (v / 'research/data/d.csv').write_text('b\n'); assert sev(C.check(v), 'FAIL')

def test_older_video_warns_only(tmp):
    res = C.check(video(tmp, [row()], date='2026-12-17', files=FILES)); assert not sev(res, 'FAIL') and sev(res, 'WARN')


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d) if f.__code__.co_argcount else f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'evidence_check test: all good'); sys.exit(1 if fails else 0)

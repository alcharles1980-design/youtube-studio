"""A filing number that cites XBRL equals the saved fact (PILOT_LESSONS 218). Run: python3 tests/test_xbrl_match.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import xbrl_match as C
import contract_check as cc, precheck

def video(root, rows, date='2026-12-22', script='## Hook\n[note] Nothing to quote here.\n', files=None):
    v = pathlib.Path(root) / f'content/{date}-fixture'; (v / 'research/sources').mkdir(parents=True); (v / 'research/data').mkdir()
    (v / 'script.md').write_text(script); (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=rows)))      # JSON is YAML
    for name, text in (files or {}).items(): (v / name).parent.mkdir(parents=True, exist_ok=True); (v / name).write_text(text)
    return v

def sev(res, s): return [m for x, m in res if x == s]

def wired(v, label):
    out = []; cc.check_text_evidence(v, lambda l, m: out.append((l, m))); return [(l, m) for l, m in out if m.startswith(label)]

CSV = 'label,period_end,value,unit,form,filed,accession,tag,url\nRevenue,2025-01-26,130497000000,USD,10-K,2026-02-25,a,us-gaap:Revenues,u\n'

def row(val, **kw): return dict(dict(id='c1', kind='primary', value=val, as_of='2025-01-26', saved='research/data/edgar_X.csv', source='SEC XBRL, tag us-gaap:Revenues'), **kw)

def test_right_value_passes_wrong_fails(tmp):
    v = video(tmp, [row(130497000000)], files={'research/data/edgar_X.csv': CSV}); assert [s for s, _ in C.check(v)] == ['PASS']
    w = video(pathlib.Path(tmp) / 'w', [row(130479000000)], files={'research/data/edgar_X.csv': CSV}); f = sev(C.check(w), 'FAIL'); assert f and '130,497,000,000' in f[0], f
    assert wired(w, 'XBRL')[0][0] == 'FAIL'

def test_companyfacts_json_and_xbrl_key(tmp):
    fx = (ROOT / 'tests/fixtures/companyfacts_sample.json').read_text()
    r = dict(id='c1', kind='primary', value=200, xbrl='us-gaap:Revenues,2024-12-31')
    v = video(tmp, [r], files={'research/data/facts.json': fx}); assert not sev(C.check(v), 'FAIL'), C.check(v)
    w = video(pathlib.Path(tmp) / 'w', [dict(r, value=201)], files={'research/data/facts.json': fx}); assert sev(C.check(w), 'FAIL')

def test_prose_filing_rows_are_counted_not_failed(tmp):
    v = video(tmp, [dict(id='c1', kind='primary', value=5, source='prospectus', saved='research/sources/a.txt')]); res = C.check(v)
    assert not sev(res, 'FAIL') and '1 filing or source number' in res[0][1], res

def test_cites_xbrl_with_none_saved_fails_new_warns_old(tmp):
    assert sev(C.check(video(tmp, [row(1)])), 'FAIL') and not sev(C.check(video(pathlib.Path(tmp) / 'o', [row(1)], date='2026-12-17')), 'FAIL')


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d) if f.__code__.co_argcount else f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'xbrl_match test: all good'); sys.exit(1 if fails else 0)

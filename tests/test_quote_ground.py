"""Every quote is word for word in its saved source (PILOT_LESSONS 217). Run: python3 tests/test_quote_ground.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import quote_ground as C
import contract_check as cc, precheck

def video(root, rows, date='2026-12-22', script='## Hook\n[note] Nothing to quote here.\n', files=None):
    v = pathlib.Path(root) / f'content/{date}-fixture'; (v / 'research/sources').mkdir(parents=True); (v / 'research/data').mkdir()
    (v / 'script.md').write_text(script); (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=rows)))      # JSON is YAML
    for name, text in (files or {}).items(): (v / name).parent.mkdir(parents=True, exist_ok=True); (v / name).write_text(text)
    return v

def sev(res, s): return [m for x, m in res if x == s]

def wired(v, label):
    out = []; cc.check_text_evidence(v, lambda l, m: out.append((l, m))); return [(l, m) for l, m in out if m.startswith(label)]

SRC = {'research/sources/a.txt': 'The rocket failed approximately 30 seconds into its initial launch attempt.242 He said: "we had one shot left".\n| Revenue | ...... | 4,423 |\n',
       'research/sources/b.htm': '<p>It took <span>\ufb01</span>ve days, <b>$</b> 115,844 million.</p>'}

def row(cid, quote, **kw): return dict(dict(id=cid, kind='primary', quote=quote, saved='research/sources/a.txt'), **kw)

def test_good_quotes_pass(tmp):
    v = video(tmp, [row('c1', 'failed approximately 30 seconds into its initial launch attempt', value=30), row('c2', 'Revenue 4,423', value=4423000000),
                    row('c3', 'It took five days, $115,844 million', saved='research/sources/b.htm'), row('c4', 'The rocket failed ... one shot left')],
              files=SRC, script='## Hook\n[n] He said "we had one shot left" that day.\n')
    res = C.check(v); assert not sev(res, 'FAIL') and not sev(res, 'WARN'), res

def test_a_word_split_at_a_line_end_is_one_word(tmp):
    v = video(tmp, [row('c1', 'provides high-speed internet - and more'), row('c2', 'provides high speed internet')], files=dict(SRC, **{'research/sources/a.txt': 'It provides high-\nspeed internet - and more.'}))
    f = sev(C.check(v), 'FAIL'); assert len(f) == 1 and 'c2' in f[0], f

def test_a_quote_card_may_name_its_speaker(tmp):      # INBOX i602: SpaceX: "many deemed impossible" was reported as not in the source
    sc = "scenes:\n- headline: A\n  spoken: x\n  pictures:\n  - file: a.jpg\n    text: {type: quote, words: '%s'}\n"
    got = lambda w: [m for m in sev(C.check(video(pathlib.Path(tmp) / str(len(w)), [], files=dict(SRC, **{'visuals/SCENES.yaml': sc % w}))), 'FAIL')]
    assert not got('SpaceX: "we had one shot left"') and len(got('SpaceX: "we had two shots left now"')) == 2

def test_one_changed_word_fails(tmp):
    v = video(tmp, [row('c1', 'failed approximately 31 seconds into its initial launch attempt'), row('c2', 'The rock failed')], files=SRC)
    f = sev(C.check(v), 'FAIL'); assert len(f) == 2 and 'c1' in f[0] and 'c2' in f[1], f
    assert [l for l, m in wired(v, 'QUOTE-GROUND')] == ['FAIL', 'FAIL']

def test_spoken_and_screen_quotes_must_be_in_a_source(tmp):
    spec = "HOOK_PARAGRAPHS = 0\nSPEC = [{'steps': [[{'k': 'quote', 'q': 'THOUGHT TO BE A FUEL LEAK', 's': 'FAA'}, {'k': 'quote', 'q': 'OUR OWN READING OF IT', 's': 'OUR READING'}]]}]\n"
    v = video(tmp, [], files=dict(SRC, **{'visuals/spec.py': spec}), script='## Hook\n[n] He said "we had two shots left" that day.\n')
    f = sev(C.check(v), 'FAIL'); assert len(f) == 2 and any('two shots' in m for m in f) and any('FUEL LEAK' in m for m in f), f

def test_screen_quotes_leaves_sys_path_as_it_found_it(tmp):
    v = video(tmp, [], files={'visuals/spec.py': 'SPEC = []\n', 'visuals/panels.py': 'PANELS = {}\ndef load_content(): pass\n'})
    before = list(sys.path); C.screen_quotes(v)
    added = [p for p in sys.path if str(v.resolve()) in p or str(v) in p]
    assert not added, f'left on sys.path: {added}'

def test_missing_value_warns_and_older_video_only_warns(tmp):
    v = video(tmp, [row('c1', 'failed approximately 30 seconds', value=300), row('c2', 'never written')], date='2026-12-17', files=SRC)
    res = C.check(v); assert not sev(res, 'FAIL') and len(sev(res, 'WARN')) == 2, res
    assert C.report(res, 'x', quiet=True) == 0

def test_precheck_has_the_three_rows(tmp):
    v = video(tmp, [], files=SRC); names = [r[0] for r in precheck.checks(v, 'script')]
    assert {'quote_ground', 'xbrl_match', 'evidence_check'} <= set(names), names


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d) if f.__code__.co_argcount else f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'quote_ground test: all good'); sys.exit(1 if fails else 0)

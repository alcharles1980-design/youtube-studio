"""contract_check.py: a proposed says file is tried without touching the ledger (--says, INBOX i079), and every spoken ledger row is named in Sources (SOURCES-ROWS, i204, i590).
Run: python3 tests/test_contract_says.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = '## Hook\n[n] It sold 14.6 billion dollars of things. Sales grew by 50 percent.\n\n## Sources\n- "It sold 14.6 billion dollars of things." <- c1\n- "Sales grew by 50 percent." <- c2\n'


def row(cid, says, val): return dict(id=cid, kind='primary', says=says, value=val, as_of='2026-09-30', source='the filing', retrieved='2026-12-29', url='https://example.com', used_in=['outline'])


def run(root, script, claims, *extra, date='2026-12-29'):
    v = pathlib.Path(root) / f'{date}-x'; v.mkdir(exist_ok=True); (v / 'script.md').write_text(script); (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=claims)))
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(v), '--stage', 'script', '--json', *extra], capture_output=True, text=True, timeout=120)
    return (json.loads(r.stdout)['lines'] if r.stdout.startswith('{') else []), r.stderr, (v / 'claims.yaml').read_text()


def claims_fails(lines): return [m for l, m in lines if l == 'FAIL' and m.startswith('CLAIMS')]


def test_a_proposed_says_is_tried_and_the_ledger_stays():
    with tempfile.TemporaryDirectory() as d:
        old = [row('c1', [], 14600000000)]; p = pathlib.Path(d) / 'says.yaml'
        p.write_text(json.dumps(dict(says=dict(c1=['sold 14.6 billion dollars'], c2=['grew by 50 percent']), new_rows=[row('c2', [], 50)])))
        a, _, was = run(d, SCRIPT, old); assert len(claims_fails(a)) >= 2, a
        b, e, now = run(d, SCRIPT, old, '--says', str(p)); assert b and not claims_fails(b) and now == was, (claims_fails(b), e)
        p.write_text(json.dumps(dict(says=dict(c1=['sold 15 billion dollars'])))); c, _, _ = run(d, SCRIPT, old, '--says', str(p)); assert claims_fails(c), c
        for bad in ('[1]', 'says: 3', json.dumps(dict(says=dict(c9=['x'])))):
            p.write_text(bad); c, e, _ = run(d, SCRIPT, old, '--says', str(p)); assert not c and 'contract_check: --says' in e and 'Traceback' not in e, (bad, e)


def test_a_saved_source_is_still_found_in_the_scratch_copy():
    """29 Dec 2026, review finding C1: research/ was linked, quote_ground takes no file outside the video folder, so every row with a saved source failed on a new video"""
    with tempfile.TemporaryDirectory() as d:
        r = dict(row('c1', ['sold 14.6 billion dollars'], 14600000000), quote='sold 14.6 billion dollars of things', saved='research/sources/a.txt'); two = row('c2', ['grew by 50 percent'], 50)
        f = pathlib.Path(d) / '2026-12-29-x/research/sources/a.txt'; f.parent.mkdir(parents=True); f.write_text('In the year it sold 14.6 billion dollars of things.')
        p = pathlib.Path(d) / 'says.yaml'; p.write_text(json.dumps(dict(says=dict(c1=['sold 14.6 billion dollars']))))
        own = lambda lines: sorted(m for l, m in lines if l == 'FAIL')
        a, _, _ = run(d, SCRIPT, [r, two]); b, e, _ = run(d, SCRIPT, [r, two], '--says', str(p)); assert b and own(a) == own(b), (own(a), own(b), e)


def test_every_spoken_row_is_named_in_sources():
    rows = [row('c1', ['sold 14.6 billion dollars'], 14600000000), row('c2', ['grew by 50 percent'], 50)]
    got = lambda script, **k: [(l, m) for l, m in run(d, script, rows, **k)[0] if m.startswith('SOURCES-ROWS')]
    with tempfile.TemporaryDirectory() as d:
        assert [l for l, _ in got(SCRIPT)] == ['PASS']
        gone = got(SCRIPT.replace('<- c2', '<- narration')); assert [l for l, _ in gone] == ['FAIL'] and 'c2 is spoken' in gone[0][1], gone
        swapped = got(SCRIPT.replace('<- c1', '<- c2')+ '- c1 stands here alone\n'); assert [l for l, _ in swapped] == ['FAIL'] and 'does not name its row c1' in swapped[0][1], swapped
        assert [l for l, _ in got(SCRIPT.replace('<- c1', '<- c0-c2').replace('<- c2', '<- c1 to c3'))] == ['PASS'], 'a range names the rows inside it (C2)'
        minus = got(SCRIPT.replace('<- c1', '<- c1 (ours: c0 - c3)').replace('<- c2', '<- c0 (ours: c0 - c3)')); assert [l for l, _ in minus] == ['FAIL'] and 'c2 is spoken' in minus[0][1], ('a sum is no range (D1)', minus)
        assert [l for l, _ in got(SCRIPT.replace('<- c2', ''), date='2026-12-17')] == ['WARN'] and not got(SCRIPT.replace('<- c1', '').replace('<- c2', ''))


def test_a_render_needs_a_scrap_report_of_this_voice():      # V18; INBOX i617, i628, i629
    import hashlib
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import contract_check as cc
    assert "'Sentences sha: '" in (ROOT / 'pipeline/voice/scrap_check.py').read_text() and 'check_monotony(v, add); check_scraps(v, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text()
    A, B = dict(p=0, text='the opening', dur=1.0), dict(p=4, text='the body', dur=2.0); sha = lambda rows: hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:16]
    say = lambda rows, word='PASS': f'SCRAP CHECK: {word}: 0 scraps\nSentences sha: {sha(rows)} (x.json)\n'
    with tempfile.TemporaryDirectory() as d:
        def got(*reports, name='2026-12-30-x', film=[A, B], opening=None, body=None):
            v = pathlib.Path(d) / name; shutil.rmtree(v, ignore_errors=True); (v / 'audits').mkdir(parents=True); (v / 'voice').mkdir()
            for f, r in (('sentences', film), ('hook_sentences', opening), ('body_sentences', body)):
                if r is not None: (v / f'voice/{f}.json').write_text(json.dumps(r))
            for n, t in enumerate(reports): (v / f'audits/2026-12-30_v{n}_scrap_check.md').write_text(t)
            out = []; cc.check_scraps(v, lambda l, m: out.append(l)); return out
        assert got(say([A, B])) == ['PASS'] and got(say([A])) == ['FAIL'] == got() == got(say([A, B], 'FAIL')) == got('SCRAP CHECK: PASS: 0\n') == got(say([A, B]), say([A, B], 'FAIL')) and got(name='2026-12-17-x') == ['WARN'] and got(film=None) == []
        # review F4: the opening, where he heard the scraps, is part of the film
        parts = dict(opening=[A], body=[B])
        assert got(say([B]), **parts) == ['FAIL'] and got(say([A, B]), **parts) == ['PASS'] and got(say([B]), film=None, body=[B]) == ['FAIL'] == got(say([B]), film=[B], body=[B])
        assert got(say([A]), say([B]), film=None, **parts) == ['PASS'] and got(say([A]), say([B], 'FAIL'), film=None, **parts) == ['FAIL']
        new = [dict(B, dur=2.5)]; assert got(say([A, B]), opening=[A], body=new) == ['FAIL'], 'the joined file is older than the body: a report of it is not of this voice'


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)

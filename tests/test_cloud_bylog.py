"""A check job's result comes back in the job's own log, with no dataset commit (change request 167; the hub takes 128 commits an hour and a job that had run every test lost its
result to HTTP 429). The job side is run_check.py's real main(); the host side is the real engine with the stand-in hub. NOTHING IS LAUNCHED AND NOTHING IS SPENT.
Run: python3 tests/test_cloud_bylog.py"""
import contextlib, importlib.util, io, json, os, pathlib, time
import cloud_gate_fixture as fx      # first: it puts the scratch pipeline on the path
from cloud_gate_fixture import ROOT, expect, git, tmp

W = fx.World(); cc = W.cc
JOBWORD = 'fake-job-value-123456'


def runner():
    spec = importlib.util.spec_from_file_location('run_check_bylog', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]
    return m


def job(test_body, mode='tests', **part):
    """the real main() of the job program on a scratch repo -> (the lines it printed, the dataset paths of each commit it made)"""
    m = runner(); d = tmp('ys_bylog_'); r = d / 'repo'; (r / 'tests').mkdir(parents=True)
    (r / 'tests/test_mod.py').write_text(test_body); git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
    real = m.Run.must; m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else ''
    commits = []; m.versions = lambda run: {}; m.put = lambda spec, token, files, msg: commits.append([p for p, _ in files])
    spec = dict(tag='T9', key='k', commit=git(r, 'rev-parse', 'HEAD'), branch='main', url=str(r), check='c', dir='checks/s/c', dataset='D', setup=[], image='i', timeout=900, work=str(d / 'w'), mode=mode, files=['tests/test_mod.py'], times=1, limit=60, **part)
    old = dict(os.environ); out = io.StringIO()
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN=JOBWORD)
        with contextlib.redirect_stdout(out): m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return out.getvalue().split('\n'), commits


def test_a_check_job_prints_its_result_and_commits_only_its_start_marker():
    lines, commits = job('print("ok")\n')
    expect(commits == [['began/T9']], f'no result commit: {commits}')
    res, why = cc.read_block(lines, 'T9')
    expect(res is not None and not why and res['ok'] is True and (res['reds'], res['open']) == (0, 0) and [s['name'] for s in res['steps']] == ['tests/test_mod.py'], f'read back: {res} {why}')
    expect([l for l in lines if l][-1] == 'YS-END T9 reds=0 open=0' and 'RESULT PRINTED PASS' in lines, f'the end line is still last: {lines[-4:]}')


def test_long_output_and_the_token():
    """300 failing lines of 5,000 characters that hold the token: every line of the block stays short, the verdict is whole, and the token is not in it"""
    body = f'import sys\nfor i in range(300): print("{JOBWORD} " + "x" * 5000 + str(i))\nprint("AssertionError: the last line")\nsys.exit(1)\n'
    lines, _ = job(body)
    res, why = cc.read_block(lines, 'T9')
    expect(res is not None and res['reds'] == 1 and res['ok'] is False and res['steps'][0]['failing'][-1] == 'AssertionError: the last line', f'read back: {why} {str(res)[:300]}')
    block = [l for l in lines if l.startswith('YS-R')]
    expect(max(map(len, block)) <= 1100, f'longest block line {max(map(len, block))}')
    expect(res and JOBWORD not in json.dumps(res) and max(len(x) for x in res['steps'][0]['failing']) <= 1000, 'the token is taken out and the lines are cut')


def test_no_character_that_breaks_the_hubs_log_client():
    """huggingface_hub reads the log with a line splitter that also splits at U+0085, U+2028 and U+2029; one of them in a test's output made every later read of the log fail"""
    spec = importlib.util.spec_from_file_location('run_check_say', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    d = tmp('ys_bylog_say_'); run = m.Run(d, time.time() + 60, dict(os.environ)); out = io.StringIO()
    with contextlib.redirect_stdout(out): run.sh([os.sys.executable, '-c', 'import sys; sys.stdout.buffer.write("a\\x85b\\u2028c\\u2029d\\n".encode())'])
    expect('a b c d' in out.getvalue() and not set('\x85\u2028\u2029') & set(out.getvalue()), f'printed: {out.getvalue()!r}')


def test_no_piece_of_the_token_stays_at_the_cut():
    out = io.StringIO()
    with contextlib.redirect_stdout(out): runner().emit(dict(tag='T9'), dict(tag='T9', steps=[dict(name='x', failing=['y' * 990 + JOBWORD])], reds=1, open=0, ok=False), JOBWORD)
    res, why = cc.read_block(out.getvalue().split('\n'), 'T9')
    expect(res and JOBWORD[:6] not in json.dumps(res), f'{why} {str(res)[-60:]}')


def test_pictures_still_save_to_the_dataset():
    m = runner(); work = tmp('ys_bylog_up_'); (work / 'result.json').write_text('{}'); (work / 'log.txt').write_text('l'); sent = []
    m.put = lambda spec, token, files, msg: sent.append([p for p, _ in files])
    for mode in m.LOG_MODES: m.upload(dict(dir='checks/s/c', tag='t', mode=mode), work, 'tok')
    expect(sent == [], f'a log mode commits nothing for its result: {sent}')
    m.upload(dict(dir='checks/s/c', tag='t', mode='pictures'), work, 'tok')
    expect(len(sent) == 1 and 'runs/t.json' in sent[0], f'pictures: one commit: {sent}')


# ---------- the host side ----------
def printed(how='green', cut=None, end=True):
    """one `tests` job that left its result ONLY in its log -> the hub. cut(lines) damages the log."""
    h = W.reset(); W.tests(); j = h.jobs[0]; spec = j['spec']; tag = spec['tag']
    res = h.finish(j, how, result=False, log=False)
    out = io.StringIO()
    with contextlib.redirect_stdout(out): runner().emit(spec, res, JOBWORD)
    lines = ['$ a command'] + [l for l in out.getvalue().split('\n') if l]
    if end: lines.append(f"YS-END {tag} reds={res['reds']} open={res['open']}")
    h.logs[j['id']] = cut(lines) if cut else lines
    return h, tag


def test_the_verdict_comes_from_the_log():
    h, tag = printed(); code, out = W.tests()
    spec = h.jobs[0]['spec']
    expect(code == 0 and 'TESTS PASS' in out and 'did not come down' not in out, f'green from the log: {code} {out}')
    expect('YS-RESULT-END' in (W.r / 'WORK/cloud_checks/checks' / W.sha / spec['check'] / 'log.txt').read_text(), 'the log is kept for people')
    expect(W.records()[0]['state'] == 'closed' and len(h.jobs) == 1, 'closed, nothing bought again')
    h, tag = printed('red'); code, out = W.tests(); expect(code == 1 and 'planted' in out, f'red from the log: {code} {out}')


def test_a_log_read_short_of_the_end_line_still_counts_a_whole_block():
    h, tag = printed(end=False); code, out = W.tests(); expect(code == 0, f'the block carries its own checksum: {code} {out}')


def damaged():
    at = lambda lines, mark: next(i for i, l in enumerate(lines) if l.startswith(mark))
    def change(lines):
        i = at(lines, 'YS-R '); lines[i] = lines[i][:-4] + ('AAAA' if not lines[i].endswith('AAAA') else 'BBBB'); return lines
    return {'cut before its end': lambda l: l[:at(l, 'YS-RESULT-END')] + l[at(l, 'YS-RESULT-END') + 1:], 'a line lost': lambda l: [x for i, x in enumerate(l) if i != at(l, 'YS-R ')], 'a line changed': change,
            'only the first line': lambda l: l[:at(l, 'YS-RESULT-BEGIN') + 1] + [x for x in l if x.startswith('YS-END')], 'its checksum garbled': lambda l: [x[:-12] + 'junk' if x.startswith('YS-RESULT-BEGIN') else x for x in l]}


def test_a_cut_or_garbled_block_is_never_a_pass_or_a_red():
    for name, cut in damaged().items():
        h, tag = printed(cut=lambda l, c=cut: [x for x in c(l) if not x.startswith('YS-END')], end=False); code, out = W.tests()
        expect(code == 2 and 'UNPROVEN' in out and 'in the job log' in out, f'{name}, no end line: {code} {out}')
        W.tests('--again'); expect(len(h.jobs) == 1, f'{name}: it may have been red, nothing is bought')
        h, tag = printed(cut=cut); code, out = W.tests()
        expect(code == 2 and 'BROKEN' in out and 'PASS' not in out and 'RED' not in out, f'{name}, end line says no red: {code} {out}')


def test_a_lost_log_is_no_verdict_and_a_red_line_still_counts():
    h, tag = printed(cut=lambda l: []); code, out = W.tests(); expect(code == 2 and 'UNPROVEN' in out, f'empty log: {code} {out}')
    h, tag = printed('red', cut=lambda l: [f'YS-RED {tag_of(l)} ["tests/test_a.py", 1, ["planted"]]'], end=False); code, out = W.tests(); expect(code == 1, f'the red line alone: {code} {out}')


def tag_of(lines): return next(l.split()[1] for l in lines if l.startswith('YS-RESULT-BEGIN'))


def test_another_runs_block_is_not_this_runs_result():
    h, tag = printed(cut=lambda l: [x.replace(tag_of(l), 'other-run') for x in l], end=False); code, out = W.tests()
    expect(code == 2 and 'UNPROVEN' in out, f'another tag: {code} {out}')


if __name__ == '__main__': fx.main(globals(), 'a check job hands its result back through its log')

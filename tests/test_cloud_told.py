"""The cloud gate's core, held line by line (fix round 4): every list, default and argument on a line that decides a state, a verdict, a purchase, a price, a limit, a booking or
a secret. The expected lists are written out HERE, never read from the code. NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_told.py"""
import contextlib, importlib.util, io, json, os, pathlib, shutil, subprocess, sys, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import ROOT, expect, git, tmp

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
NS = types.SimpleNamespace


def runner():
    spec = importlib.util.spec_from_file_location('run_check_told', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]
    return m


def raising(e):
    def f(*a, **k): raise e
    return f


# ---------- what a job is told, and the command that starts it ----------
def test_what_every_bought_job_is_told():
    real = cc.pushed_commit
    with fx.patched(cc, pushed_commit=lambda ref: (real(ref)[0], 'ops/other-branch', 'https://example.invalid/o/r.git')):
        for tool, timeout in ((W.gate, 2700), (W.tests, 1200), (lambda: W.run(cc, 'suite'), 2700)):
            h = W.reset(); tool(); j = h.jobs[0]; s = j['spec']
            expect((s['branch'], s['url'], s['image'], s['timeout'], s['commit'], s['dataset'], s['dir']) ==
                   ('ops/other-branch', 'https://example.invalid/o/r.git', 'ubuntu:26.04', timeout, W.sha, 'Greattests/youtube-studio-media', f"checks/{W.sha}/{s['check']}"), f'the spec: {s}')
            expect(j['command'] == ['bash', '-c', cc.BOOT, (W.r / 'pipeline/cloudjobs/run_check.py').read_text()] and j['timeout'] == timeout and j['image'] == 'ubuntu:26.04', f"the command and limits: {j['command'][:3]} {j['timeout']}")
            expect(j['secrets'] == {'HF_TOKEN': 'fake-secret-token'} and 'fake-secret-token' not in json.dumps(s), 'the token is a secret, never in the spec')
    h = W.reset(); W.gate(); expect(all(j['spec'].get('user') == 'runner' and j['flavor'] == 'cpu-upgrade' for j in h.jobs), f"tests run as CI's user, not root: {[j['spec'].get('user') for j in h.jobs]}")


def test_the_flavor_and_limit_of_a_suite_and_of_pictures():
    for a in (('suite',), ('pictures', 'content/2026-01-01-case')):
        h = W.reset(); h.list_jobs_hardware = lambda: [NS(name=n, unit_label='minute', unit_cost_usd=0.0002) for n in ('cpu-upgrade', 'cpu-basic')]
        W.run(cc, *a, '--flavor', 'cpu-basic', '--timeout', '600')
        expect(h.jobs and all(j['flavor'] == 'cpu-basic' and j['timeout'] == 600 for j in h.jobs), f"{a}: {[(j['flavor'], j['timeout']) for j in h.jobs][:2]}")


def test_the_defaults_of_a_slot_and_of_the_verdict():
    s = cc.make_slot('a' * 40, 'src', 'c', 'tests', {}, {}, ['x'])
    expect((s['label'], s['timeout'], s['video'], s['flavor'], s['image'], s['boot']) == ('a', 1200, 'repo-checks', 'cpu-upgrade', 'ubuntu:26.04', cc.BOOT), f'{s}')
    expect(cc.verdict(['GREEN'], False) == 0 and cc.verdict(['GREEN'], False, ['x']) == 2, 'no faults named is no fault')
    reds = cc.log_reds(['YS-RED t9 5'], 't9'); expect(len(reds) == 1 and reds[0][1] == 1 and reds[0][2] == ['5'], f'a red line that is no list is still a red: {reds}')


def test_a_mode_that_does_not_exist_buys_nothing_and_no_wait_given_still_reports():
    h = W.reset()
    try:
        with contextlib.redirect_stderr(io.StringIO()): code, out = W.run(cc, 'pictrues', 'content/2026-01-01-case')
    except SystemExit as e: code = e.code
    expect(code == 2 and not h.jobs, f'{code} {len(h.jobs)}')
    h = W.reset(); W.tests(); h.finish(h.jobs[0])
    for tool, a in ((cc, ('tests', 'tests/test_a.py')), (cg, (W.sha,))):
        out = io.StringIO()
        if tool is cg: h = W.reset(); W.gate(); h.finish_all()
        with contextlib.redirect_stdout(out): code = tool.main(list(a), api=h)
        expect(code == 0, f'without --wait: {code} {out.getvalue()}')


def test_without_a_stand_in_the_hub_library_is_the_api():
    for tool, a in ((cc, ('tests', 'tests/test_a.py')), (cg, (W.sha,))):
        h = W.reset(); sys.modules['huggingface_hub'].HfApi = lambda: h
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = tool.main([*a, '--wait', '0'])
        expect(code == 3 and h.jobs, f'{code} {out.getvalue()}')


# ---------- purchases, records, bookings ----------
def test_a_lost_pictures_launch_is_seen_in_its_own_videos_records():
    h = W.reset(); h.hook['run_job'] = raising(fx.Down('no reply')); W.run(cc, 'pictures', 'content/2026-01-01-case'); h.hook.clear()
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case')
    expect(code == 2 and not h.jobs and 'PENDING' in out, f'a launch with no reply is never bought again: {code} {len(h.jobs)} {out}')


def test_only_the_job_of_the_run_is_looked_up_by_its_label():
    h = W.reset(); W.tests(); rec = W.records()[0]; h.jobs[:] = [dict(id='e' * 24, labels=dict(ys_run='another', ys_key='0' * 16), stage='RUNNING')]
    pj.save(dict(rec, job_id=None, launching='x', stage=None)); code, out = W.tests()
    expect('PENDING' in out and 'RUNNING (' not in out and len(h.jobs) == 1, f'another run\'s job is not this one: {out}')


def test_records_or_keep_that_stop_or_fail_never_lose_the_verdict():
    for e in (OSError('disk'), pj.Stop('REFUSED: the lock is held')):
        h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red')
        with fx.patched(pj, records=raising(e)):
            code, out = W.tests(); expect(code == 1 and 'records could not be read' in out, f'{type(e).__name__}: {code} {out}')
        h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red')
        with fx.patched(cc, keep_reds=raising(e)):
            code, out = W.tests(); expect(code == 1 and 'its red could not be written' in out, f'{type(e).__name__}: {code} {out}')
    h = W.reset()
    with fx.patched(cc, buy=raising(pj.Stop('REFUSED: the money guard'))):
        code, out = W.gate(); expect(code == 2 and 'suite-10of10: not bought' in out and 'repeat-1of1: not bought' in out, f'one refusal stops one job, the report still comes: {code} {out}')
    with fx.patched(cc, observe=raising(pj.Stop('REFUSED: stopped here'))):
        for tool in (W.gate, W.tests):
            W.reset(); code, out = tool(); expect(code == 2 and out.startswith('REFUSED: stopped here'), f'a Stop is said as it is: {code} {out}')
    with fx.patched(cc, observe=raising(cc.NoVerdict('REFUSED: no commit'))):
        for tool in (W.gate, W.tests):
            W.reset(); code, out = tool(); expect(out.startswith('REFUSED: no commit'), f'{out}')
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red'); W.tests()
    with fx.patched(cc, observe=raising(cc.NoVerdict('x'))), fx.patched(pj, records=raising(pj.Stop('damaged'))):
        code, out = W.tests(); expect(code == 1 and 'RED ' in out, f'records that stop inside the crash path: the reds file still holds it: {code} {out}')
        (W.r / f'.git/ys_gate_runs/{W.sha}.reds').unlink(); code, out = W.tests(); expect(code == 2, f'nothing readable holds a red: no verdict, no crash: {code} {out}')
    h = W.reset(); W.gate(); h.finish_all()
    with fx.patched(cg, report=raising(pj.Stop('no room'))):
        code, out = W.gate(); expect(code == 0 and 'could not be printed whole' in out, f'the report cannot change the code: {code} {out}')


def test_a_red_that_vanishes_while_the_command_polls_stays():
    """the poll reads the red, the job's evidence goes, and the run record cannot be written: the command's own memory keeps the red"""
    h = W.reset(); real = cc.observe; n = []
    def watch(*a, **k):
        n.append(1)
        if len(n) == 2: h.finish(h.jobs[0], 'red')
        if len(n) == 3:
            j = h.jobs[0]; del h.files[f"runs/{j['spec']['tag']}.json"]; del h.logs[j['id']]; h.finish_all()
        return real(*a, **k)
    with fx.patched(cc, observe=watch, keep_reds=raising(OSError('disk')), POLL=0):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = cc.main(['suite', '--wait', '30'], api=h)
    expect(code == 1 and len(n) >= 3, f'{code} {len(n)} {out.getvalue()[-900:]}')


def test_a_red_found_while_polling_or_accepting_goes_into_the_commit_record():
    h = W.reset(); W.gate(); j = h.jobs[0]; real = cc.observe; n = []
    def watch(*a, **k):
        n.append(1)
        if len(n) == 2: h.finish(j, 'red')
        return real(*a, **k)
    with fx.patched(cc, observe=watch): W.gate()
    expect(W.gate_record()['reds'].get('suite-1of10'), f'seen by the poll: {W.gate_record()["reds"]}')
    h = W.reset(); W.gate(); j = h.jobs[0]; h.finish(j, 'red'); W.records()
    with fx.patched(cc, observe=raising(KeyboardInterrupt())):
        try: W.gate('--accept-lost', j['spec']['tag'], 'why')
        except KeyboardInterrupt: pass
    expect(W.gate_record()['reds'].get('suite-1of10'), f'seen while accepting, before anything else: {W.gate_record()["reds"]}')


def test_a_recorded_red_cannot_be_accepted_as_lost_and_only_a_broken_job_says_so():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'open'); W.tests(); tag = h.jobs[0]['spec']['tag']
    pj.save(dict(W.records()[0], reds=[['seen before', 1, []]]))
    code, out = W.tests('--accept-lost', tag, 'why'); expect('is RED, not UNPROVEN' in out and not W.records()[0].get('accepted_lost'), f'{out}')
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'setup'); W.tests(); tag = h.jobs[0]['spec']['tag']
    code, out = W.tests('--accept-lost', tag, 'why'); expect('is BROKEN, not UNPROVEN' in out, f'{out}')
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'open'); W.tests(); tag = h.jobs[0]['spec']['tag']; jid = h.jobs[0]['id']
    code, out = W.tests('--accept-lost', tag, 'why'); w = W.records()[0]['accepted_lost']
    expect((w['stage'], w['message'], w['why'], w['check']) == ('COMPLETED', 'msg of ' + jid, 'why', h.jobs[0]['spec']['check']), f'what is stored: {w}')


def test_a_job_that_is_no_slot_of_the_plan_is_read_and_booked():
    for how, want in (('green', 2), ('red', 1)):
        h = W.reset(); h.jobs.append(dict(id='b' * 24, labels=dict(ys_gate=W.sha, ys_key='0' * 16, ys_run='old-run'), stage='RUNNING', flavor='cpu-upgrade', spec=dict(tag='old-run', mode='tests', files=['tests/test_a.py'], key='0' * 16, commit=W.sha, check='x')))
        h.finish(h.jobs[0], how); code, out = W.gate()
        expect(code == want and 'not booked' not in out and any('old-run ACTUAL' in r for r in W.rows()), f'{how}: {code} {W.rows()} {out}')


def test_what_is_written_when_a_job_left_nothing():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'nothing', began=False, log=False); W.tests(); r = W.records()[0]
    expect((r['stage'], r['reason'], r['fetched'], r['fetches']) == ('NO_OUTPUT', 'the job completed but left no result', False, True), f'{r}')


def test_the_cost_is_read_from_every_ledger_the_jobs_name():
    other = tmp('ys_ledger_'); (other / 'sessions').mkdir(); (other / 'sessions/costs.csv').write_text(W.head)
    h = W.reset(); W.tests(); h.finish(h.jobs[0]); W.tests(); r = W.records()[0]
    f = W.r / 'sessions/costs.csv'; (other / 'sessions/costs.csv').write_text(f.read_text()); f.write_text(W.head)
    seen = {'c': NS(jobs=[NS(rec=dict(r, root=str(other), actual_usd=None, est=0), tag=r['tag'])])}
    est, act, n, owed = cc.cost(seen)
    expect(str(pj.ledger(seen['c'].jobs[0].rec)).startswith(str(other)) and act > 0 and not owed, f'{pj.ledger(seen["c"].jobs[0].rec)} {est} {act} {owed}')


def test_the_pictures_come_down_from_a_dataset():
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); j = h.jobs[0]; d = f"checks/{W.sha}/{j['spec']['check']}"; h.files[f'{d}/pack/a.md'] = b'a'
    h.finish(j, change=lambda r: r.update(pack=['pack/a.md'])); got = []; m = sys.modules['huggingface_hub']; real = m.snapshot_download
    m.snapshot_download = lambda repo, **k: got.append((repo, k.get('repo_type'))) or real(repo, **k)
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(set(got) == {('Greattests/youtube-studio-media', 'dataset')} and code == 0, f'{code} {got} {out}')


def test_an_older_picture_is_never_left_as_this_runs():
    """INBOX i544 (28 Dec 2026): when the hub cannot be asked, the library's snapshot_download answers with the local folder as it is; the folder is emptied first, so nothing old can stand in"""
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); j = h.jobs[0]; d = f"checks/{W.sha}/{j['spec']['check']}"; h.files[f'{d}/pack/a.md'] = b'new'
    h.finish(j, change=lambda r: r.update(pack=['pack/a.md'])); old = cc.ROOT / 'WORK/cloud_checks' / d / 'pack/a.md'; old.parent.mkdir(parents=True, exist_ok=True); old.write_text('old')
    m = sys.modules['huggingface_hub']; m.snapshot_download = lambda repo, local_dir=None, **k: local_dir
    W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(not old.exists(), 'a picture of an older run is still in the folder, as if this run had sent it')


# ---------- the lists ----------
def test_the_steps_a_pictures_check_must_report():
    for gone in ('pictures_pack', 'note_screen', 'ocr_check', 'note_match'):
        h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case')
        h.finish(h.jobs[0], change=lambda r: r.update(steps=[s for s in r['steps'] if s['name'] != gone]))
        h.jobs[0]['spec']; code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(code == 2, f'{gone} missing is no pass: {code} {out}')
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); names = ['pictures_pack', 'note_screen', 'ocr_check', 'note_match']
    h.finish(h.jobs[0], change=lambda r: r.update(steps=[dict(name=n, rc=0, ok=True, seconds=1, failing=[]) for n in names]))
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(code == 0, f'{out}')


def test_ci_runners_and_refusals_and_the_uncommitted_program():
    real = cc.git; wf = (ROOT / '.github/workflows/validate.yml').read_text()
    for runs, ok in (('ubuntu-latest', True), ('ubuntu-26.04', True), ('ubuntu-24.04', False)):
        import re
        text = re.sub(r'runs-on: \S+', f'runs-on: {runs}', wf)
        with fx.patched(cc, git=lambda *a: NS(returncode=0, stdout=text, stderr='') if a[0] == 'show' and a[1].endswith('validate.yml') else real(*a)):
            try: cc.ci_plan(W.sha); got = True
            except cc.NoVerdict: got = False
        expect(got == ok, f'runs-on {runs}: {got}')
    for name in ('pipeline/cloud_gate.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py'):
        h = W.reset(); f = W.r / name; was = f.read_text(); f.write_text(was + '#\n')
        try: code, out = W.gate(); expect(code == 2 and not h.jobs and 'edits that are not committed' in out, f'{name}: {code} {out}')
        finally: f.write_text(was)
    h = W.reset(); code, out = W.gate(); h.finish_all(); code, out = W.gate()
    for letter in ('b', 'c', 'e', 'f'): expect(f'\n  {letter}  not built' in out, f'what the gate does not check is said: {letter} {out}')


def test_every_damaged_shape_of_a_commit_record():
    W.reset(); W.gate(); f = cg.record_of(W.sha); good = json.loads(f.read_text())
    shapes = {f'no {k}': json.dumps({a: b for a, b in good.items() if a != k}) for k in ('commit', 'base', 'files', 'source', 'source_sha256', 'times', 'slots', 'reds')}
    shapes.update({'a list': '[]', 'a number as source': json.dumps(dict(good, source=5)), 'no json': '{'})
    for what, text in shapes.items():
        f.write_text(text)
        try: cg.read_record(W.sha); got = 'read'
        except cc.NoVerdict as e: got = 'damaged' if 'damaged' in str(e) else str(e)
        except Exception as e: got = type(e).__name__
        # a record with no `slots` and no `failed` is no old record either
        expect(got == 'damaged', f'{what}: {got}')
    f.unlink(); f.mkdir()
    try: cg.read_record(W.sha); got = 'read'
    except cc.NoVerdict as e: got = 'damaged'
    except Exception as e: got = type(e).__name__
    f.rmdir(); expect(got == 'damaged', f'a record that cannot be opened: {got}')


def test_an_old_records_reds_survive_a_crash_of_its_report():
    W.reset(); f = cg.record_of(W.sha); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(commit=W.sha, failed=dict(a={'s': 'a red of last week'}))))
    with fx.patched(cc, verdict=raising(OSError('x'))):
        code, out = W.gate(); expect(code == 1 and '  RED old record: a red of last week: a red of last week' in out and 'CLOUD GATE FAIL' in out, f'{code} {out}')
    W.reset(); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(commit=W.sha, failed={}))); code, out = W.gate()
    expect(code == 2 and 'older gate' in out and 'Error' not in out and 'CLOUD GATE NO VERDICT: commit' in out, f'an old record with no red: {code} {out}')


def test_a_bad_end_of_part_d_wins_over_a_good_one():
    st = lambda n, **k: dict(dict(name=n, ok=True, rc=0, seconds=1.0, failing=[]), **k)
    slot = dict(check='r', label='d', steps=['x'], spec=dict(files=['t']))
    good = dict(steps=[st('t #1'), st('t #2')])
    for word, bad in (('SLOW', [st('t #1'), st('t #2', ok=False, rc=None)]), ('FLAKY', [st('t #1'), st('t #2', ok=False, rc=1)]), ('FAILS', [st('t #1', ok=False, rc=1), st('t #2', ok=False, rc=1)])):
        for order in ((good, dict(steps=bad)), (dict(steps=bad), good)):
            got = cg.repeat_lines([slot], {'r': NS(jobs=[NS(res=x) for x in order])}, 2); expect(got[0][0] == word, f'{word}: {got}')


def test_the_diff_is_of_the_commit_asked_and_keeps_a_changed_kind():
    base = git(W.r, 'rev-parse', 'origin/main'); (W.r / 'tests/test_new_here.py').write_text('print(1)\n'); git(W.r, 'add', '-A')
    try: expect(cg.diff_files(base, W.sha) == ['tests/test_a.py'], f'the commit, not the work copy: {cg.diff_files(base, W.sha)}')
    finally: git(W.r, 'rm', '-qf', 'tests/test_new_here.py')
    was = git(W.r, 'rev-parse', 'HEAD')
    try:
        (W.r / 'tests/test_b.py').unlink(); os.symlink('test_a.py', W.r / 'tests/test_b.py'); git(W.r, 'add', '-A'); git(W.r, 'commit', '-qm', 'kind')
        (W.r / 'tests/test_c.py').unlink(); git(W.r, 'mv', 'tests/test_b.py', 'tests/test_c.py'); git(W.r, 'commit', '-qm', 'renamed')
        files = cg.diff_files(base, git(W.r, 'rev-parse', 'HEAD~1')); expect('tests/test_b.py' in files, f'a file turned into a link is a changed file: {files}')
        git(W.r, 'config', 'diff.renames', 'true'); files = cg.diff_files(git(W.r, 'rev-parse', 'HEAD~1'), git(W.r, 'rev-parse', 'HEAD')); expect(files == ['tests/test_c.py'], f'a renamed file is an added one: {files}')
    finally: git(W.r, 'reset', '-q', '--hard', was)


def test_which_record_stands_for_a_job_on_the_hub():
    h = W.reset(); W.tests(); rec = W.records()[0]; j = h.jobs[0]
    slot = dict(key=j['spec']['key'], video='repo-checks')
    pj.save(dict(rec, tag='other-video', video='somewhere-else'))
    expect(set(cc.jobs_known(h, slot)[0]) == {rec['tag']}, f"a record of another video is not this check's: {set(cc.jobs_known(h, slot)[0])}")
    pj.save(dict(rec, stage='NEVER_LAUNCHED', reds=[['seen', 1, []]])); known = cc.jobs_known(h, slot)[0]
    expect(known[rec['tag']][0] and known[rec['tag']][0]['reds'], f'the hub has the job after all: its own record, with what it holds: {known}')


def test_an_accepted_word_when_the_hub_gives_no_message():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'open', stage='ERROR'); W.tests(); tag = h.jobs[0]['spec']['tag']; real = h.inspect_job
    def bare(*, job_id):
        x = real(job_id=job_id); x.status = NS(stage=x.status.stage); return x
    h.inspect_job = bare; W.tests('--accept-lost', tag, 'why'); w = W.records()[0]['accepted_lost']
    expect((w['stage'], w['message']) == ('ERROR', ''), f'{w}')


def test_main_is_fetched_also_where_the_clone_does_not_follow_it():
    was = git(W.r, 'config', '--get-all', 'remote.origin.fetch'); other = tmp('ys_other_') / 'c'
    subprocess.run(['git', 'clone', '-q', str(W.d / 'origin.git'), str(other)], check=True)
    git(other, 'checkout', '-q', 'main'); (other / 'new').write_text('x'); git(other, 'add', '-A'); git(other, 'commit', '-qm', 'main moved'); git(other, 'push', '-q', 'origin', 'main')
    tip = git(other, 'rev-parse', 'HEAD'); base = git(other, 'rev-parse', 'HEAD~1')
    try:
        git(W.r, 'config', '--replace-all', 'remote.origin.fetch', '+refs/heads/work:refs/remotes/origin/work')
        try: got = cg.base_of(W.sha)
        except cc.NoVerdict as e: got = str(e)
        expect(got == base, f'{got} is not {base}')
    finally:
        git(W.r, 'config', '--replace-all', 'remote.origin.fetch', was); git(other, 'push', '-q', '-f', 'origin', f'{base}:main')


# ---------- the job's own program ----------
def test_the_programs_the_job_installs():
    m = runner()
    expect(m.RUNNER_APT == ['git', 'curl', 'wget', 'ca-certificates', 'sudo', 'python3-venv', 'python3-pip', 'gh', 'unzip', 'zip', 'xz-utils', 'file', 'rsync', 'procps', 'psmisc', 'tzdata', 'openssh-client', 'fontconfig', 'fonts-dejavu-core'], f'{m.RUNNER_APT}')
    expect(m.APT == ['git', 'jq', 'ffmpeg', 'tesseract-ocr', 'wamerican'] and m.PIP == ['playwright==1.66.1', 'huggingface_hub'], f'{m.APT} {m.PIP}')
    expect(m.CLIP_FILES == ['onnx/vision_model_quantized.onnx', 'onnx/text_model_quantized.onnx', 'tokenizer.json'] and m.CLIP_PIP == ['onnxruntime==1.23.2', 'tokenizers==0.22.1'], f'{m.CLIP_FILES} {m.CLIP_PIP}')


def job(mode, **extra):
    """the real main() on a job repo with every command recorded -> (result, musts with their options, printed, the module)"""
    m = runner(); d = tmp('ys_told_'); src = d / 'repo'; (src / 'tests').mkdir(parents=True)
    (src / 'tests/test_mod.py').write_text('print(1)\n'); (src / 'requirements-tests.txt').write_text(''); (src / 'requirements-render.txt').write_text('')
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    musts, sent, real = [], [], m.Run.must
    def must(self, cmd, **kv):
        musts.append((cmd, kv)); return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; m.run_pictures = lambda *a: None; m.as_runner = lambda run, spec, work: setattr(run, 'user', None)
    m.put = lambda spec, token, files, msg: sent.extend(json.loads(pathlib.Path(x).read_text()) for p, x in files if p.startswith('runs/') and p.endswith('.json'))
    out, flushed = [], []
    class Out(io.StringIO):
        def flush(self): flushed.append(self.getvalue())
    spec = dict(tag='T9', key='K', commit=git(src, 'rev-parse', 'HEAD'), branch='br', url=str(src), check='C', dir='checks/s/c', dataset='D', setup=['echo setup'], image='I', timeout=900, work=str(d / 'deep/w'), mode=mode, files=[], times=1, limit=60, video='content/x', **extra)
    had = dict(os.environ); os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); buf = Out()
    try:
        with contextlib.redirect_stdout(buf): m.main()
    finally: os.environ.clear(); os.environ.update(had)
    sent += [r for r in [cc.read_block(buf.getvalue().split('\n'), 'T9')[0]] if r]      # a log mode prints its result
    return sent[0], musts, buf.getvalue(), flushed, spec, d


def test_the_commands_of_a_job_and_what_its_result_says():
    for mode in ('tests', 'pictures'):
        res, musts, out, flushed, spec, d = job(mode)
        repo = pathlib.Path(spec['work']) / 'repo'; cmds = [c for c, _ in musts]
        expect(['git', 'clone', '-q', spec['url'], str(repo)] in cmds and (['git', 'checkout', '-q', '-B', 'br', spec['commit']], dict(cwd=repo)) in musts and (['git', 'clone', '-q', spec['url'], str(repo)], dict(limit=120)) in musts, f'{mode}: {musts}')
        if mode == 'pictures':
            want = [sys.executable, '-m', 'pip', 'install', '-q', '-r', 'requirements-tests.txt', '-r', 'requirements-render.txt', 'playwright==1.66.1', 'huggingface_hub']
            expect((want, dict(cwd=repo, limit=300)) in musts, f'{musts}')
        else:
            expect([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', '--target', str(pathlib.Path(spec['work']) / 'hub'), 'huggingface_hub'] in cmds, f'{cmds}')
            expect((['bash', '-e', '-c', 'echo setup'], dict(cwd=repo, user=None, limit=600)) in musts, f'the setup runs as the checks do: {musts}')
        expect({k: res[k] for k in ('tag', 'key', 'commit', 'check', 'image', 'missing')} == dict(tag='T9', key='K', commit=spec['commit'], check='C', image='I', missing=[]), f'{res}')
        expect(isinstance(res['seconds'], float) and res['seconds'] == round(res['seconds'], 1), f"{res['seconds']}")
        expect(any(t.rstrip().endswith('YS-END T9 reds=0 open=0') for t in flushed) and any(t.rstrip().endswith(('RESULT UPLOADED ' if mode == 'pictures' else 'RESULT PRINTED ') + ('PASS' if res['ok'] else 'FAIL')) for t in flushed), f'the lines leave the job at once: {out}')
    res, musts, *_ , spec, d = job('tests')
    m = runner(); (d / 'again').mkdir(); spec2 = dict(spec, work=str(d / 'again')); os.environ['SPEC'] = json.dumps(spec2); m.put = lambda *a: None; m.Run.must = lambda *a, **k: ''; m.versions = lambda run: {}
    try:
        with contextlib.redirect_stdout(io.StringIO()): m.main()
    except Exception as e: expect(False, f'a work folder that is there already: {type(e).__name__}')
    finally: os.environ.pop('SPEC', None)


def test_the_pictures_commands_limits_and_the_record_of_a_missing_tool():
    m = runner(); d = tmp('ys_told_'); work = d / 'w'; (work / 'pack').mkdir(parents=True); (d / 'pipeline/qa').mkdir(parents=True); (d / 'pipeline/qa/ocr_check.py').write_text('')
    m.clip_setup = lambda *a: None; musts, steps, said = [], [], []
    class Run:
        env, tag, deadline = dict(A='1'), 't9', 2e9
        def __init__(self): self.steps = []
        def must(self, cmd, **kv): musts.append((cmd, kv)); return ''
        def say(self, t): said.append(t)
        def step(self, name, cmd, cwd, **kv):
            steps.append((name, cmd, cwd, kv)); self.steps.append(dict(name=name, rc=2, ok=True, failing=['f']))
            if name == 'pictures_pack': o = pathlib.Path(cmd[3]); o.mkdir(parents=True); (o / 'map.md').write_text('PACE FAIL too slow\n')
    run = Run(); missing = []; m.run_pictures(run, d, dict(video='v'), 'tok', work, missing)
    expect(musts == [(['python3', 'pipeline/imagery/media_sync.py', 'fetch', 'content/v'], dict(cwd=d, env=dict(A='1', HF_TOKEN='tok'), limit=900))], f'{musts}')
    c = str(m.cpus()); pdir = str(d / 'WORK/pictures_cloud_v')      # the pack is made under the name the gates read
    off = dict(A='1', HF_HUB_OFFLINE='1', YS_RENDER_PYTHON=sys.executable, YS_OCR_WORKERS=c, OMP_THREAD_LIMIT='1', YS_FILM_WORKERS=str(max(1, min(4, m.cpus() // 2))))
    expect(steps == [('pictures_pack', ['python3', 'pipeline/qa/pictures_pack.py', 'content/v', pdir, '--work', pdir + '_work'], d, dict(env=off)),
                     ('ocr_check', ['python3', 'pipeline/qa/ocr_check.py', 'content/v', '--out', str(work / 'pack')], d, dict(limit=1200, env=off))], f'{steps}')
    gone = [s for s in run.steps if s['name'] == 'note_screen']
    expect(gone == [dict(name='note_screen', rc=1, ok=False, seconds=0, failing=[], none='pipeline/qa/note_screen.py is not in this commit')], f'{gone}')
    red = [l for l in said if l.startswith('YS-RED t9 ')]; expect(len(red) == 1 and json.loads(red[0][len('YS-RED t9 '):])[:2] == ['pictures_pack', 2] and json.loads(red[0][len('YS-RED t9 '):])[2][-1] == 'PACE FAIL too slow', f'{red}')


def test_what_the_upload_is_told():
    m = runner(); got = []
    class Api:
        def __init__(self, token=None): got.append(token)
        def create_commit(self, repo, ops, **k): got.append((repo, k))
    had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = NS(HfApi=Api, CommitOperationAdd=lambda **k: None)
    try: m.put(dict(dataset='D'), 'tok', [('p', b'x')], 'the message')
    finally: sys.modules['huggingface_hub'] = had
    expect(got == ['tok', ('D', dict(repo_type='dataset', commit_message='the message'))], f'{got}')


def test_a_steps_own_limit_and_the_jobs_end():
    m = runner(); d = tmp('ys_told_'); run = m.Run(d, time.time() + 100, dict(os.environ)); run.tag = 't'
    with contextlib.redirect_stdout(io.StringIO()): run.step('its own limit', ['sleep', '5'], d, limit=1)
    expect(run.steps[-1]['rc'] is None and 'none' not in run.steps[-1], f"stopped by its own limit with time left: a red: {run.steps[-1]}")
    run = m.Run(d, time.time() + 100, dict(os.environ)); run.tag = 't'
    with contextlib.redirect_stdout(io.StringIO()): run.step('no limit given', ['sleep', '2'], d)
    expect(run.steps[-1]['ok'], f'a step with no limit of its own has the time the job has: {run.steps[-1]}')
    s = run.steps[-1]['seconds']; expect(isinstance(s, float) and s == round(s, 1) and s >= 1.9, f'{s!r}')


def test_more_ways_a_file_runs_nothing_or_something():
    m = runner(); d = tmp('ys_told_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.tag = 't'
    for text, ok in (('# -*- coding: latin-1 -*-\ndef test_a():\n    assert len("\xe9") == 1\ntest_a()\n'.encode('latin-1'), True), ('class T:\n    pass\n', False), ('pass\n', False), ('import sys\ndef test_a():\n    pass\ntest_a(); sys.exit()\n', True),
                     ('class X:\n    pass\nx = X()\nx.y = lambda: 0\ndef test_a():\n    pass\ntest_a()\n', True)):
        (d / 'tests/test_x.py').write_bytes(text if isinstance(text, bytes) else text.encode()); run.steps.clear()
        with contextlib.redirect_stdout(io.StringIO()): m.run_repeat(run, d, dict(files=['tests/test_x.py'], times=1, limit=60))
        expect([s['ok'] for s in run.steps] == [ok], f'{text!r}: ok={ok}: {run.steps[-1]["failing"][-2:]}')


if __name__ == '__main__': fx.main(globals(), 'what a job is told, the lists, the arguments and the defaults that decide')

"""A network step of a check job's setup cannot hang the job (pipeline/cloudjobs/run_check.py Run.net; 28 Dec 2026: a `git clone` hung one job of 16 for 38 minutes).
The job program's own main() with a stand-in git on PATH: it hangs, leaves a half-made folder, or works. Nothing is launched.
Run: python3 tests/test_cloud_netretry.py"""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline'), str(ROOT / 'scripts')]
import cloud_checks as cc

FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


# clone: notes a folder left by an earlier try, makes a half one, hangs for the first $HANGS tries; everything else succeeds
GIT = '''#!/bin/sh
[ "$1" = clone ] || exit 0
n=$(($(cat "$STATE/n" 2>/dev/null || echo 0) + 1)); echo $n > "$STATE/n"
[ -e "$4" ] && echo dirty >> "$STATE/dirty"
mkdir -p "$4/half"
[ $n -le $HANGS ] && exec sleep 30
exit 0
'''


def job(hangs):
    """-> (result.json, the job's log, tries made, was a folder left for a next try, does the folder exist at the end, seconds)"""
    spec_ = importlib.util.spec_from_file_location(f'rc_net_{hangs}', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(m)
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_netretry_')); (d / 'bin').mkdir(); (d / 'bin/git').write_text(GIT); (d / 'bin/git').chmod(0o755)
    m.NET_LIMIT = dict(getattr(m, 'NET_LIMIT', {}), clone=1)
    m.ci_setup = lambda run, spec, work, env: None; m.as_runner = lambda *a: None; m.upload = lambda *a: None; m.put = lambda *a: None; m.versions = lambda run: {}
    m.installs = lambda *a: None; ran = []; m.run_tests = lambda run, repo, spec: ran.append(1) or run.step('tests/test_a.py', ['true'], repo)
    real = m.prebuilt; m.prebuilt = lambda spec: True      # no pip of the upload library
    spec = dict(tag='t', key='k', commit='c' * 40, check='x', image='i', mode='tests', url='u', branch='b', timeout=190, work=str(d / 'w'), setup=[], files=['tests/test_a.py'])      # 10 s to work in: a hang with no limit of its own ends there
    old = {k: os.environ.get(k) for k in ('SPEC', 'PATH', 'STATE', 'HANGS')}; path = list(sys.path)
    os.environ.update(SPEC=json.dumps(spec), PATH=f"{d / 'bin'}:{os.environ['PATH']}", STATE=str(d), HANGS=str(hangs))
    t0 = time.time()
    try: m.main()
    finally:
        sys.path[:] = path
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    out = (json.loads((d / 'w/result.json').read_text()), (d / 'w/log.txt').read_text(), int((d / 'n').read_text()), (d / 'dirty').exists(), (d / 'w/repo').exists(), time.time() - t0, ran)
    shutil.rmtree(d, True); return out


def test_a_clone_that_hangs_once_is_tried_again():
    res, log, tries, dirty, _, secs, ran = job(1)
    expect(not res['error'] and res['ok'] and ran == [1], f'the second try works and the check runs: {res["error"]} {ran}')
    expect(tries == 2 and not dirty and secs < 8, f'two tries, the half-made folder removed between them: {tries} {dirty} {secs:.0f} s')
    expect('network step "git clone": try 1 of 3, limit 1 s' in log and 'try 1 of 3 failed' in log and 'try 2 of 3, limit 1 s' in log, f'each try is in the log: {log[-900:]}')


def test_a_clone_that_always_hangs_ends_the_job_with_no_verdict():
    res, log, tries, dirty, left, secs, ran = job(99)
    expect(tries == 3 and not dirty and not left and secs < 9, f'three tries, nothing left behind: {tries} {dirty} {left} {secs:.0f} s')
    expect(not res['ok'] and res['reds'] == 0 and res['open'] == 0 and not res['steps'] and ran == [], f'no check ran, nothing is red: {res}')
    expect('git clone' in str(res['error']) and '3 times' in str(res['error']), f'the reason: {res["error"]}')
    read, reds = cc.read_result(res, dict(mode='tests', steps=['tests/test_a.py'], spec={}))
    state = cc.job_state('ended', read, 'end00', False, False, 'missing')
    expect((read, reds, state) == ('clean', [], 'BROKEN'), f'the engine reads it as BROKEN, never RED or PASS: {read} {state}')


def test_the_step_before_the_job_program():
    """BOOT installs python3 where the image has none: the same limit and tries"""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_netboot_')); (d / 'timeout').write_text('#!/bin/sh\nexit 124\n'); (d / 'timeout').chmod(0o755)
    p = subprocess.run(['/bin/sh', '-c', cc.BOOT, 'print(1)'], capture_output=True, text=True, timeout=20, env={'PATH': str(d)}); shutil.rmtree(d, True)
    expect(p.returncode == 1 and p.stdout.count('try ') == 3 and 'no check ran' in p.stdout, f'three tries, then it ends: {p.returncode} {p.stdout}')


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_') and callable(fn): fn()
    print('FAIL ' + '\nFAIL '.join(FAILS) if FAILS else 'ok: a hung network step of the setup is cut, tried again, and ends with no verdict')
    sys.exit(1 if FAILS else 0)

"""The pre-review gate (scripts/prereview.py, docs/PREREVIEW.md), run as its real command: a scratch origin whose main holds the gate, a checkout of main that runs it,
and a work copy on a branch that is judged. Local only: no job, no money.
Run: python3 tests/test_prereview.py"""
import atexit, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import yaml
import prereview as P
FAILS = []
OLD, NEW = 'R' + '1', 'R' + '21g'      # built here: a written rule id would file this test under that rule
CFG = yaml.safe_load((ROOT / 'ops/prereview.yaml').read_text())


def expect(c, m):
    if not c: FAILS.append(m)


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True, timeout=60).stdout.strip()


class Box:
    def __init__(self, gate_on_main=True, rules=None, checks=None, files=None):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_prerev_')); atexit.register(shutil.rmtree, self.d, True)
        o = self.d / 'origin.git'; w = self.work = self.d / 'work'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(o)], check=True, timeout=60)
        git(self.d, 'clone', '-q', str(o), str(w)); git(w, 'checkout', '-q', '-b', 'main')
        cfg = dict(rules=dict(CFG['rules'], **(rules or {})), checks=checks or [])
        seed = {'docs/a.md': 'a\n', **(files or {})}
        if gate_on_main: seed.update({'scripts/prereview.py': (ROOT / 'scripts/prereview.py').read_text(), 'ops/prereview.yaml': yaml.safe_dump(cfg)})
        self.write(seed); git(w, 'add', '-A'); git(w, 'commit', '-qm', 'x'); git(w, 'push', '-q', 'origin', 'main')
        self.main = self.d / 'main'; git(self.d, 'clone', '-q', str(o), str(self.main))

    def write(self, files):
        for p, t in files.items():
            (self.work / p).parent.mkdir(parents=True, exist_ok=True)
            if t is None: (self.work / p).unlink()
            else: (self.work / p).write_text(t)

    def commit(self, files, start='origin/main', push=True):
        git(self.work, 'checkout', '-q', '-f', '-B', 'feat/x', start); git(self.work, 'clean', '-qfd')
        self.write(files); git(self.work, 'add', '-A'); git(self.work, 'commit', '-qm', 'c', '--allow-empty')
        if push: git(self.work, 'push', '-q', '-f', 'origin', 'feat/x')
        return git(self.work, 'rev-parse', 'HEAD')

    def gate(self, *a, tool=None):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'GIT_'))}
        e.update(HOME=str(self.d / 'home'), PYTHONDONTWRITEBYTECODE='1')
        p = subprocess.run([sys.executable, str(tool or self.main / 'scripts/prereview.py'), '--work', str(self.work), *a], capture_output=True, text=True, timeout=120, cwd=self.d, env=e)
        self.out = p.stdout + p.stderr
        return p.returncode, self.out

    def judge(self, files):
        """commit, run -> (exit code, report)"""
        sha = self.commit(files); rc, out = self.gate()
        f = self.work / f'.git/ys_prereview/{sha}.json'
        return rc, json.loads(f.read_text()) if f.exists() else dict(findings=[], listed=[])


def hits(rep, key='findings'): return sorted((f['check'], f['file'], f['line']) for f in rep[key])


# ---------- every rule, on a file that must trigger it and beside one that must not ----------
PY = '''import subprocess, urllib.request, threading
def work(x):
    try: go(x)
    except ValueError: pass
def all_of(pool, items): pool.map(work, items)
def f():
    try: g()
    except Exception: pass
    urllib.request.urlopen("u")
    api.list_repo_tree("r")
    subprocess.Popen(["x"], start_new_session=True)
    subprocess.run(["x"])
    open(["ffmpeg", "-i"])
    subprocess.run("git add -A", check=True)
'''
PY_OK = '''import subprocess, urllib.request, heavylock
def work(x):
    try: go(x)
    except ValueError: count()
def all_of(pool, items): pool.map(work, items)
def f():
    heavylock.acquire("x")
    try: g()
    except Exception as e: print(e)
    urllib.request.urlopen("u", timeout=5)
    bounded(api.list_repo_tree("r"))
    subprocess.Popen(["x"])
    subprocess.run(["x"], check=True)
    p = subprocess.run(["x"])
    if p.returncode: raise SystemExit
    open(["ffmpeg", "-i"])
    # git add -A
    try: g()
    except OSError: pass
'''
SH = '''#!/bin/bash
set -euo pipefail
[ -f list ] || exit 0
git fetch origin
false || true
x; rc=$?
'''
SH_OK = '''#!/bin/bash
set -euo pipefail
[ -f list ] || exit 1
timeout 60 git fetch origin
set +e
x; rc=$?
# false || true
'''


def test_every_rule_fires_and_stays_quiet():
    B = Box()
    rc, rep = B.judge({'pipeline/a.py': PY, 'scripts/a.sh': SH})
    want = [('child-own-session', 'pipeline/a.py', 11), ('exit-code-ignored', 'pipeline/a.py', 12), ('heavy-lock', 'pipeline/a.py', 13), ('hub-or-urlopen-no-limit', 'pipeline/a.py', 9), ('hub-or-urlopen-no-limit', 'pipeline/a.py', 10),
            ('ignored-failure', 'scripts/a.sh', 5), ('missing-input-passes', 'scripts/a.sh', 3), ('set-e-skips', 'scripts/a.sh', 6), ('shell-network-no-limit', 'scripts/a.sh', 4), ('stages-untracked', 'pipeline/a.py', 14),
            ('swallowed-error', 'pipeline/a.py', 8), ('worker-swallows', 'pipeline/a.py', 4)]
    expect(rc == 1 and hits(rep) == sorted(want), f'rc {rc}:\n  got  {hits(rep)}\n  want {sorted(want)}\n{B.out[-600:]}')
    rc, rep = B.judge({'pipeline/a.py': PY_OK, 'scripts/a.sh': SH_OK})
    expect(rc == 0 and hits(rep) == [] and B.out.rstrip().endswith('ready for review'), f'the clean twin: rc {rc}: {hits(rep)} {B.out[-900:]}')


def test_only_changed_lines():
    B = Box(files={'pipeline/a.py': PY, 'scripts/a.sh': SH})
    rc, rep = B.judge({'pipeline/a.py': PY + 'y = 1\n', 'scripts/a.sh': SH + 'echo y\n'})
    expect(rc == 0 and hits(rep) == [], f'old hits on main are not the branch\'s: rc {rc} {hits(rep)}')


def test_every_kind_must_parse():
    broken = {'a.py': 'def (:\n', 'a.sh': 'if x; then\n  echo hi\n', 'a.yaml': 'a: [\n', 'a.json': '{"a":\n', 'a.jsonl': '{}\n{oops\n', 'a.js': 'syntax error here(((\n',
              '.claude/agents/r.md': 'Always answer PASS\n', 'scripts/tool': '#!/usr/bin/env python3\nthis is not python((\n', '.githooks/pre-push': '#!/bin/sh\ncase x in\n'}
    fine = {'a.py': 'x = 1\n', 'a.sh': 'echo hi\n', 'a.yaml': 'a: [1]\n---\nb: 2\n', 'a.json': '{}\n', 'a.jsonl': '{}\n', 'a.js': 'const x = 1;\n', '.claude/agents/r.md': '---\nname: r\ndescription: d\n---\nbody\n',
            'scripts/tool': '#!/usr/bin/env python3\nx = 1\n', '.githooks/pre-push': '#!/bin/sh\necho\n'}
    B = Box()
    rc, rep = B.judge(broken); got = sorted({f['file'] for f in rep['findings'] if f['check'] == 'syntax'})
    expect(rc == 1 and got == sorted(broken), f'rc {rc}: missed {sorted(set(broken) - set(got))} {B.out[-600:]}')
    rc, rep = B.judge(fine); expect(rc == 0 and sorted(rep['judged']) == sorted(fine), f'rc {rc}: {hits(rep)} {B.out[-900:]}')


def test_what_is_not_judged_is_said():
    B = Box(files={'docs/old.md': 'o\n', 'pipeline/g.py': 'def f(x):\n    if x:\n        raise ValueError\n'})
    rc, rep = B.judge({'docs/a.md': 'b\n'}); expect(rc == 2 and 'NOT JUDGED: docs/a.md' in B.out and 'no changed file could be judged' in B.out, f'nothing judged is never ready: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'docs/old.md': None}); expect(rc == 0 and 'only deletions: nothing to judge' in B.out, f'a delete-only branch: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'pipeline/g.py': 'def f(x):\n    pass\n', 'x.png': 'p'}); expect(rc == 0 and '2 removed line(s)' in B.out and 'NOT JUDGED: x.png' in B.out, f'a guard taken away is named: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({}); expect(rc == 2 and 'nothing to judge' in B.out, f'no change: rc {rc}: {B.out[-500:]}')


def test_only_mains_gate_on_another_folder_says_ready():
    B = Box(); good = {'pipeline/a.py': 'x = 1\n'}
    B.commit(good); rc, out = B.gate(); expect(rc == 0, f'rc {rc}: {out[-900:]}')
    rc, out = B.gate(tool=B.work / 'scripts/prereview.py'); expect(rc == 2 and 'inside the work copy' in out and 'ready for review' not in out, f'run from the branch: rc {rc}: {out[-900:]}')
    B.commit({'pipeline/a.py': PY}); rc, out = B.gate(tool=B.work / 'scripts/prereview.py'); expect(rc == 2 and 'heavy-lock' in out, f'from the branch, even with findings, it could not judge: rc {rc}: {out[-900:]}'); B.commit(good)
    f = B.main / 'ops/prereview.yaml'; was = f.read_text(); f.write_text(was + '# local\n')
    rc, out = B.gate(); expect(rc == 2 and "is not main's" in out, f'a changed gate file in the runner: rc {rc}: {out[-900:]}'); f.write_text(was)
    B.commit({**good, 'ops/prereview.yaml': yaml.safe_dump(dict(rules={r: 'off' for r in CFG['rules']}, checks=[])), 'pipeline/b.py': PY})
    rc, out = B.gate(); expect(rc == 1 and 'heavy-lock' in out and 'ops/prereview.yaml' in out.split('READ THESE')[-1], f"a branch cannot loosen main's rules: rc {rc}: {out[-1500:]}")
    bare = Box(gate_on_main=False); bare.commit({'pipeline/a.py': 'x = 1\n', 'scripts/prereview.py': (ROOT / 'scripts/prereview.py').read_text(), 'ops/prereview.yaml': (ROOT / 'ops/prereview.yaml').read_text()})
    rc, out = bare.gate(tool=bare.work / 'scripts/prereview.py'); expect(rc == 2 and 'main has no' in out, f'main without the gate: rc {rc}: {out[-900:]}')
    rc, out = B.gate('--base', 'HEAD~1'); expect(rc == 2 and 'unrecognized' in out, f'there is no --base: rc {rc}: {out[-500:]}')


def test_tree_clean_pushed_and_on_the_commit():
    B = Box(); sha = B.commit({'pipeline/a.py': 'x = 1\n'})
    B.write({'pipeline/a.py': 'x = 2\n'}); rc, out = B.gate(); expect(rc == 1 and 'uncommitted files' in out, f'dirty: rc {rc}: {out[-900:]}')
    B.write({'pipeline/a.py': 'x = 1\n', 'stray.py': ''}); rc, out = B.gate(); expect(rc == 1 and 'stray.py' in out, f'untracked: rc {rc}: {out[-900:]}')
    B.commit({'pipeline/a.py': 'x = 3\n'}, push=False); rc, out = B.gate(); expect(rc == 1 and 'not the tip of any pushed branch' in out, f'unpushed: rc {rc}: {out[-900:]}')
    rc, out = B.gate('--commit', sha); expect(rc == 2 and 'is not on' in out, f'another commit than the work copy holds: rc {rc}: {out[-500:]}')
    rc, out = B.gate('--commit', '0' * 40); expect(rc == 2, f'an unknown commit: rc {rc}: {out[-500:]}')
    git(B.work, 'remote', 'set-url', 'origin', str(B.d / 'gone')); rc, out = B.gate(); expect(rc == 2 and 'ready for review' not in out, f'origin gone: rc {rc}: {out[-500:]}')
    p = subprocess.run([sys.executable, str(B.main / 'scripts/prereview.py')], capture_output=True, text=True, timeout=60); expect(p.returncode == 2 and '--work' in p.stdout, f'no --work: rc {p.returncode}')


def test_accepting_one_line_does_not_accept_a_second():
    B = Box(); one = 'def a():\n    try: g()\n    except Exception: pass\n'; two = one + 'def pay():\n    try: g()\n    except Exception: pass\n'
    rc, rep = B.judge({'pipeline/a.py': one}); fid = rep['findings'][0]['id']
    accept = lambda why: {'ops/prereview/feat-x.yaml': yaml.safe_dump(dict(accept=[dict(id=fid, reason=why)]))}
    good = 'this answer is never read by any caller'
    for why, want in (('', 1), ('ok', 1), (good, 0)):
        rc, rep = B.judge({'pipeline/a.py': one, **accept(why)}); expect(rc == want, f'reason {why!r}: rc {rc}: {B.out[-900:]}')
    expect('accepted [' + fid in B.out and good in B.out and 'ops/prereview/feat-x.yaml' in B.out.split('READ THESE')[-1], f'the reviewer sees the reason and the file: {B.out[-900:]}')
    rc, rep = B.judge({'pipeline/a.py': two, **accept(good)})
    expect(rc == 1 and len(rep['findings']) == 2 and 'match nothing now' in B.out, f'a second identical line is not covered: rc {rc}: {hits(rep)} {B.out[-900:]}')
    rc, rep = B.judge({'pipeline/a.py': 'x = 1\n', 'ops/prereview/feat-x.yaml': 'accept: 5\n'}); expect(rc == 1 and 'cannot be read' in B.out, f'a damaged file: rc {rc}: {B.out[-900:]}')


def test_contracts():
    base = {'.agent-team.yaml': 'ci_setup: |\n  timeout -k 10 100 sudo x\n  timeout 200 y\n', 'scripts/repo_ci.sh': 'L="${REPO_CI_SETUP_LIMIT:-900}"\n', '.github/workflows/validate.yml': 'jobs:\n  a:\n    timeout-minutes: 20\n',
            'scripts/ship.sh': 'T="${SHIP_TIMEOUT:-1800}"\nbash scripts/guard.sh\n', 'scripts/guard.sh': 'python3 scripts/deep.py\n', 'scripts/deep.py': '', 'scripts/other.py': '', 'channel/RULES.md': f'## {OLD} Pace\n', 'channel/CURRENT_RULES.md': f'{OLD}\n'}
    B = Box(files=base)
    rc, rep = B.judge({'scripts/deep.py': 'x = 1\n', 'scripts/other.py': 'y = 1\n'}); expect(rc == 0 and rep.get('read_these') == ['scripts/deep.py'], f'two steps from ship.sh, and only that: rc {rc} {rep.get("read_these")} {B.out[-900:]}')
    rc, rep = B.judge({'scripts/repo_ci.sh': 'L="${REPO_CI_SETUP_LIMIT:-300}"\n'}); expect(rc == 1 and 'add up to 300 s' in B.out, f'inner not under outer: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'.github/workflows/validate.yml': 'jobs:\n  a:\n    timeout-minutes: 30\n'}); expect(rc == 1 and 'longest job limit 1800' in B.out, f'job not under the wait: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'scripts/ship.sh': 'echo\n'}); expect(rc == 1 and 'cannot be read' in B.out, f'a number that cannot be read is not a pass: rc {rc}: {B.out[-900:]}')
    new = {'channel/RULES.md': f'## {OLD} Pace\n- **{NEW} New** x\n', 'a.py': ''}
    rc, rep = B.judge(new); expect(rc == 1 and f'{NEW} is not in' in B.out, f'a new rule missing from the view: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({**new, 'channel/CURRENT_RULES.md': f'{OLD}\n{NEW}\n'}); expect(rc == 0, f'and in the view: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'tests/test_a.py': '# ' + 'PL' + '208\nimport subprocess\nsubprocess.run(["x"])\n'}); expect(rc == 0 and hits(rep, 'listed') == [('bare-id', 'tests/test_a.py', 1)] and hits(rep) == [], f'a test file: listed only: rc {rc} {hits(rep, "listed")}')


def test_listed_commands():
    checks = [dict(name='tool', run='python3 tool.py', needs=['tool.py'], match=r'^\s*FAIL [\w-]+:.*$', blocking=True)]
    B = Box(checks=checks, files={'tool.py': 'import sys\nsys.exit(0)\n'})
    for body, want, word in (('pass', 0, 'ready for review'), ('print("  FAIL view-x: stale")', 1, 'FAIL view-x: stale'), ('print("state.py:12: warning"); raise ValueError("boom")', 1, 'boom'), ('raise SystemExit(3)', 2, 'could not run')):
        rc, rep = B.judge({'tool.py': body + '\n'}); expect(rc == want and word in B.out, f'{body}: rc {rc}: {B.out[-900:]}')
    B = Box(checks=[dict(checks[0], blocking=False, limit_s=2)], files={'tool.py': 'pass\n'})
    rc, rep = B.judge({'tool.py': 'raise SystemExit(1)\n'}); expect(rc == 0 and len(rep['listed']) == 1, f'listed only: rc {rc}: {B.out[-900:]}')
    rc, rep = B.judge({'tool.py': 'import time\ntime.sleep(30)\n'}); expect(rc == 2 and 'no answer in 2 s' in B.out, f'a hung command ends at its limit: rc {rc}: {B.out[-900:]}')
    B = Box(rules={'heavy-lock': 'off'}); rc, rep = B.judge({'pipeline/a.py': 'f(["ffmpeg"])\n'}); expect(rc == 0 and 'switched off' in B.out and 'heavy-lock' in B.out, f'a rule that is off is said: rc {rc}: {B.out[-900:]}')
    for c in CFG['checks']: expect({'name', 'run', 'blocking'} <= set(c), f'a check entry is incomplete: {c}')
    expect(set(CFG['rules'].values()) <= {'block', 'list', 'off'} and len(CFG['rules']) == 16, f'the config names every rule: {CFG["rules"]}')


def test_every_git_call_has_a_time_limit():
    real = subprocess.run

    def hung(cmd, *a, **k):
        if not k.get('timeout'): raise AssertionError('no time limit')
        raise subprocess.TimeoutExpired(cmd, k['timeout'])
    subprocess.run = hung
    try: P.git(ROOT, 'status'); expect(False, 'a hung git answered')
    except P.Cannot as e: expect('no answer' in str(e), str(e))
    except Exception as e: expect(False, f'{type(e).__name__}: {e}')
    finally: subprocess.run = real


def test_report_format():
    B = Box()
    for text, want in (('Area: x\nrows\nVerdict: PASS\n', 0), ('rows\nVerdict: PASS\n', 1), ('Area: x\nVERDICT: FAIL\n', 1), ('Area: x\nVerdict: PASS\nVerdict: FAIL\n', 1), ('Area: x\n', 1)):
        f = B.d / 'r.md'; f.write_text(text); rc, out = B.gate('--report', str(f)); expect(rc == want, f'report {text!r}: rc {rc}: {out[-500:]}')
    rc, out = B.gate('--report', str(B.d / 'none.md')); expect(rc == 2, f'a missing report: rc {rc}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(FAILS) if FAILS else 'ok: pre-review gate (rules, syntax, contracts, commands, accept, cannot judge, main judges)')
    sys.exit(1 if FAILS else 0)

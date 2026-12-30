"""The clean-tree test runs its commands side by side, so no command may leave anything a later one could read (join2_review2 D1).
Run: python3 tests/test_c9_traces.py
Each case is a small stand-in repo holding the real tests/test_c9_clean_tree.py and scripts/c9_traces.py, and stand-in commands."""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

PY = ('adapter', 'approve', 'engine', 'evals', 'evidence_lint', 'failfirst', 'fix_rounds', 'handoff_check', 'ids', 'learn', 'media_prune', 'pm', 'rules',
      'skill_lint', 'state')


def case(scripts):
    d = pathlib.Path(tempfile.mkdtemp(prefix='c9t-'))
    try:
        files = {f'scripts/{n}.py': 'pass\n' for n in PY}
        files.update({'scripts/session.sh': 'true\n', 'scripts/ship.sh': 'true\n', 'tests/check_repo.py': 'pass\n', 'README.md': 'r\n',
                      '.gitignore': '__pycache__/\n*.mark\nsessions/ledger/*.csv\n'})
        files.update(scripts)
        for f, t in files.items(): (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(t)
        for f in ('tests/test_c9_clean_tree.py', 'scripts/c9_traces.py'): shutil.copy(ROOT / f, d / f)
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; env['GIT_CONFIG_GLOBAL'] = '/dev/null'
        for cmd in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'c']):
            subprocess.run(['git', '-C', str(d), *cmd], check=True, env=env, capture_output=True)
        r = subprocess.run([sys.executable, 'tests/test_c9_clean_tree.py'], cwd=d, env=env, capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout + r.stderr
    finally: shutil.rmtree(d, ignore_errors=True)


# allowed: a compile cache, and the work log session.sh end writes
code, out = case({'scripts/helper.py': 'x = 1\n', 'scripts/state.py': 'import helper\n',
                  'scripts/session.sh': 'mkdir -p sessions/ledger; echo x >> sessions/ledger/c9test.csv\n'})
check('stand-in commands that leave only listed traces pass', code == 0, out)
# the reviewer's case: one command leaves an ignored file, another writes a tracked file only when that file is there
later = "import os\nif os.path.exists('seen.mark'): open('README.md', 'a').write('x')\n"
code, out = case({'scripts/state.py': "open('seen.mark', 'w').write('x')\n", 'scripts/rules.py': later})
check('an ignored file left for a later command fails the one that left it, whatever the order', code == 1 and 'state.py check left an unlisted trace' in out and 'seen.mark' in out, out)
code, out = case({'scripts/approve.py': "open('.git/seen', 'w').write('x')\n"})
check('a file left under .git fails', code == 1 and 'approve.py check left an unlisted trace' in out and '.git/seen' in out, out)
code, out = case({'scripts/adapter.py': "import os\nos.makedirs('seen.mark', exist_ok=True)\n"})
check('an empty folder left behind fails', code == 1 and 'adapter.py check left an unlisted trace' in out, out)
code, out = case({'scripts/pm.py': "open('sessions_x.mark', 'w').write('x')\nimport os\nos.makedirs('sessions/ledger', exist_ok=True)\nopen('sessions/ledger/c9test.csv', 'w').write('x')\n"})
check("another command may not write session.sh end's work log", code == 1 and 'sessions/ledger/c9test.csv' in out, out)
print('\n'.join(fails) if fails else 'c9 traces test: all good'); sys.exit(1 if fails else 0)

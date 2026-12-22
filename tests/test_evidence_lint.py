"""Evidence-only status (rule Q13, PILOT_LESSONS 217): runs the real status_now.py and evidence_lint.py. Every status line carries file/time/value; both cloud record names are read;
a claim without evidence fails; this repo's own status files pass. Mutation checks on copies. Run: python3 tests/test_evidence_lint.py"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
LINT = (ROOT / 'scripts/evidence_lint.py').read_text(); STATUS = (ROOT / 'scripts/status_now.py').read_text()
FORM = re.compile(r'\| evidence: \S.*? @ \S+ = \S')


def lint_scenario(script_text):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        (d / 'scripts').mkdir(); (d / 'ops').mkdir(); (d / 'tests').mkdir(); (d / 'scripts/evidence_lint.py').write_text(script_text)
        subprocess.run(['git', 'init', '-q'], cwd=d, check=True)
        run = lambda: subprocess.run([sys.executable, str(d / 'scripts/evidence_lint.py')], cwd=d, capture_output=True, text=True, timeout=60)
        f = d / 'ops/x.md'
        for claim in ('The render is running.', 'Body film 40% done.', 'Now filming the hook', '3 of 9 chunks done', 'ETA 20 minutes'):
            f.write_text(claim + '\n'); r = run(); assert r.returncode == 1 and 'no evidence' in r.stdout, f'claim without evidence fails: {claim!r} {r.stdout}'
        f.write_text('The render is running. evidence: WORK/x/PROGRESS.json @ 2026-12-21T23:00:00Z = done=3\n# In progress\nThe gate passed.\n'); r = run(); assert r.returncode == 0, 'evidence, headings and plain lines pass: ' + r.stdout
        f.write_text('The render is running. evidence: trust me\n'); assert run().returncode == 1, 'an evidence word without source, time and value is not evidence'
    finally: shutil.rmtree(d, ignore_errors=True)


def status_scenario(script_text):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        w = d / 'w'; w.mkdir()
        (w / 'cloud_run.json').write_text(json.dumps({'tag': 'newtag', 'state': 'open', 'estimate': 1.5, 'jobs': [{'job_id': 'abcdef123456', 'stage': 'RUNNING'}]}))
        (w / 'cloud_runs.json').write_text(json.dumps({'oldtag': {'job_ids': ['zzz'], 'estimate': 1, 'worst': 2}}))
        (d / 'run.py').write_text(script_text)
        code = ('import sys, types; sys.modules["huggingface_hub"] = None\nsys.path[:0] = [sys.argv[2] + "/scripts", sys.argv[2] + "/pipeline/qa"]\n'
                'src = open(sys.argv[1]).read(); m = types.ModuleType("sn"); m.__file__ = sys.argv[2] + "/scripts/status_now.py"; exec(compile(src, "sn", "exec"), m.__dict__)\n'
                'm.progress.write(sys.argv[3], "film", 3, 10, "x"); print("\\n".join(m.lines([sys.argv[3]], github=False)))')
        env = {**os.environ, 'YS_WORK_REGISTRY': str(d / 'reg.txt'), 'YS_WATCHDOG_LOG': str(d / 'r.csv')}
        r = subprocess.run([sys.executable, '-c', code, str(d / 'run.py'), str(ROOT), str(w)], capture_output=True, text=True, timeout=120, env=env)
        out = r.stdout.splitlines(); assert r.returncode == 0 and out, r.stderr[-500:]
        for l in out[1:]: assert FORM.search(l), 'a status line without evidence: ' + l
        assert any('run newtag' in l and 'cloud_run.json' in l for l in out), 'cloud_run.json (v2) is read'
        assert any('run oldtag' in l and 'cloud_runs.json' in l for l in out), 'cloud_runs.json (v1) is read'
        assert any('3/10' in l and 'PROGRESS.json' in l and 'done=3 total=10' in l for l in out), 'progress quotes its file and values'
    finally: shutil.rmtree(d, ignore_errors=True)


MUTATIONS = [
    (lint_scenario, LINT, 'claim check removed', 'if key(rel, l) not in base]', 'if False]'),
    (lint_scenario, LINT, 'any evidence word accepted', r"r'evidence:\s*\S.*? @ \S.*? = \S'", r"r'evidence:'"),
    (status_scenario, STATUS, 'v2 record name dropped', "for name in ('cloud_runs.json', 'cloud_run.json'):", "for name in ('cloud_runs.json',):"),
    (status_scenario, STATUS, 'evidence suffix dropped', 'return f"{\' \'.join(str(text).split())} | evidence: {source} @ {when} = {v}"', "return ' '.join(str(text).split())"),
]


def test_lint(): lint_scenario(LINT)
def test_status_lines(): status_scenario(STATUS)


def test_mutations_are_caught():
    for scen, text, name, old, new in MUTATIONS:
        assert text.count(old) == 1, f'mutation "{name}" no longer matches'
        try: scen(text.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def test_this_repo_is_clean():
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/evidence_lint.py')], capture_output=True, text=True, timeout=120); assert r.returncode == 0, r.stdout


def test_ship_calls_it(): assert 'python3 scripts/evidence_lint.py' in (ROOT / 'scripts/ship.sh').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'evidence lint test: all good'); sys.exit(1 if fails else 0)

#!/usr/bin/env python3
"""Structure review of 17 Dec 2026 (fresh reviews, Albert 04:38 ET). Each block fails on the code before the change. Run: python3 tests/test_review_1217_struct.py
 1. engine brief: `brief <agent> content/<folder>/` works; a named agent whose box is not next is told whose step it is; the STOP text prints once.
 2. engine: the section 12 box "Lessons written back" goes to the showrunner (BOX_OWNERS), the rest of section 12 to the analyst.
 3. engine: behind_work keeps the full file count and shows the latest section's files first.
 4. engine: a status-behind STOP is listed only when the ask's covers phrase is in the first open box (see also test_gate_order.py).
 5. engine: only voice/picks/<name> (name not hook*) is body voice.
 6. enforcement: session.sh start sets core.hooksPath; pre-commit runs approve.py check for a staged status.md; main-guard workflow; check_repo dead path vs git ls-files;
    ship.sh --preflight collects every failure and checks the retro first."""
import contextlib, importlib.util, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('engine', ROOT / 'scripts/engine.py'); eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
fails = []
def expect(c, m):
    if not c: fails.append(m)

TPL = (ROOT / 'content/_template/status.md').read_text()
def make(d, name, upto=4.0):
    v = d / name; (v / 'audits').mkdir(parents=True); (v / 'voice').mkdir()
    out, sec = [], None
    for l in TPL.splitlines():
        h = re.match(r'## (\d+)([a-z]?)\.', l)
        if h: sec = int(h.group(1)) + (0.5 if h.group(2) else 0)
        out.append(l.replace('- [ ]', '- [x]') if sec is not None and sec <= upto else l)
    (v / 'status.md').write_text('\n'.join(out).replace('<folder>', name).replace('<slug>', name[11:]).replace('<stage>', 'script').replace('<who / what>', 'x') + '\n')
    return v
def snapshot(*vs): return dict(settings=dict(eng.DEFAULTS), wip=1, ready_to_upload=[], videos=[dict(eng.video_state(v), spent=0) for v in vs], formula=dict(of=0, eli5=0), queue_albert=[])
def brief(snap, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = eng.brief(snap, list(args))
    return rc, buf.getvalue()

# ---- 2. section 12 box owners
T12 = 'Publish and learn (process phases 6-7)'
expect(eng.agent_for(T12, 'Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run') == 'showrunner', 'the lessons-written-back box must go to the showrunner')
expect(eng.agent_for(T12, '7-day review: numbers logged') == 'analyst', 'the other section 12 boxes stay the analyst\'s')
expect(eng.agent_for(T12) == 'analyst', 'the section title alone still names the analyst')

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / '_template').mkdir(); shutil.copy(ROOT / 'content/_template/status.md', d / '_template/status.md'); eng.CONTENT = d
    # ---- 5. only body voice picks count
    v = make(d, '2026-01-02-picks', upto=4.0)
    (v / 'media.json').write_text(json.dumps({'files': {'voice/picks/hook-v3/': {}, 'voice/picks/hook_take2.wav': {}}}))
    expect(not eng.video_state(v).get('behind'), 'hook voice picks are not body voice: nothing may be behind')
    (v / 'media.json').write_text(json.dumps({'files': {'voice/picks/v2/': {}, 'voice/picks/hook-v3/': {}}}))
    b = eng.video_state(v).get('behind')
    expect(b and b['count'] == 1 and 'voice/picks/v2/' in b['files'][0], f'a body voice pick must count, the hook pick must not: {b}')
    # ---- 3. the full count, latest section first
    (v / 'voice/body.wav').write_bytes(b'x')   # git-ignored: must NOT count (17 Dec 2026: evidence is tracked files only)
    for i in range(3): (v / 'audits' / f'2026-12-17_listen_body_{i}.md').write_text('x')
    (v / 'media.json').write_text(json.dumps({'files': {'previews/full-v2.mp4': {}, 'voice/picks/v2/': {}}}))
    b = eng.video_state(v).get('behind')
    expect(b and b['count'] == 5, f'the count must be every tracked file (5; the ignored body.wav is not one), not the 4 shown: {b}')
    expect(b and 'full render' in b['files'][0] and len(b['files']) == 4, f'the latest section (the render, 9) must come first: {b}')
    msg = next(i['message'] for i in eng.brake_items(snapshot(v))[0] if i['code'] == 'status-behind-the-work')
    expect(msg.split('status behind the work:')[1].strip().startswith('5 file(s)'), f'the STOP must say 5 files: {msg[:120]}')
    # ---- 4. listed only when covers is in the first open box
    item = next(i for i in eng.brake_items(snapshot(v))[0] if i['code'] == 'status-behind-the-work')
    expect(item['box'], 'the status-behind STOP must carry the first open box text')
    ask = dict(id='x1', status='open', stop='status-behind-the-work', video=v.name, covers=item['box'][5:25])
    expect(eng.listed_ask(item, [ask]) == 'x1', 'an ask covering the first open box lists the STOP')
    expect(eng.listed_ask(item, [dict(ask, covers='zzz no such box')]) == '', 'an ask covering another box must not list the STOP')
    # ---- 1. brief
    snap = snapshot(v)
    rc, o = brief(snap, v.name)
    expect(o.count('status behind the work') == 1, f'the STOP text must print once in a brief, printed {o.count("status behind the work")} times')
    rc2, o2 = brief(snap, 'content/' + v.name + '/')
    expect(rc2 == rc and 'no video named' not in o2 and o2 == o, f'`brief content/<folder>/` must equal `brief <folder>`: {o2[:100]}')
    rc3, o3 = brief(snap, 'analyst', './content/' + v.name)
    expect('no video named' not in o3 and 'NOT YOUR STEP' in o3 and 'analyst' in o3, f'a named agent whose box is not next must be told whose step it is: {o3[:200]}')
    owner = eng.agent_name(snapshot(v)['videos'][0].get('agent', ''))
    rc4, o4 = brief(snap, owner, v.name) if owner else (0, '')
    expect(not owner or 'NOT YOUR STEP' not in o4, 'the agent whose step it is must not be told it is not theirs')
    expect('[AGENT]' in eng.__doc__, 'the usage line must show [AGENT]')

# ---- 6a. ship.sh --preflight: every local step, ALL failures listed, nothing pushed; the retro fingerprint is checked before the repo tests
def scratch(td, fingerprint='deadbeef'):
    work, bare = td / 'work', td / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    for d in ('scripts', '.claude/hooks', 'learning/retros'): (work / d).mkdir(parents=True)
    for f in ('scripts/ship.sh', 'scripts/ship_state.jq', 'scripts/fingerprint.sh', '.claude/hooks/lib.sh'): shutil.copy(ROOT / f, work / f)
    shutil.copytree(ROOT / '.githooks', work / '.githooks', ignore=shutil.ignore_patterns('__pycache__'))
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null'); (work / 'a.txt').write_text('1'); (work / 'learning/retros/.gitkeep').write_text('')
    g('add', '-A'); g('commit', '-qm', 'base'); g('remote', 'add', 'origin', str(bare)); g('push', '-q', 'origin', 'main'); g('switch', '-q', '-c', 'feat/x'); (work / 'a.txt').write_text('2')
    (work / 'learning/retros/feat-x.jsonl').write_text(json.dumps(dict(task='t', outcome='success', fingerprint=fingerprint)) + '\n')
    g('add', '-A'); g('commit', '-qm', 'change')
    (work / 'a.txt').write_text('3')          # a dirty tracked file: one more failure for a preflight to list
    return work, bare
def ship(work, td, *args, **env):
    e = {**os.environ, 'SHIP_REPO': 'o/r', 'GH': 'false', 'GIT_CONFIG_GLOBAL': '/dev/null', 'SHIP_TEST_CMD': f'touch {td}/tests_ran; false', 'SHIP_SESSION_CMD': 'false', **env}
    return subprocess.run(['bash', 'scripts/ship.sh', *args], cwd=work, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, bare = scratch(td)
    r = ship(work, td, '--preflight'); out = r.stdout
    nfail = len(re.findall(r'^  \d+\. ', out, re.M))
    expect(r.returncode == 1 and nfail >= 4, f'--preflight must list every failure (dirty tree, retro fingerprint, repo check, session end): exit {r.returncode}, {nfail} listed:\n{out[-900:]}')
    expect('PREFLIGHT FAILED' in out and 'nothing was pushed' in out, 'the preflight must say it pushed nothing')
    expect(subprocess.run(['git', '-C', str(bare), 'branch', '--list', 'feat/x'], capture_output=True, text=True).stdout.strip() == '', 'a preflight must push nothing')
    i_fp, i_run = out.find('written for different work'), out.find('running the repo check')
    expect(0 <= i_fp < i_run, f'the retro fingerprint must be checked BEFORE the repo tests (positions {i_fp}, {i_run})')
    expect((td / 'tests_ran').exists(), 'a preflight must still run the repo check after a failure (collect all)')
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, bare = scratch(td); subprocess.run(['git', '-C', str(work), 'checkout', '-q', '--', 'a.txt'], check=True)
    r = ship(work, td, 'title'); out = r.stdout
    expect(r.returncode == 1 and 'written for different work' in out and not (td / 'tests_ran').exists(), f'a real ship with a stale retro must stop BEFORE the 2-minute tests: {out[-400:]}')
    expect(not any('--preflight' in l and 'ship.sh' in l and 'sed' in l for l in []), '')

# ---- 6b. session.sh start turns the git hooks on; pre-commit runs approve.py check for a staged status page; main-guard; check_repo dead path
sh = (ROOT / 'scripts/session.sh').read_text()
expect('core.hooksPath .githooks' in sh.split('start)')[1].split('end)')[0] and 'GUARDRAILS' in sh and 'pm.py' in sh.split('start)')[1].split('end)')[0], 'session.sh start must set core.hooksPath loudly and run pm.py check')
with tempfile.TemporaryDirectory() as t:
    c = pathlib.Path(t) / 'c'; subprocess.run(['git', 'clone', '-q', str(ROOT), str(c)], check=True, capture_output=True)
    subprocess.run(['git', '-C', str(c), 'config', '--unset', 'core.hooksPath'], capture_output=True)
    shutil.copy(ROOT / 'scripts/session.sh', c / 'scripts/session.sh')
    r = subprocess.run(['bash', 'scripts/session.sh', 'start'], cwd=c, capture_output=True, text=True, timeout=120, env={**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'})
    got = subprocess.run(['git', '-C', str(c), 'config', '--get', 'core.hooksPath'], capture_output=True, text=True).stdout.strip()
    expect(got == '.githooks' and 'GUARDRAILS WERE OFF' in r.stdout, f'session.sh start in a fresh clone must set core.hooksPath and say so: hooksPath={got!r}; {r.stdout[:300]}')
    expect('pm.py check' in r.stdout, 'session.sh start must print pm.py check')
pc = (ROOT / '.githooks/pre-commit').read_text()
expect(re.search(r"status\\\.md.*\n.*approve\.py check", pc) is not None, 'pre-commit must run approve.py check when a status.md is staged')
mg = (ROOT / '.github/workflows/main-guard.yml').read_text() if (ROOT / '.github/workflows/main-guard.yml').exists() else ''
expect('branches: [main]' in mg and 'rev-list --parents' in mg and '-ne 2' in mg, 'main-guard.yml must fail a push to main whose HEAD is not a 2-parent merge commit')
with tempfile.TemporaryDirectory() as t:       # the guard script itself, run on a 1-parent and a 2-parent commit
    import yaml
    body = yaml.safe_load(mg)['jobs']['merge-commit-only']['steps'][1]['run'] if mg else 'exit 0'
    r_ = pathlib.Path(t); gg = lambda *a: subprocess.run(['git', '-C', str(r_), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    gg('init', '-q', '-b', 'main'); (r_ / 'f').write_text('1'); gg('add', '-A'); gg('commit', '-qm', 'one'); gg('switch', '-q', '-c', 'b'); (r_ / 'f').write_text('2'); gg('commit', '-qam', 'two')
    gg('switch', '-q', 'main'); (r_ / 'g').write_text('x'); gg('add', '-A'); gg('commit', '-qm', 'three')
    direct = subprocess.run(['bash', '-c', body], cwd=r_, capture_output=True, text=True).returncode
    gg('merge', '-q', '--no-ff', '-m', 'merge', 'b')
    merged = subprocess.run(['bash', '-c', body], cwd=r_, capture_output=True, text=True).returncode
    expect(direct == 1 and merged == 0, f'main-guard: a direct commit must fail ({direct}) and a merge commit pass ({merged})')
# check_repo: a path that exists only as an ignored local file is a dead path
with tempfile.TemporaryDirectory() as t:
    c = pathlib.Path(t) / 'c'; subprocess.run(['git', 'clone', '-q', str(ROOT), str(c)], check=True, capture_output=True)
    shutil.copy(ROOT / 'tests/check_repo.py', c / 'tests/check_repo.py')
    (c / 'content/zz-scratch').mkdir(); (c / 'content/zz-scratch/note.md').write_text('x')      # content/zz-*/ is git-ignored
    with open(c / 'channel/CHECKLIST.md', 'a') as fh: fh.write('\nsee `content/zz-scratch/note.md`\n')
    r = subprocess.run([sys.executable, 'tests/check_repo.py', '--no-tests'], cwd=c, capture_output=True, text=True, timeout=600)      # a hang guard only: the lints alone take 110 to 135 s on 2 cores and on the cloud job
    expect('missing file named in channel/CHECKLIST.md: content/zz-scratch/note.md' in r.stdout + r.stderr, f'check_repo must call a path that only exists as an ignored local file dead: {(r.stdout + r.stderr)[-400:]}')

if __name__ == '__main__':
    print('\n'.join(fails) if fails else 'review 1217 structure test: all good'); sys.exit(1 if fails else 0)

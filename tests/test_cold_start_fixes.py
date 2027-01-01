"""Cold-start review fixes (17 Dec 2026). Run: python3 tests/test_cold_start_fixes.py
Each block fails when its fix is reverted: a listed ask blocks now and names who clears the STOP; a bundle cut keeps the open step and the STOP;
`state.py next` writes the notes Next step (and refuses a placeholder); `rules.py stage --full` prints whole rules; the bundle has no machine-local warnings;
`engine.py brief <agent>` with nothing to do prints an example; a start does not write learning/ or memory/."""
import pathlib, sys, subprocess, tempfile, shutil, datetime, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import engine, state
fails = []
def ok(c, m):
    if not c: print('FAIL:', m); fails.append(m)

# 3. a listed ask blocks now, whatever its blocks: field says, and says who clears the STOP
stop = dict(level='STOP', code='status-behind-the-work', video='2026-12-14-x', box='the pictures box text', message='m')
ask = dict(id='a1', status='open', stop='status-behind-the-work', video='2026-12-14-x', covers='pictures box', ask='q', raised=datetime.date(2026, 12, 17))
other = dict(id='a2', status='open', video='2026-12-14-x', covers='other', ask='q2', raised=datetime.date(2026, 12, 16))
mk = lambda a, b: dict(kind='ask', id=a['id'], video=a['video'], text=a['ask'], asked=None, raised=a['raised'], since=a['raised'], blocks=b, why='', unblocks='', default='', covers=a['covers'])
q = engine.mark_stop_asks([mk(other, 'first-upload'), mk(ask, 'first-upload')], [stop], [ask, other])
by = {x['id']: x for x in q}
ok(by['a1']['blocks'] == 'now' and 'Albert decides' in by['a1']['clears'] and 'reconciles status.md' in by['a1']['clears'], 'a listed ask is blocks-now and says who clears the STOP')
ok(by['a2']['blocks'] == 'first-upload' and not by['a2'].get('clears'), 'an unlisted ask keeps its blocks field')
ok(q[0]['id'] == 'a1', 'the listed ask sorts into the blocks-now group')
ok('clears a STOP' in engine.waiting_line(by['a1']), 'waiting_line prints the clearing line')
# end to end on the real repo: every listed ask in `engine.py next` is blocks: now
out = subprocess.run([sys.executable, str(ROOT / 'scripts/engine.py'), 'next', '--json'], capture_output=True, text=True).stdout
import json
j = json.loads(out); asks = engine.load_asks(); items = engine.brake_items(engine.snapshot())[0]
listed = {engine.listed_ask(i, asks) for i in items} - {''}
ok(all(x['blocks'] == 'now' for x in j['queue_albert'] if x['id'] in listed), 'real repo: every ask that lists a STOP is blocks-now in next --json')

# 4. a bundle cut keeps the first open box and the STOP's section; finished sections go first
status = '# t\nhead words\n\n' + ''.join(f'## {n}. Done {n}\n' + ''.join(f'- [x] finished step {n}.{k} ' + 'w ' * 40 + '\n' for k in range(5)) for n in range(5)) \
    + '## 5. Open one\n- [ ] the first open box here\n\n## 6. Later open\n- [ ] later open ' + 'w ' * 300 + '\n\n## 7. Stop section\n- [x] the ticked stop box text\n\n## Spend\n' + 'cost ' * 300 + '\n'
cut = state.trim_status(status, ['the ticked stop box text'], 150)
ok('the first open box here' in cut and 'the ticked stop box text' in cut, 'trim_status keeps the first open box and the STOP section')
ok('finished step 0.0' not in cut and '[cut: finished' in cut, 'trim_status drops finished sections first')
ok(cut.count('## ') == status.count('## '), 'every heading stays, with a pointer')
ok(state.trim_status(status, [], 10**6) == status, 'under budget: nothing is cut')
b = tempfile.mkdtemp(); outf = pathlib.Path(b) / 'B.md'
subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), 'bundle', '--out', str(outf)], capture_output=True, text=True, cwd=ROOT)
bt = outf.read_text(); shutil.rmtree(b)
ok(bt.rstrip().splitlines()[-1].startswith('END OF BUNDLE ('), 'bundle ends with END OF BUNDLE')
ok('voice.md differs' not in bt and 'ci_status' not in bt, 'bundle carries no machine-specific warnings')
for it in engine.brake_items(engine.snapshot())[0]:
    if it['level'] == 'STOP' and it['video'] and it['box'] and f"VIDEO STATUS PAGE (the live checklist): {it['video']}" in bt:
        ok(' '.join(it['box'].split())[:60] in ' '.join(bt.split()), f"the bundle holds the STOP's box for {it['video']}")

# a tight budget forces the status page to be cut: the STOP's box and the current step must survive (the old cut kept the first lines only)
b = tempfile.mkdtemp(); outf = pathlib.Path(b) / 'B.md'
subprocess.run([sys.executable, '-c', f"import sys; sys.path.insert(0, 'scripts'); import state; state.bundle(out={str(outf)!r}, budget=5500)"], capture_output=True, text=True, cwd=ROOT)
bt = ' '.join(outf.read_text().split()); shutil.rmtree(b)
for it in engine.brake_items(engine.snapshot())[0]:
    if it['level'] == 'STOP' and it['video'] and it['box'] and f"VIDEO STATUS PAGE (the live checklist): {it['video']}" in bt:
        ok(' '.join(it['box'].split())[:60] in bt, f"tight budget: the STOP's box for {it['video']} is still in the bundle")
for v in engine.snapshot()['videos']:
    if v.get('box') and f"VIDEO STATUS PAGE (the live checklist): {v['folder']}" in bt:
        ok(' '.join(v['box'].split())[:60] in bt, f"tight budget: the current step of {v['folder']} is still in the bundle")
ok('END OF BUNDLE (' in bt, 'tight budget: the bundle still ends complete')

# 2. state.py next writes the notes Next step; refuses a placeholder
def run(*a, cwd=ROOT): return subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), *a], capture_output=True, text=True, cwd=cwd)
r = run('next', '<x>', '--branch', 'scratch/cold-test'); ok(r.returncode == 1 and 'placeholder' in r.stdout, 'state.py next refuses a <placeholder>')
r2 = run('objective', 'o', '--next', '<x>', '--branch', 'scratch/cold-test'); ok(r2.returncode == 1, 'objective --next refuses a <placeholder>')
for stale in (ROOT / 'sessions/active').glob('scratch-cold-test*'): stale.unlink()      # only reached when a refusal failed: never leave a scratch session behind
src = (ROOT / 'scripts/state.py').read_text(); ok("cmd in ('objective', 'next')" in src and "put(body, 'Next step', next_step)" in src, 'state.py has the next subcommand')

# 1. learn.py --dry-run writes nothing and says "1 new retro"; handoff_check's learn check fails until learn.py really runs, then passes (scratch copy)
import importlib.util, hashlib
spec = importlib.util.spec_from_file_location('hc', ROOT / 'scripts/handoff_check.py'); hc = importlib.util.module_from_spec(spec); spec.loader.exec_module(hc)
S = pathlib.Path(tempfile.mkdtemp()) / 'r'
try:
    for d in ('scripts', 'learning', 'memory', 'evals', '.claude', 'channel', 'ops'): shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'content').mkdir(); (S / 'tests').mkdir()
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    (S / 'learning/processed.txt').write_text(''); (S / 'learning/RESOLVED.md').write_text('# Resolved\n'); (S / 'memory/CORRECTIONS.md').write_text('# Corrections\n')
    py = lambda *a, inp=None: subprocess.run([sys.executable, *a], cwd=S, capture_output=True, text=True, input=inp)
    py('scripts/learn.py')       # settle the scratch copy first
    snap = lambda: {str(x.relative_to(S)): hashlib.md5(x.read_bytes()).hexdigest() for x in S.rglob('*') if x.is_file() and '__pycache__' not in str(x)}
    ok(hc.check_learn(S)[0] is True, 'scratch: a settled copy passes the learn check')
    r = py('scripts/retro.py', '--json-file', '-', inp=json.dumps(dict(task='t', outcome='success', day='2026-12-17', gotchas=['A cold start must only read, never write learning files twice over.'])))
    before = snap(); r = py('scripts/learn.py', '--dry-run'); after = snap()
    ok(before == after, 'learn.py --dry-run wrote no file')
    ok('1 new retro' in r.stdout, f'dry run reports the unprocessed retro ({r.stdout[:80]!r})')
    ok(hc.check_learn(S)[0] is False, 'handoff_check learn FAILS with an unprocessed retro')
    py('scripts/learn.py')
    ok(hc.check_learn(S)[0] is True, 'handoff_check learn passes once learn.py has run')
    r = py('scripts/learn.py', '--dry-run'); ok('changed: nothing' in r.stdout or 'changed: learning/' in r.stdout and 'memory' not in r.stdout, 'after learn.py a dry run changes no tracked file')
finally: shutil.rmtree(S.parent, ignore_errors=True)

# 1/5. rules --full and brief example
r = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'stage', 'voice', '--full'], capture_output=True, text=True, cwd=ROOT)
ok(r.returncode == 0 and 'Full text' in r.stdout and len(r.stdout) > 2 * len(subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'stage', 'voice'], capture_output=True, text=True, cwd=ROOT).stdout) * 0.9, 'rules.py stage --full prints the whole rules')
ok('youtube-studio-media' in (ROOT / 'projects/youtube-studio/RUNBOOK.md').read_text() and 'key_handoff_mint' in (ROOT / 'projects/youtube-studio/RUNBOOK.md').read_text(), 'RUNBOOK says how to fetch media and how the key comes back without asking Albert')
print('cold-start fixes test: all good' if not fails else f'{len(fails)} failure(s)'); sys.exit(1 if fails else 0)

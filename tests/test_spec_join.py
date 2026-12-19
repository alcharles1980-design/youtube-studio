"""scripts/spec_join.py (19 Dec 2026, parallel picture parts): a real picture plan (the NVIDIA video's 73 entries) split into two parts and joined
again must give back exactly the same SPEC; a bad part (wrong count, gap, overlap, a name without its _pNN_ prefix, a spec import, more steps than
sentences, a missing background) is refused with a message that names it; a joined spec.py is never joined twice; contract_check FAILs PICTURES
while a part file is left unjoined. (The `stills` command films with Chrome and is exercised by hand: python3 scripts/spec_join.py stills ...)"""
import json, pathlib, runpy, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
TOOL = ROOT / 'scripts/spec_join.py'
fails = []
def ok(c, m):
    if not c: fails.append(m)
def run(*a): return subprocess.run([sys.executable, str(TOOL), *map(str, a)], capture_output=True, text=True, timeout=300)


def fresh():
    t = pathlib.Path(tempfile.mkdtemp()); v = t / 'content' / 'x'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'voice').mkdir()
    for f in ('script.md', 'claims.yaml'): shutil.copy(SRC / f, v / f)
    shutil.copy(SRC / 'voice/lines.json', v / 'voice/lines.json')
    (v / 'research/data').mkdir(parents=True); shutil.copy(SRC / 'research/data/edgar_NVDA.csv', v / 'research/data/edgar_NVDA.csv')   # the NVIDIA header reads it
    for b in (SRC / 'visuals/backgrounds').glob('*.jpg'): (v / 'visuals/backgrounds' / b.name).write_bytes(b'')     # names only: the checks read names
    text = (SRC / 'visuals/spec.py').read_text()
    head = text[:text.index('\nSPEC = [') + 1]
    (v / 'visuals/spec.py').write_text(head + 'def build_spec():\n    return []\nSPEC = build_spec()\n')
    return t, v


orig = runpy.run_path(str(SRC / 'visuals/spec.py')); SPEC, H = orig['SPEC'], orig['HOOK_PARAGRAPHS']; N = len(SPEC); K = 30
def write_part(v, nn, name, a, b, ents=None, extra=''):
    ents = SPEC[a:b + 1] if ents is None else ents
    (v / 'visuals/parts').mkdir(exist_ok=True)
    (v / 'visuals/parts' / f'{nn}_{name}.py').write_text(f'# part {nn}\n{extra}RANGE = ({a}, {b})\nENTRIES = [\n' + ''.join(f' {e!r},\n' for e in ents) + ']\n')


# ---- the round trip on real data
t, v = fresh()
r = run('status', v); ok(r.returncode == 0 and 'not joined yet' in r.stdout and f'{N} body paragraphs' in r.stdout, 'status before any part: ' + r.stdout + r.stderr)
write_part(v, '01', 'first', 0, K - 1); write_part(v, '02', 'second', K, N - 1)
r = run('check', v, '01'); ok(r.returncode == 0 and 'FAIL' not in r.stdout, 'a part cut from a passing video must pass its check: ' + (r.stdout + r.stderr)[-600:])
r = run('join', v, '--dry-run'); ok(r.returncode == 0 and 'DRY RUN' in r.stdout and (v / 'visuals/parts/01_first.py').exists(), 'a dry run must change nothing: ' + r.stdout + r.stderr)
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import contract_check
got = []; spoken, _, raw = contract_check.read_script(v / 'script.md'); contract_check.check_pictures(v, spoken, raw, lambda l, m: got.append((l, m)))
ok(any(l == 'FAIL' and 'still in parts' in m and 'spec_join.py join' in m for l, m in got), 'contract_check must FAIL PICTURES while parts are unjoined: ' + str(got[:3]))
r = run('join', v); ok(r.returncode == 0 and 'JOINED 2 parts' in r.stdout, 'join: ' + r.stdout + r.stderr)
j = runpy.run_path(str(v / 'visuals/spec.py'))
ok(repr(j['SPEC']) == repr(SPEC) and j['HOOK_PARAGRAPHS'] == H, 'the joined SPEC must equal the original plan exactly')
ok(not list((v / 'visuals/parts').glob('[0-9][0-9]_*.py')), 'the part files must be removed after the join')
got = []; contract_check.check_pictures(v, spoken, raw, lambda l, m: got.append((l, m)))
ok(not any('still in parts' in m for l, m in got) and any(l == 'PASS' and 'one picture-plan entry for each' in m for l, m in got), 'after the join PICTURES reads the whole plan: ' + str([x for x in got if x[0] == 'FAIL'][:3]))
r = run('join', v); ok(r.returncode == 2 and 'already joined' in r.stderr, 'a joined spec.py must never be joined twice: ' + r.stderr)
shutil.rmtree(t)

# ---- refusals, each with a message that names the problem
def refused(setup, want, cmd='join', part=None):
    t, v = fresh(); setup(v); r = run(cmd, v, *([part] if part else []))
    ok(r.returncode != 0 and want in (r.stdout + r.stderr), f'{want!r} expected from {cmd}: ' + (r.stdout + r.stderr)[-400:])
    ok((v / 'visuals/spec.py').read_text().count('build_spec') >= 1, 'a refused join must leave spec.py as it was')
    shutil.rmtree(t)
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1), write_part(v, '02', 'b', K + 2, N - 1)), 'a gap')
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1), write_part(v, '02', 'b', K - 2, N - 1, SPEC[K - 2:])), 'an overlap')
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1),), 'a part is missing')
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1, SPEC[0:K - 1]), write_part(v, '02', 'b', K, N - 1)), f'{K - 1} entries for RANGE (0, {K - 1})')
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1), write_part(v, '02', 'b', K, N - 1, extra='helper = 1\n')), '_p02_')
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1, extra='from spec import *\n'), write_part(v, '02', 'b', K, N - 1)), 'import line')
many = [dict(e, steps=e['steps'] + [[]] * 9) if i == 3 else e for i, e in enumerate(SPEC[:K])]
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1, many), write_part(v, '02', 'b', K, N - 1)), 'the extra steps are never shown', 'check', '01')
few = [dict(e, steps=e['steps'][:-1]) if i == 4 and len(e['steps']) > 1 else e for i, e in enumerate(SPEC[:K])]
if few != SPEC[:K]: refused(lambda v: (write_part(v, '01', 'a', 0, K - 1, few), write_part(v, '02', 'b', K, N - 1)), 'one step per sentence', 'join')
nobg = [dict(e, bg='no_such_picture') if i == 2 else e for i, e in enumerate(SPEC[:K])]
refused(lambda v: (write_part(v, '01', 'a', 0, K - 1, nobg), write_part(v, '02', 'b', K, N - 1)), 'no_such_picture')
refused(lambda v: None, 'no part files', 'join')
# a line of code after the point where the parts begin would be dropped by a join: refused with its line number
def after_cut(v):
    write_part(v, '01', 'a', 0, K - 1); write_part(v, '02', 'b', K, N - 1)
    sp = v / 'visuals/spec.py'; sp.write_text(sp.read_text() + 'EXTRA = 1\n')
refused(after_cut, 'a join would drop it')
# the join writes files only, never the git index other agents share (review of 19 Dec 2026, finding 4)
t2, v2 = fresh(); write_part(v2, '01', 'a', 0, K - 1); write_part(v2, '02', 'b', K, N - 1)
g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=t2, capture_output=True, text=True)
g('init', '-q'); g('add', '-A'); g('commit', '-qm', 'parts')
r = run('join', v2); staged = g('diff', '--cached', '--name-only').stdout.strip()
ok(r.returncode == 0 and staged == '' and not list((v2 / 'visuals/parts').glob('0*.py')) and 'step_done.sh' in r.stdout,
   'join must remove the part files without staging anything, and print the step_done command: ' + repr(staged) + (r.stdout + r.stderr)[-200:])
shutil.rmtree(t2)

if fails:
    print('spec_join test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('spec_join test: all good')

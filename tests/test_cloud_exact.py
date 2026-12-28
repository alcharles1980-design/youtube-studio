"""The cloud gate's core, the rest of what decides (fix round 4, second break run): what CI is copied from, which commit and branch a job clones, what the job runs, step by
step and argument by argument, and what a person is told. Every expected value is written out HERE. NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_exact.py"""
import contextlib, hashlib, importlib.util, io, json, os, pathlib, signal, subprocess, sys, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import ROOT, expect, git, tmp

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
NS = types.SimpleNamespace
S = 'a1b2c3d4e5f6' + '0' * 28


def eq(got, want, what):
    expect(got == want, f'{what}:\n   got  {got!r}\n   want {want!r}')


def said_by(f, *a):
    """-> the value, or ('refused', message)"""
    try: return f(*a)
    except cc.NoVerdict as e: return ('refused', str(e))


def runner():
    spec = importlib.util.spec_from_file_location('run_check_exact', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


# ---------- what is copied from CI ----------
LONG = 'echo ' + 'x' * 70
SHARD = 'CHECK_REPO_SHARD="$SHARD/$SHARDS" python3 tests/check_repo.py'


def wf(*steps, job=None, top=None, **more):
    j = dict({'runs-on': 'ubuntu-latest', 'steps': list(steps)}, **(job or {}))
    return dict({'jobs': {'test': j}}, **(top or {}), **more)


def shard_wf(env=None, count=2, matrix=None, cmd=SHARD):
    return wf(dict(run=cmd, env=env if env is not None else {'SHARD': 'x'}), job={'strategy': {'matrix': {'shard': matrix or [1, 2]}}}, top={'env': {'SHARDS': count}})


def plan_of(workflow, team=None, gone=()):
    import yaml
    files = {'.github/workflows/validate.yml': yaml.safe_dump(workflow), '.agent-team.yaml': yaml.safe_dump(team if team is not None else {})}
    def fake(*a):
        sha, path = a[1].split(':', 1); ok = a[0] == 'show' and sha == S and path not in gone
        return NS(returncode=0 if ok else 1, stdout=files.get(path, '') if ok else '', stderr='')
    with fx.patched(cc, git=fake): return said_by(cc.ci_plan, S)


HEAD = 'REFUSED: .github/workflows/validate.yml '
TAIL = ', which the cloud job does not reproduce. Teach pipeline/cloud_checks.py (ci_plan) first. Nothing was launched.'


def test_what_is_copied_from_ci():
    run = lambda c, **k: dict(run=c, **k)
    steps = [run('pip install a'), run('  sudo apt-get update && sudo apt-get install -y b  '), run('pip3 install c'), run('echo one'), run('echo one'), dict(uses='actions/checkout@v4', name='n', id='i'),
             {'uses': 'gitleaks/gitleaks-action@v2', 'with': {}}, dict(uses='actions/upload-artifact@v4'), dict(uses='actions/cache@v4', **{'with': {'path': '~/.cache/ys-apt'}}), run(cc.APT_CACHE_ID)]
    allowed = {'runs-on': 'ubuntu-26.04', 'permissions': {}, 'name': 'n', 'timeout-minutes': 5, 'env': {'SHARD': 1, 'SHARDS': 2}, 'needs': [], 'strategy': {}}
    installs = ['pip install a', 'sudo apt-get update && sudo apt-get install -y b', 'pip3 install c']
    eq(plan_of(wf(*steps, job=allowed, top={'env': {'SHARD': 1, 'SHARDS': 1}}), {'ci_setup': ' echo own \n'}), (installs + ['echo own'], installs + ['echo one'], None), 'the whole plan')
    eq(plan_of(wf(run('echo one'))), ([], ['echo one'], None), 'no setup of its own')
    eq(plan_of(shard_wf(), {'ci_setup': 'own'}), (['own'], ['bash scripts/repo_ci.sh'], dict(cmd=SHARD, shards=2, setup=[])), 'the sharded step')
    two = shard_wf(); two['jobs']['test']['steps'].insert(0, run('pip install z'))
    eq(plan_of(two)[2], dict(cmd=SHARD, shards=2, setup=['pip install z']), 'the sharded step takes the installs before it')
    other = wf(run('bash scripts/repo_ci.sh')); eq(plan_of(other), ([], ['bash scripts/repo_ci.sh'], None), 'a repo check that is not split')
    gate = {'runs-on': 'x', 'steps': [dict(uses='actions/download-artifact@v4'), run(' python3 scripts/ci_shards.py verify s \n'), run(LONG, env={'R': "${{ needs.*.result }}"})]}
    w = wf(run('echo one')); w['jobs']['test2'] = gate; w['jobs'] = dict(gate=gate, **w['jobs']); eq(plan_of(w), ([], ['echo one'], None), 'the job that gathers the shards is not repeated')
    gate2 = dict(gate, steps=gate['steps'] + [run(LONG)]); w = wf(run('echo one')); w['jobs']['gather'] = gate2
    eq(plan_of(w), ('refused', f'{HEAD}job gather gathers the artifacts and also runs {LONG[:60]!r}{TAIL}'), 'the gathering job runs more')
    for chained in ('python3 scripts/ci_shards.py verify s && echo', 'python3 scripts/ci_shards.py verify s; echo'):
        w = wf(run('echo one')); w['jobs']['gather'] = dict(gate, steps=[gate['steps'][0], run(chained)]); got = plan_of(w); expect(got[0] == 'refused', f'{chained}: {got}')
    no = lambda w, why, what: eq(plan_of(w), ('refused', HEAD + why + TAIL), what)
    no(wf(top={'env': {'B': 1, 'A': 2, 'SHARD': 3}}), 'sets env A, B on the workflow', 'workflow env')
    no(wf(job={'env': {'A': 1}}), 'sets env A on job test', 'job env')
    no(wf(run(LONG, env={'A': 1, 'SHARD': 1})), f"sets env A on the step {LONG[:60]!r}", 'step env')
    no(wf(top={'defaults': {}}), 'has workflow-level defaults (shell or working directory)', 'defaults')
    no(wf(job={'runs-on': 'windows'}), "job test runs on 'windows' (the job here is ubuntu:26.04)", 'runner')
    no(wf(job={'services': 1, 'container': 2}), 'job test has container, services', 'job keys')
    no(wf({'run': 'a', 'if': 1, 'shell': 2}), 'has a step with if, shell', 'step keys')
    no(wf(dict(uses='other/thing@v1')), 'uses other/thing@v1', 'action')
    no(wf(dict(uses='actions/cache@v4', **{'with': {'path': 'elsewhere'}})), 'uses actions/cache@v4', 'another cache')
    no(wf(dict(uses='actions/cache@v4')), 'uses actions/cache@v4', 'a cache with no path')
    no(wf(run(cc.APT_CACHE_ID, env={'SHARD': 1})), f'has a step that hands values to later steps {cc.APT_CACHE_ID[:60]!r}', 'the cache id with an env')
    for c in (LONG + ' >> $GITHUB_ENV', LONG + ' >> ${GITHUB_PATH}', LONG + ' >> "$GITHUB_OUTPUT"'):
        no(wf(run(c)), f'has a step that hands values to later steps {c[:60]!r}', c)
    for c in (LONG + ' ${{ x }}', LONG + ' $SHARD', LONG + ' ${SHARDS}'):
        no(wf(run(c)), f'has an expression in the step {c[:60]!r}', c)
    split = 'splits the repo check in a way this does not know (job test: env SHARD, SHARDS and the matrix 1..SHARDS are expected)'
    no(shard_wf(env={}), split, 'no env'); no(shard_wf(env={'SHARD': 1, 'SHARDS': 2}), split, 'more env'); no(shard_wf(cmd=SHARD + ' ${{ x }}'), split, 'an expression')
    no(shard_wf(count='2'), split, 'a count that is text'); no(shard_wf(matrix=[1, 2, 3]), split, 'a matrix that does not fit'); no(shard_wf(matrix=[1]), split, 'a short matrix'); no(shard_wf(matrix=[0, 1]), split, 'from 0')
    bare = shard_wf(); del bare['jobs']['test']['strategy']; no(bare, split, 'no matrix')
    for gone in ('.github/workflows/validate.yml', '.agent-team.yaml'):
        eq(plan_of(wf(run('a')), gone=(gone,)), ('refused', f'{gone} is not in commit {S[:12]}: nothing to copy CI from. Nothing was launched.'), gone)


def test_what_is_copied_from_ci_when_parts_are_left_out():
    run = lambda c, **k: dict(run=c, **k)
    eq(plan_of(wf(run('a')), team=''), ([], ['a'], None), 'a team file that says nothing')
    w = wf(run('a')); w['jobs']['none'] = {'runs-on': 'ubuntu-latest'}; eq(plan_of(w), ([], ['a'], None), 'a job with no steps')
    eq(plan_of(wf(run('echo "$CHECK_REPO_SHARD_OUT"'))), ([], ['echo "$CHECK_REPO_SHARD_OUT"'], None), 'the name alone is no repo check')
    eq(plan_of(wf(dict(uses='other/thing@v1', **{'with': {'path': '~/.cache/ys-apt'}}))), ('refused', HEAD + 'uses other/thing@v1' + TAIL), "another action with the cache's path")
    split = HEAD + 'splits the repo check in a way this does not know (job test: env SHARD, SHARDS and the matrix 1..SHARDS are expected)' + TAIL
    w = shard_wf(); del w['env']; eq(plan_of(w), ('refused', split), 'no SHARDS at all')
    w = shard_wf(); del w['jobs']['test']['steps'][0]['env']; eq(plan_of(w), ('refused', split), 'a split step with no env')
    eq(plan_of(wf(run('a'), top={'env': {'A': 1, 'SHARD': 1, 'SHARDS': 2}})), ('refused', HEAD + 'sets env A on the workflow' + TAIL), 'only the unknown ones are named')
    every = dict(name='n', run='a', uses='u', env={}, id='i', **{'with': {}, 'if': 1})
    eq(plan_of(wf(every)), ('refused', HEAD + 'has a step with if' + TAIL), 'only the unknown keys are named')


# ---------- which commit, branch and address the job clones ----------
def git_stub(answers, log):
    def fake(*a):
        log.append(a); r = answers(a)
        return r if isinstance(r, NS) else NS(returncode=0 if r is not None else 1, stdout=r or '', stderr='')
    return fake


def test_the_branches_of_origin_that_hold_a_commit():
    t = {n: n * 40 for n in 'abcd'}; log = []
    def heads(pairs): return ''.join(f'{tip}\trefs/heads/{b}\n' for b, tip in pairs) + '\n'
    with fx.patched(cc, git=git_stub(lambda a: heads([('x/one', S), ('two', t['b']), ('three', S)]), log)):
        eq(cc.origin_heads_with(S), ['x/one', 'three'], 'tips that are the commit'); eq(log, [('ls-remote', '--heads', 'origin')], 'nothing else is asked')
    have = {t['a'], t['b']}; log.clear()
    def answers(a):
        if a[0] == 'ls-remote': return heads([('yes', t['a']), ('no', t['b']), ('far', t['c']), ('gone', t['d'])])
        if a[0] == 'cat-file': return '' if a[2][:40] in have else None
        if a[0] == 'fetch': have.add(t['c']); return ''
        return '' if a[3] in (t['a'], t['c']) else None
    with fx.patched(cc, git=git_stub(answers, log)): eq(cc.origin_heads_with(S), ['yes', 'far'], 'branches that contain it')
    eq([a for a in log if a[0] == 'fetch'], [('fetch', '-q', '--no-tags', 'origin', 'refs/heads/far', 'refs/heads/gone')], 'what is fetched')
    eq([a for a in log if a[0] == 'merge-base'], [('merge-base', '--is-ancestor', S, t[x]) for x in 'abc'], 'ancestry is asked of the tips that are here')
    eq([a for a in log if a[0] == 'cat-file'][:4], [('cat-file', '-e', t[x] + '^{commit}') for x in 'abcd'], 'what is here')
    log.clear(); have.update(t.values())
    with fx.patched(cc, git=git_stub(answers, log)): cc.origin_heads_with(S)
    expect(not [a for a in log if a[0] == 'fetch'], f'nothing to fetch: {log}')
    with fx.patched(cc, git=lambda *a: NS(returncode=2, stdout='', stderr='  ' + 'e' * 300 + 'END  ')):
        eq(said_by(cc.origin_heads_with, S), ('refused', 'origin could not be asked (git ls-remote): ' + 'e' * 197 + 'END Nothing was launched.'), 'origin cannot be asked')


def test_what_is_known_of_a_pushed_commit():
    log = []
    def answers(mine, url, sha=S + '\n'):
        def f(a):
            if a[:2] == ('rev-parse', '--verify'): return sha
            if a[0] == 'rev-parse': return mine + '\n'
            return url + '\n'
        return f
    def pushed(on, mine='work', url='https://github.com/o/r.git', sha=S + '\n'):
        log.clear()
        with fx.patched(cc, git=git_stub(answers(mine, url, sha), log), origin_heads_with=lambda s: on if s == S else []): return said_by(cc.pushed_commit, 'REF')
    eq(pushed(['main', 'work']), (S, 'work', 'https://github.com/o/r.git'), 'my own branch first')
    eq(log, [('rev-parse', '--verify', 'REF^{commit}'), ('rev-parse', '--abbrev-ref', 'HEAD'), ('remote', 'get-url', 'origin')], 'what git is asked')
    eq(pushed(['z', 'main'])[1], 'main', 'then main'); eq(pushed(['a', 'main'])[1], 'main', 'main before an earlier name'); eq(pushed(['z', 'b'])[1], 'b', 'then the first by name')
    eq(pushed(['main'], url='git@github.com:o/r.git')[2], 'https://github.com/o/r.git', 'ssh address')
    eq(pushed(['main'], url='https://u:SECRET@github.com/o/r.git')[2], 'https://github.com/o/r.git', 'no secret')
    eq(pushed(['main'], url='https://example.invalid/git@github.com:x')[2], 'https://example.invalid/git@github.com:x', 'only at the start')
    eq(pushed([]), ('refused', f'commit {S[:12]} is on no origin branch: push it first (the job clones it from GitHub). Nothing was launched.'), 'not pushed')
    eq(pushed(['main'], sha=None), ('refused', "no commit 'REF' here"), 'no such commit')


def test_what_a_standalone_command_may_name():
    log = []; have = {'tests/test_a.py', 'tests/test_b.py', 'tests/sub/test_c.py', 'tests/test_d.txt', 'tests/helper.py', 'content/v-1.x/visuals/media_manifest.json', 'content/bad name/visuals/media_manifest.json'}
    def plan(mode, targets):
        with fx.patched(cc, git=git_stub(lambda a: '' if a[2].startswith(S + ':') and a[2].split(':', 1)[1] in have else None, log)): return said_by(cc.plan, mode, targets, S)
    eq(plan('suite', []), ('suite', 'repo-checks', {}), 'suite')
    eq(plan('suite', ['x']), ('refused', 'suite takes no target'), 'suite with a target')
    h = hashlib.sha256(b'tests/test_a.py\ntests/test_b.py').hexdigest()[:8]
    log.clear(); eq(plan('tests', ['tests/test_b.py', 'tests/test_a.py', 'tests/test_b.py']), ('tests-' + h, 'repo-checks', {'files': ['tests/test_a.py', 'tests/test_b.py']}), 'tests')
    eq(log, [('cat-file', '-e', f'{S}:tests/test_a.py'), ('cat-file', '-e', f'{S}:tests/test_b.py')], 'each is looked up in the commit')
    eq(plan('tests', []), ('refused', 'name at least one tests/<file>.py'), 'no file')
    eq(plan('tests', ['tests/test_a.py', 'tests/test_none.py', 'tests/sub/test_c.py', 'tests/test_d.txt', 'tests/helper.py']), ('refused', f'not a test file of commit {S[:12]}: tests/helper.py, tests/sub/test_c.py, tests/test_d.txt, tests/test_none.py'), 'bad files')
    eq(plan('pictures', ['content/v-1.x']), ('pictures-v-1.x', 'v-1.x', {'video': 'v-1.x'}), 'pictures')
    eq(plan('pictures', ['content/v-1.x/']), ('pictures-v-1.x', 'v-1.x', {'video': 'v-1.x'}), 'a slash after it')
    for bad in ([], ['content/a', 'content/b']): eq(plan('pictures', bad), ('refused', 'pictures takes one content/<folder>'), f'{bad}')
    for name in ('none', 'bad name'):
        eq(plan('pictures', [f'content/{name}']), ('refused', f'content/{name}/visuals/media_manifest.json is not in commit {S[:12]}: the job could not fetch the pictures'), name)
    with fx.patched(cc, git=git_stub(lambda a: 'tests/test_b.py\ntests/test_a.py\ntests/test_c.sh\ntests/x_test_d.py\ntests/test_.py\ntests/sub/test_e.py\n' if a == ('ls-tree', '--name-only', S, 'tests/') else None, [])):
        eq(cc.files_at(S), ['tests/test_.py', 'tests/test_a.py', 'tests/test_b.py'], 'the test files of a commit')


def test_the_jobs_a_suite_is_made_of():
    other = ['pip install a', 'echo step']; split = dict(cmd='SPLIT', shards=3, setup=['pip install a'])
    def jobs(n=0, s=split, sha=S):
        with fx.patched(cc, ci_plan=lambda x: ([], other + ['bash scripts/repo_ci.sh', 'python3 tests/check_repo.py --x'], s) if x == sha else 1 / 0), fx.patched(cc.ci_shards, ALONE=('one', 'two')):
            return said_by(cc.shard_jobs, sha, n)
    base = dict(user='runner', setup=['pip install a'])
    parts = [dict(base, steps=other)] + [dict(base, run='SPLIT', shard=i, of=3) for i in (1, 2, 3)]
    eq(jobs(), [dict(check=f'suite-{i}of4', part=p, key_part=dict(p, shard_job=f'suite-{i}of4'), mode='suite' if i == 1 else 'shard') for i, p in enumerate(parts, 1)], 'as CI splits it')
    eq([(j['check'], j['part'].get('of')) for j in jobs(5)], [(f'suite-{i}of5', None if i == 1 else 4) for i in range(1, 6)], 'as many as asked')
    eq(len(jobs(4)), 4, 'the smallest split')
    for n, shown in ((3, 3), (2, 2)):
        eq(jobs(n), ('refused', f"--shards {shown}: 1, or at least 4 (one job for CI's other steps, one for each file that runs alone, one for the rest)"), f'{n} jobs')
    eq(jobs(0, None), ('refused', 'REFUSED: validate.yml at this commit has no sharded repo check step to split. Use --shards 1. Nothing was launched.'), 'no split step')


# ---------- small words that carry a verdict or a next step ----------
def test_the_lines_and_names_that_are_passed_on():
    eq(cc.said('a. Nothing was launched.\nNothing was uploaded or launched.'), 'a. That job was not launched. / That job was not launched.', 'said')
    eq(cc.why_of(OSError('x' * 500)), 'OSError: ' + 'x' * 400, 'why_of')
    with fx.patched(cc, cost=lambda seen: (1.5, 0.25, 3, False)): eq(cc.cost_text({}), '3 jobs; cost: estimated $1.5000, actual $0.2500', 'cost')
    with fx.patched(cc, cost=lambda seen: (1.5, 0.25, 3, True)): eq(cc.cost_text({}), '3 jobs; cost: estimated $1.5000, actual so far $0.2500', 'cost to come')
    for e in (OSError('x'), SystemExit('x')):
        def boom(seen, e=e): raise e
        with fx.patched(cc, cost=boom): eq(cc.cost_text({}), f'cost not known ({type(e).__name__})', 'no cost')
    got = []
    with fx.patched(sys.modules['huggingface_hub'], hf_hub_download=lambda *a, **k: got.append((a, k)) or '/x/y'):
        eq(cc.download('runs/t.json'), pathlib.Path('/x/y'), 'download')
    eq(got, [(('Greattests/youtube-studio-media', 'runs/t.json'), dict(repo_type='dataset', local_dir=str(cc.ROOT / 'WORK/cloud_checks')))], 'what is downloaded')
    with fx.patched(cc, git=lambda *a: NS(returncode=1, stdout='', stderr='y' * 300 + 'END')):
        eq(said_by(cg.git_out, 'diff', 'z' * 100), ('refused', 'git ' + ('diff ' + 'z' * 100)[:80] + ' failed: ' + 'y' * 197 + 'END This run launched nothing.'), 'git_out')


def test_what_is_said_of_one_slot():
    slot = dict(check='c'); j = lambda tag, state, **k: NS(**dict(dict(tag=tag, state=state, reds=[], res=None, rec=None, notes=[], began='unread', hub='ended', job_id=tag), **k))
    step = lambda n, ok=False, **k: dict(name=n, ok=ok, **k)
    res = dict(error='Boom', steps=[step('s0', True), step('s1', none='cut short'), step('s2', failing=['l%d' % i for i in range(35)]), step('s3', failing=['y' * 400])])
    jobs = [j('t1', 'GREEN', notes=['n1'], reds=[['never', 1, ['x']]]), j('t2', 'UNPROVEN', reds=[[f'r{i}', 7, [] if i == 0 else ['first', 'z' * 300]] for i in range(10)], res=res,
              notes=['the start marker could not be read (x)'], rec=dict(accepted_lost=dict(check='c', stage='ERROR', message='m', when='W', why='because'))),
            j('t3', 'BROKEN', notes=['the start marker could not be read (y)'], res=dict(steps=[step('fine', True, failing=['not to be said'])])), j('t4', 'BROKEN', res={'error': ''})]
    want = ['  c: UNPROVEN (t1 GREEN, t2 UNPROVEN, t3 BROKEN, t4 BROKEN); next: it may have been red: run the same command again later; if it stays so: --accept-lost t2 "why"', '      a fault',
            '      t1: n1', '      t2: the start marker could not be read (x)', '      t2: the start marker could not be read: run again first', '      RED r0: exit 7']
    want += [f'      RED r{i}: ' + 'z' * 200 for i in range(1, 8)] + ['      Boom', '      NONE s1: cut short', '      FAIL s2']
    want += [f'        l{i}' for i in range(5, 35)] + ['      FAIL s3', '        ' + 'y' * 300, "      ACCEPTED AS LOST: run t2 (c), hub stage ERROR, hub message 'm'; reason given W: because", '      t3: the start marker could not be read (y)']
    eq(cc.slot_lines(S, slot, NS(state='UNPROVEN', jobs=jobs, faults=['a fault'])), want, 'the report of a slot')
    eq(cc.slot_lines(S, slot, NS(state='GREEN', jobs=[j('t', 'GREEN')], faults=[])), ['  c: GREEN (t GREEN)'], 'a green slot')
    eq(cc.slot_lines(S, slot, NS(state='ABSENT', jobs=[], faults=[])), ['  c: ABSENT; next: no job: run the same command once the printed reason is gone'], 'no job')


# ---------- the gate's report ----------
def report(code, why, slots, seen, reds=None, faults=(), notes=(), files=('tests/test_a.py', 'tests/test_b.sh'), times=2):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), fx.patched(cc, cost_text=lambda s: 'COST', slot_lines=lambda sha, s, x: [f"  SLOT {s['check']} of {sha[:4]}"]):
        cg.report(S, dict(base='b' * 40, files=list(files), times=times), slots, seen, reds or {}, list(faults), list(notes), why, code)
    d = cc.ROOT / 'WORK/cloud_gate' / S
    return out.getvalue().replace(str(d), 'OUT').split('\n')[:-1], json.loads((d / 'gate.json').read_text()), (d / 'repeat.txt').read_text(), (d / 'gate.json').read_text()


def test_the_gates_report_line_by_line():
    st = lambda n, **k: dict(dict(name=n, ok=True, rc=0, seconds=1.0, failing=[]), **k)
    job = lambda state, res=None, rec=None, notes=(): NS(state=state, hub='running' if state == 'RUNNING' else 'ended', res=res, rec=rec, notes=list(notes), tag='tg')
    seen_of = lambda **k: {n: NS(state=v[0], jobs=list(v[1:]), faults=[]) for n, v in k.items()}
    lost = dict(check='s2', stage='ERROR', message='m', when='W', why='y')
    files = [f'tests/test_{i}.py' for i in range(1, 7)]
    slots = [dict(check='s1', label='a'), dict(check='s2', label='a'), dict(check='r', label='d', steps=[1], spec=dict(files=files))]
    steps = [st(f'{files[0]} #1'), st(f'{files[0]} #2')] + [st(f'{f} #{i}', ok=False, rc=1) for f in files[1:] for i in (1, 2)]
    seen = seen_of(s1=('GREEN', job('GREEN', dict(seconds=120.0))), s2=('GREEN', job('GREEN', dict(seconds=600.0), dict(accepted_lost=lost))), r=('GREEN', job('GREEN', dict(steps=steps))))
    accepted = "ACCEPTED AS LOST: run tg (s2), hub stage ERROR, hub message 'm'; reason given W: y"
    fails = [f'FAILS {f}: 2 runs, 1 / 1 / 1 s (fastest / median / slowest), 2 of 2 red' for f in files[1:]]
    detail_d = '1 GREEN; ' + '; '.join(fails[:4]) + '; and 1 more; NOT COVERED (changed, not repeated): tests/test_b.sh'
    reds = {'s9': [['n%d' % i, i, [] if i == 0 else ['first', 'z' * 300]] for i in range(5)]}
    lines, g, txt, raw = report(1, None, slots, seen, reds=reds, faults=['F'], notes=['N'], files=files + ['tests/test_b.sh'])
    want = [f'CLOUD GATE FAIL: commit {S[:12]} against bbbbbbbbbbbb (7 files changed)', '  a  NO VERDICT  10.0 min   2 slots  full test suite: 2 GREEN', '  d  PASS               -   1 slots  new or changed test files: ' + detail_d,
            '  b  not built in this change (guard table: change request 173)', '  c  not built: forced failures of outside calls', '  e  not built: fresh clone', '  f  not built: static rules',
            f'  SLOT s2 of {S[:4]}', '  ' + accepted, '  RED s9: n0: exit 0'] + ['  RED s9: n%d: ' % i + 'z' * 200 for i in (1, 2)] + ['  N', '  F', '  COST; files: OUT', '  FAIL stays for this commit: fix it in a new commit.']
    eq(lines, want, 'a red commit')
    eq(g, dict(commit=S, base='b' * 40, verdict='FAIL', reds=reds, accepted_lost=[accepted], parts=[dict(part='a', what='full test suite', state='NO VERDICT', detail='2 GREEN', seconds=600.0),
                                                                                                    dict(part='d', what='new or changed test files', state='PASS', detail=detail_d, seconds=0)]), 'gate.json')
    expect(raw.startswith('{\n "commit"'), raw[:20])
    eq(txt.split('\n')[-2:], [fails[-1], ''], 'every file in repeat.txt'); eq(len(txt.split('\n')), 7, 'six lines')
    two = [dict(check='s1', label='a'), dict(check='s2', label='a')]
    lines, g, txt, _ = report(3, None, two, seen_of(s1=('RUNNING', job('RUNNING')), s2=('GREEN', job('GREEN', notes=['n']))), reds={'s2': [['r', 1, ['why']]]}, files=())
    eq(lines, [f'CLOUD GATE RUNNING: commit {S[:12]} against bbbbbbbbbbbb (0 files changed)', '  a  FAIL               -   2 slots  full test suite: 1 RUNNING, 1 GREEN', '  d  PASS               -   0 slots  new or changed test files: the diff adds or changes no test file'] +
               ['  b  not built in this change (guard table: change request 173)', '  c  not built: forced failures of outside calls', '  e  not built: fresh clone', '  f  not built: static rules',
                f'  SLOT s1 of {S[:4]}', f'  SLOT s2 of {S[:4]}', '  RED s2: r: why', '  COST; files: OUT', '  STILL RUNNING: run the same command again (without --again).'], 'still running')
    lines, *_ = report(1, None, two, seen_of(s1=('RUNNING', job('RUNNING')), s2=('GREEN',)))
    eq(lines[-1], '  FAIL stays for this commit: fix it in a new commit. Jobs still run: the same command collects them.', 'red with jobs out')
    for n, more in ((2, ''), (4, ''), (5, '; and 1 more'), (6, '; and 2 more')):
        fs = [f'tests/test_{i}.py' for i in range(n)]; bad = dict(steps=[st(f'{f} #{i}', ok=False, rc=1) for f in fs for i in (1, 2)])
        g = report(1, None, [dict(check='r', label='d', steps=[1], spec=dict(files=fs))], seen_of(r=('GREEN', job('GREEN', bad))), files=())[1]
        want = '1 GREEN; ' + '; '.join(f'FAILS {f}: 2 runs, 1 / 1 / 1 s (fastest / median / slowest), 2 of 2 red' for f in fs[:4]) + more
        eq(g['parts'][1]['detail'], want, f'{n} bad files')
    one = [dict(check='s1', label='a')]; green = seen_of(s1=('GREEN', job('GREEN')))
    eq(report(2, 'REASON', one, green)[0][-1], '  NO VERDICT: the next step is above (REASON)', 'not read in full')
    eq(report(2, None, one, green, faults=['F'])[0][-1], '  NO VERDICT: fix the cause in a new commit; this commit gets no verdict', 'coverage')
    eq(report(2, None, one, green)[0][-1], '  NO VERDICT: the next step of each slot is above', 'a slot open')
    lines, g, *_ = report(2, 'REASON', one, green); eq(g['parts'][0]['state'], 'NO VERDICT', 'a part of a commit not read in full is no pass')
    lines, g, *_ = report(0, None, one, green); eq((g['parts'][0]['state'], lines[-1]), ('PASS', '  COST; files: OUT'), 'a pass says nothing more')
    x = seen_of(s1=('GREEN', job('GREEN'))); x['s1'].faults = ['f']; eq(report(0, None, one, x)[0].count(f'  SLOT s1 of {S[:4]}'), 1, 'a slot with a fault is shown')


# ---------- the job: each command and each argument ----------
class Rec:
    """stands for Run: keeps every call"""
    def __init__(self, **env): self.calls, self.env, self.user, self.open = [], env, None, 0
    def must(self, cmd, **kv): self.calls.append(('must', cmd, kv)); return ''
    def say(self, text): pass
    def step(self, name, cmd, cwd, **kv): self.calls.append(('step', name, cmd, cwd, kv)); return True, ''


def test_the_job_made_into_the_runner():
    m = runner(); work = tmp('ys_exact_'); r = Rec(); m.ci_setup(r, {}, work, {'PATH': '/bin', 'KEEP': '1'}); venv = str(work / 'venv')
    eq(r.calls, [('must', 'apt-get update -qq && apt-get install -y -qq ' + ' '.join(m.RUNNER_APT) + ' >/dev/null', {'limit': 400}), ('must', [sys.executable, '-c', m.FETCH, m.NODE_URL, m.NODE_SHA, str(work), 'node.tar.xz'], {'limit': 180}),
                 ('must', [sys.executable, '-m', 'venv', venv], {})], 'the setup')
    eq(r.env, dict(PATH=f'{venv}/bin:{work}/node-v24.24.0-linux-x64/bin:/bin', KEEP='1', CI='true', LANG='C.UTF-8', RUNNER_TEMP=str(work / 'runner_temp'), CHECK_REPO_TEST_LIMIT='1800'), 'its environment')
    r = Rec(); m.ci_setup(r, {}, work, {}); eq(r.env['PATH'], f'{venv}/bin:{work}/node-v24.24.0-linux-x64/bin:', 'no PATH, and the folder is there already'); expect((work / 'runner_temp').is_dir(), 'the folder')
    r = Rec(A='1'); m.as_runner(r, {}, work); eq((r.calls, r.user, r.env), ([], None, {'A': '1'}), 'no user asked')
    r = Rec(A='1'); m.as_runner(r, {'user': 'runner'}, work)
    eq(r.calls, [('must', 'id runner >/dev/null 2>&1 || useradd -m -s /bin/bash runner', {}), ('must', f"echo 'runner ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/runner && chown -R runner:runner {work}", {})], 'the user')
    eq((r.user, r.env), ('runner', dict(A='1', HOME='/home/runner', USER='runner', LOGNAME='runner')), 'runs as it')


def suite(base_out, base_rc=0, parent_rc=0, commit='C'):
    m = runner(); work = tmp('ys_exact_'); repo = work / 'repo'; r = Rec(A='1'); r.user = 'u'; asked = []
    def run(argv, **kv):
        asked.append((argv, kv)); return NS(returncode=base_rc if 'merge-base' in argv else parent_rc, stdout=base_out)
    m.subprocess = NS(run=run); m.run_suite(r, repo, dict(commit=commit, steps=['pip install a\nb', 'sudo apt-get -y install c', 'pip3 install d', 'bash scripts/repo_ci.sh\nsecond', 'python3 tests/check_repo.py', 'echo ' + 'q' * 120]), work)
    return m, work, repo, r, asked


def test_the_suite_job_step_by_step():
    m, work, repo, r, asked = suite('BASE\n')
    env = dict(A='1', CHECK_REPO_SHARD_OUT=str(work / 'runner_temp/shard-all.json')); bash = lambda c: ['bash', '-e', '-c', c]; long = 'echo ' + 'q' * 120
    step = lambda name, c, **kv: ('step', name, bash(c), repo, kv)
    eq(r.calls, [('must', [sys.executable, '-c', m.FETCH, m.GITLEAKS_URL, m.GITLEAKS_SHA, str(work), 'gitleaks.tar.gz'], {'limit': 180})] + [('must', bash(c), dict(cwd=repo, user='u', limit=600)) for c in ('pip install a\nb', 'sudo apt-get -y install c', 'pip3 install d')] +
                [step('bash scripts/repo_ci.sh', 'bash scripts/repo_ci.sh\nsecond', limit=None, env=env, failing=m.repo_failures, repo_check=True),
                 step('python3 tests/check_repo.py', 'python3 tests/check_repo.py', limit=None, env=env, failing=m.repo_failures, repo_check=True),
                 step(long[:100], long, limit=1500, env=None, failing=m.repo_failures, repo_check=False),
                 ('step', 'gitleaks (secret scan)', [str(work / 'gitleaks'), 'git', '--no-banner', '--redact', '-v', '--log-opts=BASE..C', '.'], repo, dict(limit=1800))], 'the steps')
    say = ['git', '-c', 'safe.directory=*']
    eq(asked, [(say + ['merge-base', 'origin/main', 'C'], dict(cwd=repo, capture_output=True, text=True))], 'the base')
    scan = lambda r: r.calls[-1][2][-2]
    for base_out, rc, parent, want, what in (('C\n', 0, 0, 'C~1..C', 'a commit on main: what it brought in'), ('junk', 1, 0, 'C~1..C', 'no merge base'), ('C\n', 0, 1, 'C', 'a first commit'), ('', 0, 0, 'C~1..C', 'an empty answer')):
        m, work, repo, r, asked = suite(base_out, rc, parent); eq(scan(r), '--log-opts=' + want, what)
        eq(asked[1], (say + ['rev-parse', '-q', '--verify', 'C~1'], dict(cwd=repo, capture_output=True)), 'the parent is looked for')


def test_the_shard_job_and_its_report():
    m = runner(); work = tmp('ys_exact_'); r = Rec(A='1'); r.user = 'u'
    m.run_shard(r, work, dict(setup=['one', 'two'], shard=2, of=7, run='RUN'), work)
    eq(r.calls, [('must', ['bash', '-e', '-c', c], dict(cwd=work, user='u', limit=600)) for c in ('one', 'two')] + [('step', 'tests/check_repo.py, shard 2/7', ['bash', '-e', '-c', 'RUN'], work, dict(env=dict(A='1', SHARD='2', SHARDS='7'), failing=m.repo_failures, repo_check=True))], 'the shard')
    eq(m.report_of(work, {}), ('', {}), 'no report')
    (work / 'runner_temp').mkdir(); (work / 'runner_temp/shard-all.json').write_text(json.dumps(dict(shard='1/1', ran={'test_a.py': 3}))); (work / 'runner_temp/shard-2.json').write_text(json.dumps(dict(shard='2/7', ran={})))
    eq(m.report_of(work, {}), ('1/1', {'tests/test_a.py': 3}), 'the one-job report'); eq(m.report_of(work, {'shard': 2}), ('2/7', {}), "a shard's report")


def test_the_lines_a_red_step_keeps():
    m = runner()
    eq(m.tail('a\n\n  \nb\n'), ['a', 'b'], 'no blank lines')
    eq(m.tail('a\n\n  \n' + '\n'.join(map(str, range(40))) + '\n\n'), [str(i) for i in range(10, 40)], 'tail')
    eq(m.map_failures('\n'.join(['PACE FAIL x', 'INFO FAIL ' + 'y' * 400, 'ok', 'A FAIL no', 'OCR could not run', 'XY PASS (z): XY: skipped'] + [''] * 23 + ['AT FAIL', 'PAST FAIL'])),
       ['PACE FAIL x', ('INFO FAIL ' + 'y' * 400)[:300], 'OCR could not run', 'XY PASS (z): XY: skipped', 'AT FAIL'], 'the map')
    body = [f'f{i}' for i in range(90)]
    eq(m.repo_failures('\n'.join(['install', 'dur tests/a 1', 'bad one', '', 'bad two', 'tests run (3)', 'after'])), ['bad one', 'bad two'], 'between the times and the count')
    eq(m.repo_failures('\n'.join(body + ['tests run (0)'])), body[10:90], 'no test ran: the lines just above')
    eq(m.repo_failures('\n'.join(body[:5] + ['tests run (0)'])), body[:5], 'fewer than that')
    eq(m.repo_failures('\n'.join(['dur tests/a'] + body + ['tests run (1)'])), body[:80], 'at most 80')
    eq(m.repo_failures('x\ny'), ['x', 'y'], 'no count line: the tail')


def test_how_a_command_of_the_job_is_run():
    m = runner(); d = tmp('ys_exact_'); seen = []; killed = []
    class P:
        pid = 4321
        def __init__(self, cmd, **kv): seen.append((cmd, kv)); kv['stdout'].write('OUT\n'); self.hang = 'hang' in cmd; self.waits = []
        def wait(self, timeout=None):
            seen.append(('wait', timeout))
            if self.hang and timeout is not None: raise subprocess.TimeoutExpired('c', timeout)
            return 3
    def killpg(pid, sig):
        killed.append((pid, sig))
        if len(killed) > 1: raise ProcessLookupError()
    m.subprocess = NS(Popen=P, STDOUT=subprocess.STDOUT, TimeoutExpired=subprocess.TimeoutExpired); m.os = NS(killpg=killpg, unlink=os.unlink); m.time = NS(time=lambda: 1000.0)
    run = m.Run(d, 1500.0, {'E': '1'})
    with contextlib.redirect_stdout(io.StringIO()) as out:
        eq(run.sh(['a', 'b'], cwd=d), (3, 'OUT\n'), 'what comes back')
    cmd, kv = seen[0]; kv.pop('stdout')
    eq((cmd, kv), (['a', 'b'], dict(shell=False, cwd=d, stderr=subprocess.STDOUT, env={'E': '1'}, start_new_session=True)), 'how it is started')
    eq(seen[1], ('wait', 500.0), 'the time left is the limit'); eq(out.getvalue(), '$ a b\nOUT\n(exit 3)\n', 'what is said')
    eq((d / 'log.txt').read_text(), out.getvalue(), 'and logged')
    expect(not (d / 'log.txt.step').exists(), 'the step file is gone')
    seen.clear(); run.user = 'u'
    with contextlib.redirect_stdout(io.StringIO()): run.sh('s', env={'F': '2'}, limit=20, user='u')
    kv = seen[0][1]; eq((kv['shell'], kv['env'], kv['user'], kv['group'], kv['extra_groups']), (True, {'F': '2'}, 'u', 'u', []), 'a shell string, its own env and user'); eq(seen[1], ('wait', 20), 'its own limit')
    seen.clear()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        eq(run.sh('hang', limit=9000), (None, 'OUT\n'), 'stopped'); eq(run.sh('hang', limit=7), (None, 'OUT\n'), 'gone already')
    eq([x for x in seen if x[0] == 'wait'], [('wait', 500.0), ('wait', None), ('wait', 7), ('wait', None)], 'never past the deadline; the dead process is collected')
    eq(killed, [(4321, signal.SIGKILL)] * 2, 'the whole group'); expect(out.getvalue().startswith('$ hang\n'), 'a shell string is shown as it is'); expect('(STOPPED after 500 s)' in out.getvalue() and '(STOPPED after 7 s)' in out.getvalue(), out.getvalue())
    seen.clear(); m.time = NS(time=lambda: 9000.0)
    with contextlib.redirect_stdout(io.StringIO()): run.sh('x')
    eq(seen[1], ('wait', 1), 'past the deadline a second is left')
    calls = []; run.sh = lambda cmd, **kv: calls.append((cmd, kv)) or (run.rc, 'O')
    run.rc = 0; eq(run.must('c', cwd=d), 'O', 'must')
    for rc, cmd, shown in ((1, 'c' * 400, 'c' * 400), (None, ['a', 'b' * 400], 'a ' + 'b' * 400)):
        run.rc = rc
        try: run.must(cmd); got = 'passed'
        except RuntimeError as e: got = str(e)
        eq(got, f'setup step failed (exit {rc}): {shown}'[:300], 'a setup that fails')
    eq(calls[0], ('c', dict(cwd=d)), 'passed on')


def test_bytes_that_are_no_text_do_not_stop_the_job():
    m = runner(); d = tmp('ys_exact_'); run = m.Run(d, time.time() + 60, dict(os.environ))
    with contextlib.redirect_stdout(io.StringIO()):
        try: rc, out = run.sh(['printf', '\\377\\376']); run.log.write('\udcff'); run.log.flush()
        except Exception as e: rc, out = type(e).__name__, ''
    expect(rc == 0 and '\ufffd' in out, f'{rc} {out!r}')


def test_the_model_the_job_fetches_and_the_versions_it_tells():
    m = runner(); d = tmp('ys_exact_'); r = Rec(); m.clip_setup(r, d); eq(r.calls, [], 'a commit without the check')
    f = d / 'pipeline/qa/note_match.py'; f.parent.mkdir(parents=True); f.write_text('REV = "6b7c5237"'); short = Rec(); m.clip_setup(short, d); eq(len(short.calls), 2, 'the first eight characters are the pin')
    f.write_text('REV = "other"')
    try: m.clip_setup(r, d); got = ''
    except RuntimeError as e: got = str(e)
    eq((got, r.calls), ('note_match.py at this commit does not pin the approved CLIP revision 6b7c5237: nothing was downloaded', []), 'another revision')
    f.write_text('REV = "6b7c523703ae26e39be4b03774966f8571c7f523"'); m.clip_setup(r, d)
    eq(r.calls, [('must', [sys.executable, '-m', 'pip', 'install', '-q', 'onnxruntime==1.23.2', 'tokenizers==0.22.1'], {'limit': 300}),
                 ('must', [sys.executable, '-c', m.PRELOAD, 'Xenova/clip-vit-base-patch32', '6b7c523703ae26e39be4b03774966f8571c7f523', 'onnx/vision_model_quantized.onnx', 'onnx/text_model_quantized.onnx', 'tokenizer.json'], {'limit': 180})], 'the model')
    asked = []
    m.subprocess = NS(run=lambda c, **kv: asked.append((c, kv)) or NS(stdout=f' {c.split()[0]} 1\n{c.split()[0]} 2 \n')); m.platform = NS(python_version=lambda: 'P', machine=lambda: 'M', release=lambda: 'K'); m.os = NS(cpu_count=lambda: 8)
    apt = 'dpkg-query -W ca-certificates curl ffmpeg file fontconfig fonts-dejavu-core gh git jq openssh-client procps psmisc python3-pip python3-venv rsync sudo tesseract-ocr tzdata unzip wamerican wget xz-utils zip'
    eq(m.versions(NS(env={'E': 1})), dict(python='P', machine='M', cpus=8, kernel='K', ffmpeg='ffmpeg 1\nffmpeg 2', node='node 1\nnode 2', apt=['dpkg-query 1', 'dpkg-query 2'], pip=['python3 1', 'python3 2']), 'the versions')
    eq(asked, [(c, dict(shell=True, capture_output=True, text=True, env={'E': 1})) for c in ('ffmpeg -version | head -1', 'node --version', apt, 'python3 -m pip freeze')], 'how they are asked')


if __name__ == '__main__': fx.main(globals(), 'what CI, git, the job and the report are asked and answer, to the letter')

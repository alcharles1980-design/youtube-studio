"""Main's run after a merge may stand on the change request's run only for the very same tree (30 Dec 2026; scripts/ci_reuse.py, validate.yml).
Run: python3 tests/test_ci_reuse.py. Real git merges in a scratch repo; GitHub is a stand-in `gh` that serves the answers of one case."""
import copy, json, os, pathlib, subprocess, sys, tempfile
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {str(detail)[:400]}')
    print(('ok   ' if cond else 'FAIL ') + name)

tmp = tempfile.TemporaryDirectory(); T = pathlib.Path(tmp.name); R = T / 'repo'; R.mkdir()
def git(*a):
    return subprocess.run(['git', '-C', str(R), '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], check=True, capture_output=True, text=True).stdout.strip()
def commit(name):
    (R / name).write_text(name); git('add', '-A'); git('commit', '-qm', name); return git('rev-parse', 'HEAD')

os.environ['GIT_COMMITTER_DATE'] = os.environ['GIT_AUTHOR_DATE'] = '2026-12-30T10:00:00+00:00'
git('init', '-q', '-b', 'main'); commit('base')
git('switch', '-qc', 'work'); HEAD = commit('work')
git('switch', '-q', 'main'); git('merge', '-q', '--no-ff', 'work', '-m', 'merge'); MERGE = git('rev-parse', 'HEAD')
TREE = git('rev-parse', 'HEAD^{tree}')
git('switch', '-qc', 'moved', HEAD + '~1'); commit('main-moved'); git('merge', '-q', '--no-ff', 'work', '-m', 'merge'); OTHER = git('rev-parse', 'HEAD')      # main moved: another tree
git('switch', '-qc', 'direct', MERGE); DIRECT = commit('direct')

def merged(name, path, when='2026-12-30T11:00:00+00:00'):
    """a branch that changes `path`, merged into a copy of main's base at `when` -> (merge, head)"""
    git('switch', '-qc', name, HEAD + '~1'); (R / path).parent.mkdir(parents=True, exist_ok=True)
    git('switch', '-qc', name + '-b'); (R / path).parent.mkdir(parents=True, exist_ok=True); (R / path).write_text(name); git('add', '-A'); git('commit', '-qm', name); head = git('rev-parse', 'HEAD')
    git('switch', '-q', name)
    old = os.environ['GIT_COMMITTER_DATE']; os.environ['GIT_COMMITTER_DATE'] = when
    git('merge', '-q', '--no-ff', name + '-b', '-m', 'merge'); os.environ['GIT_COMMITTER_DATE'] = old
    return git('rev-parse', 'HEAD'), head

(T / 'gh').write_text('#!/usr/bin/env python3\nimport json, sys\nd = json.load(open(%r))\np = sys.argv[2]\n'
                      'k = "artifacts" if "/artifacts" in p else "pulls" if "/pulls" in p else "runs"\n'
                      'if d.get(k) is None: sys.exit("HTTP 500")\nopen(%r, "a").write(p + "\\n")\nprint(json.dumps(d[k]))\n' % (str(T / 'answers.json'), str(T / 'asked')))
os.chmod(T / 'gh', 0o755)

RUN = {'id': 7, 'path': '.github/workflows/validate.yml', 'event': 'pull_request', 'head_sha': HEAD, 'status': 'completed', 'conclusion': 'success',
       'head_repository': {'full_name': 'o/r'}}
def pull(merge=None, head=None, base='main', number=1):
    return {'number': number, 'base': {'ref': base}, 'head': {'sha': head or HEAD}, 'merge_commit_sha': merge or MERGE}
GOOD = {'pulls': [pull()], 'runs': {'total_count': 1, 'workflow_runs': [RUN]}, 'artifacts': {'total_count': 1, 'artifacts': [{'name': 'tested-tree-' + TREE, 'expired': False}]}}

def ask(at=MERGE, answers=GOOD, **env):
    git('checkout', '-qf', at)
    (T / 'answers.json').write_text(json.dumps(answers)); out = T / 'out'; out.write_text('')
    e = {**os.environ, 'PATH': f'{T}:{os.environ["PATH"]}', 'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF': 'refs/heads/main', 'GITHUB_RUN_ATTEMPT': '1',
         'GITHUB_REPOSITORY': 'o/r', 'GITHUB_SHA': at, 'GITHUB_OUTPUT': str(out),
         'TZ': 'XXX-13:30', **env}      # a machine whose own day turns between base and merge: the day is read in UTC
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/ci_reuse.py')], cwd=R, env=e, capture_output=True, text=True)
    return r.returncode, out.read_text(), r.stdout + r.stderr

def yes(name, **kw):
    got = ask(**kw); check(name, got[:2] == (0, 'reused=yes\n'), got)
def no(name, needle, **kw):
    got = ask(**kw); check(name, got[:2] == (0, 'reused=no\n') and needle in got[2], got)
def with_(part, **kw):
    a = copy.deepcopy(GOOD); a['runs' if part == 'run' else 'artifacts'][('workflow_runs' if part == 'run' else 'artifacts')][0].update(kw); return a

yes('the same tree, a green change-request run that recorded it: reused')
check('GitHub is asked for the merged head and for that run', f'head_sha={HEAD}' in (T / 'asked').read_text() and 'runs/7/artifacts' in (T / 'asked').read_text())
no('main moved, so the tree differs: everything runs', 'differs', at=OTHER)
no('a direct push (one parent): everything runs', 'parents', at=DIRECT)
no('a pull request run is never skipped', 'not a push to main', GITHUB_EVENT_NAME='pull_request')
no('a push elsewhere', 'not a push to main', GITHUB_REF='refs/heads/work')
no('re-run by hand runs everything', 'by hand', GITHUB_RUN_ATTEMPT='2')
no('the checkout is not the pushed commit', 'not the pushed commit', GITHUB_SHA=HEAD)
no('no run at all', 'no change-request run', answers={**GOOD, 'runs': {'total_count': 0, 'workflow_runs': []}})
no('a red run', 'failure', answers=with_('run', conclusion='failure'))
no('a run still going', 'in_progress', answers=with_('run', status='in_progress', conclusion=None))
no('an older green run does not outrank a newer red one', 'failure',
   answers={**GOOD, 'runs': {'total_count': 2, 'workflow_runs': [RUN, {**RUN, 'id': 9, 'conclusion': 'failure'}]}})
no('another workflow of that commit is no proof', 'no change-request run', answers=with_('run', path='.github/workflows/other.yml'))
no('a run that is not a change request', 'not a change-request run', answers=with_('run', event='push'))
no('a fork', 'not a change-request run of this repo', answers=with_('run', head_repository={'full_name': 'x/r'}))
no('a run of another commit', 'not a change-request run', answers=with_('run', head_sha=MERGE))
no('no record of the tested tree', 'did not record', answers={**GOOD, 'artifacts': {'total_count': 0, 'artifacts': []}})
no('the run tested another tree (main had moved when it ran)', 'did not record', answers=with_('art', name='tested-tree-' + '0' * 40))
no('an expired record', 'did not record', answers=with_('art', expired=True))
no('a cut list is not the list', 'more than one page', answers={**GOOD, 'runs': {'total_count': 101, 'workflow_runs': [RUN]}})
no('GitHub cannot be asked', 'could not be asked', answers={**GOOD, 'runs': None})
no('the artifacts cannot be asked', 'could not be asked', answers={**GOOD, 'artifacts': None})
no('the same head is also offered into another branch', 'base is not main', answers={**GOOD, 'pulls': [pull(), pull(base='evil', number=2, merge='0' * 40)]})
no('no change request was merged as this commit', 'no change request into main', answers={**GOOD, 'pulls': [pull(merge='0' * 40)]})
no('the change requests cannot be asked', 'could not be asked', answers={**GOOD, 'pulls': None})
for name_, path_ in (('wf', '.github/workflows/x.yml'), ('code', 'scripts/ci_reuse.py')):
    m_, h_ = merged(name_, path_)
    no(f'a merge that changes {path_} is tested on main again', 'changes the workflows', at=m_)
for name_, when_, want_ in (('nextday', '2026-12-31T00:05:00+00:00', 'no'), ('zone', '2026-12-31T01:00:00+02:00', 'yes')):
    m_, h_ = merged(name_, name_, when_)
    a_ = copy.deepcopy(GOOD); a_['pulls'] = [pull(m_, h_)]; a_['runs']['workflow_runs'][0]['head_sha'] = h_
    a_['artifacts']['artifacts'][0]['name'] = 'tested-tree-' + git('rev-parse', m_ + '^{tree}')
    if want_ == 'no': no('the first merge of a UTC day runs everything', 'first merge of a UTC day', at=m_, answers=a_)
    else: yes('the day is read in UTC, not in the committer\'s zone', at=m_, answers=a_)
no('a surprising answer', 'could not tell', answers={**GOOD, 'runs': {'message': 'Not Found'}})

# the workflow: what "reused" may switch off, and the gate script with it
wf = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text()); jobs = wf['jobs']
IF = "${{ !cancelled() && (github.event_name != 'push' || needs.reuse.outputs.reused != 'yes') }}"
check('only hooks and the shards can be left out, only on a push, and they run when "reuse" fails',
      {k: v.get('if') for k, v in jobs.items() if k != 'test' and 'if' in v} == {'hooks': IF, 'shard': IF}, {k: v.get('if') for k, v in jobs.items()})
check('the secret scan and lints run on every run', 'needs' not in jobs['static'])
gate = jobs['test']['steps'][0]
check('"reused" at the gate needs a push to main and the script\'s own yes',
      gate['env']['REUSED'] == "${{ github.event_name == 'push' && github.ref == 'refs/heads/main' && needs.reuse.outputs.reused == 'yes' }}", gate['env'])
check('the gate reads each job it needs by name', gate['env']['REUSE'] == '${{ needs.reuse.result }}' and jobs['test']['needs'] == ['reuse', 'static', 'hooks', 'shard']
      and gate['env']['EACH'] == ' '.join('${{ needs.%s.result }}' % j for j in ('static', 'hooks', 'shard')), gate['env'])
check('a failed "reuse" job cannot turn the run red, a hung step included', jobs['reuse'].get('continue-on-error') is True and all(0 < s.get('timeout-minutes', 0) < jobs['reuse']['timeout-minutes'] for s in jobs['reuse']['steps']), jobs['reuse'])
for reuse, each, reused, want in (('success', 'success skipped skipped', 'true', 0), ('success', 'success skipped skipped', 'false', 1),
                                  ('failure', 'success skipped skipped', 'true', 1), ('success', 'failure skipped skipped', 'true', 1),
                                  ('success', 'success skipped failure', 'true', 1), ('success', 'success success success', 'false', 0),
                                  ('failure', 'success success success', 'false', 0), ('cancelled', 'success success success', 'false', 0),
                                  ('failure', 'success success failure', 'false', 1), ('success', 'success success cancelled', 'false', 1)):
    env_ = {**os.environ, 'RESULTS': f'{reuse} {each}', 'REUSE': reuse, 'EACH': each, 'REUSED': reused}
    rc = subprocess.run(['bash', '-e', '-c', gate['run']], env=env_, capture_output=True).returncode
    check(f'gate {"green" if not want else "red"}: reuse {reuse}, others {each!r}, reused={reused}', rc == want, rc)
marks = [s for s in jobs['test']['steps'] if s.get('id') == 'tree' or str((s.get('with') or {}).get('name', '')).startswith('tested-tree-')]
check('the tree is recorded last, only by a change request, only after success',
      len(marks) == 2 and jobs['test']['steps'][-2:] == marks and all(s.get('if') == "github.event_name == 'pull_request'" for s in marks), marks)
check('ship.sh counts scripts/ci_reuse.py as one of the checks', 'out="$out scripts/ci_reuse.py"' in (ROOT / 'scripts/ship.sh').read_text())

# the cloud suite still reproduces the whole workflow, and refuses anything more in the new places
sys.path.insert(0, str(ROOT / 'pipeline')); import cloud_checks as cc
real = (ROOT / '.github/workflows/validate.yml').read_text()
def plan(text):
    d = pathlib.Path(tempfile.mkdtemp(dir=T)); (d / '.github/workflows').mkdir(parents=True)
    (d / '.github/workflows/validate.yml').write_text(text); (d / '.agent-team.yaml').write_text('ci_setup: "true"\n')
    for a in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'x']): subprocess.run(['git', '-C', str(d), *a], check=True)
    old, cc.ROOT = cc.ROOT, d
    try: return 'ok', cc.ci_plan(cc.git('rev-parse', 'HEAD').stdout.strip())
    except cc.NoVerdict as e: return 'refused', str(e)
    finally: cc.ROOT = old
how, got = plan(real)
check('the cloud suite takes the real workflow, without the two CI-only steps', how == 'ok' and not any('ci_reuse' in c or 'tested-tree' in c for c in got[1]) and got[2]['shards'] == 7, got)
for old, new, word in (('        run: python3 scripts/ci_reuse.py\n', '        run: python3 scripts/ci_reuse.py && bash x.sh\n', 'job reuse also does'),
                       ("needs.reuse.outputs.reused != 'yes') }}\n    timeout-minutes: 20", "false) }}\n    timeout-minutes: 20", 'has if'),
                       ('>> "$GITHUB_OUTPUT"\n      - uses: actions/upload-artifact', '>> "$GITHUB_OUTPUT"; bash x.sh\n      - uses: actions/upload-artifact', 'also runs')):
    check(f'the workflow holds {old.strip()[:40]!r}', real.count(old) == 1)
    how, got = plan(real.replace(old, new)); check(f'refused: {word}', how == 'refused' and word in got, got)

print('\n'.join(fails) if fails else 'ci reuse: all good'); sys.exit(1 if fails else 0)

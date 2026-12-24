"""scripts/change.py: which change is this is STATED, never guessed. The real script runs in scratch repos with a local bare origin and a fake gh that logs every call
(no network, no real push). Run: python3 tests/test_change.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / 'scripts/change.py').read_text()
FAKE_GH = '''#!/bin/sh
echo "$*" >> "$GH_LOG"
[ -n "$GH_FAIL" ] && { echo "HTTP 502" >&2; exit 1; }
cat "$GH_ANSWER"
'''


class Repo:
    def __init__(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='change-'))
        self.w, self.bare, self.log, self.answer = self.d / 'w', self.d / 'own/repo.git', self.d / 'gh.log', self.d / 'gh.json'
        (self.d / 'bin').mkdir(); (self.d / 'bin/gh').write_text(FAKE_GH); (self.d / 'bin/gh').chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_') and k not in ('YS_CHANGE', 'AGENT_ID')}
        self.env.update(PATH=f'{self.d / "bin"}{os.pathsep}{os.environ["PATH"]}', GH_LOG=str(self.log), GH_ANSWER=str(self.answer), AGENT_ID='builder-t',
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.g('init', '-q', '--bare', '-b', 'main', str(self.bare), cwd=self.d)
        self.g('init', '-q', '-b', 'main', str(self.w), cwd=self.d)
        (self.w / 'scripts').mkdir(); (self.w / 'scripts/change.py').write_text(SRC)
        (self.w / '.gitignore').write_text('__pycache__/\n')
        self.g('add', '-A'); self.g('commit', '-qm', 'base'); self.g('remote', 'add', 'origin', str(self.bare)); self.g('push', '-q', 'origin', 'main'); self.g('fetch', '-q', 'origin')

    def g(self, *a, cwd=None):
        return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=cwd or self.w, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def run(self, *a, cwd=None, **env):
        cwd = cwd or self.w
        r = subprocess.run([sys.executable, str(cwd / 'scripts/change.py'), *a], cwd=cwd, env={**self.env, **env}, capture_output=True, text=True, timeout=60)
        return r.returncode, (r.stdout + r.stderr).strip()

    def branch(self, name, base='main'):
        self.g('switch', '-q', '-c', name, base); self.commit(name)

    def commit(self, name, msg=None):
        f = self.w / f'{name.replace("/", "-")}.txt'; f.write_text((f.read_text() if f.exists() else '') + 'line\n')
        self.g('add', '-A'); self.g('commit', '-qm', msg or f'work on {name}')

    def card(self, n, *a): return self.run('open', '--number', str(n), *a)

    def read(self, cid): return json.loads((self.w / f'records/changes/{cid}.json').read_text())

    def write(self, cid, commit=True, **over):
        c = {'v': 1, 'id': cid, 'number': int(cid[2:]), 'branch': 'x', 'title': 't', 'opened_at': '2026-12-24T00:00:00Z', 'opened_by': 'a', 'base': 'b', 'continues': None, **over}
        f = self.w / f'records/changes/{cid}.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(c) + '\n')
        if commit: self.g('add', '-A'); self.g('commit', '-qm', f'card {cid}')

    def land(self, name):
        self.g('switch', '-q', 'main'); self.g('merge', '-q', '--no-ff', '-m', 'land', name); self.g('push', '-q', 'origin', 'main'); self.g('fetch', '-q', 'origin')

    def prs(self, *rows):
        self.answer.write_text(json.dumps([{'number': n, 'title': f'title {n}', 'head': {'ref': ref, 'label': f'own:{ref}'}} for n, ref in rows]))

    def calls(self): return self.log.read_text().splitlines() if self.log.exists() else []

    def close(self): shutil.rmtree(self.d, ignore_errors=True)


def repo(f):
    def run():
        r = Repo()
        try: f(r)
        finally: r.close()
    run.__name__ = f.__name__
    return run


def refused(res, *words, code=1):
    assert res[0] == code and 'REFUSED' in res[1] if code == 1 else res[0] == code, f'expected exit {code}: {res}'
    for w in words: assert w in res[1], f'"{w}" missing: {res}'
    assert 'Traceback' not in res[1], res


@repo
def test_open_then_current(r):
    r.branch('ops/a')
    refused(r.run('current'), 'has no card', 'change.py open')
    r.prs((156, 'ops/a'))
    rc, out = r.run('open'); assert rc == 0 and 'CR156' in out, out
    assert r.calls() == ['api repos/own/repo/pulls?head=own:ops/a&state=open']
    c = r.read('CR156')
    assert (c['id'], c['number'], c['branch'], c['title'], c['opened_by'], c['continues']) == ('CR156', 156, 'ops/a', 'title 156', 'builder-t', None), c
    assert c['base'] == r.g('rev-parse', 'origin/main') and c['opened_at'].endswith('Z')
    assert r.g('status', '--porcelain') == '' and '[skip ci]' in r.g('log', '-1', '--format=%s')
    assert r.g('show', '--name-only', '--format=', 'HEAD') == 'records/changes/CR156.json'
    assert r.run('current') == (0, 'CR156')
    head = r.g('rev-parse', 'HEAD'); rc, out = r.run('open'); assert rc == 0 and 'already there' in out and r.g('rev-parse', 'HEAD') == head, 'open twice writes nothing: ' + out


@repo
def test_open_refusals(r):
    r.branch('ops/a')
    r.prs()
    refused(r.run('open'), 'no open change request', "gh api repos/own/repo/pulls -f title=", "head='ops/a'")
    r.prs((7, 'ops/other'))      # GitHub ignored the head filter
    refused(r.run('open'), 'no open change request')
    r.prs((7, 'ops/a'), (8, 'ops/a')); refused(r.run('open'), '2 open change requests')
    r.answer.write_text('{"message": "Not Found"}'); refused(r.run('open'), 'not a list', code=2)
    r.answer.write_text('<html>'); refused(r.run('open'), 'not a list', code=2)
    refused(r.run('open', GH_FAIL='1'), 'HTTP 502', '--number', code=2)
    (r.d / 'bin/gh').unlink(); refused(r.run('open', PATH=str(r.d / 'bin')), 'could not run', code=2)
    for bad in ('0', '-3', 'CR5', '05', '', '1.5'): refused(r.run('open', f'--number={bad}'), 'not a change')
    for bad in ('156', 'cr1', 'CR0', ''): refused(r.card(9, f'--continues={bad}'), 'not a change id')
    refused(r.card(9, '--continues', 'CR9'), 'cannot continue itself')
    r.g('switch', '-q', 'main'); refused(r.card(9), 'main is not a change')
    r.g('switch', '-q', '--detach', 'ops/a'); refused(r.card(9), 'detached')
    assert not (r.w / 'records').exists(), 'a refusal writes nothing'


@repo
def test_stated_wins_and_order(r):
    r.branch('ops/a'); assert r.card(5)[0] == 0
    assert r.run('current', YS_CHANGE='CR8') == (0, 'CR8')
    assert r.run('current', '--change', 'CR9', YS_CHANGE='CR8') == (0, 'CR9')
    assert r.run('current', YS_CHANGE='') == (0, 'CR5'), 'an empty value is not a statement'
    assert r.run('current', '--change', 'CR9', YS_CHANGE='nonsense') == (0, 'CR9')


@repo
def test_malformed_id_refused_everywhere(r):
    r.branch('ops/a'); assert r.card(5)[0] == 0
    for bad in ('5', 'cr5', 'CR05', 'CR0', 'CR5 ', 'CR5\n', 'CR', 'XR5', '', '../CR5', 'CR5x'):
        refused(r.run('current', f'--change={bad}'), 'not a change id')
        refused(r.run('show', bad), 'not a change id')
        refused(r.run('open', f'--continues={bad}', '--number', '6'), 'not a change id')
        if bad: refused(r.run('current', YS_CHANGE=bad), 'not a change id')
    sys.path.insert(0, str(r.w / 'scripts'))
    from change import is_id
    assert is_id('CR1') and is_id('CR156') and not any(is_id(b) for b in ('CR05', 'CR5\n', None, 5, 'CR١'))


@repo
def test_merged_in_branch_is_not_this_change(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.branch('ops/b'); r.g('switch', '-q', 'ops/b'); assert r.card(2)[0] == 0
    r.g('merge', '-q', '--no-edit', 'ops/a')
    assert r.run('current') == (0, 'CR2')
    r.g('switch', '-q', 'ops/a'); assert r.run('current') == (0, 'CR1')


@repo
def test_stacked_child(r):
    r.branch('ops/parent'); assert r.card(1)[0] == 0
    r.branch('ops/child', 'ops/parent')
    refused(r.run('current'), 'has no card', 'CR1 = ops/parent')
    rc, out = r.card(2); assert rc == 0, 'a stacked child needs no --continues while the parent branch exists: ' + out
    assert r.run('current') == (0, 'CR2')


@repo
def test_second_card_needs_continues(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    refused(r.card(2), 'has not landed', '--continues CR1')      # closed and opened again
    refused(r.card(2, '--continues', 'CR77'), '--continues CR1')
    assert r.card(2, '--continues', 'CR1')[0] == 0 and r.read('CR2')['continues'] == 'CR1'
    assert r.run('current') == (0, 'CR2')
    refused(r.card(3), '--continues CR2')
    refused(r.card(3, '--continues', 'CR1'), '--continues CR2')
    assert r.card(3, '--continues', 'CR2')[0] == 0 and r.run('current') == (0, 'CR3')


@repo
def test_deleted_card_still_counts(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.g('rm', '-q', 'records/changes/CR1.json'); r.g('commit', '-qm', 'drop the card')
    refused(r.card(2), '--continues CR1')


@repo
def test_a_card_once_damaged_and_repaired_does_not_block_for_good(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    good = (r.w / 'records/changes/CR1.json').read_text()
    (r.w / 'records/changes/CR1.json').write_text('{half'); r.g('commit', '-qam', 'damaged')
    (r.w / 'records/changes/CR1.json').write_text(good); r.g('commit', '-qam', 'repaired')
    assert r.card(2, '--continues', 'CR1')[0] == 0


@repo
def test_recut_branch_still_counts(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.g('push', '-q', 'origin', 'ops/a'); r.g('fetch', '-q', 'origin')
    r.g('switch', '-q', 'main'); r.g('branch', '-qD', 'ops/a'); r.branch('ops/a')      # cut afresh under the same name
    refused(r.card(2), '--continues CR1')


@repo
def test_renamed_branch(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.g('branch', '-m', 'ops/renamed')
    refused(r.run('current'), 'has no card', 'CR1 = ops/a', '--change CR<N>')
    assert r.run('current', '--change', 'CR1') == (0, 'CR1')
    refused(r.card(1), 'names branch ops/a')
    refused(r.card(2), '--continues CR1')
    assert r.card(2, '--continues', 'CR1')[0] == 0 and r.run('current') == (0, 'CR2')


@repo
def test_two_cards_by_hand(r):
    r.branch('ops/a'); r.write('CR1', branch='ops/a'); r.write('CR2', branch='ops/a')
    refused(r.run('current'), '2 cards', 'CR1, CR2', '--change CR<N>', 'git rm')
    assert r.run('current', '--change', 'CR2') == (0, 'CR2')
    r.write('CR1', branch='ops/a', continues='CR2'); r.write('CR2', branch='ops/a', continues='CR1')
    refused(r.run('current'), 'circle')


@repo
def test_hand_edited_and_damaged_cards(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.write('CR1', branch='ops/elsewhere')
    refused(r.run('current'), 'has no card')
    for over in ({'id': 'CR2'}, {'number': 2}, {'continues': 'x'}, {'branch': 5}, {'v': 2}):
        r.write('CR1', **{'branch': 'ops/a', **over}); refused(r.run('current'), 'damaged', code=2)
    (r.w / 'records/changes/CR1.json').write_text('{half'); r.g('commit', '-qam', 'half'); refused(r.run('current'), 'damaged', code=2)
    refused(r.card(2), 'damaged', code=2)


@repo
def test_old_cards_on_main_are_not_picked_up(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0; r.land('ops/a')
    r.g('switch', '-q', 'ops/a'); refused(r.run('current'), 'has no card'); refused(r.card(1), 'already on main')
    r.branch('ops/new'); refused(r.run('current'), 'has no card')
    assert 'CR1 =' not in r.run('current')[1]
    r.g('switch', '-q', 'main'); r.g('branch', '-qD', 'ops/a'); r.branch('ops/a')      # the same name used again after landing
    refused(r.run('current'), 'has no card'); refused(r.card(1), 'already on main')
    assert r.card(2)[0] == 0 and r.run('current') == (0, 'CR2'), 'a landed card needs no --continues'


@repo
def test_main_moved_on_before_the_branch_merged_it(r):
    r.branch('ops/other'); assert r.card(1)[0] == 0
    r.branch('ops/a', 'main'); assert r.card(2)[0] == 0
    r.land('ops/other'); r.g('switch', '-q', 'ops/a')
    assert r.run('current') == (0, 'CR2')
    r.g('merge', '-q', '--no-edit', 'origin/main'); assert r.run('current') == (0, 'CR2')


@repo
def test_number_of_another_branch(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0; r.g('push', '-q', 'origin', 'ops/a'); r.g('fetch', '-q', 'origin')
    r.branch('ops/b', 'main'); refused(r.card(1), 'belongs to branch ops/a')


@repo
def test_detached_needs_change(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.g('switch', '-q', '--detach')
    refused(r.run('current'), 'detached', '--change')
    assert r.run('current', '--change', 'CR1') == (0, 'CR1')


@repo
def test_shallow_and_no_main(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0; r.g('push', '-q', 'origin', 'ops/a')
    s = r.d / 's'; r.g('clone', '-q', '--depth', '1', '--no-single-branch', f'file://{r.bare}', str(s), cwd=r.d); r.g('switch', '-q', 'ops/a', cwd=s)
    refused(r.run('current', cwd=s), 'shallow copy', 'git fetch --unshallow', code=2)
    refused(r.run('open', '--number', '2', cwd=s), 'shallow', code=2)
    assert r.run('current', '--change', 'CR1', cwd=s) == (0, 'CR1')
    r.g('update-ref', '-d', 'refs/remotes/origin/main'); refused(r.run('current'), 'git fetch origin main', code=2)


@repo
def test_shallow_mark_on_the_first_commit_hides_nothing(r):
    r.branch('ops/a'); (r.w / '.git/shallow').write_text(r.g('rev-list', '--max-parents=0', 'HEAD') + '\n')
    assert r.g('rev-parse', '--is-shallow-repository') == 'true'
    assert r.card(1)[0] == 0 and r.run('current') == (0, 'CR1')


@repo
def test_git_cannot_run(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    refused(r.run('current', PATH=str(r.d / 'bin')), 'could not run git', code=2)


@repo
def test_worktree(r):
    r.branch('ops/a'); assert r.card(1)[0] == 0
    r.g('switch', '-q', 'main'); t = r.d / 'tree'; r.g('worktree', 'add', '-q', str(t), 'ops/a')
    assert r.run('current', cwd=t) == (0, 'CR1')
    sys.path.insert(0, str(r.w / 'scripts'))
    from change import current, NoChange
    assert current(root=t) == 'CR1'
    try: current(root=r.d)
    except NoChange as e: assert e.code == 2
    else: raise AssertionError('not a repo must raise NoChange')


@repo
def test_killed_before_commit(r):
    r.branch('ops/a')
    (r.w / '.git/index.lock').write_text('')
    refused(r.card(1), 'NOT committed', 'index.lock', code=2)
    (r.w / '.git/index.lock').unlink()
    refused(r.run('current'), 'has no card', 'not committed yet')
    before = (r.w / 'records/changes/CR1.json').read_text()
    assert r.card(1)[0] == 0 and r.run('current') == (0, 'CR1') and (r.w / 'records/changes/CR1.json').read_text() == before
    r.write('CR2', commit=False, branch='ops/zzz'); refused(r.card(2, '--continues', 'CR1'), 'says something else')


@repo
def test_commit_refused_by_a_hook(r):
    r.branch('ops/a')
    h = r.d / 'hooks'; h.mkdir(); (h / 'pre-commit').write_text('#!/bin/sh\necho "lease held" >&2\nexit 1\n'); (h / 'pre-commit').chmod(0o755)
    r.g('config', 'core.hooksPath', str(h))
    refused(r.card(1), 'NOT committed', 'lease held', code=2)


@repo
def test_show_and_list(r):
    r.branch('ops/a'); assert r.card(1, '--title', 'first one')[0] == 0; r.g('push', '-q', 'origin', 'ops/a'); r.g('fetch', '-q', 'origin')
    r.branch('ops/b', 'main'); assert r.card(2)[0] == 0
    assert 'CR1' not in r.run('list')[1] and 'CR2' in r.run('list')[1]
    rc, out = r.run('list', '--all'); assert rc == 0 and 'CR1  ops/a  "first one"' in out and 'CR2' in out and '[origin/ops/a]' in out, out
    rc, out = r.run('list', '--all', '--json'); assert [c['id'] for c in json.loads(out)] == ['CR1', 'CR2'], out
    refused(r.run('show', 'CR1'), 'try --all')
    rc, out = r.run('show', 'CR1', '--all', '--json'); assert rc == 0 and json.loads(out)[0]['branch'] == 'ops/a', out
    refused(r.run('show', 'CR9', '--all'), 'no card for CR9')
    r.write('CR3', commit=False); (r.w / 'records/changes/CR3.json').write_text('nope'); r.g('add', '-A'); r.g('commit', '-qm', 'bad')
    rc, out = r.run('list'); assert rc == 2 and 'CR2' in out and 'damaged' in out, out
    refused(r.run('show', 'CR3'), 'damaged', code=2)
    assert r.run('show', 'CR2')[0] == 0, 'a damaged card elsewhere does not stop show'


@repo
def test_only_open_without_number_calls_gh(r):
    r.branch('ops/a'); r.prs((1, 'ops/a'))
    for a in (('current',), ('current', '--change', 'CR1'), ('list',), ('list', '--all'), ('show', 'CR1', '--all'), ('open', '--number', '1'), ('current',), ('open', '--number', '1')):
        r.run(*a)
    assert r.calls() == [], r.calls()
    r.run('open'); assert len(r.calls()) == 1


if __name__ == '__main__':
    fails = 0
    for name, f in list(globals().items()):
        if name.startswith('test_') and callable(f):
            try: f(); print('ok  ', name)
            except Exception as e: fails += 1; print('FAIL', name, type(e).__name__, str(e)[:600])
    sys.exit(1 if fails else 0)

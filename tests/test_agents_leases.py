"""Parallel agents (Albert, 21 Dec 2026 23:58 ET): registry, one writer per worktree and per path, the git pre-commit check, the orchestrator
lease and recorded reports (scripts/agents.py). Run: python3 tests/test_agents_leases.py
Every case runs in a scratch repo with real linked worktrees, so the registry is shared the way it is on this machine."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

def clean_env(**extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
    e.update(extra)
    return e

def sh(cwd, *cmd, env=None):
    return subprocess.run(list(cmd), cwd=cwd, env=env or clean_env(), capture_output=True, text=True, timeout=60)

class Box:
    def __init__(self):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='al-')).resolve()
        self.main = self.td / 'main'
        (self.main / 'scripts').mkdir(parents=True); (self.main / '.githooks').mkdir()
        for f in ('pre-commit', 'secret_patterns.sh', 'secret_patterns.py', 'secret-patterns.txt'):
            shutil.copy(ROOT / '.githooks' / f, self.main / '.githooks' / f)
        os.chmod(self.main / '.githooks/pre-commit', 0o755)
        if (ROOT / 'scripts/agents.py').exists(): shutil.copy(ROOT / 'scripts/agents.py', self.main / 'scripts/agents.py')
        (self.main / 'code').mkdir(); (self.main / 'code/a.txt').write_text('1\n'); (self.main / 'code/b.txt').write_text('1\n')
        for c in (('git', 'init', '-q', '-b', 'main'), ('git', 'config', 'core.hooksPath', '.githooks'), ('git', 'add', '-A'), ('git', 'commit', '-qm', 'base', '--no-verify')):
            r = sh(self.main, *c); assert r.returncode == 0, r.stderr
        self.wa = self.wt('wa'); self.wb = self.wt('wb')

    def wt(self, name):
        d = self.td / name
        r = sh(self.main, 'git', 'worktree', 'add', '-q', '-b', name, str(d)); assert r.returncode == 0, r.stderr
        return d

    def agents(self, *a, cwd=None, **env):
        return sh(cwd or self.main, sys.executable, str(self.main / 'scripts/agents.py'), *a, env=clean_env(**env))

    def commit(self, wt, path, agent=None, delete=False):
        f = wt / path
        if delete: f.unlink()
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text((f.read_text() if f.exists() else '') + 'x\n')
        sh(wt, 'git', 'add', '-A')
        r = sh(wt, 'git', 'commit', '-qm', 'c', env=clean_env(**({'AGENT_ID': agent} if agent else {})))
        if r.returncode: sh(wt, 'git', 'reset', '-q', '--hard', 'HEAD'); sh(wt, 'git', 'clean', '-qfd')
        return r

    def chat(self, wt):
        return self.agents('whoami', cwd=wt).stdout.strip() or 'main-unknown'

    def reg(self):
        return self.main / '.git/agents/agents_live.json'

    def age(self, who, minutes=999, boot=None):
        d = json.loads(self.reg().read_text())
        rows = [d['agents'].get(who)] + ([d['lead']] if d.get('lead') and d['lead']['id'] == who else [])
        for row in rows:
            if not row: continue
            row['heartbeat'] -= minutes * 60
            if boot: row['boot'] = boot
        self.reg().write_text(json.dumps(d))

    def close(self):
        shutil.rmtree(self.td, ignore_errors=True)

def ok_(r, msg=''):
    assert r.returncode == 0, f'{msg} exit {r.returncode}: {r.stdout}{r.stderr}'
    return r

def no_(r, *needles, msg=''):
    assert r.returncode != 0, f'{msg} should have been refused: {r.stdout}{r.stderr}'
    out = r.stdout + r.stderr
    for n in needles: assert n in out, f'{msg} refusal does not say {n!r}: {out}'
    return r

# ---- registry ----
def test_register_list_heartbeat_done(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--parent', 'sess-9', '--worktree', str(b.wa), '--area', 'code/a.txt'))
    out = ok_(b.agents('list')).stdout
    for n in ('b1', 'builder', 'sess-9', 'wa', 'code/a.txt', 'LIVE'): assert n in out, (n, out)
    b.age('b1'); assert 'STALE' in ok_(b.agents('list')).stdout
    ok_(b.agents('heartbeat', 'b1')); assert 'LIVE' in ok_(b.agents('list')).stdout
    ok_(b.agents('done', 'b1')); assert 'b1' not in ok_(b.agents('list')).stdout
    assert 'b1' in ok_(b.agents('list', '--all')).stdout
    no_(b.agents('heartbeat', 'b1'), 'done')
    no_(b.agents('heartbeat', 'nobody'), 'not registered')
    assert sh(b.main, 'git', 'status', '--porcelain').stdout == '', 'the registry must never be a tracked or untracked repo file'

def test_one_writer_per_worktree_and_no_duplicate_id(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    no_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wa)), 'b1', 'worktree')
    no_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wb)), 'b1')
    ok_(b.agents('register', 'r1', '--role', 'reviewer', '--worktree', str(b.wa), '--read-only'))
    no_(b.agents('register', 'main', '--role', 'builder', '--worktree', str(b.wb)), 'reserved')

def test_concurrent_register_one_wins(b):
    ps = [subprocess.Popen([sys.executable, str(b.main / 'scripts/agents.py'), 'register', f'c{i}', '--role', 'builder', '--worktree', str(b.wa)],
                           cwd=b.main, env=clean_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(6)]
    codes = []
    for p in ps: p.communicate(timeout=60); codes.append(p.returncode)
    assert codes.count(0) == 1, codes

def test_overlapping_leases_refused_released_and_expired(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    ok_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wb)))
    ok_(b.agents('lease', 'b1', 'pipeline/qa', 'scripts/*.sh'))
    for p in ('pipeline/qa/x.py', 'pipeline', 'pipeline/qa/', './pipeline/qa', 'scripts/ship.sh', 'scripts', '.', 'scripts/s*'):
        no_(b.agents('lease', 'b2', p), 'b1', msg=p)
    ok_(b.agents('lease', 'b2', 'pipeline/render', 'scripts/a.py', 'pipeline/qa2'))
    no_(b.agents('lease', 'b2', '../x'), 'repo-relative')
    ok_(b.agents('release', 'b1', 'pipeline/qa')); ok_(b.agents('lease', 'b2', 'pipeline/qa'))
    ok_(b.agents('release', 'b2', 'pipeline/qa'))
    ok_(b.agents('lease', 'b1', 'docs'))
    b.age('b1'); ok_(b.agents('lease', 'b2', 'docs'), 'a stale lease expires')
    no_(b.agents('heartbeat', 'b1'), 'b2', msg='the expired agent must not silently come back over the new holder')
    ok_(b.agents('done', 'b2')); ok_(b.agents('heartbeat', 'b1'))

def test_reboot_makes_agents_stale(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    b.age('b1', minutes=0, boot='an-earlier-boot')
    assert 'STALE' in ok_(b.agents('list')).stdout
    ok_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wa)))

# ---- the pre-commit hook ----
def test_no_registry_and_no_agents_is_current_behaviour(b):
    ok_(b.commit(b.wa, 'code/a.txt'))
    ok_(b.commit(b.wa, 'code/a.txt', agent='whoever'), 'no registry at all')
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa))); ok_(b.agents('done', 'b1'))
    ok_(b.commit(b.wb, 'code/a.txt'), 'nobody live')

def test_stray_commit_in_another_worktree_refused(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa), '--area', 'code'))
    ok_(b.commit(b.wa, 'code/a.txt', agent='b1'))
    no_(b.commit(b.wb, 'code/a.txt', agent='b1'), 'b1', str(b.wa), msg='stray into another worktree')
    no_(b.commit(b.main, 'code/a.txt', agent='b1'), 'b1', msg='stray into the main checkout (21 Dec)')
    no_(b.commit(b.wa, 'code/a.txt'), 'AGENT_ID', msg='no name while agents run')
    no_(b.commit(b.main, 'code/a.txt'), 'AGENT_ID', msg='no name in an unleased folder while agents run')
    no_(b.commit(b.wa, 'code/a.txt', agent='ghost'), 'ghost')
    no_(b.commit(b.main, 'code/a.txt', agent='main'), 'main', msg='the bare name "main" is nobody')
    ok_(b.commit(b.main, 'notes.txt', agent=b.chat(b.main)), "a chat in its own folder")
    no_(b.commit(b.main, 'code/a.txt', agent=b.chat(b.main)), 'leased by b1')
    no_(b.commit(b.wa, 'code/a.txt', agent=b.chat(b.main)), 'not this chat', msg='another chat in a builder\'s folder')
    ok_(b.agents('lead', b.chat(b.main)))
    ok_(b.commit(b.wa, 'code/a.txt', agent=b.chat(b.main)), 'the orchestrator may commit anywhere')
    ok_(b.agents('register', 'r1', '--role', 'reviewer', '--worktree', str(b.wb), '--read-only'))
    no_(b.commit(b.wb, 'code/a.txt', agent='r1'), 'read-only')
    ok_(b.agents('done', 'b1'))
    no_(b.commit(b.wa, 'code/a.txt', agent='b1'), 'done')

def test_commit_respects_path_leases(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa), '--area', 'code/a.txt'))
    ok_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wb), '--area', 'code/b.txt'))
    ok_(b.commit(b.wa, 'code/a.txt', agent='b1'))
    no_(b.commit(b.wa, 'code/b.txt', agent='b1'), 'code/b.txt', 'leased by b2')
    no_(b.commit(b.wa, 'code/c.txt', agent='b1'), 'code/c.txt', 'outside')
    no_(b.commit(b.wa, 'code/b.txt', agent='b1', delete=True), 'code/b.txt', msg='a delete is a write')
    ok_(b.commit(b.wa, 'sessions/active/wa.md', agent='b1'), 'record pages are always allowed')
    no_(b.commit(b.wb, 'code/a.txt', agent='b2'), 'code/a.txt', 'b1')
    ok_(b.commit(b.wb, 'code/b.txt', agent='b2'))

def test_stale_agent_commit_revives_unless_taken(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa), '--area', 'code'))
    b.age('b1'); ok_(b.commit(b.wa, 'code/a.txt', agent='b1'))
    assert 'LIVE' in ok_(b.agents('list')).stdout, 'a commit counts as a heartbeat'
    b.age('b1'); ok_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wa)))
    no_(b.commit(b.wa, 'code/a.txt', agent='b1'), 'b2')

def test_broken_registry_fails_closed(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    b.reg().write_text('{not json')
    no_(b.commit(b.wb, 'code/a.txt'), 'agents_live.json')

# ---- the orchestrator lease ----
def test_one_orchestrator(b):
    ok_(b.agents('lead', '--check', cwd=b.wa, AGENT_ID='engine'), 'free')
    ok_(b.agents('lead', 'chat-a'))
    ok_(b.agents('lead', 'chat-a'), 'taking it again is a heartbeat')
    r = b.agents('lead', 'engine'); no_(r, 'chat-a'); assert r.returncode == 3, r.returncode
    assert b.agents('lead', '--check', AGENT_ID='engine').returncode == 3
    ok_(b.agents('lead', '--check', AGENT_ID='chat-a'))
    b.age('chat-a'); ok_(b.agents('lead', 'engine'), 'a stale lease is taken over')
    no_(b.agents('heartbeat', 'chat-a'), 'chat-a')

def test_a_jobs_lead_blocks_no_ordinary_commit(b):
    ok_(b.agents('lead', 'structure-study', cwd=b.wa))
    ok_(b.commit(b.wb, 'code/a.txt'), 'another chat, nothing registered, no name')
    ok_(b.commit(b.wb, 'code/a.txt', agent=b.chat(b.wb)), 'the same chat using its id')
    ok_(b.commit(b.wb, 'code/a.txt', agent='main'), 'the old name, with nothing registered')
    assert b.agents('lead', cwd=b.wb).returncode == 3, 'but a second orchestrator is still refused'

def test_only_a_chat_or_a_registered_orchestrator_takes_the_lead(b):
    ok_(b.agents('register', 'bob', '--role', 'builder', '--worktree', str(b.wa)))          # no --parent
    ok_(b.agents('register', 'rev', '--role', 'reviewer', '--worktree', str(b.wb), '--read-only'))
    for who in ('bob', 'rev'):
        no_(b.agents('lead', who), 'sub-agent', msg=who)
        no_(b.agents('lead', AGENT_ID=who), 'sub-agent', msg=who + ' by env')
        no_(b.agents('lead', 'another-name', AGENT_ID=who), 'sub-agent', msg=who + ' under another name')
    ok_(b.agents('done', 'bob')); no_(b.agents('lead', 'bob'), 'sub-agent', msg='a finished builder')
    ok_(b.agents('register', 'job', '--role', 'orchestrator', '--parent', 'x', '--worktree', str(b.wa)))
    no_(b.agents('lead', 'job'), 'sub-agent', msg='an orchestrator row with a parent')
    ok_(b.agents('done', 'job')); ok_(b.agents('register', 'job2', '--role', 'orchestrator', '--worktree', str(b.wa)))
    ok_(b.agents('lead', 'job2'))

def test_each_chat_has_its_own_id_and_done_frees_only_your_own_lease(b):
    ca, cb = b.chat(b.wa), b.chat(b.wb)
    assert ca != cb and ca.startswith('main-') and cb.startswith('main-'), (ca, cb)
    no_(b.agents('lead', 'main'), 'whoami')
    ok_(b.agents('lead', cwd=b.wa)); assert ca in ok_(b.agents('list')).stdout
    assert b.agents('lead', cwd=b.wb).returncode == 3, 'a second chat is not the same orchestrator'
    no_(b.agents('done', ca, cwd=b.wb), 'your own', msg='chat B closing chat A')
    no_(b.agents('done', ca, cwd=b.wa, AGENT_ID=cb), 'your own')
    assert ca in ok_(b.agents('list')).stdout
    no_(b.agents('done', ca, '--force', 'x', cwd=b.wb), 'words')
    ok_(b.agents('done', ca, '--force', 'that chat was closed', cwd=b.wb))
    ok_(b.agents('lead', cwd=b.wb)); ok_(b.agents('done', cb, cwd=b.wb))
    assert 'orchestrator lease: free' in ok_(b.agents('list')).stdout

def test_an_agent_with_no_paths_commits_record_pages_only(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    no_(b.commit(b.wa, 'top.py', agent='b1'), 'top.py', msg='no paths at all')
    ok_(b.commit(b.wa, 'sessions/active/wa.md', agent='b1'))
    ok_(b.agents('lease', 'b1', 'code')); ok_(b.commit(b.wa, 'code/a.txt', agent='b1'))
    ok_(b.agents('release', 'b1'))
    no_(b.commit(b.wa, 'code/a.txt', agent='b1'), 'code/a.txt', msg='after releasing everything')

def test_a_writer_is_never_given_a_worktree_by_default(b):
    for cwd in (b.main, b.wa):
        no_(b.agents('register', 'b1', '--role', 'builder', cwd=cwd), '--worktree')
    ok_(b.agents('register', 'r1', '--role', 'reviewer', '--read-only', cwd=b.wa))

def test_a_sub_agent_registers_nobody(b):
    ok_(b.agents('register', 'bob', '--role', 'builder', '--worktree', str(b.wa)))
    no_(b.agents('register', 'bob2', '--role', 'reviewer', '--read-only', '--worktree', str(b.wa), AGENT_ID='bob'), 'sub-agent')
    no_(b.agents('register', 'main-x', '--role', 'builder', '--worktree', str(b.wb)), 'reserved')

# ---- recorded reports ----
def test_reports_and_evidence(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    rep = b.td / 'report.md'; rep.write_text('claims\n')
    no_(b.agents('report', 'b1', str(b.td / 'missing.md')), 'missing.md')
    no_(b.agents('report', 'nobody', str(rep)), 'not registered')
    no_(b.agents('evidence', '--cite', str(rep)), 'not recorded')
    ok_(b.agents('report', 'b1', str(rep)))
    out = ok_(b.agents('evidence', 'b1')).stdout
    head = sh(b.wa, 'git', 'rev-parse', '--short=8', 'HEAD').stdout.strip()
    for n in (str(rep), head, 'unchanged', 'not verified'): assert n in out, (n, out)
    ok_(b.agents('evidence', '--cite', str(rep)))
    rep.write_text('claims, edited\n')
    assert 'CHANGED' in ok_(b.agents('evidence')).stdout
    no_(b.agents('evidence', '--cite', str(rep)), 'CHANGED')

def test_re_register_keeps_the_recorded_reports(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    rep = b.td / 'r.md'; rep.write_text('x\n')
    ok_(b.agents('report', 'b1', str(rep))); ok_(b.agents('done', 'b1'))
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    ok_(b.agents('evidence', '--cite', str(rep)))

def test_a_sub_agent_never_takes_the_orchestrator_lease(b):
    ok_(b.agents('register', 'b1', '--role', 'builder', '--parent', 'sess', '--worktree', str(b.wa)))
    no_(b.agents('lead', 'b1'), 'sub-agent')
    no_(b.agents('lead', AGENT_ID='b1'), 'sub-agent')

def test_check_command(b):
    ok_(b.agents('check'))
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)))
    ok_(b.agents('check'))
    shutil.rmtree(b.wa)
    no_(b.agents('check'), 'b1', 'worktree')

# ---- review 2 of 7015b5eb: a builder under its own folder's chat id ----
def setup_bob(b):
    chat = b.chat(b.main)
    ok_(b.agents('lead'))
    ok_(b.agents('register', 'bob', '--role', 'builder', '--parent', chat, '--worktree', str(b.wa), '--area', 'code/a.txt'))
    return chat, b.chat(b.wa)

def test_repro1_a_builders_folder_id_records_no_review(b):
    chat, fake = setup_bob(b)
    ok_(b.commit(b.wa, 'code/a.txt', agent='bob'))
    sha = sh(b.wa, 'git', 'rev-parse', 'HEAD').stdout.strip()
    rep = b.td / 'own.md'; rep.write_text(f'Review of {sha[:8]}\nVerdict: PASS\n')
    for env in ({'AGENT_ID': fake}, {}):
        r = b.agents('reviewed', 'wa', str(rep), sha, cwd=b.wa, **env); no_(r, 'bob', msg=str(env))
    b.age('bob')
    no_(b.agents('reviewed', 'wa', str(rep), sha, cwd=b.wa, AGENT_ID=fake), 'bob', msg='a stale builder is still a builder')
    no_(b.agents('reviewed', 'wa', str(rep), sha, cwd=b.wa), 'bob', msg='stale and unnamed')

def test_repro2_a_builders_folder_id_never_takes_the_lead(b):
    chat, fake = setup_bob(b)
    no_(b.agents('done', chat, '--force', 'three words here', cwd=b.wa), 'sub-agent', msg='forcing the real lead away')
    no_(b.agents('done', chat, '--force', 'three words here', cwd=b.wa, AGENT_ID='bob'), 'sub-agent')
    b.age(chat)                                                  # the real lead goes stale
    for args, env in ((('lead',), {}), (('lead',), {'AGENT_ID': fake}), (('lead', 'some-job'), {}), (('lead', fake), {})):
        no_(b.agents(*args, cwd=b.wa, **env), 'bob', msg=f'{args} {env}')
    no_(b.commit(b.wa, 'code/b.txt', agent=fake), 'bob')
    no_(b.commit(b.main, 'code/b.txt', agent=fake), 'bob')
    ok_(b.agents('lead'), 'the real chat takes its lead back')
    ok_(b.agents('done', 'bob')); ok_(b.agents('done', chat))
    ok_(b.agents('lead', cwd=b.wa), 'once the builder is closed, the folder is an ordinary chat folder again')

def test_a_writer_never_shares_the_chats_folder(b):
    no_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.main)), 'its own')
    ok_(b.agents('lead', cwd=b.wa))
    no_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa)), 'its own')
    ok_(b.agents('register', 'r1', '--role', 'reviewer', '--read-only', '--worktree', str(b.wa)))

def test_a_builder_registers_nobody_under_its_folder_id(b):
    setup_bob(b)
    no_(b.agents('register', 'rev', '--role', 'reviewer', '--read-only', cwd=b.wa), 'sub-agent')

def test_done_of_another_agent_needs_force_and_is_logged(b):
    chat, fake = setup_bob(b)
    ok_(b.agents('register', 'amy', '--role', 'builder', '--parent', chat, '--worktree', str(b.wb)))
    no_(b.agents('done', 'amy', AGENT_ID='bob'), 'sub-agent', msg='a sibling')
    no_(b.agents('done', 'amy', '--force', 'three words here', AGENT_ID='bob'), 'sub-agent')
    no_(b.agents('done', 'amy', cwd=b.wa), 'sub-agent', msg='a sibling under its folder id')
    b.age(chat); other = b.td / 'wc'; sh(b.main, 'git', 'worktree', 'add', '-q', '-b', 'wc', str(other))
    no_(b.agents('done', 'amy', cwd=other), '--force', msg='a chat that did not start it')
    ok_(b.agents('done', 'amy', '--force', 'that builder has ended', cwd=other))
    assert 'that builder has ended' in (b.main / '.git/agents/log.jsonl').read_text()
    ok_(b.agents('done', 'bob', AGENT_ID='bob'), 'itself')
    ok_(b.agents('done', b.chat(other), cwd=other), 'closing your own id when you hold nothing is fine')

if __name__ == '__main__':
    bad = 0
    tests = [(n, f) for n, f in list(globals().items()) if n.startswith('test_') and callable(f)]
    for n, f in tests:
        box = None
        try:
            box = Box(); f(box); print('ok   ' + n)
        except Exception as e:
            bad += 1; print(f'FAIL {n}: {str(e)[:300]}')
        finally:
            if box: box.close()
    print(f'{len(tests) - bad}/{len(tests)} agent lease tests passed'); sys.exit(1 if bad else 0)

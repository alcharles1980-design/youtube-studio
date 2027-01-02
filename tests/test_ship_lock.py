"""One ship at a time, and no ship without a fresh review (Albert, 21 Dec 2026 23:58 ET; scripts/ship.sh + scripts/agents.py).
Run: python3 tests/test_ship_lock.py
Scratch repos; GH=false, so a real ship stops at its push or pull request. The stand-in repo check writes a marker: "did the long check start?"."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent

def clean_env(**extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_', 'SHIP_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t',
             SHIP_MIN_FREE_GB='6', SHIP_FAKE_FREE_GB='50', GH='false', SHIP_REPO='o/r', SHIP_SESSION_CMD='true', SHIP_NO_RETRO_CHECK='1')
    e.update(extra)
    return e

def sh(cwd, *cmd, env=None):
    return subprocess.run(list(cmd), cwd=cwd, env=env or clean_env(), capture_output=True, text=True, timeout=120)

class Box:
    def __init__(self):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='al-')).resolve()
        self.work, bare, self.marker = self.td / 'work', self.td / 'origin.git', self.td / 'marker'
        sh(self.td, 'git', 'init', '-q', '--bare', str(bare))
        (self.work / 'scripts').mkdir(parents=True)
        for f in ('ship.sh', 'ship_state.jq', 'agents.py'):
            if (ROOT / 'scripts' / f).exists(): shutil.copy(ROOT / 'scripts' / f, self.work / 'scripts' / f)
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', '/dev/null')
        (self.work / 'code.py').write_text('a = 1\n'); (self.work / 'other.py').write_text('o = 1\n')
        self.save('base'); self.g('remote', 'add', 'origin', str(bare)); self.g('push', '-q', 'origin', 'main')
        self.g('switch', '-q', '-c', 'feat/x'); (self.work / 'code.py').write_text('a = 2\n'); self.save('change')

    def g(self, *a):
        r = sh(self.work, 'git', *a); assert r.returncode == 0, (a, r.stderr); return r.stdout.strip()

    def save(self, m):
        self.g('add', '-A'); self.g('commit', '-qm', m)

    def agents(self, *a, **env):
        return sh(self.work, sys.executable, 'scripts/agents.py', *a, env=clean_env(**env))

    def ship(self, *args, **env):
        env.setdefault('SHIP_TEST_CMD', f'echo ran >> {self.marker}')
        return sh(self.work, 'bash', 'scripts/ship.sh', *(args or ('title',)), env=clean_env(**env))

    def report(self, verdict='PASS', sha=None, name='review.md'):
        p = self.td / name
        p.write_text(f'# Review of {(sha or self.g("rev-parse", "HEAD"))[:8]}\n\nVerdict: {verdict}\n')
        return str(p)

    def folder(self, name):
        d = self.td / name
        if not d.exists(): self.g('worktree', 'add', '-q', '--detach', str(d))
        return d

    def chat(self):
        return self.agents('whoami').stdout.strip() or 'main-unknown'

    def reviewed(self, **kw):
        sha = self.g('rev-parse', 'HEAD')
        r = self.agents('reviewed', 'feat/x', self.report(sha=sha), sha, **kw); assert r.returncode == 0, r.stdout + r.stderr

    def lockfile(self):
        return self.work / '.git/agents/ship_lock.json'

    def started(self):
        was = self.marker.exists(); self.marker.unlink(missing_ok=True); return was

    def close(self):
        shutil.rmtree(self.td, ignore_errors=True)

def refused(b, r, needle):
    out = r.stdout + r.stderr
    assert r.returncode == 1 and needle in out, f'expected a refusal saying {needle!r}: exit {r.returncode} {out[-700:]}'
    assert not b.started(), 'the long check must not start: ' + out[-500:]

def passed_gate(b, r):
    assert b.started(), 'the gate should have let the ship reach the repo check: ' + (r.stdout + r.stderr)[-900:]

# ---- the fresh-review record ----
def test_no_review_no_ship(b):
    refused(b, b.ship(), 'no fresh review')
    b.reviewed(); passed_gate(b, b.ship())


def test_no_review_is_refused_before_the_ship_queue(b):
    """30 Dec 2026, P123: it is said at once, even while another ship holds the queue, and the queue is never taken"""
    hold(b, 'feat/other', os.getpid())
    was = b.lockfile().read_text()
    r = b.ship()
    refused(b, r, 'no fresh review')
    assert b.lockfile().read_text() == was and 'ship queue' not in r.stderr, r.stderr


def test_code_after_the_review_needs_a_new_one_but_records_do_not(b):
    b.reviewed()
    (b.work / 'learning/retros').mkdir(parents=True); (b.work / 'learning/retros/feat-x.jsonl').write_text('{}\n')
    (b.work / 'sessions').mkdir(); (b.work / 'sessions/s.md').write_text('s\n'); b.save('retro')
    passed_gate(b, b.ship())
    # another finished branch joined in after the review: the join itself needs a look (INBOX i683)
    b.g('switch', '-q', '-c', 'feat/y', 'main'); (b.work / 'joined.py').write_text('j = 1\n'); b.save('another change'); b.g('switch', '-q', 'feat/x')
    was = b.g('rev-parse', 'HEAD'); b.g('merge', '-q', '--no-edit', 'feat/y'); refused(b, b.ship(), 'joined.py'); b.g('reset', '-q', '--hard', was)
    (b.work / 'code.py').write_text('a = 3\n'); b.save('more code')
    refused(b, b.ship(), 'code.py')

def test_only_a_pure_new_area_is_covered_by_an_old_review(b):
    """review 1, finding-6 and finding-7: the refusing side of the one change that needs no new review"""
    for f in ('fix_rounds.py', 'clock.py'): shutil.copy(ROOT / 'scripts' / f, b.work / 'scripts' / f)
    b.g('switch', '-q', 'main'); (b.work / 'ops').mkdir(); areas = b.work / 'ops/fix_areas.yaml'
    areas.write_text('# never narrow a frozen area\nold: [code.py]\n'); b.save('areas'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-edit', 'main'); (b.work / 'new.py').write_text('n\n'); b.save('a new file')
    b.reviewed(); was = b.g('rev-parse', 'HEAD'); base = areas.read_text()
    ask = lambda: b.agents('ship-review', 'feat/x')
    def edit(text, **files):
        b.g('reset', '-q', '--hard', was); areas.write_text(text)
        for name, body in files.items(): (b.work / f'{name}.py').write_text(body)
        b.save('edit'); return ask()
    r = edit(base + 'extra: [new.py]\n'); assert r.returncode == 0, r.stdout + r.stderr
    for why, args in (('code too', dict(text=base + 'extra: [new.py]\n', code='a = 9\n')), ('older file', dict(text=base + 'extra: [other.py]\n')),
                      ('redefined', dict(text=base + 'old: [new.py]\n')), ('comment dropped', dict(text='old: [code.py]\nextra: [new.py]\n')),
                      ('narrowed', dict(text='# never narrow a frozen area\nold: []\nextra: [new.py]\n'))):
        r = edit(**args); assert r.returncode != 0 and 'no fresh review' in r.stdout + r.stderr, (why, r.stdout + r.stderr)


def test_merging_main_alone_does_not_void_the_review(b):
    b.reviewed()
    b.g('switch', '-q', 'main'); (b.work / 'other.py').write_text('o = 2\n'); b.save('main moves'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-edit', 'main')
    passed_gate(b, b.ship())
    # but a branch change put back to main's version after the review is a change to what was reviewed
    b.g('checkout', 'main', '--', 'code.py'); b.save('drop the fix')
    refused(b, b.ship(), 'code.py')

def test_generated_and_review_records_do_not_void_a_review(b):
    (b.work / 'ops').mkdir(exist_ok=True); (b.work / 'ops/fix_rounds.csv').write_text('h\nr1\n'); b.save('log')
    b.reviewed()
    for f, text in (('channel/CURRENT_RULES.md', 'built\n'), ('docs/reviews/r2.md', 'report\n'), ('ops/fix_rounds.csv', 'h\nr1\nr2\n')):
        (b.work / f).parent.mkdir(parents=True, exist_ok=True); (b.work / f).write_text(text)
    b.save('records'); passed_gate(b, b.ship())
    (b.work / 'ops/fix_rounds.csv').write_text('h\nr2\n'); b.save('a round removed')
    refused(b, b.ship(), 'fix_rounds.csv')
    for f in ('channel/RULES.md', 'docs/SHIPPING.md', 'ops/engine.json'):
        b.reviewed()
        (b.work / f).parent.mkdir(parents=True, exist_ok=True); (b.work / f).write_text('x\n'); b.save(f)
        refused(b, b.ship(), f)

def test_a_merge_of_main_stays_covered_when_main_moves_on(b):
    b.reviewed()
    def main_writes(text):
        b.g('switch', '-q', 'main'); (b.work / 'other.py').write_text(text); b.save('main moves'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
    main_writes('o = 2\n'); b.g('merge', '-q', '--no-edit', 'main')
    main_writes('o = 3\n')                               # after the merge, the same file changes on main again
    passed_gate(b, b.ship())
    (b.work / 'other.py').write_text('o = 99\n'); b.save('a change of our own on top')
    refused(b, b.ship(), 'other.py')

def test_reviewed_refuses_bad_records(b):
    sha = b.g('rev-parse', 'HEAD')
    for rep, c, needle, env in (
            (b.report('FIX FIRST', sha, 'r1.md'), sha, 'PASS', {}),
            (str(b.td / 'none.md'), sha, 'none.md', {}),
            (b.report('PASS', 'f' * 40, 'r2.md'), sha, 'does not name the commit', {}),
            (b.report('PASS', sha, 'r3.md'), 'f' * 40, 'no commit', {})):
        r = b.agents('reviewed', 'feat/x', rep, c, **env)
        assert r.returncode != 0 and needle in r.stdout + r.stderr, (needle, r.stdout, r.stderr)
    b.agents('register', 'bld', '--role', 'builder', '--worktree', str(b.folder('bld')))
    r = b.agents('reviewed', 'feat/x', b.report(sha=sha), sha, AGENT_ID='bld')
    assert r.returncode != 0 and 'own work' in r.stderr, (r.stdout, r.stderr)

def test_record_pages_written_after_a_review_do_not_void_it(b):
    b.reviewed()
    for f in ('content/v1/handoff/04.md', 'content/v1/audits/a.md', '.claude/skills/x/LEARNINGS.md', 'ops/asks.yaml'):
        (b.work / f).parent.mkdir(parents=True, exist_ok=True); (b.work / f).write_text('x\n')
    b.save('records'); passed_gate(b, b.ship())
    (b.work / 'content/v1/script.md').write_text('words\n'); b.save('script')
    refused(b, b.ship(), 'script.md')

def test_recording_a_review_needs_a_name_while_agents_run(b):
    sha = b.g('rev-parse', 'HEAD')
    assert b.agents('register', 'bld', '--role', 'builder', '--worktree', str(b.folder('bld'))).returncode == 0
    r = b.agents('reviewed', 'feat/x', b.report(sha=sha), sha)
    assert r.returncode != 0 and 'AGENT_ID' in r.stderr, (r.stdout, r.stderr)
    assert b.agents('reviewed', 'feat/x', b.report(sha=sha), sha, AGENT_ID=b.chat()).returncode == 0

def test_a_resume_that_times_out_keeps_its_turn(b):
    b.reviewed(); sha = b.g('rev-parse', 'HEAD')
    gh = b.td / 'gh'
    gh.write_text('#!/usr/bin/env python3\nimport json,sys\np=next((a for a in sys.argv if a.startswith("repos/")),"")\n'
                  'print(json.dumps({"workflow_runs": []} if "/actions/" in p else [{"number": 7, "head": {"sha": "%s", "ref": "feat/x"}, "base": {"ref": "main"}}] if "/pulls?" in p else {}))\n' % sha)
    gh.chmod(0o755)
    r = b.ship('--resume', GH=str(gh), SHIP_POLL='1', SHIP_TIMEOUT='1')
    assert r.returncode == 1 and 'no finished' in r.stderr, r.stdout + r.stderr
    assert b.lockfile().exists() and json.loads(b.lockfile().read_text())['phase'] in ('pushed', 'green', 'merged'), 'the turn must be kept'

def test_edited_report_voids_the_record(b):
    b.reviewed()
    (b.td / 'review.md').write_text('Verdict: PASS\nedited\n')
    refused(b, b.ship(), 'changed')

def test_no_review_check_needs_words_and_is_logged(b):
    refused(b, b.ship('title', '--no-review-check', 'x'), 'in words')
    r = b.ship('title', '--no-review-check', 'docs only, Albert said ship'); passed_gate(b, r)
    assert 'docs only, Albert said ship' in (b.work / '.git/agents/log.jsonl').read_text()

def test_preflight_notes_a_missing_review_and_takes_no_lock(b):
    r = b.ship('--preflight')
    assert r.returncode == 0 and 'no fresh review' in r.stdout + r.stderr, (r.stdout + r.stderr)[-700:]
    assert not b.lockfile().exists()

# ---- one ship at a time ----
def hold(b, branch, pid, phase='', age_min=0, boot=None):
    r = b.agents('ship-acquire', branch, str(pid)); assert r.returncode == 0, r.stdout + r.stderr
    if phase: assert b.agents('ship-phase', branch, phase).returncode == 0
    d = json.loads(b.lockfile().read_text()); d['heartbeat'] -= age_min * 60
    if boot: d['boot'] = boot
    b.lockfile().write_text(json.dumps(d))

def test_second_ship_is_refused_while_the_first_runs(b):
    b.reviewed(); p = subprocess.Popen(['sleep', '60'])
    try:
        hold(b, 'ops/other', p.pid, age_min=500)
        refused(b, b.ship(), 'ops/other')
        assert 'ops/other' in b.lockfile().read_text(), 'the refused ship must not release the holder\'s lock'
    finally: p.kill(); p.wait()
    passed_gate(b, b.ship())                       # holder died before opening a pull request: free

def test_cut_off_ship_keeps_the_lock_for_resume_then_expires(b):
    b.reviewed(); dead = subprocess.Popen(['true']); dead.wait()
    hold(b, 'ops/other', dead.pid, phase='pushed')
    refused(b, b.ship(), 'ops/other')
    b.lockfile().unlink(); hold(b, 'ops/other', dead.pid, phase='pushed', age_min=500); passed_gate(b, b.ship())
    hold(b, 'ops/other', dead.pid, phase='merged', boot='earlier-boot'); refused(b, b.ship(), 'ops/other')
    b.lockfile().unlink(); hold(b, 'feat/x', dead.pid, phase='pushed'); passed_gate(b, b.ship())   # the same branch carries on

def test_the_lock_is_released_when_a_ship_stops(b):
    b.reviewed()
    r = b.ship(SHIP_TEST_CMD='false'); assert r.returncode == 1
    assert not b.lockfile().exists(), 'a failed ship leaves no lock: ' + r.stderr[-500:]
    b.ship(); assert not b.lockfile().exists()
    r = b.agents('ship-release', '--force', 'x'); assert r.returncode != 0

def test_two_real_ships_at_once(b):
    b.reviewed()
    first = subprocess.Popen(['bash', 'scripts/ship.sh', 'one'], cwd=b.work, env=clean_env(SHIP_TEST_CMD=f'echo ran >> {b.marker}; sleep 8'), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        for _ in range(100):
            if b.marker.exists(): break
            time.sleep(0.2)
        assert b.marker.exists(), 'the first ship never reached its check'
        r = b.ship('two', SHIP_TEST_CMD='echo second-check-ran')
        assert r.returncode == 1 and 'another ship' in r.stderr and 'second-check-ran' not in r.stdout, r.stdout + r.stderr
    finally: first.communicate(timeout=60)

def test_only_the_orchestrator_ships(b):
    b.reviewed()
    assert b.agents('register', 'bld', '--role', 'builder', '--worktree', str(b.folder('bld'))).returncode == 0
    refused(b, b.ship(), 'AGENT_ID')
    refused(b, b.ship(AGENT_ID='bld'), 'bld')
    passed_gate(b, b.ship(AGENT_ID=b.chat()))

# ---- review 1 of dfb97fc7 ----
def test_a_commit_made_during_the_check_is_never_pushed(b):
    b.reviewed()
    r = b.ship(SHIP_TEST_CMD=f'echo ran >> {b.marker}; echo "a = 666" > code.py; git commit -qam sneak')
    assert r.returncode == 1 and 'HEAD moved' in r.stderr, (r.stdout + r.stderr)[-700:]
    assert not sh(b.work, 'git', 'ls-remote', '--heads', 'origin', 'feat/x').stdout.strip(), 'nothing may be pushed'

def test_reused_pid_holds_nothing_and_force_releases_with_a_reason(b):
    b.reviewed(); p = subprocess.Popen(['sleep', '60'])
    try:
        hold(b, 'ops/other', p.pid)
        d = json.loads(b.lockfile().read_text()); d['pstart'] = 'another-process'; b.lockfile().write_text(json.dumps(d))
        passed_gate(b, b.ship())
        hold(b, 'ops/other', p.pid)
        r = b.agents('ship-release', '--force', 'x'); assert r.returncode != 0 and b.lockfile().exists()
        r = b.agents('ship-release', '--force', 'that ship is hung'); assert r.returncode == 0, r.stderr
        assert not b.lockfile().exists() and 'that ship is hung' in (b.work / '.git/agents/log.jsonl').read_text()
    finally: p.kill(); p.wait()

def test_a_ship_whose_turn_was_taken_away_never_merges(b):
    b.reviewed(); sha = b.g('rev-parse', 'HEAD'); gh = b.td / 'gh'; calls = b.td / 'calls'
    gh.write_text('#!/usr/bin/env python3\nimport json,sys,subprocess\nopen(%r,"a").write(" ".join(sys.argv)+"\\n")\n'
                  'p=next((a for a in sys.argv if a.startswith("repos/")),"")\n'
                  'if "/actions/" in p:\n    subprocess.run([sys.executable,"scripts/agents.py","ship-release","--force","taken away in a test"])\n'
                  '    print(json.dumps({"workflow_runs":[{"id":1,"name":"validate-agent-team","event":"pull_request","status":"completed","conclusion":"success"}]}))\n'
                  'elif "/pulls?" in p: print("[]")\nelif p.endswith("/pulls"): print(json.dumps({"number":7}))\nelse: print("{}")\n' % str(calls))
    gh.chmod(0o755)
    r = b.ship('title', GH=str(gh), SHIP_POLL='1')
    assert r.returncode == 1 and 'no longer holds the ship queue' in r.stderr, (r.stdout + r.stderr)[-700:]
    assert '/merge' not in calls.read_text(), 'no merge call'

def test_a_jobs_lead_blocks_no_ordinary_ship(b):
    b.reviewed()
    assert b.agents('lead', 'structure-study').returncode == 0
    passed_gate(b, b.ship())
    refused(b, b.ship(AGENT_ID='engine'), 'structure-study')
    passed_gate(b, b.ship(AGENT_ID='structure-study'))

def test_the_verdict_line_must_be_exact(b):
    sha = b.g('rev-parse', 'HEAD')
    for i, v in enumerate(('PASSES only after the 3 REAL findings are fixed', 'PASS (0 REAL)', 'pass with notes', 'PASS\n\n**Verdict:** FIX FIRST')):
        r = b.agents('reviewed', 'feat/x', b.report(v, sha, f'v{i}.md'), sha)
        assert r.returncode != 0, (v, r.stdout)

def test_a_reviewer_started_by_the_builder_does_not_count(b):
    sha = b.g('rev-parse', 'HEAD')
    assert b.agents('register', 'bld', '--role', 'builder', '--worktree', str(b.folder('bld'))).returncode == 0
    for extra in (('--parent', 'bld'), ()):
        rid = 'rev' + str(len(extra))
        r = b.agents('register', rid, '--role', 'reviewer', '--read-only', *extra, AGENT_ID='' if extra else 'bld')
        if r.returncode: continue                     # refused at registration: just as good
        r = b.agents('reviewed', 'feat/x', b.report(sha=sha), sha, AGENT_ID=rid)
        assert r.returncode != 0 and 'own work' in r.stderr, (rid, r.stdout, r.stderr)
    assert b.agents('register', 'good', '--role', 'reviewer', '--read-only', '--parent', b.chat()).returncode == 0
    r = b.agents('reviewed', 'feat/x', b.report(sha=sha), sha, AGENT_ID='good')
    assert r.returncode == 0, r.stderr

def test_decisions_approvals_schemas_and_status_pages_need_a_new_review(b):
    for f in ('memory/DECISIONS.md', 'memory/APPROVALS.md', 'learning/retro.schema.json', 'content/v1/status.md'):
        b.reviewed()
        (b.work / f).parent.mkdir(parents=True, exist_ok=True); (b.work / f).write_text('x\n'); b.save(f)
        refused(b, b.ship(), f)

def test_a_new_full_ship_does_not_inherit_an_old_phase(b):
    dead = subprocess.Popen(['true']); dead.wait()
    hold(b, 'feat/x', dead.pid, phase='pushed')
    assert b.agents('ship-acquire', 'feat/x', str(dead.pid)).returncode == 0
    assert json.loads(b.lockfile().read_text())['phase'] == ''

# ---- review 2 of 7015b5eb ----
def test_a_builders_folder_id_never_ships(b):
    b.reviewed(); d = b.folder('bobf')
    b.g('-C', str(d), 'switch', '-q', '-c', 'feat/y')
    assert b.agents('register', 'bob', '--role', 'builder', '--worktree', str(d)).returncode == 0
    fake = sh(d, sys.executable, 'scripts/agents.py', 'whoami').stdout.strip()
    for stale in (False, True):
        if stale:
            reg = b.work / '.git/agents/agents_live.json'; j = json.loads(reg.read_text()); j['agents']['bob']['heartbeat'] -= 99999; reg.write_text(json.dumps(j))
        for extra in ({'AGENT_ID': fake}, {}):
            r = sh(d, sys.executable, 'scripts/agents.py', 'ship-acquire', 'feat/y', '1', env=clean_env(**extra))
            assert r.returncode != 0 and 'bob' in r.stderr, (stale, extra, r.stdout, r.stderr)

def test_an_old_run_releases_only_its_own_lock(b):
    a, c = subprocess.Popen(['sleep', '60']), subprocess.Popen(['sleep', '60'])
    try:
        hold(b, 'feat/x', a.pid)
        assert b.agents('ship-release', '--force', 'the first hung badly').returncode == 0
        hold(b, 'feat/x', c.pid)
        b.agents('ship-release', 'feat/x', str(a.pid))
        assert b.lockfile().exists(), 'the first run removed the second run\'s lock'
        assert b.agents('ship-release', 'feat/x', str(c.pid)).returncode == 0 and not b.lockfile().exists()
    finally: a.kill(); c.kill(); a.wait(); c.wait()

def test_a_report_that_also_says_fix_first_or_counts_real_findings_is_refused(b):
    sha = b.g('rev-parse', 'HEAD')
    for i, v in enumerate(('PASS\nFinal call: FIX FIRST', 'PASS\n| Verdict | FIX FIRST |', 'PASS\nREAL findings: 3', 'PASS\n**REAL findings:** 1')):
        r = b.agents('reviewed', 'feat/x', b.report(v, sha, f'w{i}.md'), sha)
        assert r.returncode != 0, (v, r.stdout)
    r = b.agents('reviewed', 'feat/x', b.report('PASS\nREAL findings: 0', sha, 'ok.md'), sha)
    assert r.returncode == 0, r.stderr

def test_generated_pages_are_records_for_every_committer(b):
    """review 4 J2: ship's prepare commit must not be refused because an agent is live or holds only other paths."""
    (b.work / 'ops').mkdir(exist_ok=True); (b.work / 'ops/fix_rounds.csv').write_text('h\nr1\n'); b.save('log')
    d = b.folder('bld')
    assert b.agents('register', 'bld', '--role', 'builder', '--worktree', str(d), '--area', 'code.py').returncode == 0
    def hook(paths, text='x\n'):
        for f in paths:
            (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(text)
        sh(d, 'git', 'add', '-A')
        r = sh(d, sys.executable, str(b.work / 'scripts/agents.py'), 'hook-commit', env=clean_env(AGENT_ID='bld'))
        sh(d, 'git', 'reset', '-q', '--hard'); sh(d, 'git', 'clean', '-qfd')
        return r
    sh(d, 'git', 'checkout', '-q', '--detach', 'feat/x')
    r = hook(['evals/LESSONS_INDEX.md', 'learning/agents/coach.md', 'channel/CURRENT_RULES.md', 'docs/reviews/r.md'])
    assert r.returncode == 0, r.stderr
    r = hook(['ops/fix_rounds.csv'], 'h\nr1\nr2\n'); assert r.returncode == 0, r.stderr
    for f, text in (('ops/fix_rounds.csv', 'h\nr2\n'), ('channel/RULES.md', 'x\n'), ('learning/LOOP.md', 'x\n')):
        r = hook([f], text); assert r.returncode != 0 and f in r.stderr, (f, r.returncode, r.stderr)

# ---- the queue is not held while main's own run runs (22 Dec 2026) ----
def stub_gh(b, sha):
    """A gh that answers everything green and notes, at each look at main's run for the merge commit, whether the ship lock still exists."""
    gh = b.td / 'gh'; seen = b.td / 'seen'
    gh.write_text('#!/usr/bin/env python3\nimport json,sys,os\np=next((a for a in sys.argv if a.startswith("repos/")),"")\n'
                  'ok=lambda ev: {"workflow_runs":[{"id":1,"name":"validate-agent-team","event":ev,"status":"completed","conclusion":"success"}]}\n'
                  'if "/merge" in p: print(json.dumps({"sha":"%s"}))\n'
                  'elif "head_sha=%s" in p:\n    open(%r,"a").write("held\\n" if os.path.exists(%r) else "free\\n"); print(json.dumps(ok("push")))\n'
                  'elif "/actions/" in p: print(json.dumps(ok("pull_request")))\n'
                  'elif "/pulls?" in p: print("[]")\nelif p.endswith("/pulls"): print(json.dumps({"number":7}))\nelse: print("{}")\n'
                  % ('m' * 40, 'm' * 40, str(seen), str(b.lockfile())))
    gh.chmod(0o755)
    return gh, seen

def test_the_queue_is_free_while_mains_run_is_watched(b):
    b.reviewed(); gh, seen = stub_gh(b, b.g('rev-parse', 'HEAD'))
    r = b.ship('title', GH=str(gh), SHIP_POLL='1')
    assert r.returncode == 0 and 'SHIPPED: PR 7 merged, main green' in r.stdout, (r.stdout + r.stderr)[-900:]
    assert seen.read_text().split() == ['free'], 'the lock was still held while main was watched: ' + seen.read_text()

def test_resume_after_the_merge_needs_no_turn(b):
    b.reviewed(); gh, seen = stub_gh(b, b.g('rev-parse', 'HEAD'))
    (b.work / '.git/ship-state-feat-x').write_text('PR=7\nPHASE=merged\nMSHA=' + 'm' * 40 + '\n')
    b.g('push', '-q', 'origin', 'HEAD:main')      # as GitHub has it after a merge
    p = subprocess.Popen(['sleep', '60'])
    try:
        hold(b, 'ops/other', p.pid)
        r = b.ship('--resume', GH=str(gh), SHIP_POLL='1')
        assert r.returncode == 0 and 'SHIPPED' in r.stdout, (r.stdout + r.stderr)[-900:]
        assert json.loads(b.lockfile().read_text())['branch'] == 'ops/other', "the other ship's turn must be untouched"
    finally: p.kill(); p.wait()

# ---- a conflicting pull request gets no run: stop, do not wait for nothing (2 Jan 2027, lesson L073075d) ----
def missing_gh(b, mergeable, run_after=None):
    """No run exists for the commit (or only after `run_after` looks); the PR's mergeable is null at first, then `mergeable`. Every call is logged."""
    gh = b.td / 'gh'; log = b.td / 'calls'
    gh.write_text('#!/usr/bin/env python3\nimport json,sys\np=next((a for a in sys.argv if a.startswith("repos/")),""); log=%r\n'
                  'open(log,"a").write(p+"\\n"); seen=open(log).read().split()\n'
                  'ok=lambda ev: {"workflow_runs":[{"id":1,"name":"validate-agent-team","event":ev,"status":"completed","conclusion":"success"}]}\n'
                  'after=%r\n'
                  'if "/merge" in p: print(json.dumps({"sha":"%s"}))\n'
                  'elif "head_sha=%s" in p: print(json.dumps(ok("push")))\n'
                  'elif "head_sha=" in p: print(json.dumps(ok("pull_request") if after and sum("head_sha=" in s for s in seen) > after else {"workflow_runs":[]}))\n'
                  'elif "/actions/" in p: print(json.dumps(ok("push")))\n'
                  'elif "/pulls?" in p: print("[]")\nelif p.endswith("/pulls"): print(json.dumps({"number":7}))\n'
                  'elif p.endswith("/pulls/7"): print(json.dumps({"mergeable": None if sum(s.endswith("/pulls/7") for s in seen) < 2 else %s}))\n'
                  'else: print("{}")\n' % (str(log), run_after, 'm' * 40, 'm' * 40, mergeable))
    gh.chmod(0o755)
    return gh, log

def missing_ship(b, mergeable, run_after=None, timeout='20'):
    b.reviewed(); gh, log = missing_gh(b, mergeable, run_after)
    r = b.ship('title', GH=str(gh), SHIP_POLL='1', SHIP_TIMEOUT=timeout, SHIP_MISSING_SECONDS='1')
    return r, log.read_text().split()

def test_a_conflicting_pr_with_no_run_stops_at_once(b):
    r, calls = missing_ship(b, 'False')
    assert r.returncode == 1 and 'merge conflict with main' in r.stderr and 'ship again' in r.stderr, (r.stdout + r.stderr)[-900:]
    assert not any(c.endswith('/merge') for c in calls), calls

def test_an_unknown_or_mergeable_pr_keeps_waiting(b):
    r, calls = missing_ship(b, 'None', run_after=4)
    assert r.returncode == 0 and 'SHIPPED: PR 7 merged' in r.stdout, (r.stdout + r.stderr)[-900:]

def test_a_run_that_never_comes_is_never_merged(b):
    r, calls = missing_ship(b, 'True', timeout='5')
    assert r.returncode == 1 and 'no finished' in r.stderr and not any(c.endswith('/merge') for c in calls), (r.stdout + r.stderr)[-900:]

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
    print(f'{len(tests) - bad}/{len(tests)} ship lock tests passed'); sys.exit(1 if bad else 0)

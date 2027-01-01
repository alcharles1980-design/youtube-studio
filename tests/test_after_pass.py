"""scripts/after_pass.sh and scripts/main_moved.sh (23 Dec 2026). Run: python3 tests/test_after_pass.py [test name ...]
Scratch repositories only; origin is a local bare repository, so nothing reaches GitHub. agents.py, review.py, fix_rounds.py, retro.py and learn.py
are the real ones; the generators and the hand-off check are stand-ins."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
COPY = ['scripts', 'pipeline/qa', 'ops/fix_areas.yaml', 'learning/retro.schema.json', 'evals/levels.yaml', 'tests/test_append_only.py']
TASK = 'the change under test'
# once review.py counts rounds per change it requires --change: every run below then states one
TAKES = '--change' in (ROOT / 'scripts/review.py').read_text()
CHANGE = ['--change', 'thing'] if TAKES else []


def clean_env(**extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_', 'SHIP_', 'AFTER_', 'MAIN_', 'SLOT'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t',
             AFTER_PASS_SLOT='', PYTHONDONTWRITEBYTECODE='1')
    e.update(extra)
    return e


def sh(cwd, *cmd, env=None):
    return subprocess.run([str(c) for c in cmd], cwd=cwd, env=env or clean_env(), capture_output=True, text=True, timeout=120)


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)


class Box:
    def __init__(self):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='ap-')).resolve()
        self.work, self.bare = self.td / 'work', self.td / 'origin.git'
        sh(self.td, 'git', 'init', '-q', '--bare', self.bare)
        for c in COPY:
            src, dst = ROOT / c, self.work / c
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir(): shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__'))
            else: shutil.copy(src, dst)
        put(self.work / 'scripts/ship.sh', 'GENERATORS=("gen.py one" "absent.py two")\n')
        put(self.work / 'scripts/gen.py', 'import pathlib\np = pathlib.Path("content/BOARD.md"); p.parent.mkdir(exist_ok=True); p.write_text("board\\n")\n')
        put(self.work / 'scripts/handoff_check.py', f'import pathlib, sys\nif pathlib.Path({str(self.td / "handoff_fails")!r}).exists(): print("FAIL session: no next step"); sys.exit(1)\n')
        put(self.work / 'ops/fix_rounds.csv', 'date,area,event,real,findings,source,sha\n')
        put(self.work / 'channel/SCRIPT_FLAWS.md', '| ID | flaw |\n|---|---|\n| P' + '1 | slow |\n')
        put(self.work / 'code.py', 'a = 1\n'); put(self.work / '.gitignore', '__pycache__/\nlearning/QUEUE.md\nlearning/REPORT.md\nWORK/\n')
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', self.td / 'hooks')
        self.save('base'); self.g('remote', 'add', 'origin', self.bare); self.g('push', '-q', 'origin', 'main')
        self.g('switch', '-q', '-c', 'feat/x'); put(self.work / 'code.py', 'a = 2\n'); self.save('change')
        self.g('push', '-q', 'origin', 'feat/x')
        self.sha = self.g('rev-parse', 'HEAD')
        put(self.td / 'gh', '#!/bin/sh\ncat "$(dirname "$0")/gh.json"\n'); (self.td / 'gh').chmod(0o755)
        put(self.td / 'gh.json', '{"workflow_runs": []}')

    def push_change(self, rel, text):
        put(self.work / rel, text); self.save('change ' + rel); self.g('push', '-q', 'origin', 'feat/x')
        self.sha = self.g('rev-parse', 'HEAD')

    def g(self, *a, cwd=None):
        r = sh(cwd or self.work, 'git', *a); assert r.returncode == 0, (a, r.stderr); return r.stdout.strip()

    def save(self, m):
        self.g('add', '-A'); self.g('commit', '-qm', m)

    def report(self, body=None, name='thing_review1.md', head='Area: status\nREAL findings: 0\n', verdict='Verdict: PASS\n'):
        p = self.td / name
        p.write_text(f'{head}\nReviewed: commit {self.sha[:8]}, fresh context.\n{body or ""}\n{verdict}')
        return p

    def run(self, report=None, *extra, agent='render-engineer', **env):
        args = [report or self.report(), '--task', TASK] + (['--agent', agent] if agent else []) + (list(extra) if '--change' in extra else CHANGE + list(extra))
        return sh(self.work, 'bash', 'scripts/after_pass.sh', *args, env=self.env(**env))

    def env(self, **e):
        return clean_env(**{'GH': str(self.td / 'gh'), 'SHIP_REPO': 'o/r', **e})

    def common(self):
        return self.work / '.git'

    def queue(self):
        f = self.common() / 'ready_to_ship'
        return f.read_text().splitlines() if f.exists() else []

    def state(self):
        """Everything a refused run must leave as it was."""
        return (self.g('rev-parse', 'HEAD'), self.g('status', '--porcelain', '--untracked-files=all'), self.g('ls-remote', 'origin'), self.queue(),
                (self.common() / 'agents/reviews.json').exists(), (self.common() / 'after_pass.json').exists(),
                (self.work / 'ops/fix_rounds.csv').read_text(), (self.work / 'docs').exists())

    def rows(self):
        return (self.work / 'ops/fix_rounds.csv').read_text().count(',status,review,')

    def retros(self):
        f = self.work / 'learning/retros/feat-x.jsonl'
        return len(f.read_text().splitlines()) if f.exists() else 0

    def hook(self, name, body, where=None):
        f = (where or self.td / 'hooks') / name
        put(f, '#!/bin/sh\n' + body); f.chmod(0o755)

    def kill_line(self):
        """Shell that kills the after_pass process above itself (only an ancestor of the caller, never another run)."""
        return ('p=$PPID\nwhile [ "$p" -gt 1 ]; do\n  if tr "\\0" " " < /proc/$p/cmdline | grep -q "after_pass[.]py"; then kill -9 $p; break; fi\n'
                '  p=$(sed -n "s/^PPid:[[:space:]]*//p" /proc/$p/status)\ndone\nsleep 1\n')


def ready(b, r):
    assert r.returncode == 0, r.stdout + r.stderr
    head = b.g('rev-parse', 'HEAD')
    assert r.stdout.strip().splitlines()[-1] == f'READY TO SHIP feat/x {head}', r.stdout
    assert b.queue() == [f'READY TO SHIP feat/x {head}'], b.queue()
    assert b.g('ls-remote', 'origin', 'refs/heads/feat/x').split()[0] == head
    assert b.g('status', '--porcelain', '--untracked-files=all') == ''
    assert b.rows() == 1 and b.retros() == 1, (b.rows(), b.retros())
    assert not (b.common() / 'after_pass.json').exists()
    rec = json.loads((b.common() / 'agents/reviews.json').read_text())['feat/x']
    assert rec['commit'] == b.sha and rec['report'].endswith('docs/reviews/thing_review1.md'), rec


def refused(b, r_of, needle, code=1):
    before = b.state()
    r = r_of()
    out = r.stdout + r.stderr
    assert r.returncode == code and needle in out, f'wanted exit {code} saying {needle!r}; got {r.returncode}: {out[-600:]}'
    assert b.state() == before, f'something was written: {before} -> {b.state()}'
    assert b.retros() == 0


# ---- the whole way ----
def test_pass_report_goes_all_the_way(b):
    ready(b, b.run(None, '--gotcha', 'the box only has two processors', '--went-well', 'small change'))
    assert (b.work / 'content/BOARD.md').read_text() == 'board\n'
    row = json.loads((b.work / 'learning/retros/feat-x.jsonl').read_text())
    assert row['agents'] == ['render-engineer'] and row['gotchas'] == ['the box only has two processors'] and row['outcome'] == 'success'


def test_a_review_made_without_the_quick_checks_is_noted_and_goes_on(b):
    """INBOX i647: a note, never a refusal; the same words stay in the commit that saves the review"""
    body = lambda: b.g('log', '-1', '--format=%B', '--grep=review PASS saved')
    r = b.run(); ready(b, r); assert 'NOT on record' in r.stdout and 'before the review: NOT on record' in body(), r.stdout
    c = Box()
    try:
        put(c.common() / 'ready_for_review', f'feat/x {c.sha} 2026-12-30T00:00Z\n'); r = c.run(); ready(c, r)
        assert 'NOT on record' not in r.stdout and 'before the review: yes' in c.g('log', '-1', '--format=%B', '--grep=review PASS saved'), r.stdout
        d = Box(); (d.common() / 'ready_for_review').mkdir(); ready(d, d.run()); shutil.rmtree(d.td, ignore_errors=True)      # a record that cannot be read stops nothing
    finally: shutil.rmtree(c.td, ignore_errors=True)


def test_a_second_run_changes_nothing(b):
    ready(b, b.run()); head = b.g('rev-parse', 'HEAD')
    record = (b.common() / 'agents/reviews.json').read_text()
    ready(b, b.run())
    assert b.g('rev-parse', 'HEAD') == head and (b.common() / 'agents/reviews.json').read_text() == record


def test_a_marked_head_gets_one_plain_commit_on_top(b):
    ready(b, b.run())
    b.g('commit', '-q', '--allow-empty', '-m', 'cost row [CI Skip]'); b.g('push', '-q', 'origin', 'feat/x'); old = b.g('rev-parse', 'HEAD')
    r = b.run(); assert r.returncode == 0, r.stdout + r.stderr
    head = b.g('rev-parse', 'HEAD')
    assert b.g('rev-parse', 'HEAD~1') == old and '[CI' not in b.g('log', '-1', '--format=%B') and b.g('diff', old, head) == '', b.g('log', '-3', '--format=%B')
    assert b.g('ls-remote', 'origin', 'refs/heads/feat/x').split()[0] == head and b.queue()[-1] == f'READY TO SHIP feat/x {head}', b.queue()
    ready_again = b.run(); assert ready_again.returncode == 0 and b.g('rev-parse', 'HEAD') == head, ready_again.stdout + ready_again.stderr


def test_dry_run_writes_nothing(b):
    before = b.state()
    r = b.run(None, '--dry-run')
    assert r.returncode == 0 and 'every check passed' in r.stdout and b.state() == before, r.stdout + r.stderr


def test_area_from_the_flag(b):
    ready(b, b.run(b.report(head='REAL findings: 0\n'), '--area', 'status'))


def test_heavy_steps_use_the_shared_queue(b):
    slot = b.td / 'slot.sh'
    slot.write_text(f'echo "$SLOT_PRIO $@" >> {b.td}/slot.log\n"$@"\n')
    ready(b, b.run(AFTER_PASS_SLOT=str(slot)))
    log = (b.td / 'slot.log').read_text()
    for need in ('scripts/learn.py', 'scripts/gen.py one', 'scripts/handoff_check.py --before-push'):
        assert any(l.startswith('1 ') and need in l for l in log.splitlines()), (need, log)


# ---- refused before anything is written ----
def test_fail_report(b):
    refused(b, lambda: b.run(b.report(verdict='Verdict: FAIL\n')), 'only for a PASS')


def test_two_verdict_lines(b):
    refused(b, lambda: b.run(b.report(verdict='Verdict: PASS\nVerdict: PASS\n')), 'exactly one verdict line')
    refused(b, lambda: b.run(b.report(body='verdict: looks fine')), 'exactly one verdict line')
    refused(b, lambda: b.run(b.report(verdict='')), 'exactly one verdict line')


def test_real_row_or_count(b):
    table = '| id | label | what |\n|---|---|---|\n| 1 | REAL | broken |\n'
    refused(b, lambda: b.run(b.report(body=table)), 'REAL finding')
    refused(b, lambda: b.run(b.report(head='Area: status\nREAL findings: 2\n')), 'REAL finding')
    refused(b, lambda: b.run(b.report(head='Area: status\n')), 'no REAL table row', code=2)


def test_area(b):
    refused(b, lambda: b.run(b.report(head='Area: nowhere\nREAL findings: 0\n')), 'unknown area')
    refused(b, lambda: b.run(b.report(head='REAL findings: 0\n')), 'first line')
    refused(b, lambda: b.run(b.report(head='# Review\nArea: status\nREAL findings: 0\n')), 'first line')
    refused(b, lambda: b.run(None, '--area', 'voice'), 'disagrees')


def test_bare_rule_id_but_finding_names_are_fine(b):
    refused(b, lambda: b.run(b.report(body='It follows R' + '20z well.')), 'bare rule id')
    refused(b, lambda: b.run(b.report(body='The flaw P' + '1 is gone.')), 'bare rule id')
    table = '| id | label | what |\n|---|---|---|\n| P' + '1 | cosmetic | a name |\n\nSee thing_review1:P' + '1 again.'
    ready(b, b.run(b.report(body=table)))


def test_product_names_are_not_rule_ids(b):
    """30 Dec 2026, P120: Cloudflare's R2 and other letter+digit words are not ids; a real bare id still refuses and its line is quoted"""
    put(b.work / 'channel/RULES.md', '- **R2** Hook\n- **R18c** motion\n')
    b.save('rules'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    refused(b, lambda: b.run(b.report(body='The hook follows R' + '2 well.')), 'in: "The hook follows R' + '2 well."')
    refused(b, lambda: b.run(b.report(body='See R' + '18c.')), 'bare rule id')
    words = 'Files sit in Cloudflare R2 behind a Worker; the R2 bucket is private. Also S3, H264, a 10-Q, a T4, CO2 and R99.'
    ready(b, b.run(b.report(body=words)))


def test_every_fault_is_said_in_one_run_with_its_fix(b):
    """30 Dec 2026, P121: one fault a run cost three runs"""
    put(b.work / 'code.py', 'a = 3\n'); b.save('code after the review')      # not pushed either
    rep = b.report(head='Area: nowhere\nREAL findings: 0\n')
    before = b.state()
    r = b.run(rep, agent='nobody')
    assert r.returncode == 1 and b.state() == before, r.stdout + r.stderr
    for need in ('unknown area', '--new-area', 'has no card', 'not pushed', 'fix: git push -u origin feat/x', 'code changed after the reviewed commit', 'ready_for_review.py', 'faults'):
        assert need in r.stderr, (need, r.stderr)


def test_a_general_agent_card_is_accepted_and_scored_to_the_tool_owner(b):
    put(b.work / '.claude/agents/builder.md', '---\nname: builder\n---\n'); b.save('card'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    ready(b, b.run(agent='builder'))
    assert json.loads((b.work / 'learning/retros/feat-x.jsonl').read_text())['agents'] == ['coach']


def new_files(b):
    put(b.work / 'freshdir/worker.js', 'x\n'); b.save('new files'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')


def test_a_new_area_is_added_in_the_same_step(b):
    put(b.work / 'code.py', 'a = 2\n'); new_files(b)
    rep = b.report(head='Area: new-bits\nREAL findings: 0\n')
    r = b.run(rep, '--new-area', 'new-bits: [freshdir/*]')
    assert r.returncode == 0 and 'READY TO SHIP' in r.stdout, r.stdout + r.stderr
    assert (b.work / 'ops/fix_areas.yaml').read_text().endswith('new-bits: ["freshdir/*"]\n')
    assert (b.common() / 'agents/reviews.json').exists() and b.g('status', '--porcelain') == ''
    again = b.run(rep, '--new-area', 'new-bits: [freshdir/*]'); assert again.returncode == 0, again.stdout + again.stderr


def test_a_new_area_never_takes_files_that_were_there(b):
    new_files(b)
    rep = b.report(head='Area: new-bits\nREAL findings: 0\n')
    for globs, why in (('[freshdir/*, code.py]', 'not new'), ('["*"]', 'not new'), ('[later/*]', 'matches no file')):
        refused_rep = b.run(rep, '--new-area', f'new-bits: {globs}')
        assert refused_rep.returncode == 1 and why in refused_rep.stderr, (globs, refused_rep.stderr)
    put(b.work / 'scripts/status_now.py', 'x = 1\n'); b.save('touches a listed area'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    r = b.run(b.report(head='Area: new-bits\nREAL findings: 0\n'), '--new-area', 'new-bits: [freshdir/*]')
    assert r.returncode == 1 and 'these already do' in r.stderr and 'new-bits' not in (b.work / 'ops/fix_areas.yaml').read_text(), r.stderr


def test_a_pattern_that_starts_with_a_star_is_written_so_the_file_still_parses(b):
    """review 1, finding-3"""
    put(b.work / 'freshdir/a_worker.js', 'x\n'); b.save('new files'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    rep = b.report(head='Area: new-bits\nREAL findings: 0\n')
    r = b.run(rep, '--new-area', 'new-bits: ["*_worker.js"]')
    assert r.returncode == 0, r.stdout + r.stderr
    import yaml
    assert yaml.safe_load((b.work / 'ops/fix_areas.yaml').read_text())['new-bits'] == ['*_worker.js']


def test_a_name_that_is_not_text_writes_nothing(b):
    new_files(b); before = b.state(); was = (b.work / 'ops/fix_areas.yaml').read_text()
    for name in ('2026', 'on', 'null', '1x'):
        r = b.run(b.report(head=f'Area: {name}\nREAL findings: 0\n'), '--new-area', f'{name}: [freshdir/*]')
        assert r.returncode == 1 and '--new-area' in r.stderr, (name, r.stdout + r.stderr)
    assert b.state() == before and (b.work / 'ops/fix_areas.yaml').read_text() == was


def test_every_id_the_rule_pages_define_is_known(b):
    """review 1, finding-1 and finding-2; asked of the REAL pages"""
    import re
    sys.path.insert(0, str(ROOT / 'scripts')); import after_pass
    rules, flaws = after_pass.defined_ids()
    for page, rx, have in (('channel/RULES.md', r'(?m)^#{1,6} +(R\d+[a-z]{0,2})\b', rules), ('channel/RULES.md', r'(?m)^- \*\*(R\d+[a-z]{0,2})\b', rules),
                           ('channel/CURRENT_RULES.md', r'\*\*(R\d+[a-z]{0,2})\*\*', rules), ('channel/SCRIPT_FLAWS.md', r'(?m)^\| *\**([A-Z]\d+[a-z]?)\** *\|', flaws)):
        want = set(re.findall(rx, (ROOT / page).read_text()))
        assert want and want <= have, (page, sorted(want - have))
    assert {'R' + '21', 'R' + '2'} <= rules
    found = lambda t: [i for i, _ in after_pass.bare_ids(t)]
    for i in sorted(rules | flaws):
        assert found(f'It breaks {i}.') == [i], i
    r2 = 'R' + '2'
    for line in (f'{r2} is broken: the worker script skips the check', f'{r2} is not held in the storage step', f'the bucket breaks {r2}', f'Cloudflare R2 holds it, against {r2}',
                 f'see Rule:{r2}', f'| {r2} | the hook is weak |'):
        assert r2 in found(line), line
    assert not found('Cloudflare R2, an R2 bucket, R2 storage and R2 objects; Cloudflare\'s R2. See thing_review1:R' + '2.')


def test_agent_is_required_and_known(b):
    refused(b, lambda: b.run(agent=''), '--agent <name> is required')
    refused(b, lambda: b.run(agent='builder-of-things'), 'not a specialist')
    refused(b, lambda: b.run(agent='builder-of-things'), 'has no card')


def test_dirty_tree(b):
    b.report()
    put(b.work / 'new.py', 'x\n')
    refused(b, lambda: b.run(), 'not clean')
    (b.work / 'new.py').unlink(); put(b.work / 'code.py', 'a = 3\n')
    refused(b, lambda: b.run(), 'not clean')


def test_unpushed_head(b):
    put(b.work / 'memory/note.md', 'n\n'); b.save('a record, not pushed')
    refused(b, lambda: b.run(), 'not pushed')
    b.g('push', '-q', 'origin', ':feat/x')
    refused(b, lambda: b.run(), 'not on origin')


def test_code_after_the_reviewed_commit(b):
    put(b.work / 'code.py', 'a = 3\n'); b.save('more code'); b.g('push', '-q', 'origin', 'feat/x')
    refused(b, lambda: b.run(), 'code changed after the reviewed commit')
    refused(b, lambda: b.run(None, '--commit', b.g('rev-parse', 'HEAD')), 'does not name the commit')


def test_which_commit(b):
    first = b.sha
    put(b.work / 'memory/note.md', 'n\n'); b.save('record'); b.g('push', '-q', 'origin', 'feat/x')
    rec = b.g('rev-parse', 'HEAD')[:8]
    refused(b, lambda: b.run(b.report(body=f'Also seen {rec}.')), '2 commits of this branch')
    refused(b, lambda: b.run(b.report(body='', head='Area: status\nREAL findings: 0\n'), '--commit', 'deadbeef'), 'failed')
    r = b.run(b.report(body=f'Also seen {rec}.'), '--commit', first)
    assert r.returncode == 0, r.stdout + r.stderr


def test_on_main(b):
    b.report()
    b.g('switch', '-q', 'main')
    refused(b, lambda: b.run(), 'you are on main')


def builder_setup(b):
    wt = b.td / 'lead'; b.g('worktree', 'add', '-q', '--detach', wt)
    me = sh(wt, sys.executable, b.work / 'scripts/agents.py', 'whoami').stdout.strip()
    r = sh(wt, sys.executable, b.work / 'scripts/agents.py', 'register', 'builder-1', '--role', 'builder', '--parent', me, '--worktree', b.work, '--area', 'memory/MEMORY.md', 'evals/INBOX.md', env=clean_env(AGENT_ID=me))
    assert r.returncode == 0, r.stderr
    r = sh(b.work, sys.executable, 'scripts/kb.py', 'before', 'builder', 'ship', 'save a review that passed', env=clean_env(AGENT_ID='builder-1')); assert r.returncode == 0, r.stderr
    return wt, me, sh(b.work, sys.executable, 'scripts/agents.py', 'whoami').stdout.strip()


def not_recorded(b, r):
    assert r.returncode == 3 and 'NOT READY YET' in r.stdout and 'READY TO SHIP' not in r.stdout, r.stdout + r.stderr
    assert not (b.common() / 'agents/reviews.json').exists() and not b.queue()


def test_a_builder_cannot_record_its_own_review(b):
    wt, me, folder = builder_setup(b)
    # its own id, or the folder's chat id: everything else is done, the recording is left, and nothing says ready
    not_recorded(b, b.run(AGENT_ID='builder-1'))
    assert b.rows() == 1 and b.retros() == 1
    head = b.g('rev-parse', 'HEAD')
    r = b.run(AGENT_ID=folder); not_recorded(b, r)
    assert b.g('rev-parse', 'HEAD') == head
    # no id, or a made-up one, from the builder's folder: the same
    for who in ({}, {'AGENT_ID': 'main-made-up'}):
        not_recorded(b, b.run(**who))
    # the main chat that does not say who it is gets agents.py's own refusal
    r = sh(wt, 'bash', b.work / 'scripts/after_pass.sh', b.report(), '--work-copy', b.work, '--task', TASK, '--agent', 'render-engineer', *CHANGE, env=b.env())
    assert r.returncode == 1 and 'would not accept' in r.stderr and not b.queue(), r.stdout + r.stderr
    # the main chat runs the printed command from its own folder: recorded, no commit, ready
    cmd = b.run(AGENT_ID=folder).stdout.split('The main chat runs:\n', 1)[1].strip()
    assert cmd.startswith(f'cd {b.work} && ') and '--work-copy' in cmd, cmd
    cmd = cmd.replace(f'cd {b.work} && ', f'cd {wt} && ', 1)      # here the clone's first folder is the builder's own
    r = sh(wt, 'bash', '-c', cmd, env=b.env())
    assert r.returncode == 0, r.stdout + r.stderr
    assert b.queue() == [f'READY TO SHIP feat/x {head}'] and b.g('rev-parse', 'HEAD') == head
    assert json.loads((b.common() / 'agents/reviews.json').read_text())['feat/x']['by'] == me
    # once it is recorded, the builder's next run is simply ready
    r = b.run(AGENT_ID=folder); assert r.returncode == 0 and b.queue() == [f'READY TO SHIP feat/x {head}'], r.stdout + r.stderr


def test_the_main_chat_cannot_commit_in_a_builders_copy_without_the_lead(b):
    wt, me, folder = builder_setup(b)
    rep = b.report()
    go = lambda: sh(wt, 'bash', b.work / 'scripts/after_pass.sh', rep, '--work-copy', b.work, '--task', TASK, '--agent', 'render-engineer', *CHANGE, env=b.env(AGENT_ID=me))
    refused(b, go, 'you cannot commit in this work copy')
    assert sh(wt, sys.executable, b.work / 'scripts/agents.py', 'lead').returncode == 0
    ready(b, go())


def test_work_copy_must_be_of_this_clone(b):
    rep = b.report()
    go = lambda cwd, w: lambda: sh(cwd, 'bash', b.work / 'scripts/after_pass.sh', rep, '--work-copy', w, '--task', TASK, '--agent', 'render-engineer', *CHANGE, env=b.env())
    refused(b, go(b.td, b.work), 'same clone')
    refused(b, go(b.work, b.td / 'nowhere'), 'not a work copy')
    refused(b, go(b.work, b.td), 'not a work copy')


def test_a_generated_page_that_ship_would_refuse_is_not_ready(b):
    """29 Dec 2026, review finding F2: learn.py may write .claude/skills/BACKLOG.md, which agents.py does not count as a record; ship refused what this had called ready"""
    put(b.work / 'scripts/gen.py', 'import pathlib\np = pathlib.Path(".claude/skills/BACKLOG.md"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text("x\\n")\n')
    b.save('a generator'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    r = b.run(); out = r.stdout + r.stderr
    assert r.returncode == 1 and 'code changed after the reviewed commit' in out and 'BACKLOG.md' in out and 'READY TO SHIP' not in out, out


def test_change_id(b):
    refused(b, lambda: b.run(None, '--change', 'two words'), 'one word')
    if TAKES:
        r = sh(b.work, 'bash', 'scripts/after_pass.sh', b.report(), '--task', TASK, '--agent', 'render-engineer', env=b.env())
        assert r.returncode == 1 and '--change <id> is required' in r.stderr, r.stdout + r.stderr
    else:
        r = b.run(None, '--change', '163'); assert 'does not take --change yet' in r.stdout, r.stdout
        ready(b, r)


def test_change_id_is_passed_when_review_py_takes_it(b):
    if TAKES: ready(b, b.run(None, '--change', 'thing')); return      # the real tool takes it: every other test goes through it
    stand_in = ('import sys, pathlib\n# usage: save code REPORT --area A --change C\n'
                f'pathlib.Path({str(b.td / "args")!r}).write_text(" ".join(sys.argv[1:]))\nsys.argv = sys.argv[:-2]\n'
                'sys.path.insert(0, "scripts"); import runpy; runpy.run_path("scripts/review_real.py", run_name="__main__")\n')
    shutil.move(b.work / 'scripts/review.py', b.work / 'scripts/review_real.py')
    b.push_change('scripts/review.py', stand_in)
    refused(b, lambda: b.run(), '--change <id> is required')
    ready(b, b.run(None, '--change', 'thing'))
    assert (b.td / 'args').read_text().endswith('--area status --change thing')


def test_the_checks_cannot_run(b):
    (b.work / 'scripts/fix_rounds.py').rename(b.td / 'moved'); b.save('gone'); b.g('push', '-q', 'origin', 'feat/x')
    refused(b, lambda: b.run(), 'lacks scripts/fix_rounds.py', code=2)


def test_no_generator_list(b):
    b.push_change('scripts/ship.sh', 'nothing here\n')
    refused(b, lambda: b.run(), 'GENERATORS', code=2)


def test_report_missing_or_unreadable(b):
    refused(b, lambda: b.run(b.td / 'none.md'), 'no such report')
    bad = b.td / 'bin.md'; bad.write_bytes(b'\xff\xfe\x00')
    refused(b, lambda: b.run(bad), 'cannot be read', code=2)


def test_the_name_already_holds_another_report(b):
    b.push_change('docs/reviews/thing_review1.md', 'another\n')
    refused(b, lambda: b.run(), 'holds another report')


def test_origin_gone_or_silent(b):
    b.report()
    b.g('config', 'protocol.ext.allow', 'always'); b.g('config', 'remote.origin.url', 'ext::sleep 61.37')
    start = time.time()
    r = b.run(AFTER_PASS_NET_TIMEOUT='2')
    assert time.time() - start < 30, 'it waited for the silent origin instead of stopping it'
    left = [p for p in pathlib.Path('/proc').glob('[0-9]*/cmdline') if p.exists() and b'sleep\x0061.37\x00' == p.read_bytes()]
    assert not left, 'the call to origin was left running'
    assert r.returncode == 2 and 'did not answer within 2 s' in r.stderr and b.rows() == 0, r.stdout + r.stderr
    b.g('config', 'remote.origin.url', b.td / 'nowhere.git')
    r = b.run()
    assert r.returncode == 1 and 'asking origin' in r.stderr and b.rows() == 0, r.stdout + r.stderr


def test_a_forged_commit_note_does_not_carry_code(b):
    rep = b.report(); note = 'After-pass: ' + hashlib.sha256(rep.read_bytes()).hexdigest()[:12]
    put(b.work / 'code.py', 'a = 3\n'); b.save('sneaked in\n\n' + note)
    refused(b, lambda: b.run(rep), 'code changed after the reviewed commit')


def test_damaged_log(b):
    put(b.work / 'ops/fix_rounds.csv', 'nonsense\n'); b.save('bad'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    refused(b, lambda: b.run(), 'wrong header', code=2)


def test_main_has_new_log_lines(b):
    main = b.td / 'main'; b.g('worktree', 'add', '-q', main, 'main')
    put(main / 'sessions/costs.csv', 'a new cost row\n'); b.g('add', '-A', cwd=main); b.g('commit', '-qm', 'main spends', cwd=main); b.g('push', '-q', 'origin', 'main', cwd=main)
    b.g('update-ref', 'refs/remotes/origin/main', b.g('rev-parse', 'feat/x~1'))      # a stale local copy must not hide it
    b.report()
    refused(b, lambda: b.run(), 'merge main into this branch first')
    b.g('merge', '-q', '--no-edit', 'origin/main'); b.g('push', '-q', 'origin', 'feat/x')
    ready(b, b.run())      # the proof is the reviewed commit's: merging main asks for no new one


def test_the_append_only_check_cannot_run(b):
    b.push_change('tests/test_append_only.py', 'import nothing_here\n')
    refused(b, lambda: b.run(), 'could not run', code=2)


# ---- stopped or killed part-way, then run again ----
def killed(b, r):
    assert r.returncode in (-9, 137), (r.returncode, r.stdout, r.stderr)
    assert not b.queue()
    for _ in range(100):      # the orphaned git commit ends on its own a moment later
        if not (b.common() / 'index.lock').exists(): break
        time.sleep(0.1)


def test_killed_after_the_save_commit(b):
    b.hook('post-commit', f'[ -e {b.td}/once ] && exit 0\ntouch {b.td}/once\n' + b.kill_line())
    killed(b, b.run())
    assert b.rows() == 1 and b.retros() == 0
    ready(b, b.run())


def test_killed_with_the_review_saved_but_not_committed(b):
    b.hook('pre-commit', f'[ -e {b.td}/once ] && exit 0\ntouch {b.td}/once\n' + b.kill_line() + 'exit 1\n')
    killed(b, b.run())
    assert b.rows() == 1 and b.g('status', '--porcelain')
    ready(b, b.run())


def test_half_written_log_row_and_report_copy(b):
    rep = b.report(); sha = hashlib.sha256(rep.read_bytes()).hexdigest()
    put(b.work / 'docs/reviews/thing_review1.md', rep.read_text()[:20])
    with open(b.work / 'ops/fix_rounds.csv', 'a') as f: f.write('2026-12-23,stat')
    put(b.common() / 'after_pass.json', json.dumps({'stage': 'save', 'report': sha, 'head': b.sha}))
    ready(b, b.run(rep))
    assert '2026-12-23,stat\n' not in (b.work / 'ops/fix_rounds.csv').read_text()


def test_killed_while_the_learning_pages_were_being_written(b):
    real = b.work / 'scripts/learn.py'
    shutil.move(real, b.work / 'scripts/learn_real.py')
    real.write_text(f'import os, pathlib, sys, runpy, signal\nonce = pathlib.Path({str(b.td / "once")!r})\n'
                    'if not once.exists():\n    once.touch()\n    pathlib.Path("memory").mkdir(exist_ok=True); pathlib.Path("memory/MEMORY.md").write_text("HALF")\n'
                    f'    os.system({b.kill_line()!r})\n    sys.exit(1)\n'
                    'sys.path.insert(0, "scripts"); runpy.run_path("scripts/learn_real.py", run_name="__main__")\n')
    b.save('learn that dies'); b.g('push', '-q', 'origin', 'feat/x'); b.sha = b.g('rev-parse', 'HEAD')
    killed(b, b.run(None, '--gotcha', 'two processors only'))
    assert b.retros() == 1 and (b.work / 'memory/MEMORY.md').read_text() == 'HALF'
    ready(b, b.run(None, '--gotcha', 'two processors only'))
    mem = (b.work / 'memory/MEMORY.md').read_text()
    assert 'HALF' not in mem and mem.count('two processors only') == 1, mem


def test_hand_off_check_fails_then_passes(b):
    (b.td / 'handoff_fails').touch()
    r = b.run()
    assert r.returncode == 1 and 'nothing was pushed' in r.stderr and 'no next step' in r.stderr, r.stdout + r.stderr
    assert not b.queue() and b.g('ls-remote', 'origin', 'refs/heads/feat/x').split()[0] == b.sha
    (b.td / 'handoff_fails').unlink()
    put(b.work / 'sessions/active/feat-x.md', 'Next step: fixed by hand\n')
    ready(b, b.run())
    assert 'fixed by hand' in b.g('show', 'HEAD:sessions/active/feat-x.md')


def test_an_empty_session_page_is_filled_before_the_hand_off_check(b):
    b.push_change('scripts/state.py', 'import pathlib, sys\nif sys.argv[1] == "fill": p = pathlib.Path("sessions/active/feat-x.md"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(sys.argv[2] + "\\n")\n')
    ready(b, b.run())
    assert b.g('show', 'HEAD:sessions/active/feat-x.md') == f'--task={TASK}'


def test_push_refused_then_allowed(b):
    b.hook('pre-receive', 'echo no; exit 1\n', b.bare / 'hooks')
    r = b.run()
    assert r.returncode == 1 and 'git push failed' in r.stderr and not b.queue(), r.stdout + r.stderr
    (b.bare / 'hooks/pre-receive').unlink()
    ready(b, b.run())


def test_a_step_that_fails_stops_there(b):
    b.push_change('scripts/gen.py', 'import sys; print("broken generator"); sys.exit(3)\n')
    r = b.run()
    assert r.returncode == 1 and 'broken generator' in r.stderr and not b.queue(), r.stdout + r.stderr
    put(b.work / 'code.py', 'a = 9\n')
    r = b.run()
    assert r.returncode == 1 and 'not clean' in r.stderr, r.stdout + r.stderr      # a code edit is never a leftover


def test_origin_does_not_hold_what_was_pushed(b):
    b.hook('post-receive', f'git update-ref refs/heads/feat/x {b.sha}\n', b.bare / 'hooks')
    r = b.run()
    assert r.returncode == 1 and 'not ready' in r.stderr and not b.queue(), r.stdout + r.stderr


def test_a_generator_that_writes_elsewhere(b):
    b.push_change('scripts/gen.py', 'open("code.py", "w").write("a = 7\\n")\n')
    r = b.run()
    assert r.returncode == 1 and 'not records' in r.stderr and not b.queue() and 'code.py' in b.g('status', '--porcelain'), r.stdout + r.stderr


# ---- who still needs main ----
def test_main_moved(b):
    other = b.td / 'other'; b.g('worktree', 'add', '-q', '-b', 'feat/y', other, 'main')
    mm = lambda *a, **e: sh(b.work, 'bash', 'scripts/main_moved.sh', *a, env=clean_env(**e))
    r = mm(); assert r.returncode == 0 and '0 of 2' in r.stdout, r.stdout + r.stderr
    main = b.td / 'main'; b.g('worktree', 'add', '-q', main, 'main')
    put(main / 'code.py', 'a = 5\n'); b.g('commit', '-qam', 'main moves', cwd=main); b.g('push', '-q', 'origin', 'main', cwd=main)
    before = (b.g('rev-parse', 'HEAD'), b.g('for-each-ref'), b.g('status', '--porcelain'))
    r = mm()
    assert r.returncode == 1 and '2 of 3' in r.stdout, r.stdout + r.stderr
    lines = {l.split()[-1]: l for l in r.stdout.splitlines() if l.startswith('behind')}
    assert 'behind 1  WOULD CONFLICT  feat/x' in lines[str(b.work)] and 'behind 1  merges cleanly  feat/y' in lines[str(other)], r.stdout
    assert before == (b.g('rev-parse', 'HEAD'), b.g('for-each-ref'), b.g('status', '--porcelain'))
    b.g('update-ref', 'refs/remotes/origin/main', b.g('rev-parse', 'main~1'))
    r = mm(); assert r.returncode == 2 and 'git fetch origin main first' in ' '.join(r.stderr.split()), r.stdout + r.stderr
    r = mm('--offline'); assert r.returncode == 0 and 'OFFLINE' in r.stdout, r.stdout + r.stderr
    b.g('config', 'remote.origin.url', b.td / 'nowhere.git')
    r = mm(); assert r.returncode == 2 and 'did not answer' in r.stderr, r.stdout + r.stderr
    b.g('config', 'protocol.ext.allow', 'always'); b.g('config', 'remote.origin.url', 'ext::sleep 60')
    r = mm(MAIN_MOVED_TIMEOUT='2'); assert r.returncode == 2, r.stdout + r.stderr
    b.g('update-ref', '-d', 'refs/remotes/origin/main')
    r = mm('--offline'); assert r.returncode == 2 and 'no origin/main' in r.stderr, r.stdout + r.stderr


if __name__ == '__main__':
    fails = []; want = sys.argv[1:]
    for name, fn in list(globals().items()):
        if not name.startswith('test_') or (want and name not in want): continue
        box = Box()
        try: fn(box)
        except Exception as e: fails.append(f'{name}: {type(e).__name__}: {str(e)[:900]}')
        finally: shutil.rmtree(box.td, ignore_errors=True)
    print('\n'.join(fails) if fails else f'after_pass tests: all good'); sys.exit(1 if fails else 0)

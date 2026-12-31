"""Albert's topic message is his yes to TWO boxes, and to nothing else (his words, 23 Dec 2026: "yes, you can work on that provision for the first version." and
"YES is the answer"). approve.py topic-message / record-topic, and the engine's RECORD step. Run: python3 tests/test_topic_yes.py
Every case runs in a scratch copy on a video made by `engine.py start`, walked through realistic states; the printed commands are the ones that are run."""
import csv, hashlib, json, pathlib, re, shlex, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MSG, DAY, SRC = 'BlackRock and Costco, a company story video', '23 Dec 2026', 'chat, 23 Dec 2026 21:45 ET'
TOPIC, OPENING = '**Albert said yes** to the topic, title A and the angle (date)', '**Albert approved the opening** (date; his own words only tick this box)'
PAGES = ['channel/ENGINE.md', 'channel/PRODUCTION_PROCESS.md', 'content/_template/status.md', '.claude/commands/engine.md', '.claude/agents/showrunner.md', '.claude/agents/scout.md']
TEMPLATE = (ROOT / 'content/_template/status.md').read_text()
fails = []


def ok(cond, name, more=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond or not more else f'  [{str(more).strip()[-260:]}]'))
    if not cond: fails.append(name)


class Repo:
    def __init__(self, tmp, n):
        self.d = tmp / f'r{n}'
        shutil.copytree(ROOT / 'scripts', self.d / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT / 'content/_template', self.d / 'content/_template', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT / 'pipeline/qa', self.d / 'pipeline/qa', ignore=shutil.ignore_patterns('__pycache__'))
        for f in ('content/topics/2026-12-12_first-30-topics.csv', 'channel/CONTENT_GUIDE.md', 'ops/engine.json', 'pipeline/qa/spend.py'):
            self.w(f, (ROOT / f).read_text())
        self.w('ops/asks.yaml', '')
        self.w('evals/gate_log.csv', (ROOT / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n')
        csvf = self.d / 'content/topics/2026-12-12_first-30-topics.csv'      # every topic unstarted, whatever the real list says
        rows = list(csv.reader(csvf.open(newline='')))
        for r in rows[1:]: r[rows[0].index('Status')] = 'Idea'
        with csvf.open('w', newline='') as fh: csv.writer(fh, lineterminator='\n').writerows(rows)

    def w(self, rel, text):
        p = self.d / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)

    def run(self, *argv):
        return subprocess.run([sys.executable, *argv], cwd=self.d, capture_output=True, text=True, timeout=120)

    def start(self, n=1, slug='acme', date='2026-12-24'):
        r = self.run('scripts/engine.py', 'start', str(n), '--slug', slug, '--date', date)
        assert r.returncode == 0, r.stdout + r.stderr
        return Video(self, f'{date}-{slug}')

    def led(self):
        p = self.d / 'memory/APPROVALS.md'; return p.read_text() if p.exists() else ''


class Video:
    def __init__(self, repo, name): self.r, self.name, self.arg = repo, name, f'content/{name}'

    @property
    def path(self): return self.r.d / self.arg / 'status.md'

    def text(self): return self.path.read_text()

    def message(self, words=MSG, date=DAY, source=SRC):
        return self.r.run('scripts/approve.py', 'topic-message', self.arg, '--words', words, '--date', date, '--source', source)

    def record(self, which, *extra):
        return self.r.run('scripts/approve.py', 'record-topic', self.arg, '--box', which, *extra)

    def tick(self, upto, skip=(), mark='x'):
        """Tick every box that is not his above the box holding `upto`; boxes holding a `skip` phrase get `mark` instead."""
        lines = self.text().split('\n')
        end = next(i for i, l in enumerate(lines) if upto in l)
        for i in range(end):
            if lines[i].startswith('- [ ] ') and not lines[i].startswith('- [ ] **Albert'):
                m = mark if any(s in lines[i] for s in skip) else 'x'
                lines[i] = f'- [{m}] ' + lines[i][6:]
        self.path.write_text('\n'.join(lines))

    def set(self, phrase, mark, tail=''):
        lines = self.text().split('\n')
        i = next(i for i, l in enumerate(lines) if l.startswith('- [') and phrase in l)
        lines[i] = f'- [{mark}] ' + lines[i][6:] + tail
        self.path.write_text('\n'.join(lines))

    def review(self, verdict='PASS', rnd=1, body='Verdict: PASS\n'):
        rep = f'{self.arg}/audits/2026-12-24_opening_review_r{rnd}.md'
        self.r.w(rep, body)
        sha = hashlib.sha256(body.encode()).hexdigest() if verdict != 'LAUNCHED' else ''
        with (self.r.d / 'evals/gate_log.csv').open('a') as fh:
            fh.write(f'2026-12-24,{self.name},4b. Opening,render-engineer,,,0,,n,opening,1,{rnd},,{verdict},0,cold-reviewer,{rep},{sha}\n')

    def step(self):
        j = json.loads(self.r.run('scripts/engine.py', 'next', '--json').stdout)
        return j["next"]

    def stops(self):
        j = json.loads(self.r.run('scripts/engine.py', 'check', '--json').stdout)
        return [i for i in j['items'] if i['level'] == 'STOP' and i['video'] == self.name]

    def refused(self, r, name):
        ok(r.returncode == 2 and self.text() == self._before and self.r.led() == self._led, name, f'rc {r.returncode} {r.stdout} {r.stderr}')

    def snap(self): self._before, self._led = self.text(), self.r.led(); return self


def changed(a, b):
    a, b = a.split('\n'), b.split('\n')
    return [y for x, y in zip(a, b) if x != y] if len(a) == len(b) else ['the page changed length']


def printed(step):
    m = re.search(r'python3 (scripts/approve\.py record-topic \S+ --box (?:topic|opening))', step)
    return shlex.split(m.group(1)) if m else None


tmp = pathlib.Path(tempfile.mkdtemp(prefix='topicyes_'))
try:
    # ---- the two boxes are the template's own, word for word; the hook voice box is no longer his; every box the engine reads as his is really his
    sys.path.insert(0, str(ROOT / 'scripts'))
    import engine, approve
    ok(approve.TOPIC_BOXES == {'topic': ('1', TOPIC), 'opening': ('4b', OPENING)} and all(TEMPLATE.count(f'- [ ] {b}\n') == 1 for b in (TOPIC, OPENING)), 'the allow-list is exactly the two boxes of the template')
    his = [b['text'] for b in engine.parse_status(ROOT / 'content/_template/status.md')[1] if b['albert']]
    ok(len(his) == 9 and all('**Albert' in t for t in his), 'the boxes the engine reads as his are the nine that name him in bold', [t[:50] for t in his])
    ok(not any('Hook voiced' in t for t in his) and "on Albert's yes" not in TEMPLATE.split('Hook voiced', 1)[1].split('\n')[0], 'the hook voice box is not his (joined voice was settled on 19 Dec)')

    # ---- the topic message: what may be put on record
    R = Repo(tmp, 1); v = R.start()
    j = v.step()
    ok(j['action'] == 'work' and not printed(j['step']), 'a fresh video: the engine names research, no RECORD', j)
    v.snap()
    v.refused(v.record('topic'), 'no topic message on record: record-topic refuses')
    v.refused(v.record('opening'), 'no topic message on record: the opening refuses')
    for name, kw in [('a paraphrase that speaks about him', dict(words='Albert wants a video about BlackRock')), ('a question', dict(words='Should we do BlackRock?')),
                     ('one word', dict(words='Yes')), ('a deferral', dict(words='not yet, wait on BlackRock')), ('a message from before 23 Dec', dict(date='22 Dec 2026')),
                     ('a future date', dict(date='1 Jan 2099')), ('a date that does not exist', dict(date='31 Nov 2026')), ('no source', dict(source='x'))]:
        v.refused(v.message(**kw), f'topic-message refuses {name}')
    v.refused(R.run('scripts/approve.py', 'topic-message', v.arg, '--words', MSG, '--source', SRC), 'topic-message never takes today\'s clock: --date is required')
    old = R.start(2, 'oldone', '2026-12-14'); old.snap()
    old.refused(old.message(), 'a video started before 23 Dec is not covered')
    # a line typed by hand counts for nothing
    v.path.write_text(v.text().replace('## 0.', f'**Topic message ({DAY}):** "{MSG}" ; source: {SRC}\n\n## 0.', 1)); v.tick(TOPIC); v.snap()
    v.refused(v.record('topic'), 'a topic-message line typed by hand (not in the ledger) is refused')
    ok('RECORD' not in v.step()['step'], 'and the engine does not print RECORD for it')

    R = Repo(tmp, 5); v = R.start()
    crash = R.run('-c', 'import sys; sys.path.insert(0, "scripts"); import approve, os; approve.put = lambda *a: os._exit(9); approve.main(sys.argv[1:])', 'topic-message', v.arg, '--words', MSG, '--date', DAY, '--source', SRC)
    again = v.message()
    ok(crash.returncode == 9 and again.returncode == 0 and R.led().count('| topic |') == 1 and v.text().count('**Topic message (') == 1, 'topic-message killed between its two writes: the same command finishes it, one row, one line', again.stderr)

    # ---- the whole walk on a real video
    R = Repo(tmp, 2); v = R.start()
    ok(v.message().returncode == 0, 'topic-message records his message', v.message().stderr)
    ok(f'**Topic message ({DAY}):** "{MSG}"' in v.text() and '| topic |' in R.led() and not re.search(r'- \[x\]', v.text()), 'it writes one line and a ledger row marked topic, and ticks nothing')
    v.snap()
    v.refused(v.message('BlackRock again, another video'), 'a second topic message for the same video is refused')
    w = R.start(2, 'second'); w.snap()
    w.refused(w.message(), 'one message does not start a second video without --again')
    w.refused(R.run('scripts/approve.py', 'topic-message', w.arg, '--words', MSG, '--date', DAY, '--source', SRC, '--again', 'yes'), '--again needs a reason')
    r = R.run('scripts/approve.py', 'topic-message', w.arg, '--words', MSG, '--date', DAY, '--source', SRC, '--again', 'his one message names both companies')
    ok(r.returncode == 0 and '(again: his one message names both companies)' in R.led() and '(again:' in w.text(), 'with --again and a reason it is recorded for the second video too, and the reason is kept', r.stderr)
    X = Repo(tmp, 6); x = X.start(3, 'third')
    x.snap(); x.refused(x.message('do the rocket company next', source=SRC, date='22 Dec 2026'), 'old date still refused')
    ok(x.message('do the rocket company next').returncode == 0, 'a message that shares no word with the title is accepted: the link is the video it is recorded for')
    shutil.rmtree(R.d / w.arg)
    # state 1: untouched template
    v.snap()
    v.refused(v.record('topic'), 'untouched template: the topic box refuses (research boxes open)')
    v.refused(v.record('opening'), 'untouched template: the opening refuses')
    ok('RECORD' not in v.step()['step'], 'untouched template: the engine names the work, not RECORD', v.step()['step'])
    v.tick(TOPIC, skip=('Research gate run',), mark='~'); base = v.text()
    gate = next(l for l in base.split('\n') if 'Research gate run' in l)
    for name, note in [('no reason', ''), ('a note that it is waiting', ' (WAITING for tonight: n/a for now)'), ('deferred', ' -- n/a, deferred to the package stage'), ('words that give no reason', ' -- none yet'), ('a claim he accepted', ' -- accepted by Albert')]:
        v.path.write_text(base.replace(gate, gate + note)); v.snap(); v.refused(v.record('topic'), f'a research box marked [~] with {name}: refuses')
    v.path.write_text(base.replace(gate, '- [~] rewritten box: n/a, not needed')); v.snap(); v.refused(v.record('topic'), 'a [~] line that is not the template\'s box: refuses')
    v.path.write_text(base.replace(gate, gate + ' -- n/a: the gate-1 report holds the evidence')); v.snap()
    r = v.record('topic'); ok(r.returncode == 0, 'a research box marked [~] with the reason it does not apply counts as settled', r.stderr)
    v.path.write_text(v._before); (R.d / 'memory/APPROVALS.md').write_text(v._led)
    # state 2: research done
    R.w(v.arg + '/status.md', base.replace('- [~] ', '- [x] '))
    j = v.step(); cmd = printed(j['step'])
    ok(cmd and j['step'].startswith('RECORD: ') and j['agent'] == 'showrunner' and j['action'] == 'work', 'research done: next step is RECORD for the showrunner, not "ask"', j)
    board = R.run('scripts/engine.py', 'board').stdout
    ok('to the topic, title A' not in board.split('Waiting on Albert')[1].split('## Next')[0], 'the board does not list the topic box as something to ask him', board[-500:])
    before = v.text(); r = R.run(*cmd) if cmd else v.record('topic'); got = changed(before, v.text())
    ok(r.returncode == 0 and len(got) == 1 and got[0].startswith('- [x] ' + TOPIC) and f'**Albert ({DAY}):** "{MSG}"' in got[0], 'the printed command ticks the topic box and nothing else', r.stderr or got)
    ok(re.search(rf'\| {DAY} \| {v.name} \|[^\n]*\| "{MSG}" \| yes \| Albert\'s topic message, {SRC};[^\n]*topic box \|', R.led()), 'the ledger row carries his words and HIS date (not today\'s) and says which box', R.led()[-300:])
    v.snap()
    v.refused(v.record('topic'), 'a second run changes nothing')
    ok(not v.stops() and R.run('scripts/approve.py', 'check', v.arg).returncode == 0, 'no STOP, and approve.py check passes', v.stops())
    # state 3: sections 2 to 4 open
    v.refused(v.record('opening'), 'sections 2 to 4 open: the opening refuses')
    lines4 = v.text(); v.tick(OPENING); full = v.text()
    for name, phrase in [('an outline box', 'outline.md filled in'), ('a script box', 'Written from the approved outline'), ('the script cold review', 'pipeline/qa/cold_review_prompt.md'),
                         ('the Hook voiced box', 'Hook voiced'), ('the fresh opening review', 'Fresh opening review'), ('pre_albert', 'scripts/pre_albert.py content/' + v.name + ' --opening'),
                         ('the outline and opening sent to him', 'sent to him for information')]:
        for mark in (' ', '~'):
            v.path.write_text(full); v.set(phrase, mark, ' -- n/a: not needed for this video' if mark == '~' and name in ('the Hook voiced box', 'the fresh opening review', 'pre_albert', 'the outline and opening sent to him') else ''); v.review(); v.snap()
            v.refused(v.record('opening'), f'{name} at [{mark}]: the opening refuses')
    R.w('evals/gate_log.csv', (R.d / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n')
    v.path.write_text(full)
    gone = '\n'.join(l for l in full.split('\n') if 'Fresh opening review' not in l); v.path.write_text(gone); v.review(); v.snap()
    v.refused(v.record('opening'), 'a box deleted from the page above the opening: refuses')
    R.w('evals/gate_log.csv', (R.d / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n'); v.path.write_text(full); v.snap()
    v.refused(v.record('opening'), 'every box ticked but NO saved opening review: refuses')
    ok('cannot be recorded yet' in v.step()['step'] and 'not a saved PASS' in v.step()['step'] and 'do not ask him' in v.step()['step'], 'and the engine says what is missing instead of asking him', v.step()['step'])
    v.review('FIX FIRST'); v.snap(); v.refused(v.record('opening'), 'latest opening review FIX FIRST: refuses')
    v.review('PASS', 2); v.review('LAUNCHED', 3); v.snap(); v.refused(v.record('opening'), 'a later review round launched and not saved: refuses')
    v.review('PASS', 3); (R.d / v.arg / 'audits/2026-12-24_opening_review_r3.md').write_text('edited\n'); v.snap()
    v.refused(v.record('opening'), 'the saved report was edited afterwards: refuses')
    R.w('evals/gate_log.csv', (R.d / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n'); v.review()
    (R.d / 'evals/gate_log.csv').write_bytes(b'\xff\xfe damaged'); v.snap()
    v.refused(v.record('opening'), 'a damaged review log: refuses (the check cannot run)')
    R.w('evals/gate_log.csv', (ROOT / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n'); v.review()
    for rel in ('content/_template/status.md', 'content/topics/2026-12-12_first-30-topics.csv'):
        keep = (R.d / rel).read_text(); (R.d / rel).unlink(); v.snap()
        v.refused(v.record('opening'), f'{rel} missing: refuses')
        R.w(rel, keep)
    # state: the information box comes before the opening in the engine's order, and does not block
    v.set('sent to him for information', ' ') if False else None
    lines = v.text().split('\n'); i = next(i for i, l in enumerate(lines) if 'sent to him for information' in l); lines[i] = '- [ ] ' + lines[i][6:]; v.path.write_text('\n'.join(lines))
    j = v.step()
    ok(j['action'] == 'work' and 'sent to him for information' in j['step'] and j['agent'] == 'render-engineer', 'the information step is the engine\'s next step before the opening, and it is agent work', j)
    v.set('sent to him for information', ' ') if False else None
    R.w(v.arg + '/status.md', v.text().replace('- [ ] **render-engineer** The outline', '- [x] **render-engineer** The outline'))
    # held video
    R.w(v.arg + '/status.md', v.text().replace('- [ ] **Albert watched it in full**', '- [x] **Albert watched it in full**')); v.snap()
    ok(v.stops(), 'a box of his ticked by hand is still a STOP')
    v.refused(v.record('opening'), 'a video that a STOP names: record-topic refuses')
    R.w(v.arg + '/status.md', v.text().replace('- [x] **Albert watched it in full**', '- [ ] **Albert watched it in full**'))
    # his "no", or a question already out, is never overridden
    keep = v.text()
    v.set('Albert approved the opening', ' ', ' **Albert (24 Dec 2026, no):** "too slow"'); v.snap(); v.refused(v.record('opening'), 'after his "no" on the box: refuses')
    v.path.write_text(keep); v.set('Albert approved the opening', ' ', ' (asked 24 Dec 2026)'); v.snap(); v.refused(v.record('opening'), 'once he has been asked: refuses (his answer is recorded with `record`)')
    v.path.write_text(keep); v.set('Albert approved the opening', '~'); v.snap(); v.refused(v.record('opening'), 'his box marked [~] by an agent: refuses')
    v.path.write_text(keep)
    # the script's review rounds over the limit wait for his decision: the topic message does not cover that
    log = (R.d / 'evals/gate_log.csv').read_text()
    R.w('evals/gate_log.csv', log + ''.join(f'2026-12-24,{v.name},4. Script cold review,cold-reviewer,,,0,,n,cold,1,{k},,FIX FIRST,1,cold-reviewer,x,\n' for k in range(1, 9)))
    v.snap(); v.refused(v.record('opening'), 'script review rounds over the limit: refuses')
    R.w('evals/gate_log.csv', log); v.path.write_text(keep)
    # nothing else of his can be reached: every other box of his in the template, by any spelling
    for t in [b for b in his if b not in (TOPIC, OPENING)]:
        for arg in (t, t[:40]):
            v.snap(); v.refused(v.record(arg), f'--box "{arg[:45]}" refused')
    for extra in (('--words', 'go'), ('--date', DAY), ('--no',), ('--again',), ('--overtakes',)):
        v.snap(); v.refused(v.record('opening', *extra), f'record-topic takes no {extra[0]}')
    v.path.write_text(keep.replace(OPENING, '**Albert said yes** to the list (date)')); v.snap()
    v.refused(v.record('opening'), 'another box of his standing where the opening box was: refuses'); v.path.write_text(keep)
    # killed between the ledger write and the page write, then run again
    crash = R.run('-c', 'import sys; sys.path.insert(0, "scripts"); import approve, os; approve.put = lambda *a: os._exit(9); approve.main(sys.argv[1:])', 'record-topic', v.arg, '--box', 'opening')
    ok(crash.returncode == 9 and v.text() == keep and R.run('scripts/approve.py', 'check', v.arg).returncode == 0, 'killed after the ledger row: the page is whole and check still passes', crash.stderr)
    j = v.step(); cmd = printed(j['step'])
    ok(cmd and cmd[-1] == 'opening' and j['step'].startswith('RECORD: '), 'everything done: next step is RECORD for the opening', j)
    before = v.text(); r = R.run(*cmd) if cmd else v.record('opening'); got = changed(before, v.text())
    ok(r.returncode == 0 and len(got) == 1 and got[0].startswith('- [x] ' + OPENING), 'the printed command ticks the opening box and nothing else', r.stderr or got)
    rows = [l for l in R.led().split('\n') if f'| {v.name} |' in l and '| yes |' in l]
    ok(len(rows) == 2 and 'topic box |' in rows[0] and 'opening box |' in rows[1], 'two rows on one day are both kept, one per box, and the killed run left no third', rows)
    ok(not v.stops() and R.run('scripts/approve.py', 'check', v.arg).returncode == 0, 'no STOP after both, approve.py check passes', v.stops())
    j = json.loads(R.run('scripts/engine.py', 'check', '--json').stdout)
    told = [i['message'] for i in j['items'] if i['code'] == 'recorded-from-topic-message']
    out = R.run('scripts/engine.py', 'check').stdout; board = R.run('scripts/engine.py', 'board').stdout
    ok(len(told) == 2 and all(MSG in t and SRC in t and t in out and t in board for t in told) and j['exit_code'] == 0, 'engine check and the board list each box ticked from a topic message, with his words and the source', told)
    ok('Lines' in v.step().get('stage', '') or v.step().get('stage', '').startswith('5'), 'work goes straight on to section 5', v.step())
    # those words copied by hand onto another box of his do NOT count
    keep = v.text()
    for t in ('**Albert watched it in full**', '**Albert uploaded it**'):
        lines = keep.split('\n'); i = next(i for i, l in enumerate(lines) if t in l)
        lines[i] = '- [x] ' + lines[i][6:] + f' **Albert ({DAY}):** "{MSG}"'; v.path.write_text('\n'.join(lines))
        ok(v.stops() and R.run('scripts/approve.py', 'check', v.arg).returncode == 1, f'his topic words typed onto {t}: STOP, and approve.py check fails', v.stops())
    v.path.write_text(keep)
    # ...but the same words really recorded on that box by `record` do count
    r = R.run('scripts/approve.py', 'record', v.arg, '--box', 'watched it in full', '--words', MSG, '--date', DAY, '--source', 'chat, later the same day', '--overtakes')
    ok(r.returncode == 0 and not v.stops(), 'the same words really recorded on another box with `record` still count', r.stderr + str(v.stops()))

    # ---- without a topic message, the engine asks as before
    R = Repo(tmp, 3); v = R.start(); v.tick(TOPIC)
    j = v.step(); board = R.run('scripts/engine.py', 'board').stdout
    ok('to the topic, title A' in board.split('prepare and send to him next')[-1], 'no topic message: the topic box is still listed as something to send him', board[-600:])
    ok(j['action'] == 'ask' and 'approve.py ask' in j['step'] and 'RECORD' not in j['step'], 'no topic message: the engine prepares and asks, as before', j)

    # ---- his yes on the opening's rounds box stands in for the fresh review only while the opening is as he saw it (third review, finding-4)
    R = Repo(tmp, 7); v = R.start(); v.message(); v.tick(TOPIC); ok(v.record('topic').returncode == 0, 'the topic box first'); v.tick(OPENING)
    for k in range(1, 9): v.review('FIX FIRST', k, f'Opening review: FIX FIRST {k}\n')
    R.w(v.arg + '/script.md', 'the hook words\n'); R.w(v.arg + '/visuals/hook_page.py', 'x = 1\n')
    git = lambda *a, **env: subprocess.run(['git', '-C', str(R.d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, env=dict(__import__('os').environ, **env))
    git('init', '-q'); git('add', '-A'); git('commit', '-qm', 'the opening', GIT_COMMITTER_DATE='2026-12-24T01:00:00-05:00')
    r = R.run('scripts/approve.py', 'record', v.arg, '--box', 'Fresh opening review', '--words', 'Yes, take the opening', '--date', '25 Dec 2026', '--source', 'chat, 25 Dec 2026 10:00 ET', '--overtakes')
    ok(r.returncode == 0, 'his yes on the opening rounds box is recorded', r.stderr)
    git('add', '-A'); git('commit', '-qm', 'his yes', GIT_COMMITTER_DATE='2026-12-25T11:00:00-05:00')
    keep = v.text()
    R.w(v.arg + '/visuals/hook_page.py', 'x = 2\n'); git('commit', '-qam', 'a new hook page', GIT_COMMITTER_DATE='2026-12-26T01:00:00-05:00')
    v.snap(); r = v.record('opening'); v.refused(r, 'the hook page changed after his yes: it no longer stands in for the review'); ok('not a saved PASS' in r.stderr, 'and for that reason', r.stderr)
    git('revert', '--no-edit', 'HEAD', GIT_COMMITTER_DATE='2026-12-24T02:00:00-05:00', GIT_AUTHOR_DATE='2026-12-24T02:00:00-05:00')
    r = v.record('opening'); ok(r.returncode == 0, 'as he saw it, his yes past the limit stands in for the fresh review', r.stdout + r.stderr)

    # ---- the commands printed on the pages, taken FROM the pages, on every state: each runs or refuses as the pages say
    def build(state):
        R = Repo(tmp, 100 + len(list(tmp.iterdir()))); v = R.start()
        if state == 'untouched template': return R, v
        v.tick(TOPIC)
        if state == 'research done': return R, v
        v.message(); v.record('topic')
        v.tick(OPENING); v.review()
        if state == 'opening review at [~]': v.set('Fresh opening review', '~')
        if state == 'Hook voiced open': v.set('Hook voiced', ' ')
        if state == 'held video': v.set('Albert watched it in full', 'x')
        return R, v
    STATES = ['untouched template', 'research done', 'opening review at [~]', 'Hook voiced open', 'everything above done', 'held video']
    cmds = {}
    for page in PAGES:
        t = (ROOT / page).read_text()
        ok('approve.py record-topic' in t and 'topic message' in t, f'{page}: points at record-topic')
        for c in re.findall(r'`python3 (scripts/approve\.py (?:topic-message|record-topic) [^`]*)`', t):
            c = c.replace('<folder>', '2026-12-24-acme').replace('<his message, exactly>', MSG).replace('<D Mon YYYY he sent it>', DAY).replace('<where and when he sent it>', SRC)
            for one in ([c.replace('topic|opening', k) for k in ('topic', 'opening')] if 'topic|opening' in c else [c]): cmds.setdefault(one, []).append(page)
    ok(len(cmds) == 3 and all(len(set(x)) >= 4 for x in cmds.values()), 'the pages print one topic-message command and the two record-topic commands, all alike', {k[:60]: len(x) for k, x in cmds.items()})
    for state in STATES:
        for c in sorted(cmds):
            R, v = build(state)
            if 'topic-message' in c:      # works while the video is at the research gate and has no message yet
                works = state in ('untouched template', 'research done')
            else:
                if state == 'research done': v.message()
                works = (c.endswith('--box topic') and state == 'research done') or (c.endswith('--box opening') and state == 'everything above done')
            v.snap(); r = R.run(*shlex.split(c))
            if works: ok(r.returncode == 0 and v.text() != v._before, f'page command on "{state}": runs: {c[17:60]}', r.stderr)
            else: v.refused(r, f'page command on "{state}": refuses and changes nothing: {c[17:45]} {c[-13:]}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('topic yes test: all good' if not fails else f'{len(fails)} failure(s)')
sys.exit(1 if fails else 0)

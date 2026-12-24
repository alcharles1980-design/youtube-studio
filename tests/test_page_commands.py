"""The commands printed for agents in the dated lines of 23 Dec 2026 really work. Run: python3 tests/test_page_commands.py
A quick review found that the `approve.py record` command on three rule pages matched no box, so every new video would have stopped there. This takes the
command text FROM THE PAGES, fills its placeholders and runs it in a scratch copy on the video template: it must tick exactly one box (both boxes: the topic and the opening)."""
import pathlib, re, shlex, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['channel/ENGINE.md', 'channel/PRODUCTION_PROCESS.md', 'content/_template/status.md']
fails = []


def ok(cond, name):
    print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)


tmp = pathlib.Path(tempfile.mkdtemp())
try:
    S = tmp / 'r'
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'memory').mkdir(); (S / 'ops').mkdir(); (S / 'content/x').mkdir(parents=True)
    (S / 'ops/asks.yaml').write_text('')
    template = (ROOT / 'content/_template/status.md').read_text()
    status = S / 'content/x/status.md'
    # the research boxes above the topic box, done: everything in that section before it is ticked
    head, box, rest = template.partition('- [ ] **Albert said yes** to the topic')
    assert box, 'the template no longer has the topic box'
    before, sec, research = head.rpartition('## 1. Topic and research')
    ready = before + sec + research.replace('- [ ] ', '- [x] ') + box + rest

    def run(argv):
        return subprocess.run([sys.executable, *argv], cwd=S, capture_output=True, text=True, timeout=120)

    # the opening box: every box above it in section 4b done
    assert '- [ ] **Albert approved the opening**' in ready, 'the template no longer has the opening box'

    def argv_of(c):
        return shlex.split(c.replace('<folder>', 'x').replace('<his topic message, exactly>', 'Acme Corp, a company story video')
                           .replace('<chat, date, time ET>', 'chat, 23 Dec 2026 21:45 ET'))

    BOXES = [('topic box', '- [x] **Albert said yes** to the topic'), ('opening box', '- [x] **Albert approved the opening**')]
    for page in PAGES:
        found = [c for c in re.findall(r'`python3 (scripts/approve\.py record content/<folder> --box "[^`]*)`', (ROOT / page).read_text()) if '<his topic message' in c]
        ok(len(found) == 2, f'{page}: prints the two record commands for the topic message')
        if len(found) != 2: continue
        (S / 'memory/APPROVALS.md').unlink(missing_ok=True)
        status.write_text(template)
        for c, (name, _) in zip(found, BOXES):
            r = run(argv_of(c))
            ok(r.returncode == 2 and status.read_text() == template, f'{page}: {name}: run before the work above it is ticked it refuses and changes nothing')
        now = ready
        for k, (c, (name, ticked)) in enumerate(zip(found, BOXES)):
            if k == 1:   # the research boxes and the topic approval stay; the 4b work is now done too
                sec2 = now.partition('## 4b.')[2].partition('- [ ] **Albert approved the opening**')[0]
                now = now.replace(sec2, sec2.replace('- [ ] ', '- [x] '))
            status.write_text(now)
            r = run(argv_of(c))
            got = status.read_text()
            changed = [(a, b) for a, b in zip(now.split('\n'), got.split('\n')) if a != b]
            ok(r.returncode == 0 and len(changed) == 1 and changed[0][1].startswith(ticked) and 'Acme Corp' in changed[0][1],
               f'{page}: {name}: the printed command ticks exactly that box ({(r.stderr or r.stdout).strip()[-120:]})')
            now = got
        led = (S / 'memory/APPROVALS.md').read_text()
        ok(led.count('Acme Corp') == 2 and run(['scripts/approve.py', 'check', 'content/x']).returncode == 0, f'{page}: the ledger holds one row for each of the two approvals, and check passes')

    # docs/FAILURE_LADDER.md prints `approve.py raise ... --blocks later --default "(ours) ..."`: those flags, with the required ones, write an ask
    ladder = (ROOT / 'docs/FAILURE_LADDER.md').read_text()
    ok('approve.py raise ... --blocks later --default "(ours) ..."' in ladder, 'the ladder prints the raise flags this test runs')
    (S / 'ops/asks.yaml').write_text((ROOT / 'ops/asks.yaml').read_text())
    r = run(['scripts/approve.py', 'raise', '--id', 'zz-ladder-test', '--ask', 'May we keep the old path?', '--why', 'a step keeps failing', '--unblocks', 'nothing waits',
             '--blocks', 'later', '--default', '(ours) keep working around it'])
    ok(r.returncode == 0 and 'zz-ladder-test' in (S / 'ops/asks.yaml').read_text(), 'the raise command of the ladder writes an ask: ' + (r.stderr or r.stdout).strip()[-200:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('page commands test: all good' if not fails else f'{len(fails)} failure(s)')
sys.exit(1 if fails else 0)

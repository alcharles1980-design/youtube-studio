"""The commands printed, and the claims made about tools, on the pages of the failure ladder change. Run: python3 tests/test_page_commands.py
A review found a printed command that matched no box, so a page's command is taken FROM THE PAGE and run in a scratch copy. A command printed there with no
entry below fails this test.
The two `approve.py record` commands for a video started from a topic message are not on the pages: they arrive with the change ops/topic-yes, which adds a
runner for them here (tick the work above the box, run the printed command, exactly one box changes)."""
import datetime, pathlib, re, shlex, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
NEW_PAGES = ['docs/FAILURE_LADDER.md', 'docs/PARALLEL_PREFLIGHT.md']
OLD_PAGES = ['AGENTS.md', 'docs/QUALITY_SYSTEM.md', 'channel/ENGINE.md', 'channel/PRODUCTION_PROCESS.md', 'content/_template/status.md']
fails = []


def ok(cond, name):
    print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)


FIRST_DAY = datetime.date(2026, 12, 23)      # the day of this change: every later dated line on these pages is read too
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def dated_since(line):
    return any(datetime.date(int(y), MONTHS.index(m) + 1, int(d)) >= FIRST_DAY
               for d, m, y in re.findall(r'Dated lines?\b[^0-9]{0,20}(\d{1,2}) (' + '|'.join(MONTHS) + r')[a-z]* (\d{4})', line))


def text_of(page):
    """A new page whole; on an older page every line dated 23 Dec 2026 or later, and the failure ladder's own rule line."""
    s = (ROOT / page).read_text()
    if page in NEW_PAGES: return s
    return '\n'.join(l for l in s.split('\n') if dated_since(l) or 'Never park on a failure' in l)


printed = {}
for page in NEW_PAGES + OLD_PAGES:
    for c in re.findall(r'`((?:python3 (?:scripts|pipeline)/|bash scripts/)[^`]*)`', text_of(page)):
        printed.setdefault(c, []).append(page)

tmp = pathlib.Path(tempfile.mkdtemp())
try:
    S = tmp / 'r'
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'memory').mkdir(); (S / 'ops').mkdir(); (S / 'content/x').mkdir(parents=True)

    def run(argv, **kw):
        return subprocess.run([sys.executable, *argv], cwd=S, capture_output=True, text=True, timeout=120, **kw)

    def raise_ask(c):
        (S / 'ops/asks.yaml').write_text((ROOT / 'ops/asks.yaml').read_text())
        extra = shlex.split(c.split(' ... ', 1)[1])
        r = run(['scripts/approve.py', 'raise', '--id', 'zz-ladder-test', '--ask', 'May we keep the old path?', '--why', 'a step keeps failing', '--unblocks', 'nothing waits', *extra])
        return r.returncode == 0 and 'zz-ladder-test' in (S / 'ops/asks.yaml').read_text()

    def redesign(c):   # the form is accepted: with no spec written it says which file is missing (tests/test_fix_rounds.py runs the full path)
        r = subprocess.run([sys.executable, 'scripts/fix_rounds.py', 'redesign', 'zz-area'], cwd=ROOT, capture_output=True, text=True, timeout=120)
        return r.returncode != 0 and 'docs/redesign/zz-area.md does not exist' in r.stdout + r.stderr

    def slot(c):       # tests/test_slot.py runs the script; here the printed path is the script that exists
        return (ROOT / c.split()[1]).is_file()

    def cloud(c):      # not launched (a launch is a paid job): the subcommand and the option are the tool's own
        r = subprocess.run([sys.executable, 'pipeline/cloud_checks.py', '--help'], cwd=ROOT, capture_output=True, text=True, timeout=120)
        sub = c.split()[2]
        return r.returncode == 0 and re.search(r'\{[^}]*\b' + sub + r'\b[^}]*\}', r.stdout) is not None and '--commit' in r.stdout

    RUNNERS = [('python3 scripts/approve.py raise ', raise_ask), ('python3 scripts/fix_rounds.py redesign ', redesign),
               ('bash scripts/slot.sh', slot), ('python3 pipeline/cloud_checks.py tests ', cloud), ('python3 pipeline/cloud_checks.py suite ', cloud)]
    for prefix, _ in RUNNERS:
        ok(any(c.startswith(prefix) for c in printed), f'still printed on a page: {prefix.strip()}')
    for c, pages in printed.items():
        runner = next((f for prefix, f in RUNNERS if c.startswith(prefix)), None)
        ok(runner is not None and runner(c), f'{pages[0]}: `{c[:70]}` works')

    # "GitHub tests a push only when the branch has an open change request" and "older runs of a branch cancel"
    wf = (ROOT / '.github/workflows/validate.yml').read_text()
    on = wf.partition('\non:\n')[2].partition('\n#')[0]
    ok(re.sub(r'\s+', ' ', on).strip() == 'push: branches: [main] pull_request:', 'the checks run for a change request and for main, for no other push')
    ok("cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}" in wf, 'a newer run of a branch cancels the older one')

    # what the dated line on the three pages says the tools do not do yet: checked while ANY of the three says it, and all three must say the same
    PAGES3 = ['channel/ENGINE.md', 'channel/PRODUCTION_PROCESS.md', 'content/_template/status.md']
    said = {p: sorted(l.strip() for l in (ROOT / p).read_text().split('\n') if 'topic message' in l) for p in PAGES3}
    ok(said[PAGES3[0]] == said[PAGES3[1]] == said[PAGES3[2]], 'the line about his topic message is the same on all three pages, or on none: ' + str({p: len(v) for p, v in said.items()}))
    template = (ROOT / 'content/_template/status.md').read_text()
    if any('NOT IN FORCE' in l for v in said.values() for l in v):
        status = S / 'content/x/status.md'
        top, mark, rest = template.partition('## 4b.')
        sec, box, tail = rest.partition('- [ ] **Albert approved the opening**')
        assert mark and box, 'the template no longer has the opening box'
        sec = '\n'.join(l if 'Hook voiced' in l else l.replace('- [ ] ', '- [x] ') for l in sec.split('\n'))
        status.write_text(top + mark + sec + box + tail)      # everything above section 4b open, and the voicing of the hook not done
        r = run(['scripts/approve.py', 'record', 'content/x', '--box', 'approved the opening', '--words', 'Acme Corp, a story', '--source', 'chat, 23 Dec 2026 23:30 ET'])
        ok(r.returncode == 0, 'approve.py still records the opening with work above it open (the dated line says so): ' + (r.stderr or r.stdout)[-160:])
        if (ROOT / 'ops/engine.json').exists(): shutil.copy(ROOT / 'ops/engine.json', S / 'ops/engine.json')
        sys.path.insert(0, str(S / 'scripts')); sys.dont_write_bytecode = True
        import engine      # the scratch copy
        for name, start in (('topic', '- [ ] **Albert said yes** to the topic'), ('opening', '- [ ] **Albert approved the opening**')):
            before, box, after = template.partition(start)
            status.write_text(before.replace('- [ ] ', '- [~] ') + box + after)      # everything above the box is done, the box is next
            got = engine.video_state(S / 'content/x').get('next', '')
            ok('approve.py ask' in got, f'engine.py still says to ask him at the {name} box: {got[:100]}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('page commands test: all good' if not fails else f'{len(fails)} failure(s)')
sys.exit(1 if fails else 0)

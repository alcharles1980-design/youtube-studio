"""One clock (integration join 10, 15 Dec 2026; contract C6). Run: python3 tests/test_clock_use.py
No script, pipeline file, test or hook may build a plain date or time from the machine's own clock: `date.today()` and a `datetime.now()` with no zone are the 14 Dec bug
(a note given at 22:30 ET filed under the 15th). Use scripts/clock.py (today(), now(), stamp(), day_text()). Allowed: a `datetime.now(timezone.utc)` instant that is WRITTEN as
an explicit UTC value (a column or field named utc, a Z suffix) and `time.time()` for elapsed seconds; the few other lines are listed in ALLOWED with the reason."""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = {   # (file, text on the line): why
    ('pipeline/facts/facts.py', 'this = datetime.date.today().year'): 'the BLS request asks for a span of years, not a date a person reads',
    ('scripts/worktree.sh', 'datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York"))'): 'already US Eastern',
}
SKIP = {'scripts/clock.py', 'tests/test_clock_use.py', 'tests/test_state_generated.py', 'tests/test_state_asks.py'}   # the last two name the pattern inside a string they forbid
BAD = [re.compile(r'\b(?:datetime\.)?date\.today\(\)'), re.compile(r'\bdatetime\.(?:datetime\.)?now\(\s*\)'), re.compile(r'\bdt\.date\.today\(\)'), re.compile(r'\butcnow\(\)')]
files = [f for f in subprocess.run(['git', '-C', str(ROOT), 'ls-files', 'scripts', 'pipeline', 'tests', '.claude/hooks'], capture_output=True, text=True).stdout.split() if f.endswith(('.py', '.sh')) and f not in SKIP]
fails = []
for f in files:
    for n, line in enumerate((ROOT / f).read_text(errors='ignore').splitlines(), 1):
        if line.lstrip().startswith('#'): continue
        if any(b.search(line) for b in BAD) and not any(f == af and at in line for (af, at) in ALLOWED):
            fails.append(f'{f}:{n}: reads the machine clock for a date or time ({line.strip()[:100]}): use scripts/clock.py')
print('\n'.join(fails) if fails else 'clock use test: all good'); sys.exit(1 if fails else 0)

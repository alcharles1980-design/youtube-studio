"""Quick health check of the youtube-studio repo (13 Dec 2026). Run before merging any change to the pipeline or the docs:
    python3 tests/check_repo.py
Checks: every tracked .py compiles; the research scripts and their copy in the yt-video-research skill are identical;
every repo path written in backticks in the main docs exists; the topics and costs CSVs have even rows; no key-shaped
strings are committed; AGENTS.md + .claude/CLAUDE.md stay under 200 lines and memory/MEMORY.md under 150.
Exit 1 on any failure."""
import csv, filecmp, pathlib, py_compile, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split()

for f in [f for f in files if f.endswith('.py')]:
    try: py_compile.compile(str(ROOT / f), doraise=True, cfile='/tmp/_check.pyc')
    except py_compile.PyCompileError as e: fails.append(f'does not compile: {f}: {e.msg.splitlines()[-1]}')

a, b = ROOT / 'pipeline/research', ROOT / '.claude/skills/yt-video-research/scripts'
for n in ('comp.py', 'prevideo.py', 'ytr.py', 'requirements.txt'):
    if not filecmp.cmp(a / n, b / n, shallow=False): fails.append(f'research script copy differs: {n} (change both: pipeline/research/README.md)')

DOCS = ['AGENTS.md', '.claude/CLAUDE.md', 'pipeline/PIPELINE.md', 'pipeline/render/engine/README.md', 'pipeline/voice/README.md',
        'pipeline/research/README.md', 'projects/youtube-studio/STATE.md', 'projects/youtube-studio/ROADMAP.md', 'content/README.md',
        'content/_template/README.md', 'content/_template/status.md', '.claude/skills/capital-unwrapped-brand/SKILL.md',
        '.claude/skills/yt-video-research/SKILL.md'] + [f for f in files if f.startswith('channel/') and f.endswith('.md')]
BASES = ['', 'content/2026-12-12-buffett-real-engine/', 'pipeline/', 'pipeline/qa/', 'pipeline/render/engine/', 'pipeline/voice/',
         'pipeline/research/', '.claude/skills/capital-unwrapped-brand/', '.claude/skills/yt-video-research/']
for d in DOCS:
    for m in re.finditer(r'`([A-Za-z0-9_.\-/]+/[A-Za-z0-9_.\-]+\.(?:md|py|json|tsv|csv|sh|yaml|txt))`', (ROOT / d).read_text()):
        p = m.group(1)
        if p.startswith(('WORK/', '/tmp/', 'research/research.md', 'research/winners.csv', 'docs/', 'kb/', '.claude/skills/yt-x/')) or any(c in p for c in '<>*'): continue
        if not any((ROOT / base / p).exists() or (ROOT / pathlib.Path(d).parent / p).exists() for base in BASES):
            fails.append(f'missing file named in {d}: {p}')

for c in ['content/topics/2026-12-12_first-30-topics.csv', 'sessions/costs.csv']:
    widths = {len(r) for r in csv.reader(open(ROOT / c)) if r}
    if len(widths) != 1: fails.append(f'uneven rows in {c}: {sorted(widths)}')

KEY = re.compile(r'hf_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_\-]{30,}|sk-[A-Za-z0-9]{30,}|ghp_[A-Za-z0-9]{30,}')
for f in files:
    if f.endswith(('.md', '.py', '.json', '.sh', '.yaml', '.yml', '.txt', '.csv', '.tsv')) and not f.startswith('tests/'):
        try:
            if KEY.search((ROOT / f).read_text(errors='ignore')): fails.append(f'key-shaped string in {f}')
        except IsADirectoryError: pass

n = lambda f: len((ROOT / f).read_text().splitlines())
if n('AGENTS.md') + n('.claude/CLAUDE.md') >= 200: fails.append('AGENTS.md + .claude/CLAUDE.md is 200+ lines: condense')
if n('memory/MEMORY.md') >= 150: fails.append('memory/MEMORY.md is 150+ lines: condense')

print('\n'.join(fails) if fails else f'repo check: all good ({len(files)} tracked files)')
sys.exit(1 if fails else 0)

"""Every backticked repo path in .claude/agents, .claude/commands and .claude/skills/*/SKILL.md must exist (setup review, 14 Dec 2026).
Run: python3 tests/test_agents_paths.py   (exit 1 on a missing path).  Fails on the old tree (dead paths in researcher, integrator, ui-tester, ...)."""
import glob, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = sorted(glob.glob(str(ROOT / '.claude/agents/*.md')) + glob.glob(str(ROOT / '.claude/commands/*.md')) + glob.glob(str(ROOT / '.claude/skills/*/SKILL.md')))
# Not repo paths: placeholders, files of the user's machine, output folders made when used, files of other repos.
PENDING = set()   # was state.py, review.py, approve.py, ship.sh: all exist now (14 Dec 2026). Keep empty: a command named in a card must exist.
SKIP_PREFIX = ('reference/', '~/', '/', 'http', 'learning/agents/', 'content/<', 'content/_', 'sessions/active/<', 'sessions/logs/', 'dist/', 'research/video-notes/')
PATH = re.compile(r'^[\w.<>{}*-]+(?:/[\w.<>{}*-]+)*/?$')
EXT = ('.md', '.py', '.sh', '.yaml', '.yml', '.json', '.csv', '.toml', '.txt', '.jsonl', '.jpg', '.png')
PLACEHOLDER = {'research/study.md', 'tests/cases.md', 'reference/'}   # a video folder's own file, and the skill-internal layout skill-authoring teaches
OTHER_REPO = ('if the repo has', 'trading repos')   # a line that names a file of another repo (kb/learnings.md): skipped
CONDITIONAL = ('if it exists', 'if present', 'where present')   # 'X if it exists' may be absent ONLY when X is per-video or generated; a tool or page of the repo must exist
PER_VIDEO = ('audits/', 'handoff/', 'research/', 'visuals/', 'voice/', 'render/', 'package/', 'thumbnails/', 'screens/')   # folders of one video (made as the video goes)
def per_video(tok):
    return '/' not in tok or tok.startswith(PER_VIDEO)   # a bare name (status.md, claims.yaml) is a video's own file
GENERATED = {'HANDOFF_BUNDLE.md', 'learning/QUEUE.md', 'learning/REPORT.md', 'alcharles1980-design/youtube-studio'}  # built by a script, git-ignored, or a GitHub name
# Every file and folder in the tree, so a bare name (script.md, voice/, contract_check.py) counts when a path ends with it.
ALL = set()
for p_ in ROOT.rglob('*'):
    if '.git' in p_.parts[len(ROOT.parts):] or 'node_modules' in p_.parts: continue
    ALL.add(str(p_.relative_to(ROOT)))
def exists(tok):
    t = tok.rstrip('/')
    return t in ALL or any(a.endswith('/' + t) for a in ALL)
bad = []
for f in FILES:
    rel = pathlib.Path(f).relative_to(ROOT)
    text = pathlib.Path(f).read_text()
    for n, line in enumerate(text.splitlines(), 1):
        for tok in re.findall(r'`([^`\n]+)`', line):
            tok = tok.strip().rstrip(',.;:')
            tok = re.sub(r'^(?:python3?|bash)\s+', '', tok).split(' ')[0]
            if not tok or ' ' in tok or not PATH.match(tok): continue
            if '/' not in tok and not tok.endswith(EXT): continue
            if tok.startswith(SKIP_PREFIX): continue
            if any(c in tok for c in '<*{'):          # a pattern: its folder part must exist (lib/clients/<id>.py needs lib/clients/)
                head = re.split(r'[<*{]', tok)[0].rsplit('/', 1)[0]
                if head and '/' in tok and not exists(head): bad.append(f'{rel}:{n}: folder `{head}/` of `{tok}` does not exist')
                continue
            if tok in PENDING or tok in GENERATED or tok in PLACEHOLDER: continue
            if any(c in line.lower() for c in OTHER_REPO): continue
            if any(c in line.lower() for c in CONDITIONAL) and per_video(tok): continue
            if tok.startswith(('~', '$')): continue
            if tok.startswith('../'):
                if not (pathlib.Path(f).parent / tok).exists(): bad.append(f'{rel}:{n}: `{tok}` does not exist')
                continue
            if not exists(tok): bad.append(f'{rel}:{n}: `{tok}` does not exist')
# Flags: `python3 scripts/x.py ... --flag` must find the flag in the script's text (dead flags were found in integrator.md, 14 Dec 2026).
for f in FILES:
    rel = pathlib.Path(f).relative_to(ROOT)
    for n, line in enumerate(pathlib.Path(f).read_text().splitlines(), 1):
        for cmd in re.findall(r'`(?:(?:python3?|bash)\s+)?((?:scripts|pipeline|tests)/[\w./-]+)([^`]*)`', line):
            script, rest = cmd
            sp = ROOT / script
            if not sp.is_file() or script in PENDING: continue
            body = sp.read_text(errors='ignore')
            for flag in re.findall(r'(?<![\w-])(--[a-z][\w-]*)', rest):
                if flag not in body: bad.append(f'{rel}:{n}: `{script}` has no flag {flag}')
if bad:
    print('\n'.join(bad)); print(f'FAIL: {len(bad)} dead path(s)'); sys.exit(1)
print(f'ok: {len(FILES)} files, every backticked path exists')

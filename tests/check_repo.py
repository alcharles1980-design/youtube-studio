"""Quick health check of the youtube-studio repo (13 Dec 2026). Run before merging any change to the pipeline or the docs:
    python3 tests/check_repo.py            everything (CI)
    python3 tests/check_repo.py --fast     skips the test files named in tests/slow_tests.txt and says which (the pre-push hook)
    python3 tests/check_repo.py --no-tests the lints only, no test file is run; it says so in a loud line (used by tests/test_check_tracked_only.py)
The check judges what git holds: tracked files, plus new files that are NOT ignored. A git-ignored scratch folder (content/zz-*/, a local
trial script) is never read: on 15 Dec 2026 such folders failed the local run before a push although a clean copy passed.
Checks: every tracked .py compiles; the research scripts and their copy in the yt-video-research skill are identical;
every repo path written in backticks in the main docs exists; the topics and costs CSVs have even rows; no key-shaped
strings are committed; AGENTS.md + .claude/CLAUDE.md stay under 200 lines and memory/MEMORY.md under 150; the engine can
read every video's status.md, content/BOARD.md is current and no approval is ticked without a date; the template's script, picture plan
and hook page agree; the upload-extras tool and the render engine agree on the end hold; the publish guard is wired in
and blocks what it should; every specialist agent file keeps to its limits and has a level; the golden tests pass and the
lessons index is current; every claims ledger agrees with its script; the facts tool and the structure study pass their
self-tests; every blueprint has a version and an evidence block; the template keeps its value and structure fields; no
saved pull of data has been edited.
Exit 1 on any failure."""
import csv, filecmp, importlib.util, json, os, pathlib, py_compile, re, runpy, signal, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True      # loading the hook helpers must not leave __pycache__ folders in .githooks
FAST = '--fast' in sys.argv[1:]
fails = []
T0 = T_LAP = time.time(); LAPS = []
def lap(name):
    """Record how long the part since the last lap took (the three slowest are printed at the end)."""
    global T_LAP
    LAPS.append((time.time() - T_LAP, name)); T_LAP = time.time()
files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split()
NO_TESTS = '--no-tests' in sys.argv[1:]
if not NO_TESTS:      # 21 Dec 2026: a full run once filled the disk (a test held 2.9 GB of temp files); refuse to start under 6 GB free (diskcheck.MIN_FREE_GB), for the repo's disk and for /tmp
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import diskcheck
    _min = float(os.environ.get('CHECK_REPO_MIN_FREE_GB', diskcheck.MIN_FREE_GB))
    for _d in (ROOT, pathlib.Path('/tmp')):
        if diskcheck.free_gb(_d) < _min: sys.exit(f'check_repo: not started: {diskcheck.free_gb(_d):.1f} GB free on the disk of {_d}, under {_min:g} GB; free disk first (the tests write temp files).\n' + '\n'.join(diskcheck.report(None, ROOT)))
if NO_TESTS: print('check_repo: !!! --no-tests: the test files are NOT run in this call (lints only); never use it before a push !!!')
# Q12: the repo check is light and NEVER takes the machine's heavy lock (a render running for hours must not refuse a push or a ship). Its tests get a private lock, so the small renders and packs
# they make do not meet a real one. The one heavy file, test_cloud_states.py, is given the real lock and runs its quick set when another job holds it (the check on GitHub, on an idle machine, runs it in full).
TEST_LOCK = os.environ.get('YS_HEAVY_LOCK') or '/tmp/ys-heavy.lock'
def test_env(name, lane=0):      # tests run side by side (lanes, below) never meet each other's lock
    side = f'.lane{lane}' if lane else ''
    if name == 'test_cloud_states.py': return {'YS_HEAVY_LOCK': TEST_LOCK + side, 'YS_HEAVY_FALLBACK': 'quick'}
    return {'YS_HEAVY_LOCK': f'/tmp/ys-heavy-tests.{os.getpid()}{side}.lock'}
HELD = {h for h in subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n') if h}
HELD_DIRS = {str(par) for h in HELD for par in pathlib.PurePosixPath(h).parents if str(par) != '.'}
def held(p):
    """Is this file, or any file under this folder, held by git (tracked, or new and not ignored)? Ignored local files are never checked."""
    rel = str(pathlib.Path(p).relative_to(ROOT)) if pathlib.Path(p).is_absolute() else str(p).rstrip('/')
    return rel in HELD or rel in HELD_DIRS

for f in [f for f in files if f.endswith('.py')]:
    try: py_compile.compile(str(ROOT / f), doraise=True, cfile='/tmp/_check.pyc')
    except py_compile.PyCompileError as e: fails.append(f'does not compile: {f}: {e.msg.splitlines()[-1]}')

a, b = ROOT / 'pipeline/research', ROOT / '.claude/skills/yt-video-research/scripts'
for n in ('comp.py', 'prevideo.py', 'ytr.py', 'requirements.txt'):
    if not filecmp.cmp(a / n, b / n, shallow=False): fails.append(f'research script copy differs: {n} (change both: pipeline/research/README.md)')

DOCS = ['AGENTS.md', '.claude/CLAUDE.md', 'pipeline/PIPELINE.md', 'pipeline/render/engine/README.md', 'pipeline/voice/README.md',
        'pipeline/research/README.md', 'projects/youtube-studio/STATE.md', 'projects/youtube-studio/ROADMAP.md', 'content/README.md',
        'content/_template/README.md', 'content/_template/status.md', 'content/_template/UPLOAD.md', 'README.md', 'ops/SCHEDULES.md', '.claude/skills/capital-unwrapped-brand/SKILL.md',
        '.claude/skills/yt-video-research/SKILL.md'] + [f for f in files if f.startswith('channel/') and f.endswith('.md')]
BASES = ['', 'content/2026-12-12-buffett-real-engine/', 'pipeline/', 'pipeline/qa/', 'pipeline/render/engine/', 'pipeline/voice/',
         'pipeline/research/', '.claude/skills/capital-unwrapped-brand/', '.claude/skills/yt-video-research/']
for d in DOCS:
    for m in re.finditer(r'`([A-Za-z0-9_.\-/]+/[A-Za-z0-9_.\-]+\.(?:md|py|json|tsv|csv|sh|yaml|txt))`', (ROOT / d).read_text()):
        p = m.group(1)
        if p.startswith(('WORK/', '/tmp/', 'research/research.md', 'research/winners.csv', 'docs/', 'kb/', '.claude/skills/yt-x/')) or any(c in p for c in '<>*'): continue
        if p in ('learning/QUEUE.md', 'learning/REPORT.md'): continue   # built by scripts/learn.py and git-ignored: absent in a fresh clone and in CI
        # judged against what git holds (HELD), never .exists(): an ignored local file hid a dead path on 17 Dec 2026 (structure review)
        if not any(held(pathlib.PurePosixPath(os.path.normpath(str(base + p))).as_posix()) or held(pathlib.PurePosixPath(os.path.normpath(str(pathlib.Path(d).parent / p))).as_posix()) for base in BASES):
            fails.append(f'missing file named in {d}: {p}')

for c in ['content/topics/2026-12-12_first-30-topics.csv', 'sessions/costs.csv', 'business/scoreboard.csv', 'business/channel_snapshots.csv']:
    widths = {len(r) for r in csv.reader(open(ROOT / c)) if r}
    if len(widths) != 1: fails.append(f'uneven rows in {c}: {sorted(widths)}')

# One list for the pre-commit, the hooks, the ledger mask and this check, read through the one Python reader (.githooks/secret_patterns.py),
# which fails closed: a missing or broken list is a failure here, never "no key found".
_sp = importlib.util.spec_from_file_location('secret_patterns', ROOT / '.githooks/secret_patterns.py'); secret_patterns = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(secret_patterns)
NAMES_KEYS = {'tests/test_hooks.sh', 'tests/test_machinery_secrets.py', '.githooks/secret-patterns.txt'}      # the files that must name key shapes
try: KEY = secret_patterns.regex()
except secret_patterns.SecretListError as e: KEY = None; fails.append(f'the secret scan cannot run: {e}')
for f in files:
    if KEY and f.endswith(('.md', '.py', '.json', '.sh', '.yaml', '.yml', '.txt', '.csv', '.tsv', '.toml')) and f not in NAMES_KEYS and f != '.gitleaks.toml':
        try:
            if KEY.search((ROOT / f).read_text(errors='ignore')): fails.append(f'key-shaped string in {f}')
        except (IsADirectoryError, FileNotFoundError): pass
gl = subprocess.run([sys.executable, str(ROOT / '.githooks/gen_gitleaks.py'), '--check'], capture_output=True, text=True)
if gl.returncode: fails.append(gl.stdout.strip() or gl.stderr.strip()[-300:])

# A "<...>" placeholder left in a video's media.json (folder, repo, storage, file names) means nothing was ever uploaded under that name.
for mj_ in sorted(p for p in (ROOT / 'content').glob('*/media.json') if held(p)):
    if mj_.parent.name.startswith('_'): continue
    try: md_ = json.load(open(mj_))
    except ValueError as e: fails.append(f'{mj_.relative_to(ROOT)} does not load: {e}'); continue
    vals_ = [md_.get(k) for k in ('storage', 'repo_id', 'folder')] + list((md_.get('files') or {}).keys())
    vals_ += [str(v_.get(k_)) for v_ in (md_.get('files') or {}).values() if isinstance(v_, dict) for k_ in ('sha256', 'size') if k_ in v_]
    if any(isinstance(v_, str) and re.search(r'[<>]', v_) for v_ in vals_): fails.append(f'{mj_.relative_to(ROOT)} still has a "<" or ">" placeholder: fill it in (python3 scripts/engine.py start does the folder)')

n = lambda f: len((ROOT / f).read_text().splitlines())
if n('AGENTS.md') + n('.claude/CLAUDE.md') >= 200: fails.append('AGENTS.md + .claude/CLAUDE.md is 200+ lines: condense')
if n('memory/MEMORY.md') >= 150: fails.append('memory/MEMORY.md is 150+ lines: condense')
# memory/MEMORY.md is merge=union (.gitattributes): a merge of main can bring back lines one side moved to ARCHIVE.md, or list a line twice
# (23 Dec 2026: rules-kb review 6 K1, cloud-tail reviews 3 W1 and the 81069143 merge). Dated lessons live in one place, once.
_mem = [l for l in (ROOT / 'memory/MEMORY.md').read_text().splitlines() if l.startswith('- 20')]
_arch = set((ROOT / 'memory/ARCHIVE.md').read_text().splitlines()) if (ROOT / 'memory/ARCHIVE.md').exists() else set()
_both = [l for l in _mem if l in _arch]; _twice = sorted({l for l in _mem if _mem.count(l) > 1})
if _both: fails.append(f'memory/MEMORY.md has {len(_both)} dated line(s) already in memory/ARCHIVE.md (a union merge brought them back): delete them from MEMORY.md, e.g. "{_both[0][:70]}"')
if _twice: fails.append(f'memory/MEMORY.md lists {len(_twice)} dated line(s) twice (a union merge): keep one copy, e.g. "{_twice[0][:70]}"')

# The production engine (channel/ENGINE.md): it must be able to read the repo, the board must be current, no STOP brake on.
try: json.load(open(ROOT / 'ops/engine.json'))
except Exception as e: fails.append(f'ops/engine.json does not load: {e}')
r = subprocess.run([sys.executable, str(ROOT / 'scripts/engine.py'), 'board', '--check'], capture_output=True, text=True)
if r.returncode: fails.append('content/BOARD.md is stale: run python3 scripts/engine.py board --write\n  ' + (r.stdout + r.stderr).strip().replace('\n', '\n  ')[-600:])
# The engine's one answer (contract C1): `engine.py check --json` prints one JSON object and exits 0 (no STOP), 3 (every STOP is listed as a question
# for Albert), 1 (a STOP nobody is waiting on) or 2 (the engine failed). 0 and 3 pass; 1, 2 and anything that is not that JSON fail. Never read
# from message wording: tests/engine_stops.py.
sys.path.insert(0, str(ROOT / 'tests')); import engine_stops
rj_ = subprocess.run([sys.executable, str(ROOT / 'scripts/engine.py'), 'check', '--json'], capture_output=True, text=True)
fails += engine_stops.faults(rj_.returncode, rj_.stdout, rj_.stderr)
# G3 (15 Dec 2026): a word of Albert's on a status page counts only when it came through scripts/approve.py (it is in memory/APPROVALS.md); a typed one fails the repo check
ra_ = subprocess.run([sys.executable, str(ROOT / 'scripts/approve.py'), 'check'], capture_output=True, text=True)
if ra_.returncode: fails.append('scripts/approve.py check failed (a word of Albert\'s typed by hand, or a ledger row whose words are gone):\n  ' + (ra_.stdout + ra_.stderr).strip().replace('\n', '\n  ')[-600:])

# The publish guard (channel/ENGINE.md section 5: publishing is Albert's alone) is wired in and does what it says.
import os, shutil, tempfile
GUARD = ROOT / '.claude/hooks/publish_guard.py'
settings = json.load(open(ROOT / '.claude/settings.json'))
if not any('publish_guard.py' in h.get('command', '') and 'mcp__' in e.get('matcher', '') for e in settings.get('hooks', {}).get('PreToolUse', []) for h in e.get('hooks', [])):
    fails.append('.claude/settings.json no longer runs .claude/hooks/publish_guard.py on connector (mcp__) tools')
box = tempfile.mkdtemp()                          # the guard writes its ledger under CLAUDE_PROJECT_DIR: keep it out of the repo
def guard(payload):
    g = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload), capture_output=True, text=True, env={**os.environ, 'CLAUDE_PROJECT_DIR': box})
    return 'block' if g.returncode == 2 else 'ask' if '"ask"' in g.stdout else 'allow' if g.returncode == 0 else f'crash: {g.stderr[-200:]}'
tool = lambda n: dict(tool_name=n, tool_input={})
bash = lambda c: dict(tool_name='Bash', tool_input=dict(command=c))
write = lambda f, c: dict(tool_name='Write', tool_input=dict(file_path=f, content=c))
YT = 'https://www.googleapis.com/youtube/v3'
CASES = [(tool(f'mcp__vidIQ__vidiq_{n}'), 'block') for n in ('video_upload', 'update_video', 'update_video_thumbnail', 'reply_to_comment', 'youtube_comment_remove', 'social_post_publish', 'instagram_publish_reel')]
CASES += [(tool(f'mcp__youtube__{n}'), 'block') for n in ('delete_video', 'insert_video', 'videos_insert', 'create_comment', 'update_thumbnail', 'upload', 'create_playlist',
                                                             'uploadVideo', 'insertVideo', 'setThumbnail')]
CASES += [(tool(n), 'block') for n in ('mcp__tiktok__post', 'mcp__twitter__post_tweet')]
CASES += [(tool(n), 'allow') for n in ('mcp__vidIQ__vidiq_keyword_research', 'mcp__vidIQ__vidiq_balance', 'mcp__vidIQ__vidiq_video_transcript', 'mcp__Nexlev__get_video_rpm',
                                       'mcp__Nexlev__faceless_outliers_videos', 'mcp__Nexlev__search_niche_finder_channels', 'mcp__Nexlev__youtube_channel_outliers',
                                       'mcp__Nexlev__get_video_transcript', 'mcp__Nexlev__youtube_search', 'mcp__Nexlev__get_niche_finder_categories',
                                       'mcp__Nexlev__youtube_video_comments', 'mcp__Nexlev__edit_thumbnail', 'mcp__youtube__search', 'mcp__claude-artifacts__publish_files',
                                       'mcp__claude-artifacts__reply_comment', 'mcp__Claude_Docs__update', 'mcp__Supabase__execute_sql',
                                       'mcp__vidIQ__vidiq_update_competitors')]
# the bare names the 15 Dec review found going through, and every paid generate_* tool: blocked by default (name words), not by object words
CASES += [(tool(f'mcp__vidIQ__vidiq_{n}'), 'block') for n in ('publish', 'tiktok_publish', 'set_title', 'social_account_disconnect', 'generate_video', 'ai_video_generate', 'generate_image',
                                                              'generate_thumbnail', 'thumbnail_generate', 'generate_comment_replies', 'social_post_draft_create_and_schedule', 'x_trending_post_search',
                                                              'upload_image', 'get_video_upload_schedule', 'instagram_my_post_analytics', 'social_post_list')]      # read tools with a blocked word in the name are blocked until their exact name is on READ_ONLY_TOOLS
CASES += [(tool(n), 'block') for n in ('mcp__Nexlev__generate_thumbnail', 'mcp__Nexlev__removeVideo', 'mcp__unknown__send_reply', 'mcp__unknown__scheduleThing')]
CASES += [(bash(f'curl -X POST "https://www.googleapis.com/upload/youtube/v3/videos?part=snippet" -H "x: y"'), 'block'),
          (bash(f'curl {YT}/commentThreads?part=snippet -d @c.json'), 'block'),
          (bash(f'curl --json @v.json {YT}/videos'), 'block'),
          (bash(f'wget --post-file=v.json {YT}/videos'), 'block'),
          (bash(f"""python3 -c "import requests; requests.post('{YT}/videos', json=b)" """), 'block'),
          (bash('''python3 -c "yt.videos().insert(part='snippet', body=b).execute()" '''), 'block'),
          (bash('youtube-upload --title x video.mp4'), 'block'),
          (bash('cd /tmp && HTTPS_PROXY=x youtubeuploader -filename v.mp4'), 'block'),
          (bash(f'curl "{YT}/videos?part=statistics&id=abc"'), 'allow'),
          (bash(f'curl -G {YT}/search -d q=nvidia -d part=snippet'), 'allow'),
          (bash('grep -rn youtube-upload channel/'), 'allow'),
          (bash('python3 scripts/engine.py next'), 'allow'),
          (write('pipeline/publish/up.py', 'yt.videos().insert(part="snippet", body=b).execute()'), 'ask'),
          (write('notes.txt', 'requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable")'), 'ask'),
          (dict(tool_name='NotebookEdit', tool_input=dict(notebook_path='x.ipynb', new_source='youtube.thumbnails().set(videoId=v).execute()')), 'ask'),
          (write('channel/LAUNCH.md', 'the API call videos().insert( stays private until the audit'), 'allow'),
          (write('scripts/engine.py', 'print("upload is Albert\'s")'), 'allow')]
for payload, want in CASES:
    got = guard(payload)
    if got != want: fails.append(f"publish guard: {payload['tool_name']} {str(payload['tool_input'])[:70]} -> {got}, expected {want}")
GUARD_CASES = len(CASES)
shutil.rmtree(box, ignore_errors=True)

# The template must build as it stands: one picture-plan entry for each script paragraph after the hook, one hook scene for
# each hook paragraph, and the upload-extras markers in UPLOAD.md.
T = ROOT / 'content/_template'
paras = 0
for line in (T / 'script.md').read_text().splitlines():
    if line.startswith('## Sources'): break
    paras += line.startswith('[')
spec = runpy.run_path(str(T / 'visuals/spec.py'))
scenes = len(re.findall(r"^\s*\{'type':", (T / 'visuals/hook_page.py').read_text().split('SCENES = [', 1)[1].split('\n]', 1)[0], re.M))
if spec['HOOK_PARAGRAPHS'] != scenes: fails.append(f"template: HOOK_PARAGRAPHS is {spec['HOOK_PARAGRAPHS']} but hook_page.py has {scenes} scenes")
if paras - spec['HOOK_PARAGRAPHS'] != len(spec['SPEC']): fails.append(f"template: script.md has {paras - spec['HOOK_PARAGRAPHS']} paragraphs after the hook but spec.py has {len(spec['SPEC'])} entries")
if 'publish_prep:start' not in (T / 'UPLOAD.md').read_text(): fails.append('template UPLOAD.md lost its publish_prep markers')
if "TOTAL = paras[-1]['t1'] + 4.0" not in (ROOT / 'pipeline/render/engine/build.py').read_text() or 'END_TAIL = 4.0' not in (ROOT / 'pipeline/publish/publish_prep.py').read_text():
    fails.append('the end hold differs: pipeline/render/engine/build.py (TOTAL = ... + 4.0) and END_TAIL in pipeline/publish/publish_prep.py must match')

# The team, the claims ledger and the training loop (channel/TEAM.md, evals/README.md; on trial since 13 Dec 2026).
import yaml
SPECIALISTS = ['showrunner', 'scout', 'source-researcher', 'story-editor', 'scriptwriter', 'fact-checker', 'cold-reviewer', 'art-director',
               'voice-producer', 'render-engineer', 'qc-inspector', 'packager', 'compliance-officer', 'analyst', 'coach', 'project-manager']
READ_ONLY = {'fact-checker', 'cold-reviewer', 'compliance-officer', 'qc-inspector'}      # reviewers report; they never edit
team = (ROOT / 'channel/TEAM.md').read_text()
try: levels = (yaml.safe_load((ROOT / 'evals/levels.yaml').read_text()) or {}).get('agents') or {}
except Exception as e_: levels = {}; fails.append(f'team: evals/levels.yaml does not load: {str(e_)[:80]}')
for name in SPECIALISTS:
    f = ROOT / '.claude/agents' / f'{name}.md'
    if not f.exists(): fails.append(f'team: .claude/agents/{name}.md is missing'); continue
    text = f.read_text()
    try: fm = yaml.safe_load(text.split('---')[1])
    except Exception as e: fails.append(f'team: {name}.md front matter does not parse: {str(e)[:80]}'); continue
    if fm.get('name') != name or not fm.get('description') or fm.get('model') not in ('opus', 'sonnet', 'haiku'): fails.append(f'team: {name}.md needs name (= file name), description and model')
    tools = {t.strip() for t in str(fm.get('tools', '')).split(',') if t.strip()}
    if name in READ_ONLY and (not tools or tools & {'Edit', 'MultiEdit', 'NotebookEdit'}): fails.append(f'team: {name} is a reviewer and must have a tool list with no Edit (Write only to its report file; review.py save checks)')
    for part in ('**Job:**', '**Owns:**', '**Never:**', '**Before you hand off:**', '**Done when:**', '**Hand off to:**', '**Checked by:**', '**Your numbers:**'):
        if part not in text: fails.append(f'team: {name}.md has no {part} line')
    if f'**{name}**' not in team: fails.append(f'team: {name} has no row in channel/TEAM.md')
    if name not in levels: fails.append(f'team: {name} has no level in evals/levels.yaml')
sys.path.insert(0, str(ROOT / 'scripts'))
import engine as _engine
for _, who in _engine.AGENTS:
    for name in re.findall(r'[a-z]+(?:-[a-z]+)*', re.sub(r'\(.*?\)', '', who)):
        if name not in ('then', 'and') and name not in SPECIALISTS: fails.append(f'engine: AGENTS names "{name}", which is not a specialist in .claude/agents/')
# The golden tests (our own past mistakes as test cases) must pass, and the lessons index must be current.
r = subprocess.run([sys.executable, str(ROOT / 'scripts/evals.py'), 'run', '--quiet'], capture_output=True, text=True)
if r.returncode: fails.append('golden tests fail (python3 scripts/evals.py run):\n  ' + (r.stdout + r.stderr).strip().replace('\n', '\n  ')[-700:])
GOLDEN = (re.search(r'(\d+) of (\d+) cases pass', r.stdout) or [None, '?', '?'])[2]
# Builder Bb's three checks (each fails the repo check on exit code 1 and names the command to run). They arrive with Bb's branch.
for args_, what_ in ((['scripts/evals.py', 'cards', '--check'], 'the lesson cards in learning/agents/ differ from a fresh build'),
                     (['scripts/evals.py', 'lessons', '--check'], 'evals/LESSONS_INDEX.md differs from a fresh build'),
                     (['scripts/learn.py', '--verify-corrections'], "a line filed as Albert's exact words in memory/CORRECTIONS.md is not found at its named source")):
    r = subprocess.run([sys.executable, str(ROOT / args_[0])] + args_[1:], capture_output=True, text=True)
    if r.returncode: fails.append(f'{what_} (exit {r.returncode}). Run: python3 {" ".join(args_)}\n  ' + (r.stdout + r.stderr).strip().replace('\n', '\n  ')[-400:])
# Every claims ledger in the repo must load. It must also agree with its script once the video's script-stage box is ticked
# (or when the video predates that box, like the pilot's worked example): a ledger that has drifted from a finished script
# is worse than none. Before that the ledger is work in progress, which is the state of the work and not a fault in the repo.
for led in sorted(p for p in (ROOT / 'content').glob('2*/claims.yaml') if held(p)):
    st = (led.parent / 'status.md').read_text() if (led.parent / 'status.md').exists() else ''
    box = re.search(r'^- \[(.)\].*contract_check\.py.*--stage script', st, re.M)
    strict = box.group(1) == 'x' if box else True
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(led.parent), '--stage', 'script', '--json'], capture_output=True, text=True)
    try: bad = [m for l, m in json.loads(r.stdout)['lines'] if l == 'FAIL' and m.startswith(('CLAIMS', 'QUOTES')) and (strict or 'does not parse' in m or 'must be' in m)]
    except ValueError: bad = ['contract_check crashed: ' + (r.stderr + r.stdout).strip()[-200:]]
    fails += [f'{led.parent.name}/claims.yaml: {m[:200]}' for m in bad[:5]]
for need in ('claims.yaml', 'handoff/_note.md'):
    if not (T / need).exists(): fails.append(f'template: content/_template/{need} is missing')
if yaml.safe_load((T / 'claims.yaml').read_text()).get('claims') != []: fails.append('template: claims.yaml must start with no rows (claims: [])')

# The skeleton and what is ours (channel/VALUE.md, channel/EVIDENCE.md, data/SOURCES.md, research/structure/; Albert, 14 Dec 2026:
# "put this structure in place comprehensively so that it's followed every time").
for tool in ('pipeline/qa/fact_diff.py', 'pipeline/facts/facts.py', 'pipeline/research/structure_study.py', 'pipeline/research/watch_notes.py'):
    r = subprocess.run([sys.executable, str(ROOT / tool), 'selftest'], capture_output=True, text=True)
    if r.returncode: fails.append(f'{tool} selftest fails:\n  ' + (r.stdout + r.stderr).strip().replace('\n', '\n  ')[-400:])
r = subprocess.run([sys.executable, str(ROOT / 'pipeline/research/structure_study.py'), 'validate'], capture_output=True, text=True)
if r.returncode: fails.append('research/structure/videos.csv has rows the codebook refuses:\n  ' + r.stdout.strip().replace('\n', '\n  ')[-400:])
for bp in sorted(p for p in (ROOT / 'channel/blueprints').glob('[0-9]-*.md') if held(p)):
    t = bp.read_text()
    if bp.name.startswith('5-'): continue                       # Shorts: cut from a long video, no skeleton of its own
    if '**Version:**' not in t or '## Evidence' not in t or 'Grade ' not in t: fails.append(f'blueprint {bp.name} needs a "**Version:**" line and an "## Evidence" block with its grade (channel/EVIDENCE.md)')
src = yaml.safe_load((ROOT / 'data/sources.yaml').read_text())
for sdef in src.get('sources', []):
    if sdef.get('status') not in ('built', 'manual', 'needs_key', 'open') or sdef.get('show') not in ('yes', 'credit', 'each', 'never') or not sdef.get('id') or not sdef.get('kind'):
        fails.append(f"data/sources.yaml: {sdef.get('id')} needs id, kind, status (built/manual/needs_key/open) and show (yes/credit/each/never)")
    if sdef.get('status') == 'built' and sdef.get('command') and not (ROOT / sdef['command'].split()[1]).exists(): fails.append(f"data/sources.yaml: {sdef['id']} names a command that does not exist")
tb = (T / 'brief.md').read_text()
if not re.search(r'After watching[^\n]*\n1\. .*\n2\. .*\n3\. ', tb) or 'Our own data' not in tb or 'Our own analysis' not in tb or 'Type and blueprint' not in tb:
    fails.append('template brief.md lost its value lines (type and blueprint, three "After watching" lines, our own data, our own analysis): channel/VALUE.md')
if 'Type and structure choices' not in (T / 'outline.md').read_text(): fails.append('template outline.md lost its "Type and structure choices" table (research/structure/README.md)')
tm = json.load(open(T / 'metadata.json')).get('structure') or {}
book = yaml.safe_load((ROOT / 'research/structure/codebook.yaml').read_text())
for k in ('type', 'blueprint', 'blueprint_version', 'hook_type', 'order', 'ending_type', 'title_formula', 'planned_change'):
    if k not in tm: fails.append(f'template metadata.json: structure.{k} is missing')
for k in ('hook_type', 'order', 'ending_type'):
    if k not in book['fields']: fails.append(f'the codebook lost the field {k} that metadata.json records')
for v in sorted(p for p in (ROOT / 'content').glob('2*/') if held(p)):
    if (v / 'research/data').is_dir():                           # a pull is never edited: its checksum must still match its manifest
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/facts/facts.py'), 'check', str(v)], capture_output=True, text=True)
        if r.returncode: fails.append(f'{v.name}: a saved pull does not match its manifest:\n  ' + r.stdout.strip().replace('\n', '\n  ')[-300:])
    mj = v / 'metadata.json'; st = (v / 'status.md').read_text() if (v / 'status.md').exists() else ''
    box = re.search(r'^- \[(.)\] Structure choices recorded', st, re.M)
    try: sb = json.load(open(mj)).get('structure') or {}
    except (ValueError, OSError): sb = {}
    if not isinstance(sb, dict): fails.append(f'{v.name}: metadata.json structure must be a block of fields (see content/_template/metadata.json)'); sb = {}
    started = any(x not in (None, '') for x in sb.values())
    # a block that has been filled in, or whose box is ticked, must hold the codebook's words and only the choices we allow
    # ourselves, every field of it (pipeline/research/structure_study.py ours_problems; fresh review, 14 Dec 2026)
    if started or (box and box.group(1) == 'x'):
        import importlib.util
        sp_ = importlib.util.spec_from_file_location('structure_study', ROOT / 'pipeline/research/structure_study.py')
        ss_ = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(ss_)
        fails += [f'{v.name}: metadata.json {p}' for p in ss_.ours_problems(sb)]
rj = ROOT / 'research/structure/reliability.json'
if rj.exists():                                                  # the agreement on record can be worked out again from the coders' own files
    import importlib.util
    sp2 = importlib.util.spec_from_file_location('structure_study', ROOT / 'pipeline/research/structure_study.py'); ss2 = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(ss2)
    rel_rounds = ss2.rounds()                                     # every round, appended by agree --write, never replaced (21 Dec 2026)
    if not rel_rounds: fails.append('research/structure/reliability.json holds no coding round')
    for rr in rel_rounds:
        srcs = [ROOT / s for s in rr.get('sources', [])]
        if len(srcs) != 2 or not all(s.exists() for s in srcs): fails.append(f'research/structure/reliability.json round {rr.get("date")} must name the two coders\' files it came from (research/structure/coders/), and both must be in the repo'); continue
        agr, both = ss2.agreement(ss2.load(srcs[0]), ss2.load(srcs[1]))
        if {k: list(x) for k, x in agr.items()} != rr.get('fields') or len(both) != rr.get('videos'): fails.append(f'research/structure/reliability.json round {rr.get("date")} does not match its two coders\' files')
    if 'rounds' in json.load(open(rj)) and json.load(open(rj)).get('pooled') != {k: list(v) for k, v in ss2.pooled(rel_rounds).items()}: fails.append('research/structure/reliability.json: the pooled counts are not the sum of its rounds')
ev = (ROOT / 'channel/EVIDENCE.md').read_text()
if len(re.findall(r'^\| \d+ \|', ev, re.M)) < 20: fails.append('channel/EVIDENCE.md lost its rows: every rule the channel depends on has one, with a grade')

# Every tests/test_*.py runs, so a new test file can never be forgotten (14 Dec 2026: tests/test_spoken_text.py was run by nothing).
# Each has its own time limit; any non-zero exit fails the check; the names are listed in the output with their times.
lap('everything before the test files')
r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/versions.py'), 'selftest'], capture_output=True, text=True, timeout=600)
if r.returncode: fails.append('pipeline/qa/versions.py selftest fails:\n  ' + (r.stdout + r.stderr).strip().replace('\n', '\n  ')[-500:])
TEST_FILES = sorted(p.name for p in (ROOT / 'tests').glob('test_*.py') if held(p))
# A test file run as a script must run its tests: pytest-style `def test_` functions with no `__main__` runner pass without running
# (19 Dec 2026: tests/test_chunks_key.py did exactly that until a runner was added).
for t_ in TEST_FILES:
    src_ = (ROOT / 'tests' / t_).read_text(errors='replace')
    if re.search(r'(?m)^def test_\w+\(', src_) and '__main__' not in src_:
        fails.append(f'tests/{t_} defines test_ functions but has no `if __name__ == "__main__":` runner: check_repo runs it as a script, so its tests never run')
SLOW = {l.split('#')[0].strip() for l in (ROOT / 'tests/slow_tests.txt').read_text().splitlines()} - {''} if (ROOT / 'tests/slow_tests.txt').exists() else set()
SKIPPED = [t_ for t_ in TEST_FILES if FAST and t_ in SLOW]
# Shards (scripts/ci_shards.py, docs/SHIPPING.md): CI splits the test files over jobs; CHECK_REPO_SHARD="i/n" runs slice i only. Popped, so a
# test that runs this check is not sharded too.
SHARD = os.environ.pop('CHECK_REPO_SHARD', ''); SHARD_OUT = os.environ.pop('CHECK_REPO_SHARD_OUT', ''); os.environ.pop('CI_PART', None)
UNITS = None; COUNTS = {}      # UNITS: what this shard runs, a file or a part "test_x.py#1of3" (scripts/ci_shards.py); COUNTS: "@ran:total" cases for each part
if SHARD:
    sys.path.insert(0, str(ROOT / 'scripts')); import ci_shards
    UNITS = ci_shards.shard(TEST_FILES, SHARD)      # a bad value stops the run
    mine_ = {u_.split('#')[0] for u_ in UNITS}
    print(f'check_repo: !!! shard {SHARD}: only {len(mine_)} of {len(TEST_FILES)} test files run in this call !!!')
    SKIPPED += [t_ for t_ in TEST_FILES if t_ not in mine_ and t_ not in SKIPPED]
for t_ in sorted(SLOW - set(TEST_FILES)): fails.append(f'tests/slow_tests.txt names {t_}, which is not a test file in tests/')
TEST_LIMIT = int(os.environ.get('CHECK_REPO_TEST_LIMIT', '600'))
sys.path.insert(0, str(ROOT / 'scripts')); import tempcap      # Q12: each test file gets its own temp folder, capped and removed
CAPS = {l.split('#')[0].split()[0]: int(l.split('#')[0].split()[1]) for l in (ROOT / 'tests/temp_caps.txt').read_text().splitlines() if l.split('#')[0].strip()} if (ROOT / 'tests/temp_caps.txt').exists() else {}
# Contract C9: no test leaves a tracked or new file changed (tests/tree_guard.py). Slow tests are outside it, as before.
sys.path.insert(0, str(ROOT / 'tests')); import tree_guard
# LANES: inside a CI shard the test files run side by side (the runner has 4 CPUs; 23 Dec 2026, docs/SHIPPING.md). Each lane after the first works
# in its OWN full copy of the checkout, so a test never sees another's files and the changed-tree check still names the file that did it. Within a
# lane files run one after the other, as before. A run by hand (no shard) has one lane. CHECK_REPO_LANES sets the number.
import shutil, tempfile, threading
LANES = int(os.environ.pop('CHECK_REPO_LANES', '') or (2 if SHARD and (os.cpu_count() or 1) >= 4 else 1))
todo_ = [u_ for u_ in (UNITS if UNITS is not None else TEST_FILES) if not NO_TESTS and u_.split('#')[0] not in SKIPPED]
ROOTS = [ROOT]
if LANES > 1 and not (ROOT / '.git').is_dir(): LANES = 1      # a linked worktree: a copy of it would share its index and HEAD
if LANES > 1 and len(todo_) > 1:
    w_ = ci_shards.weights() if SHARD else {}
    if SHARD: todo_.sort(key=lambda u_: -ci_shards.seconds(u_, w_))      # longest first, so no long file starts last
    try:
        for k_ in range(1, LANES):
            d_ = pathlib.Path(tempfile.mkdtemp(prefix=f'ys-lane{k_}-', dir=ROOT.parent)) / ROOT.name
            ROOTS.append(d_)
            subprocess.run(['cp', '-a', str(ROOT), str(d_)], check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as e:      # no second copy: one lane, which is slower and checks the same
        print(f'check_repo: no copy of the checkout for a second lane ({e}): the tests run one after the other')
        for d_ in ROOTS[1:]: shutil.rmtree(d_.parent, ignore_errors=True)
        ROOTS = [ROOT]
    print(f'check_repo: {len(ROOTS)} lanes')
# Files that write under one fixed folder outside the checkout (/tmp/review/<video>_<date>_<kind>) never run at the same time as each other.
ONE_AT_A_TIME = re.compile(r'review_fixture|review\.py|^import review\b', re.M)
alone_ = {u_ for u_ in todo_ if ONE_AT_A_TIME.search((ROOT / 'tests' / u_.split('#')[0]).read_text(errors='replace'))}
turn_ = threading.Condition(); busy_ = [False]
def take_():
    with turn_:
        while todo_:
            for k_, u_ in enumerate(todo_):
                if u_ in alone_ and busy_[0]: continue
                busy_[0] = busy_[0] or u_ in alone_
                return todo_.pop(k_)
            turn_.wait()
    return None
def run_unit_(unit_, lane_, root_, guard_):
    t_, _, part_ = unit_.partition('#'); part_ = part_.replace('of', '/')      # "1of3" in names, "1/3" for the test itself
    t1 = time.time()
    cap_ = CAPS.get(t_, int(os.environ.get('CHECK_REPO_TEMP_CAP_MB', '1500')))
    how_ = f'CI_PART={part_} ' if part_ else ''
    rc_, out_, peak_ = tempcap.run([sys.executable, str(root_ / 'tests' / t_)], TEST_LIMIT, cap_, cwd=root_, env={**test_env(t_, lane_), **({'CI_PART': part_} if part_ else {})})      # own process group: a hang is cut off whole
    if rc_ == 'cap': fails.append(f'tests/{t_} STOPPED: its temp files passed {cap_} MB (peak {peak_:.0f} MB); make the test smaller or clean up as it goes (tests/temp_caps.txt)')
    elif rc_ == 'left': fails.append(f'tests/{t_} left processes running after it ended (they were stopped): wait for or kill what the test starts')
    if 'HEAVY TEST SKIPPED' in out_:
        print(f'check_repo: !!! tests/{t_}: another heavy job holds the lock, so only its quick set ran !!!')
        if part_: fails.append(f'tests/{t_} part {part_} ran only the quick set: a part of a split file must run in full')
    if rc_ in ('cap', 'left'): pass
    elif rc_ is None: fails.append(f'tests/{t_} HUNG: no result in {TEST_LIMIT} s, so it was stopped (run it by hand: {how_}python3 tests/{t_})')
    elif rc_: fails.append(f'tests/{t_} fails (exit {rc_}; run: {how_}python3 tests/{t_}):\n  ' + out_.strip().replace('\n', '\n  ')[-500:])
    if part_:      # the part must say how many of the file's cases it ran (tests/ci_part.py); the gate job adds the parts up
        said_ = re.findall(rf'(?m)^ci-part {part_}: ran (\d+) of (\d+)\s*$', out_)
        if said_: COUNTS[unit_] = f'@{said_[-1][0]}:{said_[-1][1]}'
        elif rc_ == 0: fails.append(f'tests/{t_} declares CI_PARTS but part {part_} printed no "ci-part {part_}: ran k of m" line (tests/ci_part.py): it cannot be shown which cases ran')
    ch_ = guard_.changed()
    if ch_ and t_ not in SLOW: fails.append(f'tests/{t_} left the repo changed (a test writes only in its own scratch folder; if something else edited this folder during the run, run the check again):\n  ' + ch_.replace('\n', '\n  '))
    LAPS.append((time.time() - t1, f'tests/{unit_}'))
broke_ = []
def lane_(k_):
    try:
        guard_ = tree_guard.Guard(ROOTS[k_])
        while (u_ := take_()) is not None:
            try: run_unit_(u_, k_, ROOTS[k_], guard_)
            finally:
                with turn_:
                    if u_ in alone_: busy_[0] = False
                    turn_.notify_all()
    except BaseException as e: broke_.append(f'the test runner broke in lane {k_}: {type(e).__name__}: {e}')      # a thread's error must turn the check red
want_ = len(todo_); before_ = len(LAPS)
if todo_:
    lanes_ = [threading.Thread(target=lane_, args=(k_,)) for k_ in range(len(ROOTS))]
    for th_ in lanes_: th_.start()
    for th_ in lanes_: th_.join()
for d_ in ROOTS[1:]: shutil.rmtree(d_.parent, ignore_errors=True)
fails += broke_
if len(LAPS) - before_ != want_: fails.append(f'{want_} test files or parts were to run and {len(LAPS) - before_} did')
T_LAP = time.time()

# Lint (audit row 15, a FAILURE since 14 Dec 2026): the agent standards card, the agent files, the flaw lists, the prompts and the lists
# of boxes must agree, so the card cannot name a check that no agent or list carries.
import datetime
read_ = lambda rel: (ROOT / rel).read_text() if (ROOT / rel).exists() else ''
std_ = read_('channel/AGENT_STANDARDS.md')
sec2_ = std_.split('## 2.')[1].split('## 3.')[0] if '## 2.' in std_ else ''
sec3_ = std_.split('## 3.')[1].split('## 4.')[0] if '## 3.' in std_ else ''
rows2_ = [l.split('|')[1] for l in sec2_.splitlines() if l.startswith('| ') and not l.startswith('| Stage') and not l.startswith('|---')]
try:
    import yaml
    specialists_ = sorted(levels)
except Exception: specialists_ = []
agent_text_ = {}
for f_ in sorted(p for p in (ROOT / '.claude/agents').glob('*.md') if held(p)): agent_text_[f_.stem] = f_.read_text()
for n_ in specialists_:
    t_ = agent_text_.get(n_)
    if t_ is None: fails.append(f'LINT: specialist {n_} (evals/levels.yaml) has no file in .claude/agents/'); continue
    if '**First, every run' not in t_: fails.append(f'LINT: .claude/agents/{n_}.md has no "**First, every run" line')
    if 'channel/AGENT_STANDARDS.md' not in t_: fails.append(f'LINT: .claude/agents/{n_}.md does not name channel/AGENT_STANDARDS.md')
    if not any(re.search(rf'\b{re.escape(n_)}\b', r_, re.I) for r_ in rows2_): fails.append(f'LINT: {n_} has no row in channel/AGENT_STANDARDS.md section 2')
ids_ = sorted(set(re.findall(r'\b[FMNPV]\d{1,3}\b', sec3_)))
place_ = {'F': ['pipeline/qa/cold_review_prompt.md', 'pipeline/qa/fact_review_prompt.md'], 'M': ['pipeline/qa/cold_review_prompt.md', 'pipeline/qa/fact_review_prompt.md'],
          'N': ['pipeline/qa/cold_review_prompt.md', 'pipeline/qa/fact_review_prompt.md'], 'P': ['pipeline/qa/visual_review_prompt.md'],
          'V': ['pipeline/voice/README.md', 'pipeline/qa/listen_check.py', 'channel/RULES.md']}
for i_ in ids_:
    w_ = rf'\b{i_}\b'
    where_ = read_('channel/SCRIPT_FLAWS.md') + read_('content/_template/status.md') + read_('channel/CHECKLIST.md')
    if not re.search(w_, where_): fails.append(f'LINT: {i_} (AGENT_STANDARDS section 3) is in none of channel/SCRIPT_FLAWS.md, content/_template/status.md, channel/CHECKLIST.md')
    if not any(re.search(w_, read_(p_)) for p_ in place_[i_[0]]): fails.append(f'LINT: {i_} is in none of the prompts for its class ({", ".join(place_[i_[0]])})')
    if not any(re.search(w_, t_) for t_ in agent_text_.values()): fails.append(f'LINT: {i_} is named in no file of .claude/agents/')
sys.path.insert(0, str(ROOT / 'scripts')); import engine as engine_
def handoff_day(line):
    """The date on a handoff's first line, anywhere on it (engine.DATE: '14 Dec 2026', '14 Dec', '2026-12-14'); None when it has none. A year-less date is 2026."""
    m = engine_.DATE.search(line)
    if not m: return None
    try:
        if m.group(4): return datetime.date(int(m.group(4)), int(m.group(5)), int(m.group(6)))
        return datetime.datetime.strptime(f'{m.group(1)} {m.group(2)} {m.group(3) or 2026}', '%d %b %Y').date()
    except ValueError: return None
# The 6-line rule is a content rule, not a calendar one (setup review, 14 Dec 2026: a cut-off date made a handoff's rule depend on which
# clock the agent wrote its date by). Handoffs that predate the rule are named in tests/legacy_handoffs.txt; every other handoff has
# the six numbered lines. Adding a name to that list is a visible change in the diff.
LEGACY = {l.strip() for l in read_('tests/legacy_handoffs.txt').splitlines() if l.strip() and not l.startswith('#')}
def handoff_lint(name, text, legacy=()):
    """-> the lint failure for one numbered handoff file's text, or ''."""
    day_ = handoff_day(text.splitlines()[0] if text else '')
    if day_ is None: return f'LINT: {name} has no date on its first line (put the date, e.g. "14 Dec 2026", on line 1: python3 -c "from scripts.clock import day_text; print(day_text())")'
    if name not in legacy and len(re.findall(r'^\d\. \*\*', text, re.M)) < 6: return f'LINT: {name} has fewer than 6 numbered lines (Done, Checks run, Open doubts, For the next stage, Definition of done met, Suggestion)'
    return ''
for t_, nm_, leg_, want_ in (('# Handoff 3 (15 Dec 2026)\n1. **Done**\n', 'new.md', (), 'fewer than 6'), ('# Handoff 3, 2026-12-16\n1. **Done**\n', 'new.md', (), 'fewer than 6'),
                             ('# Handoff 3\n1. **Done**\n', 'new.md', (), 'no date'), ('# Handoff 3 (14 Dec 2026)\n1. **Done**\n', 'old.md', ('old.md',), ''),
                             ('# Handoff 3 (14 Dec 2026)\n1. **Done**\n', 'new.md', (), 'fewer than 6')):
    got_ = handoff_lint(nm_, t_, leg_)
    if (want_ not in got_) if want_ else got_: fails.append(f'LINT selftest: handoff {t_.splitlines()[0]!r} ({nm_}) gave {got_!r}, expected {want_ or "nothing"}')
for h_ in sorted(p for p in (ROOT / 'content').glob('*/handoff/[0-9]*.md') if held(p)):
    r_ = handoff_lint(str(h_.relative_to(ROOT)), h_.read_text(), LEGACY)
    if r_: fails.append(r_)

lap('lint')
ran_ = {name_[len('tests/'):]: round(d_, 1) for d_, name_ in LAPS if name_.startswith('tests/')}
for t_, d_ in sorted(ran_.items()): print(f'dur tests/{t_} {d_}')     # python3 scripts/ci_shards.py refresh <CI log> reads these
if SHARD_OUT: pathlib.Path(SHARD_OUT).write_text(json.dumps({'shard': SHARD, 'ran': {k_ + COUNTS.get(k_, ''): v_ for k_, v_ in ran_.items()}}))
slow = sorted(LAPS, reverse=True)[:3]
print('\n'.join(fails) if fails else f'repo check: all good ({len(files)} tracked files; {GUARD_CASES} publish-guard cases; {GOLDEN} golden cases)')
print(f'tests run ({len(TEST_FILES) - len(SKIPPED)}): ' + ', '.join(t_ for t_ in TEST_FILES if t_ not in SKIPPED))
if SKIPPED and not SHARD: print(f'--fast SKIPPED {len(SKIPPED)} slow test file(s) (tests/slow_tests.txt; the check on GitHub runs them): ' + ', '.join(SKIPPED))
print(f'took {time.time() - T0:.0f} s; slowest: ' + '; '.join(f'{n} {d:.1f} s' for d, n in slow))
sys.exit(1 if fails else 0)

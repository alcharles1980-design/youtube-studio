"""Shared helper for tests/test_state_*.py, test_engine_*.py (setup review, 14-15 Dec 2026).

Round 2 (15 Dec 2026): every test builds its OWN small scratch repository here and never reads the live videos' state, so a change to a real status page,
to ops/asks.yaml or to the topic list cannot turn a test red or green by itself. The scratch repo holds two small videos written below
(PILOT with a ticked approval box that has no recorded words, SECOND an ordinary video), a handful of rule pages, and a COPY of the code under test
(scripts/engine.py, state.py, clock.py, session.sh, handoff.sh, fingerprint.sh, the hooks, the secret-pattern list, the continuity pages).
It is a fresh `git init`, so every file has the clone's own time: nothing may depend on file times.

    d = make_repo('fix2/x')            # -> pathlib.Path of the scratch repo (call cleanup(d) when done)
    state(d, 'write'); engine(d, 'check', '--json'); py(d, 'print(1)'); commit_all(d, 'msg')
"""
import datetime, json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
_HOME = tempfile.mkdtemp(prefix='statefix_home_')      # an empty home: no ~/.claude/youtube/voice.md of this machine can change what `show` says
ENV = dict(os.environ, HOME=_HOME, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
PILOT, SECOND = '2026-12-12-pilot', '2026-12-14-second'
SCRIPTS = ['scripts/engine.py', 'scripts/approve.py', 'scripts/state.py', 'scripts/clock.py', 'scripts/session.sh', 'scripts/handoff.sh', 'scripts/fingerprint.sh', 'scripts/adapter.py']
COPY_DIRS = ['.claude/hooks']
COPY_FILES = ['pipeline/qa/spend.py', 'scripts/records.py', '.githooks/secret_patterns.py', '.githooks/secret-patterns.txt', 'continuity/state.schema.json', 'continuity/BOOTSTRAP_PROMPT.md', 'continuity/INTAKE.md', 'continuity/PROTOCOL.md', 'continuity/private_terms.txt']


def today():
    sys.path.insert(0, str(ROOT / 'scripts')); import clock
    return clock.today()


def day(n=0):
    """'D Mon YYYY' for today minus n days (US Eastern), the form of Albert's word on a box."""
    d = today() - datetime.timedelta(days=n)
    return f"{d.day} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.month - 1]} {d.year}"


def run(cmd, cwd, timeout=120, env=None, check=False, input=None):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, env=env or ENV, input=input)
    if check and r.returncode: raise SystemExit(f'fixture: {cmd} failed: {r.stdout[-300:]} {r.stderr[-300:]}')
    return r


PILOT_STATUS = f'''# Status and checklist: Pilot

**Now:** package (gate 11). **Waiting on:** Claude.

## 0. Start
- [x] Folder made (14 Dec 2026)

## 8. Opening test (gate 9)
- [x] v5 opening test approved by Albert 13 Dec 2026 04:17 ET (render/v5-opening-test.mp4)

## 9. Render and checks (gates 10-10d)
- [ ] Render the video (`python3 pipeline/render/render_video.py content/{PILOT} WORK`)
- [ ] Final-file check, 0 CRITICAL
'''
SECOND_STATUS = f'''# Status and checklist: Second

**Now:** script cold review (gate 4). **Waiting on:** Claude.

## 0. Start
- [x] Folder made (14 Dec 2026)

## 3. Script (gates 2-3)
- [x] Script written (14 Dec 2026, draft 1)

## 4. Script cold review (gate 4)
- [ ] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here)
- [ ] Fresh fact review of the FINAL draft: PASS, saved in audits/

## 4b. Opening (hook only; gate 9)
- [ ] **Albert approved the opening** (date; his own words only tick this box)

## 5. Lines (gate 5)
- [ ] Prepare the lines (`python3 pipeline/voice/prep_lines.py content/{SECOND}/script.md content/{SECOND}/voice/lines.json`)
- [ ] Read-back reviewed after Albert's decision on the opening
'''
GUIDE = '''# Content guide (fixture)

## 6. Topics

| # | Title | Pillar |
|---|---|---|
| 1 | Alpha Story | A |
| 2 | Second Story | A |
| 3 | Third Story | B |

### Launch order
| Order | Topics |
|---|---|
| 1 | 1 2 3 |

## 7. Demand scan
'''
ASKS = '''- id: "pilot-words"
  ask: "What were your words when you approved the pilot opening?"
  raised: "2026-12-13"
  asked: "2026-12-14"
  why: "Only recorded words count."
  unblocks: "Clears the stop on the pilot."
  status: "open"
  blocks: "now"
  default: "(ours) Say it again now in one line."
  source: "content/2026-12-12-pilot/status.md"
  video: "2026-12-12-pilot"
  covers: "v5 opening test approved by Albert 13 Dec 2026"
  stop: "approval-without-words"

- id: "second-opening"
  ask: "Is the opening of the second video right?"
  raised: "2026-12-14"
  why: "Nothing after it starts until you say yes."
  unblocks: "The body of video 2."
  status: "open"
  blocks: "now"
  default: "(ours) No suggestion."
  source: "content/2026-12-14-second/status.md"
  video: "2026-12-14-second"
  covers: "Albert approved the opening"

- id: "channel-name"
  ask: "May we search the trade mark registers for the channel name?"
  raised: "2026-12-12"
  why: "Never checked."
  unblocks: "The channel name."
  status: "open"
  blocks: "first-upload"
  default: "(ours) Yes."
  source: "channel/LAUNCH.md"

- id: "music"
  ask: "Music under the narration: none or one licensed track?"
  raised: "2026-12-11"
  why: "Not decided anywhere."
  unblocks: "The mix step."
  status: "open"
  blocks: "later"
  default: "(ours) None."
  source: "channel/LAUNCH.md"
'''


def _w(d, rel, text):
    p = d / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def make_repo(branch='fix2/x', pilot=True, second=True):
    d = pathlib.Path(tempfile.mkdtemp(prefix='statefix_'))
    for rel in SCRIPTS + COPY_FILES:
        if (ROOT / rel).is_file(): (d / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / rel, d / rel)
    for rel in COPY_DIRS: shutil.copytree(ROOT / rel, d / rel, ignore=shutil.ignore_patterns('__pycache__'))
    t = today(); okdate = (t - datetime.timedelta(days=1)).isoformat()
    _w(d, 'channel/CONTENT_GUIDE.md', GUIDE)
    _w(d, 'content/topics/2026-12-12_first-30-topics.csv', '#,Title,Status\n1,Alpha Story,Idea\n2,Second Story,Idea\n3,Third Story,Idea\n')
    _w(d, 'ops/engine.json', json.dumps(dict(wip_limit=3, video_budget_usd=5, month_budget_usd=40, max_fix_rounds=3, formula_share_warn=0.9, channel_created=True, start_without_asking=False,
                                              next_topic_asked='', last_policy_check=okdate, policy_check_every_days=60, last_demand_scan=okdate, demand_scan_every_days=31), indent=2) + '\n')
    _w(d, 'ops/asks.yaml', ASKS)
    _w(d, 'ops/SCHEDULES.md', '# Schedules\n\n| Job | Project | Where | When |\n|---|---|---|---|\n| nightly learning | youtube-studio | GitHub Actions `learn.yml` | nightly 02:17 |\n')
    _w(d, 'sessions/costs.csv', 'utc,project,branch,what,est_usd,actual_usd\n')
    _w(d, 'sessions/active/.gitkeep', '')
    _w(d, 'evals/gate_log.csv', 'date,video,section,agent,rounds,first_pass,escaped,found_by,note,kind,draft,round,score,verdict,real,who,report\n')
    _w(d, 'memory/APPROVALS.md', f'# Approvals\n\n| date | video | box | his words | source |\n|---|---|---|---|---|\n| {day(2)} | {SECOND} | a fixture box | "TEST ONLY not Albert: go ahead" | fixture |\n| {day(30)} | {SECOND} | an old fixture box | "TEST ONLY not Albert: old" | fixture |\n')
    _w(d, 'memory/DECISIONS.md', '# Decisions\n' + ''.join(f'- 2026-12-1{i % 9}: fixture decision {i}\n' for i in range(80)))
    _w(d, 'memory/MEMORY.md', '# Memory\n')
    _w(d, 'AGENTS.md', '# AGENTS.md (fixture)\nAlbert reads on a phone. Rules for every agent.\n')
    _w(d, '.claude/CLAUDE.md', '# CLAUDE.md (fixture)\nStart every reply with Objective and Task.\n')
    _w(d, 'channel/AGENT_STANDARDS.md', '# Standards card (fixture)\nOne card.\n')
    _w(d, 'channel/voice.md', 'a calm voice\n')
    for n in ('PROJECT', 'STATE', 'ROADMAP', 'RUNBOOK'): _w(d, f'projects/youtube-studio/{n}.md', f'# {n} (fixture)\n\nHand-kept text that must survive.\n')
    _w(d, '.gitignore', 'sessions/ledger/\nsessions/logs/*.log\nHANDOFF_BUNDLE.md\n__pycache__/\n')
    _w(d, 'content/_template/README.md', 'how to copy this folder\n\n# Video: <title>\n')
    _w(d, 'content/_template/status.md', '# Status and checklist: <title>\n\n**Now:** <stage>. **Waiting on:** <who / what>.\n\n## 0. Start\n- [ ] Folder made (14 Dec 2026)\n')
    _w(d, 'content/_template/metadata.json', json.dumps(dict(title='', topic_id=None, pillar='')) + '\n')
    _w(d, 'content/_template/media.json', json.dumps(dict(repo_id='fixture/media', folder='videos/<this folder name>/', files={})) + '\n')
    vids = []
    if pilot: vids.append((PILOT, PILOT_STATUS, 1, 'Pilot'))
    if second: vids.append((SECOND, SECOND_STATUS, 2, 'Second'))
    for folder, status, tid, title in vids:
        _w(d, f'content/{folder}/status.md', status)
        _w(d, f'content/{folder}/metadata.json', json.dumps(dict(title=title, topic_id=tid, pillar='A')) + '\n')
        _w(d, f'content/{folder}/media.json', json.dumps(dict(repo_id='fixture/media', folder=f'videos/{folder}/', files={'final/x.mp4': 'sha'})) + '\n')
        _w(d, f'content/{folder}/audits/.gitkeep', '')
    run(['git', 'init', '-q', '-b', branch], d, check=True)
    run(['git', 'config', 'core.hooksPath', '/dev/null'], d)
    run(['git', 'add', '-A'], d, check=True)
    run(['git', 'commit', '-q', '-m', 'fixture'], d, check=True)
    return d


def state(d, *args, timeout=120, env=None):
    return run([sys.executable, 'scripts/state.py', *args], d, timeout, env=env)


def engine(d, *args, timeout=120, env=None):
    return run([sys.executable, 'scripts/engine.py', *args], d, timeout, env=env)


def approve(d, *args, timeout=120):
    """scripts/approve.py in the scratch repo: the ONLY way a word of Albert's (a fake one, "TEST ONLY not Albert") reaches a status page and the ledger."""
    return run([sys.executable, 'scripts/approve.py', *args], d, timeout)


def py(d, code, env=None):
    """Run python code inside the scratch repo with its own scripts/ on the path (so `import engine, state, clock` are the scratch copies)."""
    return run([sys.executable, '-c', 'import sys; sys.path.insert(0, "scripts")\n' + code], d, env=env)


def commit_all(d, msg='x', when=None):
    env = dict(ENV)
    if when: env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    run(['git', 'add', '-A'], d, check=True, env=env)
    run(['git', 'commit', '-q', '--allow-empty', '-m', msg], d, check=True, env=env)


def status_of(d, folder):
    return d / 'content' / folder / 'status.md'


def edit(d, rel, old, new):
    p = d / rel
    t = p.read_text()
    if old not in t: raise SystemExit(f'fixture: {old!r} not found in {rel}')
    p.write_text(t.replace(old, new, 1))


def cleanup(d):
    shutil.rmtree(d, ignore_errors=True)


def report(name, fails):
    print('\n'.join(fails) if fails else f'{name}: all good')
    sys.exit(1 if fails else 0)

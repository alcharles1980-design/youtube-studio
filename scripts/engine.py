#!/usr/bin/env python3
"""The production engine's eyes: every video's next step, who owns it, and which topic comes next (channel/ENGINE.md).

One source of truth, no second copy: each video's `status.md` (boxes in gate order), the topics list and the launch
order in channel/CONTENT_GUIDE.md section 6. This script only READS them, except `start`, which makes a new video
folder from content/_template/, marks the topic's row and rewrites content/BOARD.md.

usage:
  python3 scripts/engine.py board [--write | --check] [--json]   every video: stage, next step, who; the topic queue
  python3 scripts/engine.py next [--json] [--free]   the one next action for an agent, and what is waiting on Albert now
                                                  (--free: leave out videos another agent holds on an unmerged video/ branch)
  python3 scripts/engine.py start N [--slug S] [--date YYYY-MM-DD] [--dry-run]   new folder for topic N from the template
  python3 scripts/engine.py check                 the brakes: videos in production, spend, overdue re-checks, approvals with no date

Box marks in status.md:  [x] done (date + finding)   [ ] open   [~] waived (n/a, or an accepted exception, with the reason)
A box with **Albert ...** in it is Albert's: an agent prepares it, asks, adds "(asked <date>)" to the box, and never ticks it.
Settings (limits, budgets, re-check dates, start_without_asking): ops/engine.json.
--write saves content/BOARD.md; --check fails if it is stale. The board never depends on today's date; `next` and `check` do."""
import csv, datetime, io, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
TOPICS = CONTENT / 'topics/2026-12-12_first-30-topics.csv'
GUIDE = ROOT / 'channel/CONTENT_GUIDE.md'
SETTINGS = ROOT / 'ops/engine.json'
BOARD = CONTENT / 'BOARD.md'
COSTS = ROOT / 'sessions/costs.csv'
DEFAULTS = dict(wip_limit=2, video_budget_usd=5, month_budget_usd=40, max_fix_rounds=3, formula_share_warn=0.5, channel_created=False,
                start_without_asking=False, next_topic_asked='', last_policy_check='', policy_check_every_days=60, last_demand_scan='', demand_scan_every_days=31)
ALBERT = re.compile(r"\*\*Albert|Albert's (final )?yes|by Albert\b", re.I)
ASKED = re.compile(r'\(asked[^)]*\)', re.I)
# ONE written form for Albert's own word on any box (15 Dec 2026, pre-merge review #1/#2): **Albert (14 Dec 2026):** "his words"
# (straight or curly quotes, at least one character inside). A pending note ("Waiting for Albert to say "approved"", "Albert's "yes" pending",
# "Ask Albert for his "yes" on 15 Dec") is NOT it. contract_check.check_gate4 and the ticked-approval check below both use albert_word().
ALBERT_FORM = '**Albert (D Mon YYYY):** "his words"'
ALBERT_WORD = re.compile(r'\*\*Albert \((\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})\):\*\*[ \t]*["\u201c]((?=[^"\u201c\u201d]*[^\s"\u201c\u201d])[^"\u201c\u201d]+)["\u201d]')
# Words that are a refusal or a deferral, not a yes (15 Dec 2026, confirmation review F2): the form with these does not tick a box.
NOT_A_YES = re.compile(r"^\W*(no|nope|not yet|not now|wait|later|hold|hold on|pending|maybe|undecided|no thanks)\W*$", re.I)
def albert_word(text):
    """-> (datetime.date, his words) for the first **Albert (D Mon YYYY):** "words" in `text`, else None (also None for a date that does not exist)."""
    for m in ALBERT_WORD.finditer(text):
        try: d = datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
        except ValueError: continue
        if d > datetime.date.today() or NOT_A_YES.match(m.group(4).strip()): continue      # a future date, or "no" / "not yet", is not his word for this box
        return d, m.group(4).strip()
    return None
MONTHS = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
DATE = re.compile(r'\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*(?: (\d{4}))?\b|\b(\d{4})-(\d{2})-(\d{2})\b')
ELI5 = re.compile(r"explained like you'?re (5|five)", re.I)
SLUG = re.compile(r'[a-z0-9][a-z0-9-]{1,60}$')
# Which page to read for a stage (matched on words in the status.md section title).
DOCS = [('start', 'channel/PRODUCTION_PROCESS.md step 1; channel/ENGINE.md section 3 (the branch is the claim)'),
        ('research', '.claude/skills/yt-video-research/SKILL.md; channel/PACKAGING.md sections 1-2'),
        ('outline', 'content/_template/outline.md; channel/FIRST_CUT.md'),
        ('cold review', 'pipeline/qa/cold_review_prompt.md; pipeline/qa/fact_review_prompt.md (fresh agents)'),
        ('script', 'channel/RULES.md R10; channel/SCRIPT_FLAWS.md; the pillar blueprint in channel/blueprints/'),
        ('lines', 'pipeline/voice/README.md steps 1-2'),
        ('pictures', 'channel/FIRST_CUT.md; pipeline/render/engine/README.md; pipeline/qa/visual_review_prompt.md'),
        ('voice', 'pipeline/voice/README.md'),
        ('opening', 'render_video.py VIDEO WORK --opening (channel/QUALITY_STANDARD.md gate 9)'),
        ('render', 'pipeline/render/engine/README.md; channel/BENCHMARK.md'),
        ('package', 'channel/PACKAGING.md; pipeline/qa/package_check.py; pipeline/qa/safety_check.py (gate 11b)'),
        ('store', 'scripts/export_video.py index; content/README.md'),
        ('publish', 'the video\'s UPLOAD.md; channel/GROWTH.md section 5; scripts/scoreboard.py')]
# Which specialist is first to handle a stage (channel/TEAM.md), matched on words in the status.md section title.
AGENTS = [('start', 'showrunner'), ('research', 'scout, then source-researcher (the claims ledger)'), ('outline', 'story-editor'),
          ('cold review', 'cold-reviewer and fact-checker (fresh contexts)'), ('script', 'scriptwriter'), ('lines', 'voice-producer'),
          ('pictures', 'art-director'), ('voice', 'voice-producer'), ('opening', 'render-engineer'), ('render', 'render-engineer, then qc-inspector'),
          ('package', 'packager, then compliance-officer (fresh context)'), ('store', 'render-engineer'), ('publish', 'analyst')]
# Days after the upload at which an after-upload box falls due (matched on the box's words; anything else is due at once).
DUE = [(r'48[- ]hours?|first 48', 2), (r'\b28[- ]days?\b', 28), (r'\b7[- ]days?\b', 7), (r'A/B result', 14), (r'lessons written back', 28)]


def settings():
    s = dict(DEFAULTS)
    if SETTINGS.exists(): s.update(json.load(open(SETTINGS)))
    return s


def video_dirs():
    return sorted(p for p in CONTENT.iterdir() if p.is_dir() and re.match(r'\d{4}-\d{2}-\d{2}-', p.name))


def find_date(text, base):
    """The first date written in `text` ("14 Dec 2026", "14 December", "2026-12-14"), or None. A date with no year
    takes the year of `base` (the video folder's date), or the next one if that would fall before `base`."""
    m = DATE.search(text or '')
    if not m: return None
    try:
        if m.group(4): return datetime.date(int(m.group(4)), int(m.group(5)), int(m.group(6)))
        day, mon = int(m.group(1)), MONTHS.index(m.group(2).lower()) + 1
        if m.group(3): return datetime.date(int(m.group(3)), mon, day)
        d = datetime.date(base.year, mon, day)
        return d if d >= base else datetime.date(base.year + 1, mon, day)
    except ValueError:
        return None


def parse_status(path):
    """-> (now_line, [box dicts in file order]). Only boxes under numbered '## N. Title' sections count; '## 4b. Title' is a section
    of its own that comes after 4 (sec 4.5, label '4b'), so the first open box in FILE order is what `next` names."""
    now, boxes, sec = '', [], None
    for line in path.read_text().splitlines():
        if line.startswith('**Now:**'): now = line
        h = re.match(r'## (\d+)([a-z]?)\. (.+)', line)
        if h: sec = (int(h.group(1)) + (0.5 if h.group(2) else 0), h.group(3).strip(), h.group(1) + h.group(2)); continue
        if line.startswith('## '): sec = None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec:
            boxes.append(dict(state={' ': 'open', '~': 'waived'}.get(b.group(1), 'done'), text=b.group(2).strip(),
                              sec=sec[0], title=sec[1], label=sec[2], albert=bool(ALBERT.search(ALBERT_WORD.sub('', b.group(2))))))      # his recorded word inside an agent's box does not make it his box (F4)
    return now, boxes


def doc_for(title):
    t = title.lower()
    return next((d for k, d in DOCS if k in t), 'channel/PRODUCTION_PROCESS.md')


def agent_for(title):
    t = title.lower()
    return next((a for k, a in AGENTS if k in t), 'showrunner')


def box_key(text, folder=None):
    """A box's identity for comparing a video's status.md with the template: its first 40 letters and digits, with folder
    names and <placeholders> taken out (process audit row 9)."""
    t = text.lower()
    for name in (folder.lower(), folder[11:].lower()) if folder else ():       # this video's own folder name and slug stand where the template has <folder> / <slug>
        if name: t = t.replace(name, '')
    t = re.sub(r'(content|video)/[\w<>\-]+', r'\1/', t)
    return re.sub(r'[^a-z0-9]+', '', re.sub(r'<[^<>]*>', '', t))[:40]


# A recorded exception to the template-drift WARN: the pilot was run on the first version of the checklist, and every later template
# change would otherwise warn about it forever. Any other video can record one in its status.md with a line
# "**Template drift accepted:** <reason of 20+ characters>".
DRIFT_ACCEPTED = {'2026-12-12-buffett-real-engine': 'the pilot ran on the first checklist; later template sections were never meant to be added to it (Albert approved its publishing path, 13 Dec 2026)'}


def drift_accepted(v):
    if v.name in DRIFT_ACCEPTED: return DRIFT_ACCEPTED[v.name]
    m = re.search(r'^\*\*Template drift accepted:\*\*\s*(.{20,})', (v / 'status.md').read_text(), re.M) if (v / 'status.md').exists() else None
    return m.group(1).strip() if m else ''


def status_drift(v, boxes):
    """-> (template boxes this video's status.md lacks, audit files more than a day newer than status.md). Rows 8 and 9 of
    research/process/2026-12-14_process_audit.md: a stale Now line and boxes, and a template change that never reached a live video.
    Boxes of sections the video has already passed (before its first open box) are not reported: they cannot be done any more,
    and a WARN for them every run is noise that hides the real ones."""
    tpl = CONTENT / '_template/status.md'
    have = {box_key(b['text'], v.name) for b in boxes}
    here = next((b['sec'] for b in boxes if b['state'] == 'open'), 0)
    acc, pilot = drift_accepted(v), v.name in DRIFT_ACCEPTED      # the pilot's exemption covers its own checklist's sections (before 10); the package, store and publish sections are checked
    missing = [b['text'] for b in parse_status(tpl)[1] if b['sec'] >= here and box_key(b['text'], 'x' * 11) not in have and not (acc and (not pilot or b['sec'] < 10))] if tpl.exists() else []
    st = (v / 'status.md').stat().st_mtime
    newer = sorted((f for f in (v / 'audits').glob('*') if f.is_file() and f.stat().st_mtime > st + 86400), key=lambda f: f.stat().st_mtime) if (v / 'audits').is_dir() else []
    return missing, [f.name for f in newer]


def now_mismatch(now, box):
    """'' when the status.md "Now" line names the stage of the first open box (a word of its title, or its gate number), else what it says.
    A Now line nobody rewrote after a stage was finished is how a video looks one stage behind (process audit row 8)."""
    text = re.sub(r'\*\*Waiting on:?\*\*.*', '', now.replace('**Now:**', '')).lower().strip()
    if not text or text.startswith('<'): return ''
    title = re.sub(r'\([^)]*\)', ' ', re.sub(r'`[^`]*`|\S*/\S*', ' ', box['title'].lower()))      # a path or a (note) in the title is not the stage's name
    words = {w for w in re.findall(r'[a-z]{4,}', title) if w not in ('gate', 'gates', 'only', 'hook')}
    mine = set(re.findall(r'gates? (\d+[a-z]?)', box['title'].lower()))
    if any(w in text for w in words) or (mine and mine & set(re.findall(r'gates? (\d+[a-z]?)', text))): return ''
    return text[:80]


def video_state(v):
    """One video's place in the process, read from its status.md. Nothing here depends on today's date."""
    st = v / 'status.md'
    try: meta = json.load(open(v / 'metadata.json')) if (v / 'metadata.json').exists() else {}
    except ValueError: meta = {'_broken': True}
    if not isinstance(meta, dict): meta = {'_broken': True}
    out = dict(folder=v.name, title=meta.get('title') or v.name[11:], topic_id=meta.get('topic_id'), pillar=meta.get('pillar', ''), due=None)
    if meta.get('_broken'): return dict(out, who='agent', stage='metadata.json does not load', sec=0, next='repair metadata.json (it is not valid JSON)', doc='content/_template/metadata.json', open=0, done=0, problems=[])
    if not st.exists(): return dict(out, who='agent', stage='no status.md', sec=0, next='copy content/_template/status.md', doc='content/_template/README.md', open=0, done=0, problems=[])
    now, boxes = parse_status(st)
    opened = [b for b in boxes if b['state'] == 'open']
    # a ticked approval needs Albert's own word in the one written form (ALBERT_FORM); the "(asked <date>)" note an agent adds, or a pending note, does not count
    problems = [f'approval ticked without Albert\'s word in the form {ALBERT_FORM}: "{b["text"][:70]}"' for b in boxes if b['albert'] and b['state'] == 'done' and not albert_word(b['text'])]
    out['drift_missing'], out['drift_audits'] = status_drift(v, boxes)
    out.update(now=now, open=len(opened), done=sum(b['state'] == 'done' for b in boxes), waived=sum(b['state'] == 'waived' for b in boxes), problems=problems,
               upload_open=any(b['albert'] and b['state'] == 'open' and re.search(r'upload', b['text'], re.I) for b in boxes))
    asked = [b['text'] for b in opened if ASKED.search(b['text'])]          # put to Albert (an approval, or numbers only he can read): parked
    if not boxes: return dict(out, who='agent', stage='status.md has no numbered sections', sec=0, next='rebuild it from content/_template/status.md', doc='content/_template/status.md')
    if not opened: return dict(out, who='nobody', stage='complete', sec=99, next='', doc='')
    nxt = opened[0]
    if 'publish' in nxt['title'].lower():
        # After the upload the steps of this section fall due on different days (at once, 48 hours, 7, 14 and 28 days):
        # the next step is the one due soonest that has not been put to Albert, wherever it stands in the list.
        up = [b for b in boxes if b['sec'] == nxt['sec'] and b['albert'] and re.search(r'upload', b['text'], re.I)]
        if up and up[0]['state'] == 'done':
            out['after_upload'] = True
            try: base = datetime.date.fromisoformat(v.name[:10])
            except ValueError: base = datetime.date.today()          # a folder name that is not a real date: only used when the upload date has no year
            uploaded = find_date(ASKED.sub('', up[0]['text']), base)
            def due_of(b):
                days = next((d for pat, d in DUE if re.search(pat, b['text'], re.I)), 0)
                return uploaded + datetime.timedelta(days=days) if uploaded and days else None
            free = [b for b in opened if b['sec'] == nxt['sec'] and not ASKED.search(b['text'])]
            if free:
                nxt = min(free, key=lambda b: (due_of(b) or datetime.date.min, opened.index(b)))
                d = due_of(nxt)
                out['due'] = d.isoformat() if d else None
    head = []
    for b in opened:                       # his boxes that nothing of ours stands in front of, and that he has not been asked about yet
        if not b['albert']: break
        if not ASKED.search(b['text']): head.append(b['text'])
    if nxt['albert'] and not ASKED.search(nxt['text']) and nxt['text'] not in head: head.insert(0, nxt['text'])
    out.update(albert_waiting=asked, albert_to_ask=head, albert_later=sum(b['albert'] and not ASKED.search(b['text']) for b in opened) - len(head))
    stage = f"{nxt['label']}. {nxt['title']}"
    out['now_mismatch'] = now_mismatch(now, nxt)
    if ASKED.search(nxt['text']):          # he has been asked: nothing for an agent to do on this video until he answers
        return dict(out, who='Albert', due=None, stage=stage, sec=nxt['sec'], next=nxt['text'], doc='channel/ENGINE.md section 4')
    if nxt['albert']:
        return dict(out, who='agent', agent='showrunner (the packet), with ' + agent_for(nxt['title']), prepare=True, stage=stage, sec=nxt['sec'], doc='channel/ENGINE.md section 4 (what to send, and what to ask)',
                    next='Prepare this for Albert, send it, then add "(asked <date>)" to the box: ' + nxt['text'])
    return dict(out, who='agent', agent=agent_for(nxt['title']), stage=stage, sec=nxt['sec'], next=nxt['text'], doc=doc_for(nxt['title']))


def launch_order():
    """Topic ids in launch order, read from the table under '### Launch order' in CONTENT_GUIDE.md section 6."""
    text = GUIDE.read_text()
    m = re.search(r'### Launch order.*?\n((?:\|.*\n)+)', text)
    if not m: sys.exit('engine: could not read the launch order table in channel/CONTENT_GUIDE.md section 6')
    order = []
    for row in m.group(1).splitlines()[2:]:
        cells = [c.strip() for c in row.strip('|').split('|')]
        if len(cells) >= 2:
            for n in re.findall(r'\d+', cells[1]):
                if int(n) not in order: order.append(int(n))
    if not order: sys.exit('engine: the launch order table in channel/CONTENT_GUIDE.md has no topic numbers')
    return order


def pillars():
    """Topic id -> pillar letter, from the two tables in CONTENT_GUIDE.md section 6 (A, B, C or 'extra ...')."""
    sec = GUIDE.read_text().split('## 6.', 1)[-1].split('\n## 7.', 1)[0]
    out = {}
    for row in sec.splitlines():
        a = re.match(r'\| (\d+) \|.*\|\s*(A/B|A|B|C|extra[^|]*?)\s*\|\s*$', row)          # | 1 | title | A |
        b = re.match(r'\| (\d+) [^|]+\|\s*(A/B|A|B|C)\s*\|', row)                           # | 1 BlackRock | A | evidence |
        for m in (a, b):
            if m: out.setdefault(int(m.group(1)), m.group(2).strip())
    return out


def topics():
    return {int(r['#']): r for r in csv.DictReader(open(TOPICS, newline='')) if r['#'].strip().isdigit()}


def cost_rows():
    return [r for r in csv.DictReader(open(COSTS)) if r.get('project') == 'youtube-studio'] if COSTS.exists() else []


def dollars(r):
    try: return float(r.get('actual_usd') or r.get('est_usd') or 0)
    except ValueError: return 0.0


def month_spend(month=None):
    """(month, dollars logged for this project in it). No month given: the latest month in the log (for the board,
    which must not change with the calendar). The money brake passes today's month."""
    rows = cost_rows()
    if month is None:
        if not rows: return '', 0.0
        month = max(r['utc'][:7] for r in rows)
    return month, round(sum(dollars(r) for r in rows if r['utc'].startswith(month)), 2)


def video_spend(folder):
    """Dollars logged for one video: cost rows whose `what` or `branch` names its folder or its slug."""
    keys = (folder, folder[11:])
    return round(sum(dollars(r) for r in cost_rows() if any(k and k in (r.get('what', '') + ' ' + r.get('branch', '')) for k in keys)), 2)


def snapshot():
    s, vids, tp, order, pil = settings(), [video_state(v) for v in video_dirs() if not v.name.startswith('zz')], topics(), launch_order(), pillars()
    # A topic counts as started when a video folder carries its id or its title, or its row no longer says "Idea"
    # (a folder copied by hand has no topic_id: it must not be offered again).
    norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()
    titles = {norm(v['title']) for v in vids}
    started = {v['topic_id'] for v in vids if v.get('topic_id')} | {n for n, r in tp.items() if norm(r['Title']) in titles or r.get('Status', '').strip().lower() not in ('', 'idea')}
    queue = [dict(id=n, title=tp[n]['Title'], pillar=pil.get(n, ''), status=tp[n]['Status']) for n in order if n in tp and n not in started]
    wip = [v for v in vids if v['who'] in ('agent', 'Albert') and v['sec'] <= 9]
    month, spent = month_spend()
    upcoming = [q['title'] for q in queue[:10]]
    eli5 = sum(bool(ELI5.search(t)) for t in upcoming)
    for v in vids: v['spent'] = video_spend(v['folder'])
    albert = [(v['folder'], t) for v in vids for t in v.get('albert_waiting', [])]
    # Which topic comes next is Albert's to say (PRODUCTION_PROCESS step 0b) unless he has told the engine to follow the launch order.
    ask_topic = queue[0] if queue and len(wip) < s['wip_limit'] and not s['start_without_asking'] else None
    return dict(settings=s, videos=vids, queue=queue, started=sorted(started), wip=len(wip), month=month, spent=spent,
                formula=dict(eli5=eli5, of=len(upcoming)), albert=albert, ask_topic=ask_topic,
                to_ask=[(v['folder'], t) for v in vids for t in v.get('albert_to_ask', [])],
                albert_later=sum(v.get('albert_later', 0) for v in vids),
                ready_to_upload=[v['folder'] for v in vids if v.get('upload_open') and v['sec'] >= 10])


def held_by_others():
    """Videos claimed by another agent: branches on the remote named video/<slug> with a commit that main does not have,
    other than the branch we are on. -> ({slug: age of its last commit}, note). A note means the remote could not be
    read, so nothing is known about claims."""
    run = lambda *c: subprocess.run(['git', '-C', str(ROOT), *c], capture_output=True, text=True, timeout=45)
    fail = 'the remote could not be read, so claims are unknown'
    try:
        if run('fetch', '-q', '--prune', 'origin').returncode: return {}, fail
        here = run('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
        out = run('branch', '-r', '--no-merged', 'origin/main', '--list', 'origin/video/*')
        if out.returncode: return {}, fail
        held = {}
        for b in out.stdout.split():
            if b.startswith('origin/video/') and b != f'origin/{here}':
                held[b.split('origin/video/', 1)[1]] = run('log', '-1', '--format=%cr', b).stdout.strip() or 'age unknown'
        return held, ''
    except (subprocess.TimeoutExpired, OSError):
        return {}, fail


def next_action(snap, held=(), today=None, claims_unknown=False, stopped=()):
    s, today = snap['settings'], (today or datetime.date.today()).isoformat()
    if claims_unknown:
        return dict(action='wait', why='--free was asked for but the remote could not be read: another agent may hold a video. '
                                       'Try again, or run without --free if you are the only agent working')
    free = lambda slug: not any(slug == h or slug.startswith(h) or h.startswith(slug) for h in held)
    mine = [v for v in snap['videos'] if v['who'] == 'agent' and free(v['folder'][11:]) and v['folder'] not in stopped]   # a video under a STOP brake is not worked on
    ready = sorted([v for v in mine if not v.get('due') or v['due'] <= today], key=lambda v: -v['sec'])   # finish before starting; reviews that are due come first
    if ready:
        v = ready[0]
        kind = 'ask' if v.get('prepare') else ('review' if v.get('after_upload') else 'work')
        why = {'ask': 'the next box on this video is Albert\'s and he has not been asked yet',
               'review': 'published: this step is due now (channel/GROWTH.md section 5)',
               'work': 'the video furthest along with a step an agent can do now'}[kind]
        return dict(action=kind, folder=v['folder'], stage=v['stage'], agent=v.get('agent', 'showrunner'), step=v['next'], read=v['doc'], why=why)
    queue = [q for q in snap['queue'] if free(slugify(q['title']))]
    elsewhere = len([h for h in held if not any(v['folder'][11:] == h for v in snap['videos'])])   # started on a branch, not on main yet
    if snap['wip'] + elsewhere < s['wip_limit'] and queue:
        q = queue[0]
        room = f"{snap['wip'] + elsewhere} video(s) in production" + (f" ({elsewhere} on another agent's branch)" if elsewhere else '') + f", limit {s['wip_limit']}"
        base = dict(topic=q['id'], title=q['title'], agent='showrunner (start), then scout', branch=f"video/{slugify(q['title'])}", command=f"python3 scripts/engine.py start {q['id']}")
        if not s['start_without_asking']:
            if s.get('next_topic_asked'):
                return dict(action='wait', why=f"Albert was asked on {s['next_topic_asked']} which topic starts next (the launch order says #{q['id']}); "
                                               'nothing else can be done until he answers or another video moves')
            return dict(base, action='ask', step=f'Ask Albert which topic starts next. The launch order says #{q["id"]}: {q["title"]}',
                        read='channel/PRODUCTION_PROCESS.md step 0b; channel/CONTENT_GUIDE.md section 6',
                        why=f'{room}: there is room for a new video, and which topic comes next is Albert\'s to say. After asking, write today\'s date in '
                            'next_topic_asked (ops/engine.json). Set start_without_asking to true only when he says the engine may follow the launch order')
        return dict(base, action='start', read='.claude/skills/yt-video-research/SKILL.md (the research gate comes first)',
                    why=f'{room}: room to start the next topic in the launch order (Albert has said the engine may follow it)')
    later = sorted(v['due'] for v in mine if v.get('due') and v['due'] > today)
    return dict(action='wait', why='nothing an agent may do now: every video is waiting on Albert or the limit is reached'
                                   + (f'; the next review falls due on {later[0]}' if later else ''))


def render_board(snap):
    s, L = snap['settings'], []
    L += ['# Production board (generated by `python3 scripts/engine.py board --write`; do not edit by hand)', '',
          'Read from each video\'s `status.md`, the topics list and the launch order. How agents use it: `channel/ENGINE.md`.', '',
          '## Videos', '| Video | Stage (first open box) | Next step | Who | Boxes done / open / waived |', '|---|---|---|---|---|']
    for v in snap['videos']:
        nxt = (v['next'][:110] + '...') if len(v.get('next', '')) > 113 else v.get('next', '')
        who = 'agent: prepare, then ask Albert' if v.get('prepare') else (v.get('agent') or v['who']) + (f" (due {v['due']})" if v.get('due') else '')
        L.append(f"| [{v['title']}]({v['folder']}/) | {v['stage']} | {nxt.replace('|', '/')} | {who} | {v.get('done', 0)} / {v.get('open', 0)} / {v.get('waived', 0)} |")
    if not snap['videos']: L.append('| (none yet) | | | | |')
    L += ['', '## Waiting on Albert now']
    waiting = [f'- `{f}`: {ASKED.sub("", t).replace("**", "").strip()}' for f, t in snap['albert']]
    if snap['ask_topic']:
        q = snap['ask_topic']
        waiting.append(f"- Which topic starts next? The launch order says #{q['id']}: {q['title']} (PRODUCTION_PROCESS step 0b: Albert says which).")
    L += waiting or ['- nothing']
    if snap['to_ask']: L += ['', 'To prepare and send to him next (not asked yet):'] + [f'- `{f}`: {t.replace("**", "")}' for f, t in snap['to_ask']]
    if snap['albert_later']: L.append(f"- (later, in order: {snap['albert_later']} more approval(s) of his on the videos above; each video's `status.md` lists them)")
    if not s['channel_created']:
        L.append(f"- **The channel does not exist yet**, so nothing can be uploaded: `channel/LAUNCH.md` is his one-time list ({len(snap['ready_to_upload'])} video(s) at the package or upload stage).")
    L += ['', f"## Next topics (launch order, `channel/CONTENT_GUIDE.md` section 6): {len(snap['queue'])} not started", '| Order | # | Pillar | Title |', '|---|---|---|---|']
    L += [f"| {i} | {q['id']} | {q['pillar'] or '?'} | {q['title']} |" for i, q in enumerate(snap['queue'][:8], 1)] or ['| - | - | - | the list is empty: run the monthly scan (PRODUCTION_PROCESS step 0a) |']
    f = snap['formula']
    L += ['', '## Brakes and settings (`ops/engine.json`)',
          f"- Videos in production (an open box before the package stage): **{snap['wip']}** of {s['wip_limit']} allowed.",
          f"- A new topic starts: **{'on the launch order, without asking' if s['start_without_asking'] else 'only when Albert says which'}** (`start_without_asking`).",
          f"- Spend logged for {snap['month'] or 'no month yet'}: **${snap['spent']:.2f}** (brake at ${s['month_budget_usd']} a month, ${s['video_budget_usd']} a video; `sessions/costs.csv`, a row counts for a video when its `what` names the folder).",
          f"- Title mix of the next {f['of']} topics: **{f['eli5']} use \"Explained Like You're 5\"**" + (' (over half; Albert, 14 Dec 2026: "we will edit those as we go along", so each title is looked at again when its video is packaged: channel/GROWTH.md, "Title mix")' if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn'] else '') + '.',
          f"- Last policy re-check: {s['last_policy_check'] or 'never'} (every {s['policy_check_every_days']} days). Last demand scan: {s['last_demand_scan'] or 'never'} (every {s['demand_scan_every_days']} days).", '']
    return '\n'.join(L)


def brakes(snap, today=None):
    """-> ([(level, message, video folder or None)], (month, dollars logged in it)). STOP: nothing new starts, and a
    video named in a STOP is not worked on, until it is cleared."""
    s, out, today = snap['settings'], [], today or datetime.date.today()
    if snap['wip'] > s['wip_limit']: out.append(('STOP', f"{snap['wip']} videos in production, limit {s['wip_limit']}: finish one before starting another", None))
    month, spent = month_spend(today.strftime('%Y-%m'))          # this calendar month, not the last month that happens to be in the log
    if spent >= s['month_budget_usd']: out.append(('STOP', f"${spent:.2f} logged for {month}: at the monthly brake (${s['month_budget_usd']}); ask Albert before any paid run", None))
    for v in snap['videos']:
        if v.get('spent', 0) >= s['video_budget_usd'] and v.get('open'):
            out.append(('STOP', f"{v['folder']}: ${v['spent']:.2f} logged for this video, at the per-video brake (${s['video_budget_usd']}); ask Albert before going on with it", v['folder']))
    if not s['channel_created'] and snap['ready_to_upload']:
        out.append(('WARN', f"no channel yet: {len(snap['ready_to_upload'])} video(s) are at the package or upload stage and cannot be published (channel/LAUNCH.md is Albert's list)", None))
    for key, every, what in (('last_policy_check', 'policy_check_every_days', 'YouTube policy re-check (channel/POLICY.md)'),
                             ('last_demand_scan', 'demand_scan_every_days', 'monthly demand scan (channel/CONTENT_GUIDE.md section 7)')):
        try: age = (today - datetime.date.fromisoformat(s[key])).days
        except (ValueError, TypeError): out.append(('WARN', f'{what}: no date in ops/engine.json', None)); continue
        if age > s[every]: out.append(('WARN', f'{what} is {age} days old (due every {s[every]}): do it before the next topic starts', None))
    for v in snap['videos']:
        for p in v.get('problems', []): out.append(('STOP', f"{v['folder']}: {p} (only Albert's own words tick an approval)", v['folder']))
        if v.get('due') and v['due'] < today.isoformat(): out.append(('WARN', f"{v['folder']}: an after-upload step fell due on {v['due']}: {v['next'][:80]}", v['folder']))
    for v in snap['videos']:
        if not v.get('open'): continue                      # a finished video is not kept up to date
        if v.get('drift_missing'): out.append(('WARN', f"{v['folder']}: status.md lacks {len(v['drift_missing'])} box(es) the template has (first: \"{v['drift_missing'][0][:60]}\"): add them or mark them [~] n/a with the reason (a template change does not reach a live video by itself)", v['folder']))
        if v.get('now_mismatch'): out.append(('WARN', f"{v['folder']}: the Now line says \"{v['now_mismatch']}\" but the first open box is in \"{v['stage']}\": rewrite the Now line", v['folder']))
        if v.get('drift_audits'): out.append(('WARN', f"{v['folder']}: {len(v['drift_audits'])} file(s) in audits/ are more than a day newer than status.md (latest {v['drift_audits'][-1]}): tick what was done and rewrite the Now line", v['folder']))
    f = snap['formula']
    if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn']:
        out.append(('WARN', f"{f['eli5']} of the next {f['of']} titles use one formula (\"Explained Like You're 5\"). Albert, 14 Dec 2026: \"we will edit those as we go along\": look at each title again at packaging (channel/GROWTH.md, Title mix)", None))
    return out, (month, spent)


def slugify(title):
    stop = {'how', 'the', 'a', 'an', 'of', 'in', 'to', 'into', 'like', 'youre', 'explained', 'entire', 'history', 'and', 'with', 'by', 'for', 'from', 'is', 'on', 'at', 'its', 'his', 'her', 'who', 'do', 'we', 'what', 'why'}
    words = [w for w in re.findall(r"[a-z0-9]+", title.lower().replace("'", '')) if w not in stop and not w.isdigit()]
    return '-'.join(words[:4]) or 'video'


def start(n, slug=None, date=None, dry=False):
    tp, pil = topics(), pillars()
    if n not in tp: sys.exit(f'engine: no topic {n} in {TOPICS.relative_to(ROOT)}')
    if slug and not SLUG.fullmatch(slug): sys.exit('engine: --slug takes lower-case letters, digits and hyphens only (it becomes a folder name)')
    try: day = datetime.date.fromisoformat(date) if date else datetime.date.today()
    except ValueError: sys.exit('engine: --date must be YYYY-MM-DD')
    snap = snapshot()
    if n in snap['started']: sys.exit(f'engine: topic {n} is already started (a video folder has its number or title, or its row no longer says "Idea")')
    stops = [m for lvl, m, _ in brakes(snap)[0] if lvl == 'STOP']
    if snap['wip'] >= snap['settings']['wip_limit']: stops.append(f"{snap['wip']} videos already in production (limit {snap['settings']['wip_limit']})")
    if stops and not dry: sys.exit('engine: not starting, a brake is on:\n- ' + '\n- '.join(stops))
    title = tp[n]['Title']
    folder = CONTENT / f"{day.isoformat()}-{slug or slugify(title)}"
    print(('would make ' if dry else 'making ') + str(folder.relative_to(ROOT)), f'for topic {n}: {title}')
    if dry: return
    if folder.exists(): sys.exit(f'engine: {folder.relative_to(ROOT)} already exists')
    shutil.copytree(CONTENT / '_template', folder, ignore=shutil.ignore_patterns('__pycache__'))
    readme = (folder / 'README.md').read_text()
    cut = readme.find('# Video: <title>')                      # drop the template-only "how to copy this folder" section
    (folder / 'README.md').write_text(readme[cut:].replace('<title>', title) if cut >= 0 else readme)
    for f in ('status.md', 'brief.md', 'outline.md', 'packaging.md', 'UPLOAD.md'):
        p = folder / f
        if p.exists(): p.write_text(p.read_text().replace('<title>', title).replace('<working title>', title).replace('<Title>', title))
    st = folder / 'status.md'
    st.write_text(st.read_text().replace('**Now:** <stage>. **Waiting on:** <who / what>.', '**Now:** research gate (gate 1). **Waiting on:** Claude.')
                  .replace('<slug>', folder.name[11:]).replace('content/<folder>', f'content/{folder.name}').replace('<folder>', folder.name))
    sc = folder / 'script.md'
    if sc.exists(): sc.write_text(sc.read_text().replace('<Title>', title))
    meta = json.load(open(folder / 'metadata.json'))
    meta.update(title=title, topic_id=n, pillar=pil.get(n, ''))
    (folder / 'metadata.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n')
    rows = list(csv.reader(open(TOPICS, newline='')))
    si = rows[0].index('Status')
    for r in rows[1:]:
        if r and r[0] == str(n): r[si] = f'In production: content/{folder.name}'
    buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows); TOPICS.write_text(buf.getvalue())
    if SETTINGS.exists():                                       # the question "which topic next" has been answered by this start
        cfg = json.load(open(SETTINGS))
        if cfg.get('next_topic_asked'): cfg['next_topic_asked'] = ''; SETTINGS.write_text(json.dumps(cfg, indent=2) + '\n')
    BOARD.write_text(render_board(snapshot()))                  # the repo check fails on a stale board, so the claim commit must carry it
    print(f'done, and content/BOARD.md rewritten. Commit and push the branch video/{folder.name[11:]} now (the push is the claim: '
          'channel/ENGINE.md section 3). Then the research gate: .claude/skills/yt-video-research/SKILL.md.')


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd = a[0]
    if cmd == 'start':
        def opt(k):
            if k not in a: return None
            if a.index(k) + 1 >= len(a) or a[a.index(k) + 1].startswith('--'): sys.exit(f'engine: {k} needs a value')
            return a[a.index(k) + 1]
        if len(a) < 2 or not a[1].isdigit(): sys.exit('engine: start takes a topic number, the # column in content/topics/ (python3 scripts/engine.py start 11)')
        odd = [x for x in a[2:] if x.startswith('--') and x not in ('--slug', '--date', '--dry-run')]      # "--dry" once started a video for real (14 Dec 2026)
        if odd: sys.exit(f'engine: start does not know {", ".join(odd)} (it takes --slug, --date and --dry-run); nothing was started')
        start(int(a[1]), opt('--slug'), opt('--date'), '--dry-run' in a); return 0
    snap = snapshot()
    if cmd == 'board':
        text = render_board(snap)
        if '--json' in a: print(json.dumps(snap, indent=2, default=str)); return 0
        if '--check' in a:
            if not BOARD.exists() or BOARD.read_text() != text: print('content/BOARD.md is stale: run python3 scripts/engine.py board --write'); return 1
            print('content/BOARD.md is current'); return 0
        if '--write' in a: BOARD.write_text(text); print('wrote', BOARD.relative_to(ROOT))
        else: print(text)
        return 0
    if cmd == 'next':
        held, note = held_by_others() if '--free' in a else ({}, '')
        stops, _ = brakes(snap)
        act = next_action(snap, held, claims_unknown=bool(note), stopped={f for lvl, _, f in stops if lvl == 'STOP' and f})
        if any(lvl == 'STOP' for lvl, _, _ in stops) and act['action'] in ('start', 'ask') and 'topic' in act:
            act = dict(action='wait', why='a STOP brake is on (see below): nothing new starts until it is cleared')
        if '--json' in a: print(json.dumps(dict(next=act, waiting_on_albert=snap['albert'], to_ask=snap['to_ask'], brakes=[(l, m) for l, m, _ in stops], held=held, note=note), indent=2)); return 0
        print('NEXT:', act['action'].upper())
        for k in ('folder', 'topic', 'title', 'branch', 'stage', 'agent', 'step', 'command', 'read', 'why'):
            if k in act: print(f'  {k}: {act[k]}')
        if held: print('HELD BY ANOTHER AGENT (video/ branches on the remote with work not yet in main): ' + ', '.join(f'{k} (last commit {v})' for k, v in sorted(held.items())))
        if note: print('NOTE:', note)
        print('WAITING ON ALBERT NOW:' + ('' if snap['albert'] or snap['ask_topic'] else ' nothing'))
        for f, t in snap['albert']: print(f'  - {f}: {ASKED.sub("", t).replace("**", "").strip()}')
        if snap['ask_topic']: print(f"  - which topic starts next (the launch order says #{snap['ask_topic']['id']}: {snap['ask_topic']['title']})")
        if snap['albert_later']: print(f"  (later, in order: {snap['albert_later']} more approval(s) of his)")
        for lvl, m, _ in stops: print(f'{lvl}: {m}')
        return 0
    if cmd == 'check':
        stops, (month, spent) = brakes(snap)
        for lvl, m, _ in stops: print(f'{lvl}  {m}')
        n = sum(lvl == 'STOP' for lvl, _, _ in stops)
        print(f"{n} STOP, {len(stops) - n} WARN  (videos in production {snap['wip']}/{snap['settings']['wip_limit']}; {month} ${spent:.2f} logged)")
        return 1 if n else 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

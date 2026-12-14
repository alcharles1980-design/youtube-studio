#!/usr/bin/env python3
"""The production engine's eyes: every video's next step, who owns it, and which topic starts next (channel/ENGINE.md).

One source of truth, no second copy: each video's `status.md` (boxes in gate order), the topics list and the launch
order in channel/CONTENT_GUIDE.md section 6. This script only READS them, except `start`, which makes a new video
folder from content/_template/ and marks the topic's row.

usage:
  python3 scripts/engine.py board [--write | --check] [--json]   every video: stage, next step, who; the topic queue
  python3 scripts/engine.py next [--json] [--free]   the one next action for an agent, and what is waiting on Albert now
                                                  (--free: leave out videos another agent holds on an unmerged video/ branch)
  python3 scripts/engine.py start N [--slug S] [--date YYYY-MM-DD] [--dry-run]   new folder for topic N from the template
  python3 scripts/engine.py check                 the safety brakes: WIP, spend, overdue re-checks, approvals with no date

Box marks in status.md:  [x] done (date + finding)   [ ] open   [~] waived (n/a, or an accepted exception, with the reason)
A box with **Albert ...** in it is Albert's: an agent prepares it, asks, and never ticks it.
Settings (WIP limit, budgets, re-check dates): ops/engine.json.  --write saves content/BOARD.md; --check fails if it is stale."""
import csv, datetime, io, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
TOPICS = CONTENT / 'topics/2026-12-12_first-30-topics.csv'
GUIDE = ROOT / 'channel/CONTENT_GUIDE.md'
SETTINGS = ROOT / 'ops/engine.json'
BOARD = CONTENT / 'BOARD.md'
DEFAULTS = dict(wip_limit=2, video_budget_usd=5, month_budget_usd=40, max_fix_rounds=3, formula_share_warn=0.5, channel_created=False,
                last_policy_check='', policy_check_every_days=60, last_demand_scan='', demand_scan_every_days=31)
ALBERT = re.compile(r"\*\*Albert|Albert's (final )?yes|by Albert\b", re.I)
DATE = re.compile(r'\b\d{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*( \d{4})?\b|\b\d{4}-\d{2}-\d{2}\b')
ELI5 = re.compile(r"explained like you'?re (5|five)", re.I)
# Which page to read for a stage (matched on words in the status.md section title).
DOCS = [('start', 'channel/PRODUCTION_PROCESS.md step 1'),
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
        ('publish', 'the video\'s UPLOAD.md; channel/GROWTH.md; scripts/scoreboard.py')]


def settings():
    s = dict(DEFAULTS)
    if SETTINGS.exists(): s.update(json.load(open(SETTINGS)))
    return s


def video_dirs():
    return sorted(p for p in CONTENT.iterdir() if p.is_dir() and re.match(r'\d{4}-\d{2}-\d{2}-', p.name))


def parse_status(path):
    """-> (now_line, [box dicts in file order]). Only boxes under numbered '## N. Title' sections count."""
    now, boxes, sec = '', [], None
    for line in path.read_text().splitlines():
        if line.startswith('**Now:**'): now = line
        h = re.match(r'## (\d+)\. (.+)', line)
        if h: sec = (int(h.group(1)), h.group(2).strip()); continue
        if line.startswith('## '): sec = None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec:
            boxes.append(dict(state={' ': 'open', '~': 'waived'}.get(b.group(1), 'done'), text=b.group(2).strip(),
                              sec=sec[0], title=sec[1], albert=bool(ALBERT.search(b.group(2)))))
    return now, boxes


def doc_for(title):
    t = title.lower()
    return next((d for k, d in DOCS if k in t), 'channel/PRODUCTION_PROCESS.md')


def video_state(v):
    """One video's place in the process, read from its status.md."""
    st = v / 'status.md'
    meta = json.load(open(v / 'metadata.json')) if (v / 'metadata.json').exists() else {}
    out = dict(folder=v.name, title=meta.get('title') or v.name[11:], topic_id=meta.get('topic_id'), pillar=meta.get('pillar', ''))
    if not st.exists(): return dict(out, who='agent', stage='no status.md', sec=0, next='copy content/_template/status.md', doc='content/_template/README.md', open=0, done=0, problems=['no status.md'])
    now, boxes = parse_status(st)
    opened = [b for b in boxes if b['state'] == 'open']
    problems = [f'approval ticked with no date: "{b["text"][:70]}"' for b in boxes if b['albert'] and b['state'] == 'done' and not DATE.search(b['text'])]
    head = []
    for b in opened:                       # his boxes that nothing of ours stands in front of
        if not b['albert']: break
        head.append(b['text'])
    out.update(now=now, open=len(opened), done=sum(b['state'] == 'done' for b in boxes), waived=sum(b['state'] == 'waived' for b in boxes),
               problems=problems, albert_waiting=head, albert_later=sum(b['albert'] for b in opened) - len(head),
               upload_open=any(b['albert'] and b['state'] == 'open' and re.search(r'upload', b['text'], re.I) for b in boxes))
    if not boxes: return dict(out, who='agent', stage='status.md has no numbered sections', sec=0, next='rebuild it from content/_template/status.md', doc='content/_template/status.md')
    if not opened: return dict(out, who='nobody', stage='complete', sec=99, next='', doc='')
    nxt = opened[0]
    who = 'Albert' if nxt['albert'] else 'agent'
    if 'publish' in nxt['title'].lower() and not nxt['albert']:
        # everything after the upload waits for the upload (Albert's box in the same section), then for the clock
        upload_open = any(b['albert'] and b['state'] == 'open' for b in boxes if b['sec'] == nxt['sec'])
        who = 'after upload' if upload_open else 'agent (when due)'
    return dict(out, who=who, stage=f"{nxt['sec']}. {nxt['title']}", sec=nxt['sec'], next=nxt['text'], doc=doc_for(nxt['title']))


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


def month_spend():
    """(latest month in the cost log, dollars logged for this project in that month)."""
    f = ROOT / 'sessions/costs.csv'
    rows = [r for r in csv.DictReader(open(f)) if r.get('project') == 'youtube-studio'] if f.exists() else []
    if not rows: return '', 0.0
    month = max(r['utc'][:7] for r in rows)
    val = lambda r: float(r.get('actual_usd') or r.get('est_usd') or 0)
    return month, round(sum(val(r) for r in rows if r['utc'].startswith(month)), 2)


def video_spend(folder):
    """Dollars logged for one video: cost rows whose 'what' or 'branch' names its folder or its slug."""
    f = ROOT / 'sessions/costs.csv'
    if not f.exists(): return 0.0
    keys = (folder, folder[11:])
    val = lambda r: float(r.get('actual_usd') or r.get('est_usd') or 0)
    return round(sum(val(r) for r in csv.DictReader(open(f)) if any(k and k in (r.get('what', '') + ' ' + r.get('branch', '')) for k in keys)), 2)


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
    return dict(settings=s, videos=vids, queue=queue, wip=len(wip), month=month, spent=spent,
                formula=dict(eli5=eli5, of=len(upcoming)), albert=[(v['folder'], t) for v in vids for t in v.get('albert_waiting', [])],
                albert_later=sum(v.get('albert_later', 0) for v in vids),
                ready_to_upload=[v['folder'] for v in vids if v.get('upload_open') and v['sec'] >= 10])


def held_by_others():
    """Slugs claimed by another agent: branches on the remote named video/<slug> that are not merged into main and are not
    the branch we are on. Best effort (needs the network); returns (set of slugs, note)."""
    run = lambda *c: subprocess.run(['git', '-C', str(ROOT), *c], capture_output=True, text=True, timeout=45)
    try:
        if run('fetch', '-q', '--prune', 'origin').returncode: return set(), 'could not reach the remote: claims not checked'
        here = run('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
        out = run('branch', '-r', '--no-merged', 'origin/main', '--list', 'origin/video/*').stdout.split()
    except (subprocess.TimeoutExpired, OSError):
        return set(), 'could not reach the remote: claims not checked'
    return {b.split('origin/video/', 1)[1] for b in out if b.startswith('origin/video/') and b != f'origin/{here}'}, ''


def next_action(snap, held=()):
    s = snap['settings']
    free = lambda slug: not any(slug == h or slug.startswith(h) or h.startswith(slug) for h in held)
    ready = sorted([v for v in snap['videos'] if v['who'] == 'agent' and free(v['folder'][11:])], key=lambda v: -v['sec'])   # finish before starting
    if ready:
        v = ready[0]
        return dict(action='work', folder=v['folder'], stage=v['stage'], step=v['next'], read=v['doc'],
                    why='the video furthest along with a step an agent can do now')
    due = [v for v in snap['videos'] if v['who'] == 'agent (when due)']
    queue = [q for q in snap['queue'] if free(slugify(q['title']))]
    elsewhere = len([h for h in held if not any(v['folder'][11:] == h for v in snap['videos'])])   # started on a branch, not on main yet
    if snap['wip'] + elsewhere < s['wip_limit'] and queue:
        q = queue[0]
        return dict(action='start', topic=q['id'], title=q['title'], branch=f"video/{slugify(q['title'])}", command=f"python3 scripts/engine.py start {q['id']}",
                    read='.claude/skills/yt-video-research/SKILL.md (the research gate comes first)',
                    why=f"{snap['wip'] + elsewhere} video(s) in production" + (f" ({elsewhere} on another agent's branch)" if elsewhere else '') + f", limit {s['wip_limit']}: room to start the next topic in the launch order")
    if due:
        v = due[0]
        return dict(action='review', folder=v['folder'], stage=v['stage'], step=v['next'], read=v['doc'], why='published: the next review is due when its day comes')
    return dict(action='wait', why='nothing an agent may do now: every video is waiting on Albert, on its upload, or the WIP limit is reached')


def render_board(snap):
    s, L = snap['settings'], []
    L += ['# Production board (generated by `python3 scripts/engine.py board --write`; do not edit by hand)', '',
          'Read from each video\'s `status.md`, the topics list and the launch order. How agents use it: `channel/ENGINE.md`.', '',
          '## Videos', '| Video | Stage (first open box) | Next step | Who | Boxes done / open / waived |', '|---|---|---|---|---|']
    for v in snap['videos']:
        nxt = (v['next'][:110] + '...') if len(v.get('next', '')) > 113 else v.get('next', '')
        L.append(f"| [{v['title']}]({v['folder']}/) | {v['stage']} | {nxt.replace('|', '/')} | {v['who']} | {v.get('done', 0)} / {v.get('open', 0)} / {v.get('waived', 0)} |")
    if not snap['videos']: L.append('| (none yet) | | | | |')
    L += ['', '## Waiting on Albert now']
    L += [f'- `{f}`: {t.replace("**", "")}' for f, t in snap['albert']] or ['- nothing']
    if snap['albert_later']: L.append(f"- (later, in order: {snap['albert_later']} more approval(s) of his on the videos above; each video's `status.md` lists them)")
    if not s['channel_created']:
        L.append(f"- **The channel does not exist yet**, so nothing can be uploaded: `channel/LAUNCH.md` is his one-time list ({len(snap['ready_to_upload'])} video(s) at the package or upload stage).")
    L += ['', f"## Next topics (launch order, `channel/CONTENT_GUIDE.md` section 6): {len(snap['queue'])} not started", '| Order | # | Pillar | Title |', '|---|---|---|---|']
    L += [f"| {i} | {q['id']} | {q['pillar'] or '?'} | {q['title']} |" for i, q in enumerate(snap['queue'][:8], 1)] or ['| - | - | - | the list is empty: run the monthly scan (PRODUCTION_PROCESS step 0a) |']
    f = snap['formula']
    L += ['', '## Brakes and settings (`ops/engine.json`)',
          f"- Videos in production (an open box before the package stage): **{snap['wip']}** of {s['wip_limit']} allowed.",
          f"- Spend logged for {snap['month'] or 'no month yet'}: **${snap['spent']:.2f}** (brake at ${s['month_budget_usd']} a month, ${s['video_budget_usd']} a video; `sessions/costs.csv`, a row counts for a video when its `what` names the folder).",
          f"- Title mix of the next {f['of']} topics: **{f['eli5']} use \"Explained Like You're 5\"**" + (' (over half: see channel/GROWTH.md, "Title mix")' if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn'] else '') + '.',
          f"- Last policy re-check: {s['last_policy_check'] or 'never'} (every {s['policy_check_every_days']} days). Last demand scan: {s['last_demand_scan'] or 'never'} (every {s['demand_scan_every_days']} days).", '']
    return '\n'.join(L)


def brakes(snap, today=None):
    """-> list of (level, message). STOP means the engine must not start new work until it is cleared."""
    s, out, today = snap['settings'], [], today or datetime.date.today()
    if snap['wip'] > s['wip_limit']: out.append(('STOP', f"{snap['wip']} videos in production, limit {s['wip_limit']}: finish one before starting another"))
    if snap['spent'] >= s['month_budget_usd']: out.append(('STOP', f"${snap['spent']:.2f} logged for {snap['month']}: at the monthly brake (${s['month_budget_usd']}); ask Albert before any paid run"))
    for v in snap['videos']:
        if v.get('spent', 0) >= s['video_budget_usd'] and v.get('open'):
            out.append(('STOP', f"{v['folder']}: ${v['spent']:.2f} logged for this video, at the per-video brake (${s['video_budget_usd']}); ask Albert before any paid run on it"))
    if not s['channel_created'] and snap['ready_to_upload']:
        out.append(('WARN', f"no channel yet: {len(snap['ready_to_upload'])} video(s) are at the package or upload stage and cannot be published (channel/LAUNCH.md is Albert's list)"))
    for key, every, what in (('last_policy_check', 'policy_check_every_days', 'YouTube policy re-check (channel/POLICY.md)'),
                             ('last_demand_scan', 'demand_scan_every_days', 'monthly demand scan (channel/CONTENT_GUIDE.md section 7)')):
        try: age = (today - datetime.date.fromisoformat(s[key])).days
        except (ValueError, TypeError): out.append(('WARN', f'{what}: no date in ops/engine.json')); continue
        if age > s[every]: out.append(('WARN', f'{what} is {age} days old (due every {s[every]}): do it before the next topic starts'))
    for v in snap['videos']:
        for p in v.get('problems', []): out.append(('STOP', f"{v['folder']}: {p} (only Albert's own words tick an approval)"))
    f = snap['formula']
    if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn']:
        out.append(('WARN', f"{f['eli5']} of the next {f['of']} titles use one formula (\"Explained Like You're 5\"): Albert's call (channel/GROWTH.md, Title mix)"))
    return out


def slugify(title):
    stop = {'how', 'the', 'a', 'an', 'of', 'in', 'to', 'into', 'like', 'youre', 'explained', 'entire', 'history', 'and', 'with', 'by', 'for', 'from', 'is', 'on', 'at', 'its', 'his', 'her', 'who', 'do', 'we', 'what', 'why'}
    words = [w for w in re.findall(r"[a-z0-9]+", title.lower().replace("'", '')) if w not in stop and not w.isdigit()]
    return '-'.join(words[:4]) or 'video'


def start(n, slug=None, date=None, dry=False):
    tp, pil = topics(), pillars()
    if n not in tp: sys.exit(f'engine: no topic {n} in {TOPICS.relative_to(ROOT)}')
    if any(v.get('topic_id') == n for v in (video_state(d) for d in video_dirs())): sys.exit(f'engine: topic {n} already has a video folder')
    snap = snapshot()
    stops = [m for lvl, m in brakes(snap) if lvl == 'STOP']
    if snap['wip'] >= snap['settings']['wip_limit']: stops.append(f"{snap['wip']} videos already in production (limit {snap['settings']['wip_limit']})")
    if stops and not dry: sys.exit('engine: not starting, a brake is on:\n- ' + '\n- '.join(stops))
    title = tp[n]['Title']
    folder = CONTENT / f"{date or datetime.date.today().isoformat()}-{slug or slugify(title)}"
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
    st.write_text(st.read_text().replace('**Now:** <stage>. **Waiting on:** <who / what>.', '**Now:** research gate (gate 1). **Waiting on:** Claude.'))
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
    print(f'done. Next: the research gate (.claude/skills/yt-video-research/SKILL.md), then `python3 scripts/engine.py board --write`.')


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd = a[0]
    if cmd == 'start':
        opt = lambda k: a[a.index(k) + 1] if k in a else None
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
        held, note = held_by_others() if '--free' in a else (set(), '')
        act = next_action(snap, held); stops = brakes(snap)
        if '--json' in a: print(json.dumps(dict(next=act, waiting_on_albert=snap['albert'], brakes=stops, held=sorted(held)), indent=2)); return 0
        if any(l == 'STOP' for l, _ in stops) and act['action'] == 'start': act = dict(action='wait', why='a STOP brake is on (see below)')
        print('NEXT:', act['action'].upper())
        for k in ('folder', 'topic', 'title', 'branch', 'stage', 'step', 'command', 'read', 'why'):
            if k in act: print(f'  {k}: {act[k]}')
        if held: print('HELD BY ANOTHER AGENT (unmerged video/ branches on the remote): ' + ', '.join(sorted(held)))
        if note: print('NOTE:', note)
        print('WAITING ON ALBERT NOW:' + ('' if snap['albert'] else ' nothing'))
        for f, t in snap['albert']: print(f'  - {f}: {t.replace("**", "")}')
        if snap['albert_later']: print(f"  (later, in order: {snap['albert_later']} more approval(s) of his)")
        for lvl, m in stops: print(f'{lvl}: {m}')
        return 0
    if cmd == 'check':
        stops = brakes(snap)
        for lvl, m in stops: print(f'{lvl}  {m}')
        n = sum(l == 'STOP' for l, _ in stops)
        print(f"{n} STOP, {len(stops) - n} WARN  (videos in production {snap['wip']}/{snap['settings']['wip_limit']}; {snap['month'] or 'no spend logged'} ${snap['spent']:.2f})")
        return 1 if n else 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

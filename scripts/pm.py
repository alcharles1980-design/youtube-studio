#!/usr/bin/env python3
"""The project manager's one page (17 Dec 2026; Albert, 04:38 ET: "an orchestration agent and a project manager designated agent").
The showrunner orchestrates ONE video's pass (engine.py). The project manager watches the WHOLE operation: the plan, Albert's queue, deadlines,
scheduled jobs, spend, open branches and risks. This tool only READS: every number comes from a function the engine, state.py or evals.py already has
(no second copy of any rule), and it writes no tracked file (contract C9) and no file at all (no `report --write`: a generated report would have to be
compared by state.py check, and `python3 scripts/state.py show` and `engine.py board` already print the same facts).

usage:
  python3 scripts/pm.py report [--fetch]   one phone-short page: production, Albert's queue, deadlines, schedules, spend, branches, risks
  python3 scripts/pm.py risks  [--fetch]   only the findings (REAL first)
  python3 scripts/pm.py branches [--fetch] every unmerged branch (the report shows the first few and a count)
  python3 scripts/pm.py plan               the next 3 videos and what each waits on
  python3 scripts/pm.py check  [--fetch]   exit 1 when a REAL finding exists, else 0 (WARN never fails it); prints the REAL ones
  python3 scripts/pm.py sweep  [--full]    the weekly coherence sweep: pm check, state check, board check, lesson cards, (--full: tests/check_repo.py --fast)
  --fetch  runs `git fetch -q --prune origin '+refs/heads/*:refs/remotes/origin/*'` first. This clone's own fetch rule takes main only, so without --fetch
           the branch list is compared with `git ls-remote --heads origin` and says "N origin branches not fetched" instead of "none"

REAL (check fails): an answered ask still open; an engine STOP that no open ask lists (the engine's own month, video and work-in-progress brakes are among them: an open
ask with `stop: "month-budget"` etc. lists them; pm.py keeps no budget numbers of its own); an overdue INBOX row; a branch on origin not merged into main for
more than 7 days, unless ops/kept_branches.txt lists it at its current tip with a reason dated within 30 days (then WARN branch-kept); state.py crashing.  (Thresholds 3 and 7 days: ours, 17 Dec 2026, awaiting Albert.)  WARN: everything else (an ask open over 7 days, a duplicate ask, a blocking ask never
put to Albert, a branch over 3 days old, a work copy with uncommitted files, a status.md that cannot be read, media only on this workspace, engine WARNs, stale generated state, INBOX rows due soon)."""
import datetime, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock       # noqa: E402
import engine      # noqa: E402

ASK_STALE_DAYS, BRANCH_WARN_DAYS, BRANCH_REAL_DAYS = 7, 3, 7
MEDIA_SUFFIX = ('.mp4', '.mov', '.wav', '.mp3')
COLLAPSE_OVER, COLLAPSE_NAMES = 5, 3      # the phone-short report: more WARNs than this under one code become one line
# the most lines each section of the report may give its items (24 Dec 2026: 39 unmerged branches on GitHub turned every change request red)
CAP = dict(videos=6, deadlines=6, schedules=12, spend=6, branches=8, warns=16)


# ------------------------------------------------------------------ pure analysis (plain data in, findings out; the tests feed these fixtures)
def norm(t): return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', (t or '').lower()).split())


def ask_hygiene(asks, boxes, today):
    """asks: open asks (dicts as engine.load_asks gives them). boxes: {video folder: [dict(state, text, recorded)]} where `recorded` is True when the box
    carries his word that memory/APPROVALS.md also holds. -> dict(answered_open, stale, never_asked, duplicates), each a list of (ask id, text)."""
    out = dict(answered_open=[], stale=[], never_asked=[], duplicates=[])
    seen, texts, dup_ids = {}, {}, set()
    for a in asks:
        v, c = a.get('video', ''), a.get('covers', '')
        # an ask with `stop:` is open BECAUSE of its box (engine.ask_box_warns skips it the same way): a forged tick, or a rounds box his
        # earlier words ticked that the round limit has opened again for a new decision (19 Dec 2026, the SpaceX viewer test's 8th round)
        if v and c and not a.get('stop'):
            for b in boxes.get(v, []):
                if c in b['text'] and b['state'] == 'done' and b.get('recorded'):
                    out['answered_open'].append((a['id'], f"his word is recorded on the box \"{c[:50]}\" ({v}) but the ask is still open: close it: python3 scripts/approve.py close --ask {a['id']} content/{v}")); break
        since = a.get('since')
        if since and (today - since).days > ASK_STALE_DAYS:
            out['stale'].append((a['id'], f"open {(today - since).days} days" + (f", blocks {a['blocks']}" if a.get('blocks') else '')))
        if a.get('blocks') == 'now' and not a.get('asked'):
            out['never_asked'].append((a['id'], 'blocks work now but was never put to him (main chat: approve.py ask)'))
        for key, store in (((v, c) if v and c else None, seen), (norm(a['ask']), texts)):
            if not key: continue
            if key in store:
                if a['id'] not in dup_ids: dup_ids.add(a['id']); out['duplicates'].append((a['id'], f"same question as {store[key]}"))
            else: store[key] = a['id']
    return out


KEPT_FILE = ROOT / 'ops' / 'kept_branches.txt'
KEPT_DAYS = 30      # a kept line lapses 30 days after its date: re-date it with a fresh reason, or merge / delete the branch


def load_kept(path=None):
    """ops/kept_branches.txt: `origin/<name> <tip sha> <YYYY-MM-DD> <why it waits>` per line (# = comment). -> {name: (sha, line)}.
    The "say why it waits" answer for a branch-stale REAL: a listed branch is a WARN while its tip is still the listed commit; any new commit
    on it makes it count again. Adding a line is a change reviewed like any other (it is on ship's changed-checks list)."""
    path = path or KEPT_FILE; out = {}
    if not path.exists(): return out
    for ln in path.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith('#'): continue
        parts = ln.split(None, 3)
        if len(parts) != 4 or not re.fullmatch(r'[0-9a-f]{7,40}', parts[1]): continue
        try: datetime.date.fromisoformat(parts[2])
        except ValueError: continue                      # a bad date is not a kept line (and must not crash check / ship)
        out[parts[0]] = (parts[1], parts[3], parts[2])
    return out


def branch_age_findings(branches, today=None, kept=None, tip=None):
    """branches: [(name, age in days)] on origin and not merged into main. -> [(level, code, text)]."""
    out = []
    kept = load_kept() if kept is None else kept
    tip = tip or (lambda n: git('rev-parse', n) or '')
    for name, age in sorted(branches, key=lambda x: -x[1]):
        fresh = name in kept and datetime.timedelta(0) <= (today or clock.today()) - datetime.date.fromisoformat(kept[name][2]) <= datetime.timedelta(days=KEPT_DAYS)
        if age > BRANCH_WARN_DAYS and fresh and (tip(name) or '').strip().startswith(kept[name][0]):
            out.append(('WARN', 'branch-kept', f"{name}: kept unmerged on purpose ({kept[name][1][:100]}), last commit {age} days ago")); continue
        if age > BRANCH_REAL_DAYS: out.append(('REAL', 'branch-stale', f"{name}: not merged into main, last commit {age} days ago (merge it, or say why it waits: ops/kept_branches.txt)"))
        elif age > BRANCH_WARN_DAYS: out.append(('WARN', 'branch-old', f"{name}: not merged into main, last commit {age} days ago"))
    return out


def local_only_media(folder_files, listed):
    """folder_files: relative paths of media under one video's folder (final/, previews/, voice/ top level). listed: keys of media.json "files".
    A path is stored when a key equals it, or a key ending in '/' is a folder above it. -> the paths media.json does not list (so they live on this workspace only)."""
    keys = list(listed)
    return sorted(p for p in folder_files if not any(p == k or (k.endswith('/') and p.startswith(k)) for k in keys))


def findings(d):
    """d: the gathered facts (see gather). -> [(level, code, text)], REAL first."""
    out = []
    h = d['hygiene']
    for i, t in h['answered_open']: out.append(('REAL', 'ask-answered-still-open', f'{i}: {t}'))
    for i, t in h['duplicates']: out.append(('WARN', 'ask-duplicate', f'{i}: {t}'))
    for i, t in h['stale']: out.append(('WARN', 'ask-stale', f'{i}: {t}'))
    for i, t in h['never_asked']: out.append(('WARN', 'ask-never-asked', f'{i}: {t}'))
    for it in d['brakes']:
        if it['level'] == 'STOP' and not it['listed']: out.append(('REAL', 'engine-stop-unlisted', it['message'][:200]))
        elif it['level'] == 'STOP': out.append(('WARN', 'engine-stop-listed', f"{it['message'][:140]}  [asked: {it['ask']}]"))
        else: out.append(('WARN', 'engine-' + it['code'], it['message'][:200]))
    for r in d['inbox_overdue']: out.append(('REAL', 'inbox-overdue', f"{r['id']} ({r['agent']}) due {r['due']}: {r['suggestion'][:80]}"))
    if d['inbox_soon']: out.append(('WARN', 'inbox-due-soon', f"{len(d['inbox_soon'])} INBOX row(s) due within 3 days: " + ', '.join(r['id'] for r in d['inbox_soon'])))
    out += branch_age_findings(d['branches'])
    if d['branches_note']: out.append(('WARN', 'branches-unknown', d['branches_note']))
    for w in d.get('worktrees', []): out.append(('WARN', 'worktree-dirty', f"{w[0]} on {w[1]}: {w[2]} uncommitted file(s)"))
    for f_ in d.get('unreadable', []): out.append(('WARN', 'status-unreadable', f"{f_}: status.md could not be read, so this video is missing from the report"))
    if d.get('state_error'): out.append(('REAL', 'state-tool-crashed', d['state_error']))
    for folder, paths in d['local_only'].items():
        if paths: out.append(('WARN', 'media-local-only', f"{folder}: {len(paths)} media file(s) not in media.json (workspace only, lost on a reset): {', '.join(paths[:2])}"))
    if d['state_problems']: out.append(('WARN', 'state-stale', 'generated state differs: ' + '; '.join(d['state_problems'][:3]) + '  (python3 scripts/state.py write)'))
    return sorted(out, key=lambda x: (x[0] != 'REAL', x[1]))


def plan_lines(d):
    """The next 3 videos and what each waits on -> [str]."""
    out, s = [], d['settings']
    free = max(0, s['wip_limit'] - d['wip'])
    for n, q in enumerate(d['queue'][:3], 1):
        waits = []
        if free <= 0: waits.append(f"a free slot ({d['wip']}/{s['wip_limit']} in production)")
        if not s['start_without_asking']: waits.append('Albert naming the topic (PRODUCTION_PROCESS step 0b)')
        if any(i['code'] == 'month-budget' for i in d['brakes']): waits.append('the month budget (an engine STOP)')
        out.append(f"{n}. #{q['id']} {q['title']} (pillar {q['pillar'] or '?'}) waits on: " + ('; '.join(waits) if waits else 'nothing: `engine.py start ' + str(q['id']) + '`'))
    return out or ['(no topic left in the launch order)']


# ------------------------------------------------------------------ gathering (reads the repo; every rule is the engine's, state.py's or evals.py's)
def git(*a, cwd=ROOT):
    try:
        r = subprocess.run(['git', *a], cwd=str(cwd), capture_output=True, text=True, timeout=45)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired): return None


def unmerged_branches(today, run=git, fetch_failed=False):
    """-> ([(origin/name, age in days)], note). Branches on origin whose tip main does not hold. A note means the list may be incomplete or could not be read.
    This clone fetches main only, so origin heads that are not fetched locally are counted from `git ls-remote --heads origin` and named in the note."""
    out = run('for-each-ref', '--no-merged', 'origin/main', '--format=%(refname:short) %(committerdate:unix)', 'refs/remotes/origin')
    if out is None: return [], 'could not read origin/main (no remote in this clone?): unmerged branches are unknown'
    res = []
    for line in out.splitlines():
        name, _, ts = line.rpartition(' ')
        if not name or name in ('origin', 'origin/HEAD', 'origin/main', 'origin/ids-claims') or not ts.isdigit(): continue      # ids-claims: the id record branch (scripts/ids.py), never merged by design
        age = (today - datetime.datetime.fromtimestamp(int(ts), clock.TZ).date()).days
        res.append((name, max(age, 0)))
    notes = []
    remote = run('ls-remote', '--heads', 'origin')
    local = run('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin')
    if remote is None or local is None: notes.append('origin could not be listed (offline?): branches not on this clone are unknown')
    else:
        have = set(local.split())
        heads = {l.split('refs/heads/', 1)[1].strip() for l in remote.splitlines() if 'refs/heads/' in l}
        missing = sorted(h for h in heads if h not in ('main', 'ids-claims') and f'origin/{h}' not in have)
        if missing: notes.append(f"{len(missing)} origin branch(es) not fetched ({', '.join(missing[:3])}{'...' if len(missing) > 3 else ''}): run `python3 scripts/pm.py report --fetch`")
    if fetch_failed: notes.append('fetch failed: the branch list is as old as the last successful fetch')
    return res, '; '.join(notes)


def worktrees(run=git):
    """Other work copies of this repo with uncommitted files -> [(path, branch, n files)]. Reads `git worktree list --porcelain` and `git status --porcelain` in each."""
    out = run('worktree', 'list', '--porcelain')
    res, cur = [], None
    for line in (out or '').splitlines() + ['']:
        if line.startswith('worktree '): cur = dict(path=line[9:], branch='?')
        elif line.startswith('branch ') and cur: cur['branch'] = line[7:].replace('refs/heads/', '')
        elif line.startswith('detached') and cur: cur['branch'] = '(detached)'
        elif not line and cur:
            if pathlib.Path(cur['path']).resolve() != ROOT.resolve() and pathlib.Path(cur['path']).exists():
                st = run('status', '--porcelain', cwd=cur['path'])
                n = len(st.splitlines()) if st else 0
                if n: res.append((cur['path'], cur['branch'], n))
            cur = None
    return res


def media_files(folder):
    base = ROOT / 'content' / folder
    out = []
    for sub, deep in (('final', True), ('previews', True), ('voice', False)):
        p = base / sub
        if p.is_dir():
            for f in (p.rglob('*') if deep else p.glob('*')):
                if f.is_file() and f.suffix.lower() in MEDIA_SUFFIX: out.append(str(f.relative_to(base)))
    return sorted(out)


def gather(today=None, fetch=False, run=git):
    import json
    import evals, state
    today = today or clock.today()
    fetch_failed = bool(fetch) and run('fetch', '-q', '--prune', 'origin', '+refs/heads/*:refs/remotes/origin/*') is None
    snap = engine.snapshot()
    asks_all = engine.load_asks()
    asks = [a for a in asks_all if a['status'] == 'open']
    boxes, unreadable = {}, []
    for v in snap['videos']:
        try: _, bx = engine.parse_status(ROOT / 'content' / v['folder'] / 'status.md')
        except (OSError, UnicodeDecodeError): unreadable.append(v['folder']); continue
        boxes[v['folder']] = [dict(state=b['state'], text=b['text'], recorded=bool(b['state'] == 'done' and engine.albert_word(b['text'], v['folder']) and not engine.went_ahead_only(v['folder'], b['text']))) for b in bx]
    items = engine.brake_items(snap, today)[0]
    brakes = [dict(level=i['level'], code=i['code'], message=i['message'], ask=engine.listed_ask(i, asks_all), listed=bool(engine.listed_ask(i, asks_all))) for i in items]
    openr, over, _ = evals.inbox_state(today)
    soon = evals.due_soon(today)
    br, note = unmerged_branches(today, run, fetch_failed)
    s = snap['settings']
    month = today.strftime('%Y-%m')
    local = {}
    for v in snap['videos']:
        mj = ROOT / 'content' / v['folder'] / 'media.json'
        try: listed = list((json.loads(mj.read_text()).get('files') or {})) if mj.exists() else []
        except ValueError: listed = []
        local[v['folder']] = local_only_media(media_files(v['folder']), listed) if mj.exists() else []
    state_error = ''
    try: sp = state.problems()
    except Exception as e: sp = []; state_error = f'state.py crashed ({type(e).__name__}: {str(e)[:80]}): nothing about the generated state is known'      # a broken state tool is a REAL finding, never a crash of the page
    d = dict(today=today, settings=s, snap=snap, videos=snap['videos'], queue=snap['queue'], wip=snap['wip'], asks=asks, boxes=boxes, brakes=brakes,
             queue_albert=snap['queue_albert'], inbox_open=openr, inbox_overdue=over, inbox_soon=soon, branches=br, branches_note=note, month=month,
             month_spent=engine.month_spend(month)[1], month_budget=s['month_budget_usd'], video_budget=s['video_budget_usd'], local_only=local,
             state_problems=sp, schedules=state.schedules(), state_error=state_error, unreadable=unreadable, worktrees=worktrees(run))
    d['hygiene'] = ask_hygiene(asks, boxes, today)
    return d


# ------------------------------------------------------------------ pages
def day_s(d): return f"{d.day} {engine.MONTHS[d.month - 1].capitalize()}"


def risk_lines(f, d):
    """The report's RISKS section. Every REAL finding has its own line. A WARN code with more than COLLAPSE_OVER findings (ask-stale: one per open ask,
    all of them past the limit on the same day) is one line: the count, the oldest ask ids (first items for other codes) and where to read them all."""
    since = {a['id']: a['since'] for a in d.get('asks', []) if a.get('since')}
    groups = {}
    for x in f: groups.setdefault(x[:2], []).append(x[2])
    L = []
    for (level, code), texts in groups.items():
        if level == 'REAL' or len(texts) <= COLLAPSE_OVER: L += [f"- {level} {code}: {t}" for t in texts]; continue
        names = [t.split(':')[0][:60] for t in texts]
        ask = code.startswith('ask-')
        if ask: names.sort(key=lambda i: since.get(i, datetime.date.max))
        L.append(f"- {level} {code}: {len(texts)} items, {'oldest' if ask else 'first'}: {', '.join(names[:COLLAPSE_NAMES])} "
                 "(all: python3 scripts/pm.py risks" + ("; queue: python3 scripts/state.py show)" if ask else ")"))
    return L


def capped(lines, section, rest):
    """A section with a line per item stays short: its first lines, then how many more there are and where to read them all."""
    n = CAP[section]
    return lines if len(lines) <= n else lines[:n] + [f"- ... and {len(lines) - n} more {rest}"]


def branch_lines(d):
    return [f"- {n}: {a}d" for n, a in sorted(d['branches'], key=lambda x: -x[1])] or ['- none']


def render_report(d):
    t, s, L = d['today'], d['settings'], []
    f = findings(d)
    real = [x for x in f if x[0] == 'REAL']
    L.append(f"PM report {day_s(t)} {t.year} | {len(real)} REAL, {len(f) - len(real)} WARN")
    m = engine.moves(d['snap'], items=engine.brake_items(d['snap'], t)[0])
    L.append(f"\nIN PRODUCTION ({d['wip']}/{s['wip_limit']})")
    L += capped([f"- {v['folder'][11:]}: {v['stage']} | {m[v['folder']]['next'][:90]}" for v in d['videos'] if v.get('open')], 'videos', 'videos: `python3 scripts/engine.py board`')
    L.append(f"\nALBERT'S QUEUE ({len(d['queue_albert'])}; blocks-now first, oldest first)")
    for q in d['queue_albert'][:6]:
        days = (t - q['since']).days if q['since'] else None
        L.append(f"- {q['id'] or q['video'][11:]} [{q['blocks']}] " + (f"{days}d" if days is not None else 'age?') + ('' if q['asked'] else ' (never asked)'))
    if len(d['queue_albert']) > 6: L.append(f"- ... {len(d['queue_albert']) - 6} more (python3 scripts/state.py show)")
    h = d['hygiene']
    L.append(f"hygiene: {len(h['answered_open'])} answered-but-open, {len(h['stale'])} open over {ASK_STALE_DAYS}d, {len(h['duplicates'])} duplicate, {len(h['never_asked'])} blocking never asked")
    L.append(f"\nDEADLINES\n- INBOX: {len(d['inbox_open'])} open, {len(d['inbox_overdue'])} overdue, {len(d['inbox_soon'])} due in 3 days")
    due = sorted((v for v in d['videos'] if v.get('due')), key=lambda v: str(v['due']))      # soonest first
    L += capped([f"- {v['folder'][11:]}: after-upload step due {v['due']}" for v in due], 'deadlines', 'after-upload steps: `python3 scripts/engine.py board`')
    L.append("\nSCHEDULED JOBS (ops/SCHEDULES.md)")
    L += capped([f"- {'OFF' if j['off'] else ('manual' if 'manual' in j['job'].lower() else 'on')} {j['job'][:48]} | {j['when'][:24]}" for j in d['schedules']], 'schedules', 'jobs: ops/SCHEDULES.md')
    st = d['settings']
    L.append(f"- recorded runs: policy re-check {st.get('last_policy_check')}, demand scan {st.get('last_demand_scan')}; others: no run is recorded in the repo")
    L.append(f"\nSPEND (the brakes themselves are the engine's: see RISKS)\n- {d['month']}: ${d['month_spent']:.2f} of ${d['month_budget']}")
    spent = [v for v in d['videos'] if v['spent']]
    if len(spent) > CAP['spend']: spent.sort(key=lambda v: -v['spent'])      # cut: the largest are the ones shown
    cap = lambda v: engine.video_budget(v['folder'], d['video_budget'], d.get('settings') or {})[0]      # the one answer to what a video may cost
    L += capped([f"- {v['folder'][11:]}: ${v['spent']:.2f} of ${cap(v):g}" for v in spent], 'spend', 'videos with spend: sessions/costs.csv')
    L.append("\nBRANCHES not merged into main (origin)")
    L += capped(branch_lines(d), 'branches', 'unmerged branches: `python3 scripts/pm.py branches`')
    if d['branches_note']: L.append('- ' + d['branches_note'])
    L.append("\nRISKS")
    risks = risk_lines(f, d)
    reals = [l for l in risks if l.startswith('- REAL ')]      # first, and never cut: each must be listed
    L += (reals + capped([l for l in risks if not l.startswith('- REAL ')], 'warns', 'WARN lines: `python3 scripts/pm.py risks`')) or ['- none']
    return '\n'.join(L)


def sweep(full=False):
    """The weekly coherence sweep: each command's exit code on one line. -> exit code."""
    cmds = [('pm check', [sys.executable, str(ROOT / 'scripts/pm.py'), 'check']), ('state check', [sys.executable, str(ROOT / 'scripts/state.py'), 'check']),
            ('board current', [sys.executable, str(ROOT / 'scripts/engine.py'), 'board', '--check']), ('engine check', [sys.executable, str(ROOT / 'scripts/engine.py'), 'check']),
            ('lesson cards', [sys.executable, str(ROOT / 'scripts/evals.py'), 'cards', '--check'])]
    if full: cmds.append(('repo check', [sys.executable, str(ROOT / 'tests/check_repo.py'), '--fast']))
    bad = 0
    for name, c in cmds:
        r = subprocess.run(c, cwd=str(ROOT), capture_output=True, text=True)
        ok = r.returncode == 0 or (name == 'engine check' and r.returncode == 3)      # 3 = every STOP is listed with an open ask
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}" + ('' if ok else f" (exit {r.returncode}): " + ((r.stdout + r.stderr).strip().splitlines() or [''])[0][:100]))
    return 1 if bad else 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd, fetch = a[0], '--fetch' in a
    if cmd == 'sweep': return sweep('--full' in a)
    if cmd not in ('report', 'risks', 'plan', 'check', 'branches'): print(__doc__); return 1
    try: d = gather(fetch=fetch)
    except (OSError, ValueError, KeyError, SystemExit) as e:
        msg = e.code if isinstance(e, SystemExit) and isinstance(e.code, str) else f'{type(e).__name__}: {e}'
        print(f'pm: could not read the repo: {msg}', file=sys.stderr); return 2
    if cmd == 'report': print(render_report(d)); return 0
    if cmd == 'plan': print('\n'.join(plan_lines(d))); return 0
    if cmd == 'branches': print('\n'.join(branch_lines(d) + (['- ' + d['branches_note']] if d['branches_note'] else []))); return 0
    f = findings(d)
    if cmd == 'risks':
        print('\n'.join(f"{a_} {b}: {c}" for a_, b, c in f) or 'no risks found'); return 0
    real = [x for x in f if x[0] == 'REAL']
    for a_, b, c in real: print(f'REAL {b}: {c}')
    print(f"pm check: {len(real)} REAL, {len(f) - len(real)} WARN" + ('' if real else ' (nothing overdue)'))
    return 1 if real else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

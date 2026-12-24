#!/usr/bin/env python3
"""stagetime.py: how long each stage really takes, and estimates from those measurements only (PILOT_LESSONS 201; R20e, 21 Dec 2026).

  python3 scripts/stagetime.py start STAGE VIDEO [--units N] [--path local|cloud] [--who NAME]   -> prints a run id
  python3 scripts/stagetime.py stop RUN_ID [--units N] [--result done|failed|retried]
  python3 scripts/stagetime.py estimate STAGE UNITS [--path local]      -> "estimate 34 min (from 7 runs)" or "no measurements yet"
  python3 scripts/stagetime.py list [STAGE]
  python3 scripts/stagetime.py open                   everything started and never ended, oldest first
  python3 scripts/stagetime.py report [VIDEO]         per video: stage, minutes, rounds, idle gap before it, job minutes, cost; topic to first version
  python3 scripts/stagetime.py sync [VIDEO ...] [--who NAME] [--branch]   read status.md boxes and paid-job records into the log (run by step_done.sh)
  python3 scripts/stagetime.py push | pull            the copy on Hugging Face (stage_times/<machine>.csv in the media dataset); pull before a report on a fresh clone

ROWS ARE WRITTEN WITHOUT ANYONE REMEMBERING TO:
  - scripts/produce.py writes one for every stage it runs, and a "ready" row when a stage waits for an agent;
  - `engine.py brief <agent>` on a video/ branch starts that agent's run; step_done.sh --agent <name> ends it and runs `sync`;
  - `sync` opens a row when a status.md section becomes the current one and closes it when its last box is closed, and copies every paid job's
    minutes and dollars from the run records (pipeline/paidjob.py), however the job was launched.
kind: run (work: one agent run or one driver stage), stage (a status section, open from "current" to "all boxes closed", waiting included),
ready (waiting for an agent to be started), job (a paid cloud job), mark (a moment: first-version).

Log: ys_stage_times.csv in the repo's common git folder (untracked, shared by all worktrees of this clone); sessions/ledger/stage_times.csv
(the old place) is still read. YS_STAGETIME_LOG names another file. It is never tracked, so a check, a session end or a ship writes nothing tracked (C9).
estimate = median seconds per unit of the last 10 finished runs of that stage and path x the units asked for; the count of runs is always shown.
With no finished run it says "no measurements yet" and gives no number: a made-up ETA is a flaw (the master checklist, section G)."""
import contextlib, csv, datetime, fcntl, os, pathlib, re, socket, statistics, subprocess, sys, time, uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLS = ['run_id', 'stage', 'video', 'units', 'start_utc', 'seconds', 'machine', 'path', 'kind', 'who', 'end_utc', 'result', 'job_min', 'cost_usd', 'note']
REPO = 'Greattests/youtube-studio-media'
REMOTE_DIR = 'stage_times'
UNKNOWN_START = 'start unknown: '      # the note of a row opened on the first look at a video already under way
ORIGIN = 'alcharles1980-design/youtube-studio'      # only this repo's own clones push by themselves (a test fixture never does)


def _git(*a):
    try: return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return ''


def _default_log():
    d = _git('rev-parse', '--git-common-dir')
    return (ROOT / d).resolve() / 'ys_stage_times.csv' if d else ROOT / 'sessions/ledger/stage_times.csv'


LOG = pathlib.Path(os.environ.get('YS_STAGETIME_LOG') or _default_log())
LEGACY = None if os.environ.get('YS_STAGETIME_LOG') else ROOT / 'sessions/ledger/stage_times.csv'


def now(): return datetime.datetime.now(datetime.timezone.utc)
def stamp(t): return t.strftime('%Y-%m-%dT%H:%M:%SZ')
def when(s):
    try: return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError): return None


def _read(f):
    if not f or not f.exists(): return []
    with open(f, newline='') as fh: return [{c: (r.get(c) or '') for c in COLS} for r in csv.DictReader(fh)]


def rows():
    out = _read(LOG)
    if LEGACY and LEGACY != LOG:
        have = {r['run_id'] for r in out}; out += [r for r in _read(LEGACY) if r['run_id'] not in have]
    return out


def _write(rs):
    LOG.parent.mkdir(parents=True, exist_ok=True); tmp = LOG.with_name(f'.{LOG.name}.{os.getpid()}.tmp')      # write a temp file, flush to disk, then rename (hf_rev5_N6)
    with open(tmp, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS, restval='', extrasaction='ignore'); w.writeheader(); [w.writerow(r) for r in rs]; f.flush(); os.fsync(f.fileno())
    os.replace(tmp, LOG)


@contextlib.contextmanager
def _locked():
    """every read-then-write of the log: the driver, its stages and the chats all write it"""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(str(LOG) + '.lock', 'a') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); yield


def _row(stage, video, kind='run', who='', units=0, path='local', start_utc=None, **kv):
    r = dict.fromkeys(COLS, '')
    r.update(run_id=f"{stage}-{int(time.time())}-{uuid.uuid4().hex[:6]}", stage=stage, video=video, units=units, start_utc=start_utc or stamp(now()),
             machine=socket.gethostname(), path=path, kind=kind, who=who); r.update(kv); return r


def _end(r, result='done', end=None, **kv):
    end = end or now(); t0 = when(r['start_utc'])
    r.update(end_utc=stamp(end), seconds=round(max(0.0, (end - t0).total_seconds()), 1) if t0 else '', result=result)
    for k, v in kv.items():
        if v not in (None, ''): r[k] = v


def is_open(r): return not r['end_utc'] and r['seconds'] == '' and r['kind'] != 'mark'


def start(stage, video, units=0, path='local', who='', kind='run', note=''):
    with _locked():
        rs = rows(); r = _row(stage, video, kind, who, units, path, note=note); rs.append(r); _write(rs); return r['run_id']


def stop(rid, units=None, result='done', job_min=None, cost_usd=None, note=None, push_after=True, end=None):
    with _locked():
        rs = rows(); r = next((x for x in rs if x['run_id'] == rid), None)
        if not r: raise SystemExit(f'stagetime: no run {rid}')
        t0 = when(r['start_utc']); end = max(end or now(), t0)
        _end(r, result, end, job_min=job_min, cost_usd=cost_usd, note=note)
        r['seconds'] = round((end - t0).total_seconds(), 1)
        if units is not None: r['units'] = units
        _write(rs)
    if push_after: push_soon()
    return r['seconds']


def ready(video, stage):
    """a stage waits for an agent from this moment (once per video and stage while it waits)"""
    with _locked():
        rs = rows()
        if any(r['video'] == video and r['stage'] == stage and r['kind'] in ('ready', 'run') and is_open(r) for r in rs): return
        rs.append(_row(stage, video, 'ready')); _write(rs)


def begin(video, stage, who):
    """an agent starts work on a stage: the waiting row ends; the same agent's open run goes on; another agent's open run of this stage was not finished (retried)"""
    with _locked():
        rs = rows(); mine = None
        for r in rs:
            if r['video'] != video or r['stage'] != stage or not is_open(r): continue
            if r['kind'] == 'ready': _end(r)
            elif r['kind'] == 'run' and r['who'] == who: mine = r
            elif r['kind'] == 'run' and r['path'] == 'agent': _end(r, 'retried')
        if not mine: mine = _row(stage, video, 'run', who, path='agent'); rs.append(mine)
        _write(rs); return mine['run_id']


def sections(video_dir):
    """-> [(label, title, open boxes, closed boxes)] of status.md, in file order (engine.parse_status)"""
    sys.path.insert(0, str(ROOT / 'scripts')); import engine
    _, boxes = engine.parse_status(pathlib.Path(video_dir) / 'status.md'); out = {}
    for b in boxes:
        s = out.setdefault(b['label'], [b['title'], [], []]); s[1 if b['state'] == 'open' else 2].append(b['text'])
    return [(k, v[0], v[1], v[2]) for k, v in out.items()]


BESIDE = {'6': ('7',)}      # sections that run side by side (engine.PARALLEL): the body voice beside the pictures


def _sync_video(rs, video_dir, who):
    video = video_dir.name; secs = sections(video_dir); cur = next((s for s in secs if s[2]), None)
    current = [cur[0], *BESIDE.get(cur[0], ())] if cur else []
    unseen = not any(r['video'] == video and r['kind'] not in ('job', '') for r in rs)      # first look at a video already under way: its stage began earlier
    for label, title, opened, _closed in secs:
        name = f'sec:{label}'; mine = [r for r in rs if r['video'] == video and r['stage'] == name]
        live = [r for r in mine if r['kind'] == 'stage' and is_open(r)]
        if label in current and opened and not live: rs.append(_row(name, video, 'stage', note=(UNKNOWN_START if unseen else '') + title[:80]))
        if not opened:
            for r in mine:
                if is_open(r) and (r['kind'] in ('stage', 'ready') or (r['kind'] == 'run' and r['path'] == 'agent')): _end(r)
    if who:      # the hand-back names who worked: on the stage that is current, or that it has just closed
        for r in rs:
            if r['video'] == video and r['kind'] == 'stage' and (is_open(r) and r['stage'] == f"sec:{current[0] if current else ''}" or r['end_utc'] >= stamp(now() - datetime.timedelta(seconds=5))) and who not in r['who'].split('+'):
                r['who'] = (r['who'] + '+' + who).strip('+')
    if who:      # this agent handed back: its run is over, whether or not the section is
        for r in rs:
            if r['video'] == video and r['kind'] == 'run' and r['who'] == who and r['path'] == 'agent' and is_open(r): _end(r)
    full = any(t.startswith('Full render') for s in secs for t in s[3])
    if full and any(r['video'] == video for r in rs) and not any(r['video'] == video and r['kind'] == 'mark' and r['stage'] == 'first-version' for r in rs):
        if any(r['video'] == video and r['stage'] == 'sec:9' for r in rs): rs.append(_row('first-version', video, 'mark'))      # only a video whose render was watched by this log


def _import_jobs(rs):
    """every paid job's minutes and dollars, from the run records of this clone (pipeline/paidjob.py), however it was launched"""
    try:
        sys.path.insert(0, str(ROOT / 'pipeline')); import paidjob
        recs = paidjob.records()
    except (Exception, SystemExit) as e: print(f'stagetime: paid-job records not read ({type(e).__name__})', file=sys.stderr); return
    by = {r['run_id']: r for r in rs}
    for p in recs:
        if not p.get('actual_written'): continue
        rid = 'job:' + p['tag']
        if rid in by: continue
        r = _row('job:' + p['kind'], p['video'], 'job', 'hf ' + p.get('flavor', ''), path='cloud', start_utc=p['created'])
        r['run_id'] = rid
        t0, m = when(p['created']), p.get('minutes')
        end = when(p.get('closed') or '') or (t0 + datetime.timedelta(minutes=m or 0) if t0 else now())
        _end(r, 'done' if p.get('stage') == 'COMPLETED' else 'failed', end, job_min=m, cost_usd=p.get('actual_usd'))
        rs.append(r)


def videos_on_branch():
    b = _git('rev-parse', '--abbrev-ref', 'HEAD')
    if not b.startswith('video/'): return []
    return [d.name for d in (ROOT / 'content').glob('2*') if d.name[11:] == b[6:]]


def sync(videos=(), who='', branch=False):
    """videos: folder names or content/<folder>; with branch, also the video of a video/ branch and every video that has an open row"""
    names = {pathlib.Path(v).name for v in videos}
    if branch:
        names |= set(videos_on_branch()) | {r['video'] for r in rows() if r['kind'] == 'stage' and is_open(r)}
    with _locked():
        rs = rows(); before = [dict(r) for r in rs]
        for n in sorted(names):
            d = ROOT / 'content' / n
            if (d / 'status.md').is_file() and not n.startswith(('_', 'zz')): _sync_video(rs, d, who)
        _import_jobs(rs)
        if rs != before: _write(rs)
    if rs != before: push_soon()


# ---------- the copy that is not on this machine ----------
def _may_push():
    if os.environ.get('YS_STAGETIME_PUSH') == 'off': return False
    if os.environ.get('YS_STAGETIME_REMOTE'): return True
    return not (os.environ.get('YS_STAGETIME_LOG') or os.environ.get('CI')) and ORIGIN in _git('remote', 'get-url', 'origin')


def push_soon():
    """send the log off this machine without making anyone wait; a failure costs nothing (the next push sends the whole file again)"""
    if not _may_push(): return
    try: subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), 'push'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    except OSError: pass


def push():
    with _locked(): rs = rows()
    if not rs: return 0
    name = re.sub(r'[^\w.-]', '_', socket.gethostname()) + '.csv'
    mark = pathlib.Path(str(LOG) + '.pushed')
    tmp = LOG.with_name(f'.push.{os.getpid()}.csv')
    with open(tmp, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); [w.writerow(r) for r in rs]
    try:
        if os.environ.get('YS_STAGETIME_REMOTE'):
            d = pathlib.Path(os.environ['YS_STAGETIME_REMOTE']); d.mkdir(parents=True, exist_ok=True); os.replace(tmp, d / name)
        else:
            from huggingface_hub import HfApi
            HfApi().upload_file(path_or_fileobj=str(tmp), path_in_repo=f'{REMOTE_DIR}/{name}', repo_id=REPO, repo_type='dataset', commit_message='stage timings')
        mark.write_text(f'ok {stamp(now())} {len(rs)} rows')
        return len(rs)
    except Exception as e:
        mark.write_text(f'FAILED {stamp(now())} {type(e).__name__}'); raise
    finally: tmp.unlink(missing_ok=True)


def pull():
    """merge every machine's file into this log by run_id; a row that has an end wins over the same row without one. -> rows added or completed"""
    if os.environ.get('YS_STAGETIME_REMOTE'): files = sorted(pathlib.Path(os.environ['YS_STAGETIME_REMOTE']).glob('*.csv'))
    else:
        from huggingface_hub import HfApi, hf_hub_download
        files = [pathlib.Path(hf_hub_download(REPO, p, repo_type='dataset', force_download=True)) for p in HfApi().list_repo_files(REPO, repo_type='dataset')
                 if p.startswith(REMOTE_DIR + '/') and p.endswith('.csv')]
    n = 0
    with _locked():
        rs = rows(); by = {r['run_id']: i for i, r in enumerate(rs)}
        for f in files:
            for r in _read(f):
                i = by.get(r['run_id'])
                if i is None: by[r['run_id']] = len(rs); rs.append(r); n += 1
                elif is_open(rs[i]) and not is_open(r): rs[i] = r; n += 1
        if n: _write(rs)
    return n


# ---------- reading ----------
def _union(spans):
    """minutes covered by a set of (start, end) spans, overlaps once"""
    total, last = 0.0, None
    for a, b in sorted(spans):
        if last is None or a > last: total += (b - a).total_seconds(); last = b
        elif b > last: total += (b - last).total_seconds(); last = b
    return total / 60


def summary(video, rs=None, at=None):
    """-> (stages in order of first start, first start, first-version time or None). A stage's idle = the gap between its first start and the latest
    end of the work that started before it: nothing ran and nobody worked. A "ready" or a "stage" row is not work (the video may be waiting)."""
    at = at or now(); mine = [r for r in (rs if rs is not None else rows()) if r['video'] == video and when(r['start_utc'])]
    groups = {}
    for r in mine:
        if r['kind'] != 'mark': groups.setdefault(r['stage'], []).append(r)
    end_of = lambda r: when(r['end_utc']) or (at if is_open(r) else when(r['start_utc']) + datetime.timedelta(seconds=float(r['seconds'] or 0)))
    work = [(when(r['start_utc']), end_of(r)) for r in mine if r['kind'] in ('run', 'job', '')]
    out = []
    for name, g in sorted(groups.items(), key=lambda kv: min(r['start_utc'] for r in kv[1])):
        runs = [r for r in g if r['kind'] in ('run', '')]; jobs = [r for r in g if r['kind'] == 'job']
        worked = runs or jobs
        a = min(when(r['start_utc']) for r in g); b = max(end_of(r) for r in g)
        first_work = min((when(r['start_utc']) for r in worked), default=None)
        before = [e for s, e in work if first_work and s < first_work]
        idle = max(0.0, (first_work - max(before)).total_seconds() / 60) if first_work and before else None
        num = lambda k: sum(float(r[k]) for r in g if r[k] not in ('', None))
        out.append(dict(stage=name, minutes=_union([(when(r['start_utc']), end_of(r)) for r in worked]) if worked else None, wall=(b - a).total_seconds() / 60,
                        rounds=len(runs) or len(jobs), idle=idle, job_min=num('job_min') if any(r['job_min'] for r in g) else None,
                        cost=num('cost_usd') if any(r['cost_usd'] for r in g) else None, open=any(is_open(r) for r in g),
                        unknown=any(r['note'].startswith(UNKNOWN_START) for r in g), result=(worked or g)[-1]['result'], who=', '.join(sorted({r['who'] for r in worked if r['who']}))))
    first = min((when(r['start_utc']) for r in mine), default=None)
    done = [end_of(r) for r in mine if r['stage'] == 'render' and r['result'] == 'done'] + [when(r['start_utc']) for r in mine if r['stage'] == 'first-version']
    return out, first, min(done) if done else None


def report(video=''):
    mark = pathlib.Path(str(LOG) + '.pushed')
    print(f"copy off this machine: {mark.read_text() if mark.exists() else 'never pushed'} (python3 scripts/stagetime.py push | pull)")
    rs = rows(); vids = [pathlib.Path(video).name] if video else sorted({r['video'] for r in rs if r['kind']})
    if not vids: print('no measurements yet'); return
    f = lambda x, d=1: '-' if x is None else f'{x:.{d}f}'
    for v in vids:
        stages, first, fv = summary(v, rs)
        if not stages: print(f'{v}: no measurements yet'); continue
        print(f'\n{v}')
        print(f"  {'stage':<22}{'work min':>9}{'wall min':>10}{'rounds':>7}{'idle before':>12}{'job min':>9}{'$':>7}  result / who")
        for s in stages:
            print(f"  {s['stage']:<22}{f(s['minutes']):>9}{f(s['wall']):>10}{s['rounds']:>7}{f(s['idle']):>12}{f(s['job_min']):>9}{f(s['cost'], 2):>7}  "
                  f"{'OPEN' if s['open'] else s['result'] or '-'}{'  ' + s['who'] if s['who'] else ''}{'  (began before it was first seen: wall min is too low)' if s['unknown'] else ''}")
        idle = sum(s['idle'] or 0 for s in stages)
        print('  (work min "-": no run was recorded, only the status boxes; idle counts time with no recorded run or job)')
        if any(s['unknown'] for s in stages): print('  topic to first version: not measurable, this log first saw the video when it was already under way'); continue
        if fv: print(f'  topic to first version (first row to first version): {(fv - first).total_seconds() / 60:.0f} min; idle between stages {idle:.0f} min')
        else: print(f'  topic to first version: not reached; {(now() - first).total_seconds() / 60:.0f} min since the first row; idle between stages {idle:.0f} min')


def show_open():
    o = sorted((r for r in rows() if is_open(r)), key=lambda r: r['start_utc'])
    if not o: print('nothing is open'); return
    for r in o:
        t = when(r['start_utc']); age = (now() - t).total_seconds() / 60 if t else 0
        print(f"{age:7.0f} min  {r['video']}  {r['stage']}  {r['kind'] or 'run'}  {r['who'] or '-'}  id {r['run_id']}")


def estimate(stage, units, path='local'):
    """-> (seconds or None, runs used, text)."""
    done = [r for r in rows() if r['stage'] == stage and r['path'] == path and r['kind'] in ('', 'run') and r['result'] in ('', 'done')
            and r['seconds'] not in ('', None) and float(r['seconds']) > 0 and float(r['units'] or 0) > 0][-10:]
    if not done: return None, 0, f'no measurements yet for {stage} ({path})'
    per = statistics.median(float(r['seconds']) / float(r['units']) for r in done); s = per * float(units)
    return s, len(done), f'estimate {round(s / 60)} min (from {len(done)} run{"s" if len(done) != 1 else ""})'


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    if a[0] == 'start' and len(a) >= 3: print(start(a[1], a[2], float(flag('--units', 0)), flag('--path', 'local'), flag('--who', '')))
    elif a[0] == 'stop' and len(a) >= 2: print(stop(a[1], float(flag('--units')) if flag('--units') else None, flag('--result', 'done')))
    elif a[0] == 'estimate' and len(a) >= 3: print(estimate(a[1], float(a[2]), flag('--path', 'local'))[2])
    elif a[0] == 'list': [print(r) for r in rows() if len(a) < 2 or r['stage'] == a[1]]
    elif a[0] == 'open': show_open()
    elif a[0] == 'report': report(a[1] if len(a) > 1 else '')
    elif a[0] == 'sync':
        rest = [x for i, x in enumerate(a[1:], 1) if not x.startswith('--') and a[i - 1] != '--who']
        sync(rest, flag('--who', ''), '--branch' in a)
    elif a[0] == 'push': print(push(), 'row(s) pushed')
    elif a[0] == 'pull': print(pull(), 'row(s) added or completed')
    else: sys.exit(__doc__)

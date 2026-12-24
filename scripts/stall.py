#!/usr/bin/env python3
"""stall.py: find long-running work that has stopped moving, and say how to unstick it (Albert, 23 Dec 2026; docs/STALLS.md).

  python3 scripts/stall.py check [--fix] [--json] [--github] [--repo OWNER/NAME] [--new-within MIN] [--all]

Looks at: GitHub runs and pull requests, local ship / push / check / render processes, CPU load, the ship queue, agent leases, paid Hugging Face jobs,
the heavy and paid-job locks, the shared local queue, free disk, and step files (scripts/step_beat.py). Limits: ops/stall_limits.yaml.
Exit: 0 nothing stalled, 1 something is, 2 nothing found stalled but a source could not be read (never taken as fine).
--fix does ONLY this: re-run a failed CI job whose failure was in setup (once: first attempt only), free the ship queue or heavy lock of a dead
process (not a cut-off ship that still holds its turn for --resume), book the cost of a paid job that has ended, and, when the disk is under
disk_stall_gb, delete old unused scratch folders in /tmp that match scratch_patterns (never WORK/ or a checkout of a real repo). It never kills a process,
launches a paid job or merges. --github: the GitHub checks only (the scheduled workflow). --new-within MIN: exit 1 only for stalls that
crossed their limit in the last MIN minutes (so a schedule does not alert for ever). --all also prints the items that are fine."""
import argparse, contextlib, datetime, fcntl, json, os, pathlib, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('scripts', 'pipeline', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / _d))
CHECK_NAME = 'validate-agent-team'      # the only workflow whose failed jobs --fix re-runs
SETUP_LOG = re.compile(r'repo_ci: setup')
TESTS_STARTED = re.compile(r'repo_ci: (?!setup|FAIL)\S')
SETUP_STEP = re.compile(r'^(Set up job$|Initialize containers|Run actions/(checkout|cache|setup)|Run sudo apt-get)')
RENDER = {'render_video.py', 'cloud_render.py', 'prefilm.py', 'chunks.py', 'shoot.py', 'pictures_pack.py', 'final_check.py', 'render_fg.sh'}


def limits(path=None):
    import yaml
    return yaml.safe_load((path or ROOT / 'ops/stall_limits.yaml').read_text())


def item(kind, ident, what, idle_s, limit_s, stalled=None, unstick='', fix=None, note='', unknown=False):
    if idle_s is not None: idle_s = max(0, idle_s)      # GitHub's clock can be a few seconds ahead of this one
    if stalled is None: stalled = idle_s is not None and idle_s > limit_s
    over = max(0, idle_s - limit_s) if idle_s is not None and limit_s is not None else 0
    return dict(kind=kind, id=str(ident), what=what, idle_s=None if idle_s is None else round(idle_s), limit_s=limit_s, stalled=bool(stalled),
                over_s=round(over), unstick=unstick if stalled else '', note=note, unknown=unknown, fixed='', _fix=fix if stalled else None)


def unknown(kind, why): return item(kind, '-', 'could not be checked', None, None, stalled=False, note=why, unknown=True)


def ts(s):
    """GitHub's UTC time string -> epoch seconds"""
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


# ---------- 1 GitHub ----------
def gh_call(path, method='GET', raw=False):
    r = subprocess.run(['gh', 'api', '-X', method, path], capture_output=True, text=True, errors='replace', timeout=90)
    if r.returncode: raise RuntimeError(f'gh api {path.split("?")[0]}: {r.stderr.strip()[:200]}')
    return r.stdout if raw else json.loads(r.stdout or '{}')


def pages(gh, path, key=None):
    """every page (silent truncation is the first failure class)"""
    out, n = [], 1
    while True:
        got = gh(f'{path}{"&" if "?" in path else "?"}per_page=100&page={n}')
        rows = got[key] if key else got
        out += rows
        if len(rows) < 100: return out
        n += 1


def setup_only(gh, repo, jobs):
    """True when every failed job (the gate job aside) failed before its tests started"""
    bad = [j for j in jobs if j.get('conclusion') in ('failure', 'cancelled', 'timed_out') and j['name'] != 'test']
    if not bad: return False
    for j in bad:
        failed = [s['name'] for s in j.get('steps') or [] if s.get('conclusion') in ('failure', 'cancelled', 'timed_out')]
        if failed and all(SETUP_STEP.search(n) for n in failed): continue
        try: log = gh(f'repos/{repo}/actions/jobs/{j["id"]}/logs', raw=True)      # the repo's tests step holds its own setup: only the log tells
        except Exception: return False
        if not SETUP_LOG.search(log) or TESTS_STARTED.search(log): return False
    return True


def check_github(c):
    gh, repo, cfg, now = c['gh'], c['repo'], c['cfg'], c['now']
    out = []
    prs = pages(gh, f'repos/{repo}/pulls?state=open')
    main = gh(f'repos/{repo}/actions/runs?branch=main&event=push&per_page=50')['workflow_runs']      # newest first: only the newest of each workflow is judged
    newest = {}
    for r in main: newest.setdefault(('main', r['name']), r)
    for p in prs:
        pr = gh(f'repos/{repo}/pulls/{p["number"]}')
        dirty = pr.get('mergeable_state') == 'dirty'
        if dirty:
            out.append(item('pull-request', f'#{p["number"]}', f'"{p["title"][:60]}" ({p["head"]["ref"]}) conflicts with main, so GitHub runs no check for it',
                            now - ts(pr['updated_at']), 0, stalled=True, unstick=f'git switch {p["head"]["ref"]} && git fetch origin main && git merge origin/main   (fix the conflict, push)'))
        runs = gh(f'repos/{repo}/actions/runs?head_sha={p["head"]["sha"]}&per_page=100')['workflow_runs']
        for r in runs: newest.setdefault((p['head']['ref'], r['name']), r)
        if not dirty and not any(r['name'] == CHECK_NAME for r in runs):
            out.append(item('ci-missing', f'#{p["number"]}', f'no {CHECK_NAME} run for head {p["head"]["sha"][:8]}', now - ts(pr['updated_at']), cfg['ci_no_run'] * 60,
                            unstick=f'gh pr view {p["number"]} -R {repo} --json mergeable,mergeStateStatus   (then merge main, or close and reopen the pull request)'))
    heads = {'main'} | {p['head']['ref'] for p in prs}
    active = [r for s in ('in_progress', 'queued') for r in pages(gh, f'repos/{repo}/actions/runs?status={s}', 'workflow_runs') if r['head_branch'] in heads]
    seen = set()
    for r in active:
        if str(r['id']) == str(c.get('own_run')) or r['id'] in seen: continue
        seen.add(r['id'])
        jobs = pages(gh, f'repos/{repo}/actions/runs/{r["id"]}/jobs', 'jobs')
        queued = f'use the Hugging Face suite: python3 pipeline/cloud_checks.py suite --commit {r["head_sha"]}'
        if r['status'] == 'queued' and not jobs:
            out.append(item('ci-job', r['id'], f'{r["name"]} run queued on {r["head_branch"]} (run {r["id"]})', now - ts(r['created_at']), cfg['ci_queued'] * 60, unstick=queued))
        for j in jobs:
            if j['status'] == 'completed': continue
            name = j['name'].split(' (')[0]
            if j['status'] == 'in_progress':
                idle, lim, state = now - ts(j['started_at']), cfg['ci_job'].get(name, cfg['ci_job']['other']) * 60, 'running'
                cmd = f'gh run cancel {r["id"]} -R {repo} && gh run rerun {r["id"]} --failed -R {repo}   (rerun once the cancel has finished)'
            else: idle, lim, state, cmd = now - ts(j.get('created_at') or r['created_at']), cfg['ci_queued'] * 60, j['status'], queued
            out.append(item('ci-job', j['id'], f'{r["name"]} job "{j["name"]}" {state} on {r["head_branch"]} (run {r["id"]})', idle, lim, unstick=cmd))
    for (branch, name), r in newest.items():
        if name != CHECK_NAME or r['status'] != 'completed' or r['conclusion'] not in ('failure', 'cancelled', 'timed_out'): continue
        jobs = pages(gh, f'repos/{repo}/actions/runs/{r["id"]}/jobs', 'jobs')
        if not setup_only(gh, repo, jobs):
            out.append(item('ci-failed', r['id'], f'{name} on {branch} ended {r["conclusion"]} (not a setup failure: a real red, not a stall)', now - ts(r['updated_at']), None, stalled=False))
            continue
        fix = None
        if r.get('run_attempt', 1) == 1:
            def fix(r=r):
                gh(f'repos/{repo}/actions/runs/{r["id"]}/rerun-failed-jobs', 'POST'); return 're-ran the failed jobs'
        out.append(item('ci-setup-failed', r['id'], f'{name} on {branch} failed in setup only (attempt {r.get("run_attempt", 1)})', now - ts(r['updated_at']), 0, stalled=True,
                        unstick=f'gh run rerun {r["id"]} --failed -R {repo}' if fix else f'gh run view {r["id"]} --log-failed -R {repo}   (already re-run once: find the cause)', fix=fix))
    return out


# ---------- 2 local processes ----------
def read_procs(proc=pathlib.Path('/proc')):
    up = float((proc / 'uptime').read_text().split()[0]); hz = os.sysconf('SC_CLK_TCK'); out = []
    for d in proc.iterdir():
        if not d.name.isdigit(): continue
        try:
            stat = (d / 'stat').read_text().rsplit(')', 1)[1].split()
            argv = [a for a in (d / 'cmdline').read_bytes().decode(errors='replace').split('\0') if a]
        except (OSError, IndexError): continue
        if stat[0] == 'Z' or not argv: continue
        p = dict(pid=int(d.name), ppid=int(stat[1]), argv=argv, cwd='', age_s=up - int(stat[19]) / hz, log='', log_idle_s=None)
        with contextlib.suppress(OSError): p['cwd'] = os.readlink(d / 'cwd')
        with contextlib.suppress(OSError):
            f = os.readlink(d / 'fd/1')
            if f.startswith('/') and not f.startswith('/dev/') and os.path.isfile(f): p['log'], p['log_idle_s'] = f, time.time() - os.path.getmtime(f)
        out.append(p)
    return out


def kind_of(argv):
    """what a command line is, by its program and script names (a shell -c string that only mentions them is not one)"""
    head = os.path.basename(argv[0])
    if head == 'git':
        rest = argv[1:]
        while rest and rest[0].startswith('-'): rest = rest[2:] if rest[0] in ('-c', '-C') else rest[1:]
        return 'git_push' if rest[:1] == ['push'] else None
    if re.fullmatch(r'(ba|da)?sh|python[\d.]*', head):
        args = argv[1:]
        while args and args[0].startswith('-'):
            if args[0].startswith('-c') or args[0] in ('-lc', '-m'): return None
            args = args[1:]
        head = os.path.basename(args[0]) if args else ''
    if head == 'ship.sh': return 'ship'
    if head == 'pre-push': return 'pre_push'
    if head == 'cloud_checks.py': return 'cloud_checks'
    return 'render' if head in RENDER else None


def check_processes(c):
    cfg, procs = c['cfg'], c['procs']
    by = {p['pid']: p for p in procs}
    mine, p = set(), os.getpid()
    while p in by and p not in mine: mine.add(p); p = by[p]['ppid']
    found = []
    for p in procs:
        k = kind_of(p['argv'])
        if not k or p['pid'] in mine: continue
        up, child = by.get(p['ppid']), False
        while up and not child: child, up = up['argv'] == p['argv'], by.get(up['ppid'])      # a subshell of the same command is not a second one
        if not child: found.append((k, p))
    out = []
    for k, p in found:
        lim, idle_lim = cfg['process'][k] * 60, cfg['log_idle'] * 60
        over_age = p['age_s'] > lim
        quiet = k not in cfg['quiet_ok'] and p['log_idle_s'] is not None and p['log_idle_s'] > idle_lim
        what = f'{k} pid {p["pid"]} in {p["cwd"] or "?"}: {" ".join(p["argv"])[:90]}; running {p["age_s"] / 60:.0f} min' + (f'; log {p["log"]} grew {p["log_idle_s"] / 60:.0f} min ago' if p['log'] else '')
        idle, limit = (p['log_idle_s'], idle_lim) if quiet and not over_age else (p['age_s'], lim)
        push = f'; then push with the fast hook: {cfg["fast_push"]}' if k in ('git_push', 'pre_push') else ''
        out.append(item('process', p['pid'], what, idle, limit, stalled=over_age or quiet,
                        unstick=(f'tail {p["log"]}; ' if p['log'] else '') + f'ps -o pid,etime,stat,args --ppid {p["pid"]}; if it is stuck: kill {p["pid"]}' + push))
    groups = {}
    for k, p in found: groups.setdefault((k, p['cwd'], tuple(p['argv'])), []).append(p)
    for (k, cwd, _), ps in groups.items():
        if len(ps) > 1:
            ps.sort(key=lambda p: -p['age_s'])
            ids = ','.join(str(p['pid']) for p in ps)
            out.append(item('duplicate', ids, f'{len(ps)} copies of the same {k} in {cwd}', ps[-1]['age_s'], 0, stalled=True,
                            unstick=f'see which one still writes: ps -o pid,lstart,args -p {ids}; then kill the other(s), e.g. kill {ps[0]["pid"]}'))
    return out


# ---------- 3 ship queue, 4 agent leases ----------
@contextlib.contextmanager
def store_lock(store):
    """the same file lock scripts/agents.py takes"""
    with open(store / 'lock', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX); yield


def read_json(path, empty):
    try: return json.loads(path.read_text())
    except FileNotFoundError: return empty


def check_ship_queue(c):
    import agents
    store, cfg, now = c['store'], c['cfg'], c['now']
    lk = read_json(store / 'ship_lock.json', None)
    if not lk: return []
    who = f'ship queue: {lk["branch"]} from {lk["worktree"]}, phase {lk.get("phase") or "local checks"}, pid {lk["pid"]}'
    since = now - lk['heartbeat']
    if agents.alive(lk):
        log = next((p for p in c.get('procs') or [] if p['pid'] == lk['pid'] and p['log_idle_s'] is not None), None)
        quiet = bool(log) and log['log_idle_s'] > cfg['log_idle'] * 60
        return [item('ship-queue', lk['branch'], who + f' (alive; last phase change {since / 60:.0f} min ago)', log['log_idle_s'] if quiet else since,
                     (cfg['log_idle'] if quiet else cfg['ship_phase']) * 60, unstick=(f'tail {log["log"]}; ' if log else '') + f'if it is stuck: kill {lk["pid"]}, then in {lk["worktree"]}: bash scripts/ship.sh --resume')]
    if lk.get('phase') in agents.HELD and since < agents.SHIP_HOLD_MIN * 60:
        return [item('ship-queue', lk['branch'], who + ' is DEAD with its pull request open (it keeps its turn for --resume)', since, 0, stalled=True,
                     unstick=f'cd {lk["worktree"]} && bash scripts/ship.sh --resume')]

    def fix():
        with store_lock(store):
            cur = read_json(store / 'ship_lock.json', None)
            if not cur or (cur['pid'], cur.get('pstart')) != (lk['pid'], lk.get('pstart')) or agents.alive(cur): return 'left alone: the queue changed meanwhile'
            (store / 'ship_lock.json').unlink()
            with open(store / 'log.jsonl', 'a') as f:
                f.write(json.dumps({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'event': 'ship-lock-freed-dead', 'by': 'stall.py', 'lock': lk}) + '\n')
        return 'ship queue freed'
    return [item('ship-queue', lk['branch'], who + ' is DEAD and still holds the queue', since, 0, stalled=True,
                 unstick='python3 scripts/agents.py ship-release --force "holder process is dead"', fix=fix)]


def check_leases(c):
    import agents
    reg = read_json(c['store'] / 'agents_live.json', {'agents': {}})
    out = []
    for i, a in sorted(reg['agents'].items()):
        if a.get('done'): continue
        idle = c['now'] - a['heartbeat']; rebooted = a.get('boot') != agents.boot_id(); lim = c['cfg']['lease_heartbeat'] * 60
        out.append(item('agent', i, f'{a["role"]} {i} on {a["branch"]} ({a["worktree"]})' + (' STALE: the machine restarted since its last heartbeat' if rebooted else ''),
                        idle, lim, stalled=rebooted or idle > lim,
                        unstick=f'if it still works: python3 scripts/agents.py heartbeat {i}   else: python3 scripts/agents.py done {i} --force "agent stopped, not coming back"'))
    silent = [o for o in out if o['idle_s'] > c['cfg']['restart_silent_min'] * 60 or 'restarted' in o['what']]
    if len(silent) > 1:      # a worker restart changes no boot id and no process we can see: it shows only as agents going quiet together
        ids = ', '.join(o['id'] for o in silent)
        out.append(item('restart', 'agents', f'{len(silent)} agents went silent together (the sign of a restart): ' + '; '.join(f'{o["id"]} {o["idle_s"] / 60:.0f} min' for o in silent),
                        None, None, stalled=True, unstick=f'resume each by its id (SendMessage, from the main chat): {ids}'))
    return out


# ---------- 5 paid jobs ----------
def check_paid(c):
    import paidjob
    cfg, now, api = c['cfg'], c['now'], c['hf']
    out, known, recs = [], set(), []
    for f in sorted(c['paid_dir'].glob('*.json')):
        try: recs.append(json.loads(f.read_text()))
        except ValueError: out.append(item('paid-job', f.stem, f'the run record {f} is damaged: it may name a running job', 1, 0, stalled=True, unstick=f'look at the Hugging Face jobs, then delete {f}'))
    for r in recs:
        if r.get('job_id'): known.add(r['job_id'])
        if r['state'] != 'open' and r.get('actual_written'): continue
        tag, age = r['tag'], now - ts(r['created'])
        what = f'run {tag} ({r["kind"]}, job {r.get("job_id")})'
        abandon = f'python3 pipeline/paidjob.py status; to give it up: python3 pipeline/paidjob.py abandon {tag}'
        if not r.get('job_id'):
            out.append(item('paid-job', tag, what + ': open, no job id (a launch that was cut off)', age, cfg['paid_grace'] * 60, unstick=abandon)); continue
        if api is None: out.append(unknown('paid-job', f'{tag}: no Hugging Face client')); continue
        stage = paidjob.inspect_stage(api, r['job_id'])
        if stage == 'UNKNOWN': out.append(unknown('paid-job', f'{tag}: the hub could not be asked about job {r["job_id"]}')); continue
        if stage not in paidjob.TERMINAL:
            out.append(item('paid-job', tag, what + f': {stage}, launched {age / 60:.0f} min ago, timeout {r["timeout"] / 60:.0f} min', age, r['timeout'] + cfg['paid_grace'] * 60, unstick=abandon)); continue
        ended = None
        with contextlib.suppress(Exception): ended = api.inspect_job(job_id=r['job_id']).finished_at.timestamp()
        idle = now - ended if ended else age
        if stage == 'DELETED':
            out.append(item('paid-job', tag, what + ': the job is gone from the hub and the record is open or unbooked', idle, 0, stalled=True, unstick=abandon)); continue
        if not r.get('actual_written'):
            def fix(tag=tag): return book(api, tag)
            out.append(item('paid-job', tag, what + f': {stage} but its cost is not booked', idle, 0, stalled=True, unstick='python3 pipeline/paidjob.py reconcile', fix=fix))
        if r['state'] == 'open' and stage == 'COMPLETED' and r.get('fetches', True):
            sha, _, check = str((r.get('items') or [''])[0]).partition(':')
            cmd = f'cd {r.get("root")} && python3 pipeline/cloud_checks.py suite --commit {sha}   (collects; launches nothing for a finished job)' if r['kind'] == 'check' and check.startswith('suite-') else abandon
            out.append(item('paid-job', tag, what + ': finished, results not collected', idle, cfg['paid_collect'] * 60, unstick=cmd))
    if api is not None:
        try:
            for j in api.list_jobs(status='RUNNING'):
                if j.id in known or not getattr(j, 'created_at', None): continue
                out.append(item('hub-job', j.id, f'Hugging Face job {j.id} RUNNING with no record in this clone', now - j.created_at.timestamp(), cfg['hub_orphan'] * 60,
                                unstick=f'hf jobs logs {j.id}; if it is stuck: hf jobs cancel {j.id}'))
        except Exception as e: out.append(unknown('hub-job', f'the hub job list could not be read ({type(e).__name__})'))
    return out


def book(api, tag):
    """the ACTUAL row of an ended job (paidjob.refresh: it asks and writes, it never launches)"""
    import paidjob
    wait, paidjob.LOCK_WAIT = paidjob.LOCK_WAIT, 5      # never queue behind a running paid step
    try:
        with paidjob.locked():
            rec = paidjob.find(tag=tag)
            if rec.get('actual_written'): return 'left alone: already booked'
            if paidjob.inspect_stage(api, rec['job_id']) not in ('COMPLETED', 'ERROR', 'CANCELED'): return 'left alone: the job is not shown as ended'
            rec = paidjob.refresh(api, rec)
            return f'booked ${rec["actual_usd"]:.4f}' if rec.get('actual_written') else 'not booked'
    finally: paidjob.LOCK_WAIT = wait


# ---------- 6 locks ----------
def check_heavy_lock(c):
    import heavylock
    lock = c['heavy']
    try: t = lock.read_text()
    except FileNotFoundError: return []
    try: rec = json.loads(t); rec['pid'], rec['start'], rec['boot'], rec['name']
    except (ValueError, KeyError, TypeError):
        return [item('heavy-lock', lock, 'the heavy lock cannot be read, so every heavy job is refused', 1, 0, stalled=True, unstick=f'pgrep -af "render_video|pictures_pack"; if nothing heavy runs: rm {lock}')]
    if heavylock.stale(rec):
        def fix():
            with heavylock._guard(lock):
                cur = read_json(lock, None)
                if not cur or not heavylock.stale(cur): return 'left alone: the lock changed meanwhile'
                lock.unlink()
            return 'heavy lock freed'
        return [item('heavy-lock', rec['pid'], f'heavy lock of "{rec["name"]}" held by a dead process', 1, 0, stalled=True, unstick=f'rm {lock}', fix=fix)]
    s = heavylock.stat_of(rec['pid'])
    age = float(pathlib.Path('/proc/uptime').read_text().split()[0]) - s[2] / os.sysconf('SC_CLK_TCK') if s else None
    return [item('heavy-lock', rec['pid'], f'heavy lock held by "{rec["name"]}" (pid {rec["pid"]})', age, c['cfg']['heavy_lock'] * 60, unstick=f'ps -o pid,etime,stat,args -p {rec["pid"]}; if it is stuck: kill {rec["pid"]}')]


def check_paid_lock(c):
    lock = c['paid_dir'] / 'paid.lock'
    if not lock.exists(): return []
    with open(lock) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); fcntl.flock(f, fcntl.LOCK_UN); return []      # free: the line left in the file means nothing
        except BlockingIOError: line = f.read().strip()
    m = re.match(r'pid (\d+) .* since (\S+)$', line)
    if not m: return [unknown('paid-lock', f'held, holder line not readable: {line[:80]!r}')]
    pid, idle, lim = int(m.group(1)), c['now'] - ts(m.group(2)), c['cfg']['paid_lock'] * 60
    dead = not os.path.exists(f'/proc/{pid}')
    return [item('paid-lock', pid, f'paid-job lock held: {line[:120]}' + (' (that pid is gone: a child of it still holds the file)' if dead else ''), idle, lim,
                 stalled=dead or idle > lim, unstick=f'fuser -v {lock}; if the holder is stuck: kill <that pid> (its records are saved)')]


# ---------- CPU ----------
def top_processes(n=5, sample_s=1.0, proc=pathlib.Path('/proc')):
    """the busiest processes over one second -> ['pid 12 95% python3 x.py', ...]"""
    def ticks():
        got = {}
        for d in proc.iterdir():
            if d.name.isdigit():
                with contextlib.suppress(OSError, IndexError):
                    f = (d / 'stat').read_text().rsplit(')', 1)[1].split(); got[d.name] = int(f[11]) + int(f[12])
        return got
    a = ticks(); time.sleep(sample_s); b = ticks(); hz = os.sysconf('SC_CLK_TCK'); out = []
    for pid, t in sorted(b.items(), key=lambda kv: -(kv[1] - a.get(kv[0], kv[1])))[:n]:
        with contextlib.suppress(OSError):
            args = (proc / pid / 'cmdline').read_bytes().decode(errors='replace').replace('\0', ' ').strip()
            out.append(f'pid {pid} {100 * (t - a.get(pid, t)) / hz / sample_s:.0f}% {args[:100]}')
    return out


def check_cpu(c):
    (one, five, fifteen), cpus = c['load'](), c['cpus']
    lim = c['cfg']['load_per_cpu'] * cpus
    if min(five, fifteen) <= lim: return []
    return [item('cpu', 'load', f'load {one:.1f} / {five:.1f} / {fifteen:.1f} on {cpus} CPUs (limit {lim:g}): local work is queueing. Busiest: ' + '; '.join(c['top']()), None, None, stalled=True,
                 unstick='stop only what you started; move heavy work off this machine: python3 pipeline/cloud_checks.py suite --commit <sha>')]


# ---------- disk and scratch folders ----------
def used_paths(proc=pathlib.Path('/proc')):
    """every path a live process stands in, holds open, maps, or names on its command line or environment -> (set, False when some process could not be read)"""
    used, sure = set(), True
    for d in proc.iterdir():
        if not d.name.isdigit(): continue
        try:
            links = [d / 'cwd', d / 'exe', d / 'root', *(d / 'fd').iterdir()]
            text = [(d / n).read_bytes().decode(errors='replace') for n in ('cmdline', 'environ', 'maps')]
        except (FileNotFoundError, ProcessLookupError): continue      # it has just ended
        except OSError:
            sure = sure and d.name == '1'      # the sandbox's init refuses even root; it holds nothing in /tmp
            continue
        for l in links:
            with contextlib.suppress(OSError): used.add(os.readlink(l))
        for t in text: used.update(re.findall(r'/[^\0\s:=\'"]+', t))
    return used, sure


def in_use(folder, used): return any(u == folder or u.startswith(folder + '/') for u in used)


def outside(folder, base, ref):
    """True when a git link or remote url points at something that is not inside `folder`"""
    if '://' in ref or re.match(r'[\w.-]+@', ref): return True
    return not (os.path.realpath(os.path.join(base, ref)) + '/').startswith(os.path.realpath(folder) + '/')


def look(folder):
    """one walk, no links followed -> (bytes, newest mtime, why it must be kept or '')"""
    size, newest, keep = 0, os.lstat(folder).st_mtime, ''
    def fail(e): nonlocal keep; keep = keep or 'part of it cannot be read'
    for base, dirs, files in os.walk(folder, onerror=fail):
        if 'WORK' in dirs: keep = keep or 'holds a WORK/ folder'
        for n in dirs + files:
            try: st = os.lstat(os.path.join(base, n))
            except OSError: continue
            size += st.st_blocks * 512; newest = max(newest, st.st_mtime)
        try:
            if '.git' in files:      # a linked worktree
                ref = pathlib.Path(base, '.git').read_text().partition('gitdir:')[2].strip()
                if outside(folder, base, ref): keep = keep or 'a git worktree of a repo outside it'
            if '.git' in dirs:
                cfg = pathlib.Path(base, '.git/config')
                urls = re.findall(r'(?m)^\s*url\s*=\s*(\S+)', cfg.read_text()) if cfg.exists() else []
                if any(outside(folder, base, u) for u in urls): keep = keep or 'a clone of a repo outside it (it may hold unpushed work)'
        except OSError: keep = keep or 'its git files cannot be read'
    return size, newest, keep


def scan_tmp(c):
    """-> [(path, bytes, idle seconds, 'free' | why it is kept)] for every folder in /tmp older than the age limit that no process uses"""
    used, sure = c['used']()
    out = []
    for f in sorted(c['tmp'].iterdir()):
        if f.is_symlink() or not f.is_dir() or in_use(str(f), used): continue
        size, newest, keep = look(str(f))
        idle = c['now'] - newest
        if idle < c['cfg']['scratch_age_h'] * 3600: continue
        if not any(re.fullmatch(p, f.name) for p in c['cfg']['scratch_patterns']): keep = keep or 'its name is not a known scratch pattern'
        if not sure: keep = keep or 'some process could not be inspected'
        out.append((f, size, idle, keep or 'free'))
    return out


def check_disk(c):
    """under the floor no heavy job or repo check starts, so every push is refused (seen 23 Dec 2026)"""
    free, warn, low = c['free_gb'](), c['cfg']['disk_warn_gb'], c['cfg']['disk_stall_gb']
    if free >= warn: return []
    out = [item('disk', c['tmp'], f'{free:.1f} GB free on the disk of {c["tmp"]} (warn under {warn} GB, stalled under {low} GB; pre-push refuses under 6)', None, None, stalled=free < low,
                unstick=f'du -xsh {c["tmp"]}/* 2>/dev/null | sort -h | tail; delete only what you made (or: python3 scripts/media_prune.py clean)')]
    found = scan_tmp(c)
    gone = [x for x in found if x[3] == 'free']
    gb = lambda rows: sum(x[1] for x in rows) / 1e9
    biggest = lambda rows, n: '; '.join(f'{x[0]} {x[1] / 1e9:.2f} GB' + ('' if x[3] == 'free' else f' ({x[3]})') for x in sorted(rows, key=lambda x: -x[1])[:n])
    if gone:
        def fix():
            used, sure = c['used']()      # again, at the moment of deleting
            if not sure: return 'left alone: some process could not be inspected'
            n = freed = 0
            for f, size, _, _ in gone:
                if f.is_symlink() or not f.is_dir() or in_use(str(f), used): continue
                shutil.rmtree(f, ignore_errors=True)
                if not f.exists(): n += 1; freed += size
            return f'deleted {n} unused scratch folders, {freed / 1e9:.2f} GB'
        out.append(item('scratch', c['tmp'], f'{len(gone)} unused scratch folders, {gb(gone):.2f} GB, safe to delete; largest: {biggest(gone, 5)}', None, None, stalled=free < low,
                        unstick='python3 scripts/stall.py check --fix', fix=fix))
    kept = [x for x in found if x[3] != 'free']
    if kept:
        out.append(item('scratch', 'kept', f'{len(kept)} old unused folders NOT deleted by --fix, {gb(kept):.2f} GB; largest: {biggest(kept, 8)}', None, None, stalled=False,
                        note='look at each; delete only what you made'))
    return out


# ---------- the shared local queue (/home/claude/slot.sh) ----------
def check_slots(c):
    """slot<N>.who holds "pid start-epoch command" while slot<N>.lock is locked"""
    out = []
    for who in sorted(c['slots'].glob('slot*.who')):
        lock = who.with_suffix('.lock')
        if not lock.exists(): continue
        with open(lock) as f:
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); fcntl.flock(f, fcntl.LOCK_UN); continue      # free
            except BlockingIOError: pass
        try: pid, t0, cmd = (who.read_text().strip().split(' ', 2) + [''])[:3]; pid, t0 = int(pid), int(t0)
        except ValueError: continue      # just taken, the line is not written yet
        lim = c['cfg']['slot_limit_s']
        with contextlib.suppress(OSError, ValueError):
            env = pathlib.Path(f'/proc/{pid}/environ').read_bytes().split(b'\0')
            lim = next((int(e[13:]) for e in env if e.startswith(b'SLOT_TIMEOUT=')), lim)
        dead = not os.path.exists(f'/proc/{pid}')
        out.append(item('slot', who.stem, f'{who.stem} held by pid {pid}: {cmd[:120]}' + (' (slot.sh is gone; a child of it still holds the slot)' if dead else ''), c['now'] - t0, lim,
                        stalled=dead or c['now'] - t0 > lim + 60, unstick=f'fuser -v {lock}; if it is yours and stuck: kill <that pid>'))
    return out


# ---------- 7 step files ----------
def check_steps(c):
    import watchdog
    out = []
    for work in c['works']:
        for f in sorted((work / 'steps').glob('*.json')):
            try: d = json.loads(f.read_text()); pid, lim, last, name = int(d['pid']), int(d['limit_s']), float(d['last_progress']), d['name']
            except (ValueError, KeyError, TypeError): out.append(unknown('step', f'{f} is not readable')); continue
            if d.get('log') and os.path.isfile(d['log']): last = max(last, os.path.getmtime(d['log']))
            dead = d.get('boot_id') != watchdog.boot_id() or not watchdog.alive(pid)
            out.append(item('step', name, f'step {name} pid {pid} ({f})' + (' DIED without saying done' if dead else ''), c['now'] - last, lim, stalled=dead or c['now'] - last > lim,
                            unstick=f'after looking: python3 scripts/step_beat.py done {name} --work {work}' if dead else d.get('unstick') or f'kill {pid}'))
    return out


# ---------- run ----------
def git_out(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def repo_slug():
    if os.environ.get('GITHUB_REPOSITORY'): return os.environ['GITHUB_REPOSITORY']
    return re.sub(r'^.*github\.com[:/]|\.git$', '', git_out('remote', 'get-url', 'origin'))


def context(github_only=False, repo=None):
    c = dict(cfg=limits(), now=time.time(), gh=gh_call, repo=repo or repo_slug(), own_run=os.environ.get('GITHUB_RUN_ID'), procs=None, hf=None)
    if github_only: return c
    import heavylock
    common = pathlib.Path(git_out('rev-parse', '--git-common-dir')); common = common if common.is_absolute() else ROOT / common
    works = [pathlib.Path(l[9:]) / 'WORK' for l in git_out('worktree', 'list', '--porcelain').splitlines() if l.startswith('worktree ')]
    c.update(store=common / 'agents', paid_dir=common / 'ys_paid_runs', heavy=heavylock.path(), works=works or [ROOT / 'WORK'], slots=pathlib.Path('/tmp/ys_slots'),
             tmp=pathlib.Path('/tmp'), used=used_paths, load=os.getloadavg, cpus=os.cpu_count() or 1, top=top_processes, free_gb=lambda: __import__('diskcheck').free_gb('/tmp'))
    try:
        from huggingface_hub import HfApi
        c['hf'] = HfApi()
    except Exception: pass
    return c


LOCAL = [('processes', check_processes), ('ship queue', check_ship_queue), ('agent leases', check_leases), ('paid jobs', check_paid),
         ('heavy lock', check_heavy_lock), ('paid lock', check_paid_lock), ('cpu', check_cpu), ('disk', check_disk), ('slots', check_slots), ('steps', check_steps)]


def collect(c, github_only=False, fix=False):
    out = []
    if not github_only and c.get('procs') is None:
        try: c['procs'] = read_procs()
        except Exception as e: out.append(unknown('processes', f'{type(e).__name__}: {e}'))
    for name, fn in [('github', check_github)] + ([] if github_only else LOCAL):
        try: out += fn(c)
        except (Exception, SystemExit) as e: out.append(unknown(name, f'{type(e).__name__}: {str(e)[:200]}'))      # one broken source never hides the others
    for i in out:
        act = i.pop('_fix')
        if not (fix and act): continue
        try:
            got = act()
            if got.startswith(('left alone', 'not booked')): i['note'] = got
            else: i['fixed'] = got
        except (Exception, SystemExit) as e: i['note'] = f'fix failed ({type(e).__name__}: {str(e)[:200]})'
    return out


def code(items, new_within=None):
    bad = [i for i in items if i['stalled'] and not i['fixed'] and (new_within is None or i['over_s'] <= new_within * 60)]
    return 1 if bad else 2 if any(i['unknown'] for i in items) else 0


def show(items, everything=False):
    for i in sorted(items, key=lambda i: (not i['stalled'], not i['unknown'])):
        if not (i['stalled'] or i['unknown'] or everything or i['kind'] in ('ci-failed', 'ci-job', 'process', 'cpu', 'disk', 'scratch', 'slot')): continue
        tag = 'FIXED  ' if i['fixed'] else 'STALLED' if i['stalled'] else 'UNKNOWN' if i['unknown'] else 'WARN   ' if i['kind'] == 'disk' else 'ok     '
        idle = '' if i['idle_s'] is None else f' | no progress {i["idle_s"] / 60:.0f} min' + ('' if i['limit_s'] is None else f' (limit {i["limit_s"] / 60:.0f})')
        print(f'{tag} {i["kind"]}: {i["what"]}{idle}')
        if i['note']: print(f'        note: {i["note"]}')
        if i['fixed']: print(f'        done: {i["fixed"]}')
        elif i['unstick']: print(f'        unstick: {i["unstick"]}')
    n = sum(i['stalled'] and not i['fixed'] for i in items)
    print(f'stall check: {len(items)} items, {n} stalled, {sum(bool(i["fixed"]) for i in items)} fixed, {sum(i["unknown"] for i in items)} not checkable')


def main(argv, c=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=('check',)); ap.add_argument('--fix', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--github', action='store_true'); ap.add_argument('--repo'); ap.add_argument('--new-within', type=int); ap.add_argument('--all', action='store_true')
    o = ap.parse_args(argv)
    c = c or context(o.github, o.repo)
    items = collect(c, o.github, o.fix)
    if o.json: print(json.dumps(items, indent=1))
    else: show(items, o.all)
    return code(items, o.new_within)


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

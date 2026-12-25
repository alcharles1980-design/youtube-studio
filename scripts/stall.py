#!/usr/bin/env python3
"""stall.py: find long-running work that has stopped moving, and say how to unstick it (Albert, 23 Dec 2026; docs/STALLS.md).

  python3 scripts/stall.py check [--fix] [--json] [--github] [--repo OWNER/NAME] [--new-within MIN] [--all]
  python3 scripts/stall.py watch [--start]      the local loop: a report-only check every few minutes, written beside .git (never --fix, no tracked file)
  python3 scripts/stall.py latest               what the loop last saw, or that no loop is running

Looks at: GitHub runs and pull requests, local ship / push / check / render processes, CPU load, the ship queue, agent leases, paid Hugging Face jobs,
the heavy and paid-job locks, the shared local queue, free disk, and step files (scripts/step_beat.py). Limits: ops/stall_limits.yaml.
Exit: 0 nothing stalled, 1 something is, 2 nothing found stalled but a source could not be read (never taken as fine).
--fix does ONLY this: re-run a failed CI run whose failure was in setup (once: first attempt only; never a cancelled run) and free the ship queue
or heavy lock of a dead process (not a cut-off ship that still holds its turn for --resume). It never deletes a file other than those two lock
records, writes no tracked file, never kills a process it did not start, launches a paid job or merges. Old scratch folders in /tmp are only LISTED, with no delete command. --github: the GitHub checks only (the scheduled workflow). --new-within MIN: exit 1 only for stalls that
crossed their limit in the last MIN minutes (so a schedule does not alert for ever). --all also prints the items that are fine.
A local check also starts the watch loop when none is running (not in CI, not in a clone under /tmp; STALL_WATCH=0 stops that)."""
import argparse, contextlib, datetime, fcntl, hashlib, json, os, pathlib, re, shlex, signal, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('scripts', 'pipeline', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / _d))
CHECK_NAME = 'validate-agent-team'      # the only workflow whose failed jobs --fix re-runs
SETUP_LOG = re.compile(r'repo_ci: setup')
TESTS_STARTED = re.compile(r'repo_ci: (?!setup|FAIL)\S')
SETUP_STEP = re.compile(r'^(Set up job$|Initialize containers|Run actions/(checkout|cache|setup)|Run sudo apt-get)')
MEDIA = {'.mp4', '.mov', '.mkv', '.webm', '.wav', '.mp3', '.flac', '.m4a', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.bin', '.onnx', '.pt', '.safetensors'}
SKIP_CI = re.compile(r'\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|(?m:^skip-checks: *true)')      # GitHub starts no run for such a head, on purpose
RENDER = {'cloud_tail.py', 'render_video.py', 'cloud_render.py', 'prefilm.py', 'chunks.py', 'shoot.py', 'pictures_pack.py', 'final_check.py', 'render_fg.sh'}


def limits(path=None):
    import yaml
    return yaml.safe_load((path or ROOT / 'ops/stall_limits.yaml').read_text())


# Text from GitHub, the hub, a file name, a state file or a process title is DATA. It is printed with control characters removed (item), and it
# reaches a command only quoted (q) or after matching what it must look like (num, like).
def clean(x): return re.sub(r'[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]', ' ', str(x))


def q(x): return shlex.quote(clean(x))


def num(x): return int(x)      # an id that is not a number raises: that source is then UNKNOWN


def like(pattern, x):
    if not re.fullmatch(pattern, str(x)): raise ValueError(f'unexpected value {str(x)[:60]!r}')
    return str(x)


BRANCH = r'[A-Za-z0-9_][A-Za-z0-9._/+-]*'
SHA = r'[0-9a-fA-F]{6,64}'
REPO = r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+'


def item(kind, ident, what, idle_s, limit_s, stalled=None, unstick='', fix=None, note='', unknown=False, pending=False):
    if idle_s is not None and idle_s < -600:      # a time well in the future would never go stale: say so
        idle_s, stalled, unknown, note = None, False, True, f'its time is {-idle_s / 60:.0f} min in the future: its age cannot be judged'
    if idle_s is not None: idle_s = max(0, idle_s)      # GitHub's clock can be a few seconds ahead of this one
    if stalled is None: stalled = idle_s is not None and idle_s > limit_s
    over = max(0, idle_s - limit_s) if idle_s is not None and limit_s is not None else 0
    ident, what, unstick, note = clean(ident), clean(what), clean(unstick), clean(note)
    return dict(kind=kind, id=str(ident), what=what, idle_s=None if idle_s is None else round(idle_s), limit_s=limit_s, stalled=bool(stalled),
                over_s=round(over), unstick=unstick if stalled else '', note=note, unknown=unknown, pending=pending, fixed='', _fix=fix if stalled else None)


def unknown(kind, why, pending=False):
    """pending: read, but GitHub has not computed the answer yet; it becomes a stall by its own time limit. Everything else unknown is never green."""
    return item(kind, '-', 'could not be checked', None, None, stalled=False, note=why, unknown=True, pending=pending)


def ts(s):
    """GitHub's UTC time string -> epoch seconds"""
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


# ---------- 1 GitHub ----------
def gh_call(path, method='GET', raw=False, waits=(2, 5)):
    """a read is tried again (one bad answer is common); a POST is sent once"""
    for wait in (*(waits if method == 'GET' else ()), None):
        r = subprocess.run(['gh', 'api', '-X', method, path], capture_output=True, text=True, errors='replace', timeout=45)
        bad = f'{r.stderr.strip()[:200]}' if r.returncode else 'an empty answer' if method == 'GET' and not r.stdout.strip() else ''      # empty is never read as "nothing there"
        if not bad: return r.stdout if raw else json.loads(r.stdout or '{}')
        if wait is None: raise RuntimeError(f'gh api {path.split("?")[0]}: {bad}')
        time.sleep(wait)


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
        log = gh(f'repos/{repo}/actions/jobs/{num(j["id"])}/logs', raw=True)      # the repo's tests step holds its own setup: only the log tells
        if not log.strip(): raise RuntimeError(f'the log of job {num(j["id"])} is empty')
        if not SETUP_LOG.search(log) or TESTS_STARTED.search(log): return False
    return True


def suite_instead(c, sha):
    """what to do about a queued run: the suite on Hugging Face. That command LAUNCHES, so it is not printed when a suite for this commit is already open"""
    recs, unread = [], False
    for f in sorted(c['paid_dir'].glob('*.json')) if c.get('paid_dir') else []:      # none on GitHub's own runner
        try:
            r = json.loads(f.read_text()); items = r['items'] if r['kind'] == 'check' else ['000000:-']
            if not (isinstance(r['state'], str) and isinstance(r['kind'], str) and isinstance(items, list) and items and isinstance(items[0], str) and re.fullmatch(SHA + ':.+', items[0])): raise ValueError('a field')
            recs.append(r)
        except (ValueError, KeyError, TypeError, OSError): unread = True
    def of_this(r):      # a record holds the first 12 characters of the commit, GitHub sends all 40
        short, _, check = str((r.get('items') or [''])[0]).partition(':')
        return (check == 'suite' or check.startswith('suite-')) and bool(re.fullmatch(SHA, short)) and sha.startswith(short)
    mine = [r for r in recs if r['kind'] == 'check' and r['state'] == 'open' and of_this(r)]
    if mine:
        cmds = [collect_command(r, c.get('hf'), recs) for r in mine]
        got = next((x for x in cmds if x.startswith('cd ')), None)
        return 'a suite for this commit is already running: ' + (f'collect it with {got}' if got else cmds[0])
    if unread: return 'a paid run record cannot be read, so no launch command here: look first with python3 pipeline/paidjob.py status'
    return f'if no suite runs for this commit yet (python3 pipeline/paidjob.py status), this LAUNCHES paid jobs: python3 pipeline/cloud_checks.py suite --commit {sha}'


def check_github(c):
    gh, repo, cfg, now = c['gh'], like(REPO, c['repo']), c['cfg'], c['now']
    out = c.setdefault('found', [])      # collect() keeps these when a later call fails or hangs
    prs = pages(gh, f'repos/{repo}/pulls?state=open')
    main = gh(f'repos/{repo}/actions/runs?branch=main&event=push&per_page=50')['workflow_runs']      # newest first: only the newest of each workflow is judged
    newest = {}
    for r in main: newest.setdefault(('main', r['name']), r)
    # when main last moved: a conflict it causes begins then, not when the pull request was last pushed
    moved = max((ts(r['created_at']) for r in main if r.get('created_at')), default=0)

    def one_pr(p):
        n = num(p['number'])
        for again in (True, True, False):      # GitHub works "mergeable" out after main moves; asking starts it
            pr = gh(f'repos/{repo}/pulls/{n}')
            if pr.get('mergeable_state') != 'unknown' or not again: break
            c['sleep'](2)
        state = pr.get('mergeable_state')
        dirty = state == 'dirty'
        if state == 'unknown':
            since = now - max(ts(pr['updated_at']), moved)
            if since > cfg['mergeable_unknown'] * 60:
                out.append(item('pull-request', f'#{n}', f'GitHub has not said for {since / 60:.0f} min whether it conflicts with main, so a conflict cannot be seen', since, cfg['mergeable_unknown'] * 60,
                                unstick=f'gh pr view {n} -R {repo} --json mergeable,mergeStateStatus   (still UNKNOWN: merge main into its branch, or close and reopen it)'))
            else: out.append(unknown('pull-request', f'#{n}: GitHub has not yet worked out whether it conflicts with main', pending=True))
        if dirty:
            ref = p['head']['ref']
            cmd = (f'git switch {q(ref)} && git fetch origin main && git merge origin/main   (fix the conflict, push)' if re.fullmatch(BRANCH, ref)
                   else f'no command: the branch name has unusual characters, do not paste it. Look at https://github.com/{repo}/pull/{n}')
            out.append(item('pull-request', f'#{n}', f'"{p["title"][:60]}" ({ref}) conflicts with main, so GitHub runs no check for it',
                            now - max(ts(pr['updated_at']), moved), 0, stalled=True, unstick=cmd))
        sha = like(SHA, p['head']['sha'])
        runs = gh(f'repos/{repo}/actions/runs?head_sha={sha}&per_page=100')['workflow_runs']
        for r in runs: newest.setdefault((p['head']['ref'], r['name']), r)
        if dirty or any(r['name'] == CHECK_NAME for r in runs): return
        if SKIP_CI.search(gh(f'repos/{repo}/commits/{sha}')['commit']['message']): return
        out.append(item('ci-missing', f'#{n}', f'no {CHECK_NAME} run for head {sha[:8]}', now - ts(pr['updated_at']), cfg['ci_no_run'] * 60,
                        unstick=f'gh pr view {n} -R {repo} --json mergeable,mergeStateStatus   (then merge main, or close and reopen the pull request)'))

    for p in prs:
        try: one_pr(p)
        except Exception as e: out.append(unknown('pull-request', f'#{p.get("number")}: {type(e).__name__}: {str(e)[:150]}'))
    heads = {'main'} | {p['head']['ref'] for p in prs}
    active = [r for s in ('in_progress', 'queued', 'pending') for r in pages(gh, f'repos/{repo}/actions/runs?status={s}', 'workflow_runs') if r['head_branch'] in heads]
    seen = set()

    def one_run(r):
        rid = num(r['id'])
        if str(rid) == str(c.get('own_run')) or rid in seen: return
        seen.add(rid)
        jobs = pages(gh, f'repos/{repo}/actions/runs/{rid}/jobs', 'jobs')
        queued = suite_instead(c, like(SHA, r['head_sha']))
        if r['status'] != 'in_progress' and not jobs:
            out.append(item('ci-job', rid, f'{r["name"]} run {r["status"]} on {r["head_branch"]} (run {rid})', now - ts(r['created_at']), cfg['ci_queued'] * 60, unstick=queued))
        for j in jobs:
            if j['status'] == 'completed': continue
            name = j['name'].split(' (')[0]
            if j['status'] == 'in_progress':
                idle, lim, state = now - ts(j.get('started_at') or j.get('created_at') or r['created_at']), cfg['ci_job'].get(name, cfg['ci_job']['other']) * 60, 'running'
                cmd = f'gh run cancel {rid} -R {repo} && gh run rerun {rid} --failed -R {repo}   (rerun once the cancel has finished)'
            else: idle, lim, state, cmd = now - ts(j.get('created_at') or r['created_at']), cfg['ci_queued'] * 60, j['status'], queued
            out.append(item('ci-job', j['id'], f'{r["name"]} job "{j["name"]}" {state} on {r["head_branch"]} (run {rid})', idle, lim, unstick=cmd))

    for r in active:
        try: one_run(r)
        except Exception as e: out.append(unknown('ci-job', f'run {r.get("id")}: {type(e).__name__}: {str(e)[:150]}'))
    for (branch, name), r in newest.items():
        if name != CHECK_NAME or r['status'] != 'completed' or r['conclusion'] not in ('failure', 'cancelled', 'timed_out'): continue
        rid = num(r['id'])
        if r['conclusion'] == 'cancelled':      # cancelled on purpose (queued runs are cancelled to free job slots): never started again by itself
            out.append(item('ci-failed', rid, f'{name} on {branch} was cancelled (not re-run)', now - ts(r['updated_at']), None, stalled=False))
            continue
        try: only = setup_only(gh, repo, pages(gh, f'repos/{repo}/actions/runs/{rid}/jobs', 'jobs'))
        except Exception as e:
            out.append(unknown('ci-failed', f'{name} on {branch} (run {rid}) failed and its jobs or log could not be read ({type(e).__name__})')); continue
        if not only:
            out.append(item('ci-failed', rid, f'{name} on {branch} ended {r["conclusion"]} (not a setup failure: a real red, not a stall)', now - ts(r['updated_at']), None, stalled=False))
            continue
        attempt = num(r.get('run_attempt', 1))
        fix = None
        if attempt == 1:
            def fix(rid=rid):
                gh(f'repos/{repo}/actions/runs/{rid}/rerun-failed-jobs', 'POST'); return 're-ran the failed jobs'
        out.append(item('ci-setup-failed', rid, f'{name} on {branch} failed in setup only (attempt {attempt})', now - ts(r['updated_at']), 0, stalled=True,
                        unstick=f'gh run rerun {rid} --failed -R {repo}' if fix else f'gh run view {rid} --log-failed -R {repo}   (already re-run once: find the cause)', fix=fix))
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
        p = dict(pid=int(d.name), ppid=int(stat[1]), argv=argv, cwd='', age_s=max(0, up - int(stat[19]) / hz), log='', log_idle_s=None)
        with contextlib.suppress(OSError): p['cwd'] = os.readlink(d / 'cwd')
        with contextlib.suppress(OSError):
            f = os.readlink(d / 'fd/1')
            if f.startswith('/') and not f.startswith('/dev/') and os.path.isfile(f): p['log'], p['log_idle_s'] = f, max(0, time.time() - os.path.getmtime(f))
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
        push = f'; then push again: {cfg["fast_push"]}' if k in ('git_push', 'pre_push') else ''
        out.append(item('process', p['pid'], what, idle, limit, stalled=over_age or quiet,
                        unstick=(f'tail {q(p["log"])}; ' if p['log'] else '') + f'ps -o pid,etime,stat,args --ppid {p["pid"]}; if it is stuck: kill {p["pid"]}' + push))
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


def holder_gone(lk):
    """True only when the record can be read in full, this boot's id can be read, and that process is seen to be gone. Anything else keeps its turn."""
    import agents
    pid, start, boot = lk.get('pid'), lk.get('pstart'), lk.get('boot')
    return type(pid) is int and pid > 0 and all(isinstance(x, str) and x for x in (start, boot, agents.boot_id())) and agents.pid_start(pid) != start


def check_ship_queue(c):
    import agents
    store, cfg, now = c['store'], c['cfg'], c['now']
    lk = read_json(store / 'ship_lock.json', None)
    if not lk: return []
    pid, tree = num(lk['pid']), q(lk['worktree'])
    who = f'ship queue: {lk["branch"]} from {lk["worktree"]}, phase {lk.get("phase") or "local checks"}, pid {pid}'
    since = now - lk['heartbeat']
    if agents.alive(lk):
        log = next((p for p in c.get('procs') or [] if p['pid'] == lk['pid'] and p['log_idle_s'] is not None), None)
        quiet = bool(log) and log['log_idle_s'] > cfg['log_idle'] * 60
        return [item('ship-queue', lk['branch'], who + f' (alive; last phase change {since / 60:.0f} min ago)', log['log_idle_s'] if quiet else since,
                     (cfg['log_idle'] if quiet else cfg['ship_phase']) * 60, unstick=(f'tail {q(log["log"])}; ' if log else '') + f'if it is stuck: kill {pid}, then in {tree}: bash scripts/ship.sh --resume')]
    if not holder_gone(lk):
        return [unknown('ship-queue', f'{who}: the holder is seen neither alive nor gone (a field of {store / "ship_lock.json"} or the boot id cannot be read), so nothing is freed')]
    if lk.get('phase') in agents.HELD and since < agents.SHIP_HOLD_MIN * 60:
        return [item('ship-queue', lk['branch'], who + ' is DEAD with its pull request open (it keeps its turn for --resume)', since, 0, stalled=True,
                     unstick=f'cd {tree} && bash scripts/ship.sh --resume')]

    def fix():
        with store_lock(store):
            cur = read_json(store / 'ship_lock.json', None)
            if not cur or (cur['pid'], cur.get('pstart')) != (lk['pid'], lk.get('pstart')) or agents.alive(cur) or not holder_gone(cur): return 'left alone: the queue changed meanwhile'
            (store / 'ship_lock.json').unlink()
            with open(store / 'log.jsonl', 'a') as f:
                f.write(json.dumps({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'event': 'ship-lock-freed-dead', 'by': 'stall.py', 'lock': lk}) + '\n')
        return 'ship queue freed'
    return [item('ship-queue', lk['branch'], who + ' is DEAD and still holds the queue', since, 0, stalled=True,
                 unstick='python3 scripts/agents.py ship-release --force "holder process is dead"', fix=fix)]


def other_boot(a):
    """True only when both this boot's id and the record's can be read and they differ"""
    import agents
    here, then = agents.boot_id(), a.get('boot')
    return bool(here) and isinstance(then, str) and bool(then) and then != here


def fresh_worker(c, live, out):
    """True when no agent can have survived: the machine rebooted, or the oldest Claude worker process started after every agent's last heartbeat"""
    import agents
    if all(other_boot(a) for a in live.values()): return True
    ages = [p['age_s'] for p in c.get('procs') or [] if os.path.basename(p['argv'][0]) == 'claude']
    if not ages:
        out.append(unknown('restart', 'every agent is silent and no worker process can be found, so a restart can be neither named nor ruled out'))
        return False
    return c['now'] - max(ages) > max(a['heartbeat'] for a in live.values())


def check_leases(c):
    import agents
    reg = read_json(c['store'] / 'agents_live.json', {'agents': {}})
    out = []
    for i, a in sorted(reg['agents'].items()):
        if a.get('done'): continue
        idle = c['now'] - a['heartbeat']; rebooted = other_boot(a); lim = c['cfg']['lease_heartbeat'] * 60
        out.append(item('agent', i, f'{a["role"]} {i} on {a["branch"]} ({a["worktree"]})' + (' STALE: the machine restarted since its last heartbeat' if rebooted else ''),
                        idle, lim, stalled=rebooted or idle > lim,
                        unstick=f'if it still works: python3 scripts/agents.py heartbeat {q(i)}   else: python3 scripts/agents.py done {q(i)} --force "agent stopped, not coming back"'))
    # a restart stops EVERY agent and starts a new worker. Quiet alone is normal work (long waits): one agent, or some beside a live one, is never a restart
    live = {i: a for i, a in reg['agents'].items() if not a.get('done')}
    silent = [o for o in out if (o['idle_s'] or 0) > c['cfg']['restart_silent_min'] * 60 or 'restarted' in o['what']]
    if len(silent) > 1 and len(silent) == len(out) and fresh_worker(c, live, out):
        ids = ', '.join(q(o['id']) for o in silent)
        out.append(item('restart', 'agents', f'{len(silent)} agents went silent together (the sign of a restart): ' + '; '.join(f'{o["id"]} {(o["idle_s"] or 0) / 60:.0f} min' for o in silent),
                        None, None, stalled=True, unstick=f'check each has stopped, then resume each by its id (SendMessage, from the main chat): {ids}'))
    return out


# ---------- 5 paid jobs ----------
def collect_command(r, api=None, recs=()):
    """A command ONLY when it cannot launch: every job of that exact check has its own OPEN record with a job id (cloud_checks then adopts, and its
    open-run rule refuses a second launch even if the code changed since). Anything else: no command. Never `abandon`: that gives up paid results."""
    root = r.get('root')
    none = f'no command from here: collect with the SAME command you launched (in {q(root)}). Do not abandon it: that gives up its results'
    sha, _, check = str((r.get('items') or [''])[0]).partition(':')
    held = lambda x: x.get('kind') == 'check' and x.get('state') == 'open' and x.get('job_id') and x.get('root') == root
    if not (held(r) and re.fullmatch(SHA, sha)): return none
    cmd = f'cd {q(root)} && YS_PAID_JOBS=off python3 pipeline/cloud_checks.py'      # the off switch: it can still adopt and collect, it cannot launch
    m = re.fullmatch(r'suite-\d+of(\d+)', check)
    if m:
        n = int(m.group(1))
        have = {i for x in recs if held(x) for i in x.get('items') or []}
        missing = [i for i in range(1, n + 1) if f'{sha}:suite-{i}of{n}' not in have]
        return none if missing else f'{cmd} suite --commit {sha} --shards {n}'
    m = re.fullmatch(r'pictures-([\w.-]+)', check)
    if m: return f'{cmd} pictures content/{m.group(1)} --commit {sha}'
    if check.startswith('tests-'):      # the file names are only in what the job was sent
        with contextlib.suppress(Exception):
            files = json.loads(api.inspect_job(job_id=r['job_id']).environment['SPEC'])['files']
            if all(re.fullmatch(r'tests/\w+\.py', f) for f in files) and check == 'tests-' + hashlib.sha256('\n'.join(files).encode()).hexdigest()[:8]:
                return f'{cmd} tests {" ".join(files)} --commit {sha}'
    return none


def check_paid(c):
    """report only: the cost row is a tracked file, so booking is paidjob.py's own command, run by a person or an agent"""
    import paidjob
    cfg, now, api = c['cfg'], c['now'], c['hf']
    out, known, recs = c.setdefault('found', []), set(), []
    for f in sorted(c['paid_dir'].glob('*.json')):
        try: r = json.loads(f.read_text()); r['tag'], r['state'], ts(r['created']), r['timeout'] + 0; r['state'] + '', r['kind'] + ''
        except (ValueError, KeyError, TypeError, OSError, AttributeError):
            out.append(item('paid-job', f.stem, f'the run record {f} is damaged: it may name a running job', 1, 0, stalled=True, unstick=f'cat {q(f)}; look at the Hugging Face jobs: it may name a running job, so it is kept'))
        else: recs.append(r)
    for r in recs:
        if r.get('job_id'): known.add(r['job_id'])
        if r['state'] != 'open' and r.get('actual_written') is True: continue
        tag, age = r['tag'], max(0, now - ts(r['created']))
        what = f'run {tag} ({r["kind"]}, job {r.get("job_id")})'
        abandon = f'python3 pipeline/paidjob.py status; to give it up: python3 pipeline/paidjob.py abandon {q(tag)}'
        if r['kind'] in paidjob.ODD_ANSWER_KINDS: abandon = f'python3 pipeline/paidjob.py status; once its job has ended or is gone: python3 pipeline/paidjob.py abandon {q(tag)} (it cancels nothing that is running)'
        if not r.get('job_id'):
            out.append(item('paid-job', tag, what + ': open, no job id (a launch that was cut off)', age, cfg['paid_grace'] * 60, unstick=abandon)); continue
        if api is None: out.append(unknown('paid-job', f'{tag}: no Hugging Face client')); continue
        said = paidjob.inspect_stage(api, r['job_id'])
        stage = paidjob.stage_answer(r, said)      # the one rule: for some kinds one error or an early 404 is no answer, never "the job is gone"
        if stage == 'UNKNOWN' or (stage != said and stage not in paidjob.TERMINAL): out.append(unknown('paid-job', f'{tag}: the hub gave no answer about job {r["job_id"]} ({said})')); continue
        if stage not in paidjob.TERMINAL:
            out.append(item('paid-job', tag, what + f': {stage}, launched {age / 60:.0f} min ago, timeout {r["timeout"] / 60:.0f} min', age, r['timeout'] + cfg['paid_grace'] * 60, unstick=abandon)); out[-1]['billing'] = True; continue
        ended = None
        with contextlib.suppress(Exception): ended = api.inspect_job(job_id=r['job_id']).finished_at.timestamp()
        idle = now - ended if ended else age
        if stage == 'DELETED':
            out.append(item('paid-job', tag, what + ': the job is gone from the hub and the record is open or unbooked', idle, 0, stalled=True, unstick=abandon)); continue
        if r.get('actual_written') is not True:
            out.append(item('paid-job', tag, what + f': {stage} but its cost is not booked', idle, 0, stalled=True,
                            unstick='python3 pipeline/paidjob.py reconcile   (writes the row into sessions/costs.csv of the worktree that launched it)'))
        if r['state'] == 'open' and stage == 'COMPLETED' and r.get('fetches', True):
            out.append(item('paid-job', tag, what + ': finished, results not collected', idle, cfg['paid_collect'] * 60, unstick=collect_command(r, api, recs)))
    if api is None: out.append(unknown('hub-job', 'no Hugging Face client (huggingface_hub): running jobs were not listed')); return out
    try:
        for j in api.list_jobs(status='RUNNING'):
            if j.id in known: continue
            if not getattr(j, 'created_at', None): out.append(unknown('hub-job', f'running job {j.id} has no start time')); continue
            jid = q(j.id)
            tail = (getattr(j, 'labels', None) or {}).get('stage') in paidjob.ODD_ANSWER_KINDS      # its job ends by its own timeout, and a render on another machine may be waiting for it
            out.append(item('hub-job', j.id, f'Hugging Face job {j.id} RUNNING with no record in this clone', now - j.created_at.timestamp(), cfg['hub_orphan'] * 60,
                            unstick=f'hf jobs logs {jid}; it ends by itself at its timeout' if tail else f'hf jobs logs {jid}; if it is stuck: hf jobs cancel {jid}'))
    except Exception as e: out.append(unknown('hub-job', f'the hub job list could not be read ({type(e).__name__})'))
    return out


# ---------- 6 locks ----------
def heavy_record(t):
    """the lock record with every field of its type, else ValueError / KeyError / TypeError: what cannot be read is kept"""
    r = json.loads(t)
    if any(isinstance(r[k], bool) or int(r[k]) <= 0 for k in ('pid', 'start')): raise ValueError('pid or start')
    r = dict(r, pid=int(r['pid']), start=int(r['start']), boot=str(r['boot']), name=str(r['name']))
    child = r.get('child')
    if child is not None:
        if not (isinstance(child, list) and len(child) == 2): raise ValueError('child')
        r['child'] = [int(child[0]), int(child[1])]
    return r


def check_heavy_lock(c):
    import heavylock
    lock = c['heavy']
    try: t = lock.read_text()
    except FileNotFoundError: return []
    try: rec = heavy_record(t)
    except (ValueError, KeyError, TypeError):
        return [item('heavy-lock', lock, 'the heavy lock cannot be read, so every heavy job is refused', 1, 0, stalled=True, unstick=f'cat {q(lock)}; ps -p <the pid in it>; the lock stays while that pid lives')]
    def dead(r):      # stale by the lock's own rule AND the holder is seen gone: with an unreadable boot id that rule calls a live holder stale
        now_pid = heavylock.stat_of(r['pid'])
        return heavylock.stale(r) and (now_pid is None or now_pid[0] == 'Z' or now_pid[2] != r['start']) and not heavylock.children_alive(r)
    if dead(rec):
        def fix():
            with heavylock._guard(lock):
                try: cur = heavy_record(lock.read_text())
                except (OSError, ValueError, KeyError, TypeError): cur = None
                if not cur or not dead(cur): return 'left alone: the lock changed meanwhile'
                lock.unlink()
            return 'heavy lock freed'
        return [item('heavy-lock', rec['pid'], f'heavy lock of "{rec["name"]}" held by a dead process', 1, 0, stalled=True, unstick='python3 scripts/stall.py check --fix', fix=fix)]
    s = heavylock.stat_of(rec['pid'])
    age = float(pathlib.Path('/proc/uptime').read_text().split()[0]) - s[2] / os.sysconf('SC_CLK_TCK') if s else None
    return [item('heavy-lock', rec['pid'], f'heavy lock held by "{rec["name"]}" (pid {rec["pid"]})', age, c['cfg']['heavy_lock'] * 60, unstick=f'ps -o pid,etime,stat,args -p {num(rec["pid"])}; if it is stuck: kill {num(rec["pid"])}')]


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
                 stalled=dead or idle > lim, unstick=f'fuser -v {q(lock)}; if the holder is stuck: kill <that pid> (its records are saved)')]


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


def changed(st): return max(st.st_mtime, st.st_ctime)      # cp -a, rsync -a and tar keep old mtimes: ctime says when it arrived


def look(folder):
    """one walk, no links followed -> (bytes, newest change, holds media, why it is not ordinary scratch or '')"""
    size, newest, media, keep = 0, changed(os.lstat(folder)), False, ''
    def fail(e): nonlocal keep; keep = keep or 'part of it cannot be read'
    for base, dirs, files in os.walk(folder, onerror=fail):
        if 'WORK' in dirs: keep = keep or 'holds a WORK/ folder'
        for n in dirs + files:
            try: st = os.lstat(os.path.join(base, n))
            except OSError: continue
            size += st.st_blocks * 512; newest = max(newest, changed(st))
            media = media or os.path.splitext(n)[1].lower() in MEDIA
        try:
            if '.git' in files:      # a linked worktree
                ref = pathlib.Path(base, '.git').read_text().partition('gitdir:')[2].strip()
                if outside(folder, base, ref): keep = keep or 'a git worktree of a repo outside it'
            if '.git' in dirs or ('HEAD' in files and 'config' in files and 'objects' in dirs):      # a clone, or a bare one
                cfg = pathlib.Path(base, '.git/config' if '.git' in dirs else 'config')
                urls = re.findall(r'(?m)^\s*url\s*=\s*(\S+)', cfg.read_text()) if cfg.exists() else []
                if any(outside(folder, base, u) for u in urls): keep = keep or 'a clone of a repo outside it (it may hold unpushed work)'
        except (OSError, UnicodeDecodeError): keep = keep or 'its git files cannot be read'
    return size, newest, media, keep


def scan_tmp(c):
    """-> [(path, bytes, idle seconds, holds media, why it is not ordinary scratch or '')]: folders in /tmp unchanged for the age limit that no process uses"""
    used, sure = c['used']()
    out = []
    for f in sorted(c['tmp'].iterdir()):
        if f.is_symlink() or not f.is_dir() or in_use(str(f), used): continue
        size, newest, media, keep = look(str(f))
        idle = c['now'] - newest
        if idle < c['cfg']['scratch_age_h'] * 3600: continue
        if not sure: keep = keep or 'some process could not be inspected'
        out.append((f, size, max(0, idle), media, keep))
    return out


def check_disk(c):
    """under 6 GB no heavy job or full repo check starts (seen 23 Dec 2026); a push needs only NEED_MB of .githooks/pre-push. NOTHING here deletes: it lists."""
    free, warn, low = c['free_gb'](), c['cfg']['disk_warn_gb'], c['cfg']['disk_stall_gb']
    if free >= warn: return []
    out = [item('disk', c['tmp'], f'{free:.1f} GB free on the disk of {c["tmp"]} (warn under {warn} GB, stalled under {low} GB; heavy jobs and the full repo check refuse under 6, a push under 0.5)', None, None, stalled=free < low,
                unstick=f'du -xsh {q(c["tmp"])}/* 2>/dev/null | sort -h | tail; remove only what you made yourself')]
    found = sorted(scan_tmp(c), key=lambda x: -x[1])
    top = found[:c['cfg']['scratch_list_n']]
    for f, size, idle, media, keep in top:
        why = f'no process stands in it, has a file of it open or names its path; nothing changed for {idle / 3600:.1f} h'
        if media: note = 'holds media: never auto-delete. Delete only when the same bytes are on the Hugging Face dataset' + (f'. Also: {keep}' if keep else '')
        elif keep: note = f'look first, delete only what you made: {keep}'
        else: note = 'looks unused. Look before touching it: only its maker removes it (no command is printed)'
        out.append(item('scratch', f, f'{f}  {size / 1e9:.2f} GB; {why}', None, None, stalled=False, note=note))
    if len(found) > len(top):
        out.append(item('scratch', 'rest', f'{len(found) - len(top)} more old unused folders, {sum(x[1] for x in found[len(top):]) / 1e9:.2f} GB, not listed (scratch_list_n)', None, None, stalled=False))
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
        for again in (False, True):      # slot.sh takes the lock a moment before it writes the line
            try: pid, t0, cmd = (who.read_text().strip().split(' ', 2) + [''])[:3]; pid, t0 = int(pid), int(t0); break
            except ValueError: pid = None; again or time.sleep(0.2)
        if pid is None: out.append(unknown('slot', f'{who.stem} is held and its holder line cannot be read ({who})')); continue
        lim = c['cfg']['slot_limit_s']
        with contextlib.suppress(OSError, ValueError):
            env = pathlib.Path(f'/proc/{pid}/environ').read_bytes().split(b'\0')
            lim = next((int(e[13:]) for e in env if e.startswith(b'SLOT_TIMEOUT=')), lim)
        dead = not os.path.exists(f'/proc/{pid}')
        out.append(item('slot', who.stem, f'{who.stem} held by pid {pid}: {cmd[:120]}' + (' (slot.sh is gone; a child of it still holds the slot)' if dead else ''), c['now'] - t0, lim,
                        stalled=dead or c['now'] - t0 > lim + 60, unstick=f'fuser -v {q(lock)}; if it is yours and stuck: kill <that pid>'))
    return out


# ---------- 7 step files ----------
def check_steps(c):
    import agents, watchdog
    out = []
    for work in c['works']:
        for f in sorted((work / 'steps').glob('*.json')):
            try: d = json.loads(f.read_text()); pid, lim, last, name = int(d['pid']), int(d['limit_s']), float(d['last_progress']), d['name']
            except (ValueError, KeyError, TypeError): out.append(unknown('step', f'{f} is not readable')); continue
            if d.get('log') and os.path.isfile(d['log']): last = max(last, os.path.getmtime(d['log']))
            then, born, here = d.get('boot_id'), d.get('pstart'), watchdog.boot_id()
            dead = not watchdog.alive(pid) or (isinstance(then, str) and then != '' and here not in ('', 'unknown') and then != here) or (isinstance(born, str) and born != '' and born != agents.pid_start(pid))      # a reused pid is not the step; an unreadable field is no proof of death
            out.append(item('step', name, f'step {name} pid {pid} ({f})' + (' DIED without saying done' if dead else ''), c['now'] - last, lim, stalled=dead or c['now'] - last > lim,
                            note=f'the step file suggests (not checked, read before running): {d["unstick"]!r}' if d.get('unstick') else '',
                            unstick=f'after looking: python3 scripts/step_beat.py done {q(name)} --work {q(work)}' if dead else f'kill {pid}'))
    return out


# ---------- run ----------
def git_out(*a):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError(f'git {a[0]} failed: {r.stderr.strip()[:150]}')      # empty state folders would read as "nothing there"
    return r.stdout.strip()


def repo_slug():
    if os.environ.get('GITHUB_REPOSITORY'): return os.environ['GITHUB_REPOSITORY']
    return re.sub(r'^.*github\.com[:/]|\.git$', '', git_out('remote', 'get-url', 'origin'))


def common_dir():
    p = pathlib.Path(git_out('rev-parse', '--git-common-dir'))
    return p if p.is_absolute() else ROOT / p


def watch_loop(folder, script, every, run_s, max_s, step=5):
    """one per clone (a file lock): a report-only check as a child with a time limit, every `every` s. Ends when its script is gone or after max_s."""
    with open(folder / 'stall_watch.lock', 'a') as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: return 0      # another loop has it
        lk.truncate(0); lk.write(f'{os.getpid()}\n'); lk.flush()
        t0, log = time.time(), folder / 'stall_watch.log'
        code_now = lambda: script.read_bytes() if script.exists() else None
        mine = code_now()      # a changed or removed script ends this loop: the next local `check` starts one with the current rules
        while mine is not None and code_now() == mine and time.time() - t0 < max_s:
            try:
                r = subprocess.run([sys.executable, '-u', str(script), 'check', '--new-since', str(folder / 'stall_seen.json')], capture_output=True, text=True, errors='replace', timeout=run_s, env=dict(os.environ, STALL_WATCH='0'))
                head, text = f'exit {r.returncode}', r.stdout + r.stderr
            except subprocess.TimeoutExpired as e:
                got = e.stdout or ''
                head, text = 'timed out', (got.decode(errors='replace') if isinstance(got, bytes) else got) + f'UNKNOWN setup: the check did not end within {run_s} s\n'
            stamp = time.strftime('%Y-%m-%d %H:%M:%S %z')
            tmp = folder / 'stall_latest.tmp'; tmp.write_text(f'{stamp} ({head}) from {script}\n{text}'); os.replace(tmp, folder / 'stall_latest.txt')
            bad = ''.join(f'  {l}\n' for l in text.splitlines() if l.startswith(('STALLED NEW', 'UNKNOWN')))      # the log records what is NEW; the latest report holds all
            old = log.read_text(errors='replace') if log.exists() else ''
            log.write_text(old[-500_000:] + f'{stamp} {head}\n{bad}')
            end = time.time() + every
            while time.time() < end and code_now() == mine: time.sleep(step)
    return 0


def start_watch(root=ROOT, folder=None):
    """the loop in its own session, unless one is running -> what happened"""
    if os.environ.get('STALL_WATCH') == '0' or os.environ.get('CI') or os.environ.get('GITHUB_ACTIONS') or any(os.path.realpath(root).startswith(os.path.realpath(t) + os.sep) for t in ('/tmp', tempfile.gettempdir())):
        return 'not started here (CI, STALL_WATCH=0, or a clone under the temp folder)'
    folder = folder or common_dir()
    with open(folder / 'stall_watch.lock', 'a') as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); fcntl.flock(lk, fcntl.LOCK_UN)
        except BlockingIOError: return f'running; latest: {folder / "stall_latest.txt"}'
    subprocess.Popen([sys.executable, str(root / 'scripts/stall.py'), 'watch'], cwd=root, start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f'started; latest: {folder / "stall_latest.txt"}'


def context(github_only=False, repo=None):
    c = dict(cfg=limits(), now=time.time(), sleep=time.sleep, gh=gh_call, repo=repo or repo_slug(), own_run=os.environ.get('GITHUB_RUN_ID'), procs=None, hf=None)
    if github_only: return c
    import heavylock
    common = common_dir()
    works = [pathlib.Path(l[9:]) / 'WORK' for l in git_out('worktree', 'list', '--porcelain').splitlines() if l.startswith('worktree ')]
    c.update(store=common / 'agents', paid_dir=common / 'ys_paid_runs', heavy=heavylock.path(), works=works or [ROOT / 'WORK'], slots=pathlib.Path('/tmp/ys_slots'),
             tmp=pathlib.Path('/tmp'), used=used_paths, load=os.getloadavg, cpus=os.cpu_count() or 1, top=top_processes, free_gb=lambda: __import__('diskcheck').free_gb('/tmp'))
    try:
        from huggingface_hub import HfApi
        c['hf'] = HfApi()
    except Exception: pass
    return c


LOCAL = [('processes', check_processes), ('ship queue', check_ship_queue), ('agent leases', check_leases), ('heavy lock', check_heavy_lock),
         ('paid lock', check_paid_lock), ('cpu', check_cpu), ('disk', check_disk), ('slots', check_slots), ('steps', check_steps), ('paid jobs', check_paid)]


class Hung(BaseException):
    """not an Exception: no `except Exception` on the way (ours, paidjob's, a library's) may swallow it"""


@contextlib.contextmanager
def deadline(seconds):
    """a source that stops answering (the Hugging Face client has no time limit of its own) must not stop the monitor"""
    def ring(*_): raise Hung(f'no answer in {seconds} s')
    old = signal.signal(signal.SIGALRM, ring)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try: yield
    finally: signal.setitimer(signal.ITIMER_REAL, 0); signal.signal(signal.SIGALRM, old)


def collect(c, github_only=False, fix=False, emit=None):
    """local sources first (cheap, and handed to emit at once), then the two that wait on a network, all inside one budget below the loop's limit"""
    out = []
    end = time.monotonic() + c['cfg']['check_budget_s']
    if not github_only and c.get('procs') is None:
        try: c['procs'] = read_procs()
        except Exception as e: out.append(unknown('processes', f'{type(e).__name__}: {e}'))
    for name, fn in ([] if github_only else LOCAL) + [('github', check_github)]:
        c['found'] = []
        if name == ('github' if github_only else 'paid jobs') and emit: emit(list(out))
        limit = min(c['cfg']['hub_deadline_s' if name == 'paid jobs' else 'source_deadline_s'], end - time.monotonic())
        n0 = len(out)
        try:
            if limit <= 0: raise RuntimeError('not reached: the whole check ran out of time')
            with deadline(limit): out += fn(c)
        except (Exception, SystemExit, Hung) as e: out += c['found'] + [unknown(name, f'{type(e).__name__}: {str(e)[:200]}')]      # one broken source never hides what was found
        for i in out[n0:]: i['source'] = name
    for i in out:
        act = i.pop('_fix')
        if not (fix and act): continue
        try:
            with deadline(c['cfg']['source_deadline_s']): got = act()      # a lock someone holds for ever must not hold the monitor
            if got.startswith('left alone'): i['note'] = got
            else: i['fixed'] = got
        except (Exception, SystemExit, Hung) as e: i['note'] = f'fix failed ({type(e).__name__}: {str(e)[:200]})'
    return out


def key_of_stall(i): return f'{i.get("source", "")}|{i["kind"]} {i["id"]}' + (' not-said' if 'has not said' in i['what'] else '')


def read_keys(path):
    """the stalls of the run before; a missing or damaged file means none are known, so everything is new"""
    try: return set(json.loads(path.read_text()))
    except (OSError, ValueError, TypeError): return set()


def mark_new(items, known):
    for i in items:
        if i['stalled'] and not i['fixed']: i['new'] = key_of_stall(i) not in known


def save_keys(path, items, known):
    """when something could not be read its old stalls are kept, so they do not come back as new"""
    keys = {key_of_stall(i) for i in items if i['stalled'] and not i['fixed']}
    unread = {i.get('source', '') for i in items if i['unknown']}
    keys |= known if '' in unread else {k for k in known if k.partition('|')[0] in unread}      # only the sources that could not be read
    tmp = path.with_name(path.name + '.tmp'); tmp.write_text(json.dumps(sorted(keys))); os.replace(tmp, path)


def latest_lines(folder, now=None, limit=6):
    """what the loop last saw, for any command that wants to say it (`latest`): never raises, reads one file"""
    f = folder / 'stall_latest.txt'
    try: age, text = ((now or time.time()) - f.stat().st_mtime) / 60, f.read_text(errors='replace')
    except OSError: return ['stall watch: no loop running (no report yet). Start one: python3 scripts/stall.py watch --start']
    if age > 10: return [f'stall watch: no loop running (last report {age:.0f} min old). Start one: python3 scripts/stall.py watch --start']
    bad = [clean(l)[:200] for l in text.splitlines() if l.startswith(('STALLED', 'UNKNOWN'))]
    if not any(l.startswith('stall check:') for l in text.splitlines()): bad.append(f'UNKNOWN the last check did not finish: {clean(text.splitlines()[0] if text else "empty report")[:150]}')
    bad.sort(key=lambda l: not l.startswith('STALLED NEW'))
    more = [f'  ... {len(bad) - limit} more: cat {q(f)}'] if len(bad) > limit else []
    return [f'stall watch ({max(0, age):.0f} min old): ' + (f'{len(bad)} stalled or unreadable' if bad else 'nothing stalled')] + ['  ' + l for l in bad[:limit]] + more


def code(items, new_within=None, new_only=False):
    """unknown is never green, on the schedule too; only GitHub's not-yet-computed mergeable answer waits for its own limit"""
    bad = [i for i in items if i['stalled'] and not i['fixed'] and (new_within is None or i['over_s'] <= new_within * 60) and (not new_only or i.get('new'))]
    quiet = new_within is not None or new_only      # a scheduled or repeated run
    return 1 if bad else 2 if any(i['unknown'] and (not quiet or not i['pending']) for i in items) else 0


# what blocks work first; paid jobs last (many, and none blocks another agent)
ORDER = ['ship-queue', 'heavy-lock', 'paid-lock', 'disk', 'slot', 'process', 'duplicate', 'step', 'cpu', 'restart', 'agent', 'ci-job', 'ci-setup-failed', 'ci-missing', 'pull-request', 'ci-failed', 'paid-job', 'hub-job']
GROUPED = ('pull-request', 'paid-job', 'hub-job')      # more than 3 stalled of one of these (one merge to main conflicts many): one line, a count, the three oldest


def rank(i): return (not i['stalled'] or bool(i['fixed']), not i['unknown'], not i.get('new'), ORDER.index(i['kind']) if i['kind'] in ORDER else len(ORDER))


def show(items, everything=False, total=None):
    """total: the whole list, for the count line; None prints no count line"""
    groups = {}
    for i in items:
        if i['kind'] in GROUPED and i['stalled'] and not i['fixed'] and not i.get('billing'): groups.setdefault(i['kind'], []).append(i)
    groups = {k: v for k, v in groups.items() if len(v) > 3 and not everything}
    done = set()
    for i in sorted(items, key=rank):
        if i['kind'] in groups and i['stalled'] and not i['fixed'] and not i.get('billing'):
            if i['kind'] in done: continue
            done.add(i['kind'])
            rows = sorted(groups[i['kind']], key=lambda x: -(x['idle_s'] or 0)); new = [x for x in rows if x.get('new')]
            names = lambda some: ', '.join(f'{x["id"]} ({(x["idle_s"] or 0) / 60:.0f} min)' for x in some)
            print(f'STALLED{" NEW" if new else ""} {i["kind"]}: {len(rows)} lines' + (f', {len(new)} new: {names(new)}' if new else '') + f'; the three oldest: {names(rows[:3])}')
            print(f'        unstick (the oldest): {rows[0]["unstick"]}')
            print('        all of them: python3 scripts/stall.py check --all')
            continue
        if not (i['stalled'] or i['unknown'] or everything or i['kind'] in ('ci-failed', 'ci-job', 'process', 'cpu', 'disk', 'scratch', 'slot', 'step')): continue
        tag = 'FIXED  ' if i['fixed'] else ('STALLED NEW' if i.get('new') else 'STALLED') if i['stalled'] else 'UNKNOWN' if i['unknown'] else 'WARN   ' if i['kind'] == 'disk' else 'ok     '
        idle = '' if i['idle_s'] is None else f' | no progress {i["idle_s"] / 60:.0f} min' + ('' if i['limit_s'] is None else f' (limit {i["limit_s"] / 60:.0f})')
        print(f'{tag} {i["kind"]}: {i["what"]}{idle}')
        if i['note']: print(f'        note: {i["note"]}')
        if i['fixed']: print(f'        done: {i["fixed"]}')
        elif i['unstick']: print(f'        unstick: {i["unstick"]}')
    if total is not None:
        n = sum(i['stalled'] and not i['fixed'] for i in total)
        print(f'stall check: {len(total)} items, {n} stalled, {sum(bool(i["fixed"]) for i in total)} fixed, {sum(i["unknown"] for i in total)} not checkable')
    sys.stdout.flush()


def main(argv, c=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=('check', 'watch', 'latest')); ap.add_argument('--start', action='store_true'); ap.add_argument('--new-since', metavar='FILE', help='exit 1 only for stalls not in FILE (the run before); FILE is then rewritten'); ap.add_argument('--fix', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--github', action='store_true'); ap.add_argument('--repo'); ap.add_argument('--new-within', type=int); ap.add_argument('--all', action='store_true')
    o = ap.parse_args(argv)
    if o.action == 'latest':
        try: print('\n'.join(latest_lines(common_dir())))
        except Exception as e: print(f'stall watch: could not be read ({type(e).__name__})')
        return 0
    if o.action == 'watch':
        if o.start: print(f'local watch: {start_watch()}'); return 0
        cfg = limits()
        return watch_loop(common_dir(), ROOT / 'scripts/stall.py', cfg['watch_every_s'], cfg['watch_run_s'], cfg['watch_max_h'] * 3600)
    if c is None and not o.github:
        try: print(f'local watch: {start_watch()}', file=sys.stderr)
        except Exception as e: print(f'local watch: could not be started ({type(e).__name__}: {str(e)[:150]})', file=sys.stderr)
    shown = []

    seen = pathlib.Path(o.new_since) if o.new_since else None
    known = read_keys(seen) if seen else set()

    def early(found):      # local findings are out before anything waits on a network
        if seen: mark_new(found, known)
        show(found, o.all); shown.extend(found)
    try:
        c = c or context(o.github, o.repo)      # limits, git, the state folders
        items = collect(c, o.github, o.fix, None if o.json or o.fix else early)
    except Exception as e:
        items = [unknown('setup', f'{type(e).__name__}: {str(e)[:200]}')]
        for i in items: del i['_fix']
    if seen:
        mark_new(items, known)
        try: save_keys(seen, items, known)
        except OSError as e: items.append(unknown('new-since', f'{seen} cannot be written ({type(e).__name__}): everything will look new again')); del items[-1]['_fix']
    if o.json: print(json.dumps(items, indent=1))
    else: show(items[len(shown):], o.all, total=items)
    return code(items, o.new_within, bool(seen))


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

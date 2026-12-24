#!/usr/bin/env python3
"""status_now.py: the ONLY source for status lines (PILOT_LESSONS 212; R20g, 21 Dec 2026; Albert: "verify the actual state ... never infer progress from a process merely existing").

  python3 scripts/status_now.py [--work DIR ...] [--no-github]      every line says what was read, from where, at what time

Reads, this second, from the machine: the clock, boot id and uptime, memory and disk, heavy processes, each PROGRESS.json (running only when its writer's pid is alive on THIS boot),
saved step state (stepstate), the last restart seen by the watchdog, cloud runs (WORK/cloud_runs.json against the Hugging Face job list), spend (pipeline/qa/spend.py) and, unless
--no-github, open pull requests and their runs (gh). Anything it cannot read is printed as "unknown (<why>)": never a guess, never an estimate without its basis ([M] measured from
stage_times.csv, [E] assumed). A status line sent to Albert or written to a page quotes this output and its time; a line written from memory is a flaw (channel/AGENT_STANDARDS.md and the master checklist section G: facts are read, not remembered).
A process existing is NOT progress: a render with no PROGRESS.json change for 10 minutes prints "NO PROGRESS for N min"."""
import datetime, glob, json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
SPENT_FROM = 'the cost ledger (scripts/records.py), added up by pipeline/qa/spend.py'
import watchdog, progress, stepstate
STALE_S = 600


def et_now():
    try:
        import clock; return clock.now().strftime('%Y-%m-%d %H:%M:%S ET')
    except Exception: return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


def sh(cmd, timeout=20):
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT); return r.stdout.strip()
    except Exception as e: return f'unknown ({type(e).__name__})'


def iso(t=None):
    return datetime.datetime.fromtimestamp(time.time() if t is None else t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def mtime(f):
    try: return iso(pathlib.Path(f).stat().st_mtime)
    except OSError: return 'no-file'


def ev(text, source, when, value):
    """Every line carries its evidence (docs/QUALITY_SYSTEM.md Q13): what was read, the file's mtime (or the time the command ran), and the value read."""
    v = ' '.join(str(value).split())[:160] or 'empty'
    return f"{' '.join(str(text).split())} | evidence: {source} @ {when} = {v}"


def cloud_lines(w):
    """Both record formats: cloud_runs.json ({tag: {job_ids, estimate, worst}}, v1) and cloud_run.json (one record with jobs[], v2)."""
    out = []
    for name in ('cloud_runs.json', 'cloud_run.json'):
        f = pathlib.Path(w) / name
        if not f.exists(): continue
        try:
            data = json.loads(f.read_text())
            if name == 'cloud_run.json':
                jl = data.get('jobs', [])
                runs = [(data['tag'], [j.get('job_id') for j in jl], data.get('estimate'), data.get('worst'), {j.get('job_id'): j.get('stage') for j in jl}, data.get('state'))]
            else: runs = [(tag, st['job_ids'], st.get('estimate'), st.get('worst'), {}, None) for tag, st in data.items()]
        except Exception as e:
            out.append(ev(f'[cloud] {w}: unknown ({type(e).__name__}: record not readable)', f, mtime(f), 'unreadable')); continue
        for tag, ids, est, worst, recorded, state in runs:
            try:
                from huggingface_hub import HfApi
                jobs = {j.id: str(j.status.stage) for j in HfApi().list_jobs(labels={'ys_run': tag})}; src = f'{f} + HF job list'
            except Exception as e:
                jobs = {}; src = f'{f} (HF job list not read: {type(e).__name__})'
            val = ', '.join(f"job {str(i)[:8] if i else 'not-launched'} hub={jobs.get(i, 'unknown')}" + (f' record={recorded[i]}' if recorded.get(i) else '') for i in ids) or 'no jobs'
            out.append(ev(f"[cloud] run {tag}" + (f' ({state})' if state else '') + f": estimate ${est}, worst ${worst if worst is not None else 'not recorded'}", src, mtime(f), val))
    return out


def lines(works=(), github=True):
    out = [f'STATUS read {et_now()} (every line below was read just now; "unknown" means it could not be read)']
    mem = watchdog.mem_available_mb(); du = os.statvfs('/'); free = f'{du.f_bavail * du.f_frsize / 2**30:.1f} GB'
    out.append(ev(f'[machine] boot {watchdog.boot_id()[:8]} up {watchdog.uptime() // 60} min; MemAvailable {mem} MB; disk free {free} (floor 6.0)', '/proc/meminfo + statvfs /', iso(), f'{mem} MB, {free}'))
    rs = [r for r in watchdog.rows() if r['event'] == 'restart']
    out.append(ev(f"[restarts] last seen: {rs[-1]['time_utc']} {rs[-1]['note'][:100]}" if rs else '[restarts] none in the log (python3 scripts/watchdog.py check updates it)', watchdog.LOG, mtime(watchdog.LOG), f'{len(rs)} restart row(s)'))
    heavy = [l for l in sh(['pgrep', '-af', 'shoot.py|render_video|ffmpeg|chrome-headless|chromium|pictures_pack|pytest|check_repo|cloud_render']).splitlines() if 'pgrep' not in l and 'status_now' not in l]
    out.append(ev(f'[processes] {len(heavy)} heavy process(es); a process is not progress', 'pgrep -af', iso(), '; '.join(l[:60] for l in heavy[:4]) or 'none'))
    seen = set()
    has = lambda x: (pathlib.Path(x) / 'PROGRESS.json').exists() or any(pathlib.Path(x).glob('cloud_run*.json'))
    reg = [x for x in (progress.REGISTRY.read_text().splitlines() if progress.REGISTRY.exists() else []) if x and has(x)]      # a folder that is gone is dropped (hf_rev2_N12)
    for w in list(works) + reg + [str(pathlib.Path(p).parent) for g_ in ('WORK/*/PROGRESS.json', 'WORK/*/draft720/PROGRESS.json', 'WORK/*/cloud_run*.json') for p in glob.glob(str(ROOT / g_))]:
        w = str(pathlib.Path(w).resolve())
        if w in seen: continue
        seen.add(w); p = progress.read(w); pf = pathlib.Path(w) / 'PROGRESS.json'
        if p:
            pct = f"{100 * p['done'] / p['total']:.0f}%" if p['total'] else '?'; stale = p['state'] == 'running' and p['age_s'] > STALE_S
            out.append(ev(f"[progress] {w}: {p['step']} {p['done']:g}/{p['total']:g} ({pct}) {p['state'].upper()}; written {p['age_s']} s ago; {p['note'][:80]}" + (f"  NO PROGRESS for {p['age_s'] // 60} min" if stale else ''),
                          pf, mtime(pf), f"done={p['done']:g} total={p['total']:g} pid={p.get('pid')}"))
        s = stepstate.State(w)
        if s.d: out.append(ev(f"[step] {w}: {s.status()[1]}", s.f, mtime(s.f), s.status()[1]))
        out += cloud_lines(w)
    try:
        import spend as S, clock
        tool, month = S.spend(kind='tooling'), S.spend(month=clock.today().strftime('%Y-%m'))
        out.append(ev(f"[spend] tooling ${tool:.2f} of $10.00 cap; this month ${month:.2f} of $40", SPENT_FROM, iso(), f'tooling={tool:.2f} month={month:.2f}'))
    except Exception as e: out.append(ev(f'[spend] unknown ({e})', SPENT_FROM, iso(), 'unknown'))
    head, changed = sh(['git', 'rev-parse', '--short', 'HEAD']), len(sh(['git', 'status', '--short']).splitlines())
    out.append(ev(f"[git] branch {sh(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])}, HEAD {head}, {changed} changed file(s)", 'git rev-parse + git status', iso(), f'{head}, {changed} changed'))
    if github:
        prs = sh(['gh', 'pr', 'list', '--state', 'open', '--json', 'number,headRefName,statusCheckRollup', '--jq', '.[] | "#\\(.number) \\(.headRefName)"'])
        out.append(ev(f'[github] {prs}' if prs.startswith('unknown') else f'[github] open PRs: {prs or "none"}', 'gh pr list', iso(), prs or 'none'))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if '-h' in a or '--help' in a: print(__doc__); sys.exit(0)
    works = [a[i + 1] for i, x in enumerate(a) if x == '--work' and i + 1 < len(a)]
    print('\n'.join(lines(works, '--no-github' not in a)))

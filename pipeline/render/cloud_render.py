#!/usr/bin/env python3
"""cloud_render.py: film a video's body chunks on Hugging Face CPU Jobs, N jobs in parallel (R18h, R20j-l; PILOT_LESSONS 208; hardened 21 Dec 2026).

  python3 pipeline/render/cloud_render.py plan   content/<folder> WORK [--jobs 4] [--paras 45-53]        which chunks go to which job, estimate and worst case (nothing launched)
  python3 pipeline/render/cloud_render.py run    content/<folder> WORK [--jobs 4] [--paras A-B] [--flavor cpu-upgrade] [--timeout S] [--tooling]
  python3 pipeline/render/cloud_render.py status|fetch|resume|cancel --run TAG [--work WORK]            (state in WORK/cloud_runs.json; waits are sliced: exit 0 done, 1 failed, 3 still running)
  python3 pipeline/render/cloud_render.py smoke [--tooling]                                            the EXACT production job script on a 1-chunk fixture (about a cent)
  python3 pipeline/render/cloud_render.py parity content/<folder> WORK [--frames 30] [--para N]        one sample chunk filmed on both paths, PSNR and SSIM (>= 38 dB and >= 0.98)

The python `huggingface_hub` API does everything (the `hf` command-line tool was not on the image's path: the first cloud render died with exit 127, 21 Dec 2026).
WORK holds the built page (render_video.py ... --stills or build.py: page.html, bg/, noise.png, fonts/). The chunks still to film (chunks.py's content keys; a cached chunk is never sent)
are split over the jobs by frames. Each job gets ONLY the files its own chunks load (fingerprint.beat_images), runs the engine's own shoot.py --range, writes env.json (versions) and
result.json, and uploads its chunks. They come back into WORK/chunks/<key>.mp4 after a frame count; the NORMAL local join (render_video.py --chunks, with --path cloud) runs every check.
Before anything is launched: the tag is unique (jobids.new_tag), the intent and an ESTIMATE row per job are written (sessions/costs.csv), the estimate is held to the run limit
(ops/engine.json run_limit_usd, $3, checked on the ESTIMATE; the worst case is always printed) and, with --tooling, to the $10 tooling cap. A job that fails or times out is
reported and the step STOPS: there is NO automatic fallback to the local path (Albert, 21 Dec 2026); the exact local command is printed and the reason is written to WORK/path_log.json.
Image mcr.microsoft.com/playwright/python:v1.66.1-noble; secret HF_TOKEN is passed as a hidden job secret and never printed."""
import csv, datetime, hashlib, json, math, os, pathlib, re, subprocess, sys, tarfile, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for d in ('engine', '../imagery', '../qa', '../../scripts'): sys.path.insert(0, str((HERE / d).resolve()))
FPS = 30
IMAGE = 'mcr.microsoft.com/playwright/python:v1.66.1-noble'
REPO = 'Greattests/youtube-studio-media'
PRICE = {'cpu-basic': 0.000167, 'cpu-upgrade': 0.0005}      # $ a minute (HfApi().list_jobs_hardware(), 21 Dec 2026); price_of() reads the live figure
FALLBACK_FPS = 4.0      # [E] frames a second a job films (to be replaced by stagetime measurements); SETUP_MIN: pip + apt + download [E]
SETUP_MIN = 2.0
SCHED_TIMEOUT = 300
LAUNCH_LAG = 120      # seconds a launch may take to show in the job list
ATTEMPTS = 2

CLOUD_OFF = 'cloud path disabled until the minimal rewrite passes review (hf_phase1_review6.md); set YS_CLOUD_EXPERIMENTAL=1 only for tests and the rewrite'


def require_enabled():
    if os.environ.get('YS_CLOUD_EXPERIMENTAL') != '1': raise SystemExit(CLOUD_OFF)


JOB_PY = r'''
import hashlib, json, os, pathlib, platform, subprocess, sys, tarfile, time
def sh(cmd, **k): return subprocess.run(cmd, check=True, **k)
t_start = time.time(); K = int(os.environ['JOBK']); TAG = os.environ['TAG']; REPO = os.environ['REPO']
sh([sys.executable, '-m', 'pip', 'install', '-q', 'playwright==1.66.1', 'pillow', 'numpy', 'huggingface_hub'], stdout=subprocess.DEVNULL)
sh('(apt-get update -qq && apt-get install -y -qq ffmpeg) >/dev/null 2>&1', shell=True)
from huggingface_hub import HfApi, hf_hub_download
w = pathlib.Path('/w'); w.mkdir(exist_ok=True)
for f in ('work_%d.tar' % K, 'jobspec.json'): hf_hub_download(REPO, 'cloud/%s/%s' % (TAG, f), repo_type='dataset', local_dir=str(w))
sh(['tar', 'xf', str(w / ('cloud/%s/work_%d.tar' % (TAG, K))), '-C', str(w)])
spec = json.load(open(w / ('cloud/%s/jobspec.json' % TAG))); out = w / 'out'; out.mkdir(exist_ok=True); work = w / 'work'
def frames(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip() or 0)
done = []
for c in spec['jobs'][K]:
    f = out / (c['key'] + '.mp4'); t0 = time.time()
    sh([sys.executable, str(work / 'shoot.py'), str(work / 'page.html'), str(f), '--range', str(c['a']), str(c['z'])], cwd=str(work))
    n = frames(f); done.append(dict(key=c['key'], i=c['i'], frames=n, expected=c['n'], seconds=round(time.time() - t0, 1)))
    print('chunk', c['i'], n, 'of', c['n'], 'frames', flush=True)
def v(cmd): return subprocess.run(cmd, capture_output=True, text=True).stdout.strip().split('\n')[0]
import playwright; from playwright.sync_api import sync_playwright
with sync_playwright() as p: b = p.chromium.launch(); chrome = b.version; b.close()
sha = lambda f: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
env = dict(playwright=__import__('importlib.metadata').metadata.version('playwright'), chromium=chrome, ffmpeg=v(['ffmpeg', '-version']), python=platform.python_version(), machine=platform.machine(),
           fonts={f.name: sha(f) for f in sorted((work / 'fonts').glob('*')) if f.is_file()}, shoot_sha=sha(work / 'shoot.py'), page_sha=sha(work / 'page.html'), commit=spec.get('commit', ''), cpus=os.cpu_count())
(out / 'env.json').write_text(json.dumps(env, indent=1)); (out / 'result.json').write_text(json.dumps(dict(tag=TAG, k=K, chunks=done, seconds=round(time.time() - t_start, 1)), indent=1))
with tarfile.open('/w/chunks.tar', 'w') as t: t.add(out, arcname='out')
HfApi().upload_file(path_or_fileobj='/w/chunks.tar', path_in_repo='cloud/%s/chunks_%d.tar' % (TAG, K), repo_id=REPO, repo_type='dataset')
print('UPLOADED', K, flush=True)
'''


# ---------- planning ----------
def split(chunks, n):
    """Balance chunks over n jobs by frames (largest first onto the lightest job). -> list of n lists, each in paragraph order."""
    n = max(1, min(n, len(chunks) or 1)); jobs = [[] for _ in range(n)]; load = [0] * n
    for c in sorted(chunks, key=lambda c: -c['n']):
        k = load.index(min(load)); jobs[k].append(c); load[k] += c['n']
    return [sorted(j, key=lambda c: c['i']) for j in jobs]


def hook_paragraphs(video):
    import runpy
    try: return runpy.run_path(str(pathlib.Path(video) / 'visuals/spec.py')).get('HOOK_PARAGRAPHS', 0)
    except Exception: return 0


def todo(video, work, paras=None):
    import chunks
    plan = chunks.chunk_plan(pathlib.Path(work) / 'page.html')
    cache = pathlib.Path(work) / 'chunks'
    keep = [c for c in plan if not (cache / f"{c['key']}.mp4").exists()]
    if paras:
        h = hook_paragraphs(video); keep = [c for c in keep if paras[0] <= c['i'] + h <= paras[1]]
    return plan, keep


def price_of(flavor, api=None):
    try:
        for h in (api or _api()).list_jobs_hardware():
            if h.name == flavor and getattr(h, 'unit_cost_usd', None) is not None: return float(h.unit_cost_usd) if getattr(h, 'unit_label', 'minute') == 'minute' else float(h.unit_cost_usd) / 60
    except Exception: pass
    return PRICE[flavor]


def fps_estimate(frames):
    import stagetime
    s, n, text = stagetime.estimate('cloud_film', frames, path='cloud')
    return (s, f'[M] {text}') if s is not None else (frames / FALLBACK_FPS, f'[E] no measurements yet, assumed {FALLBACK_FPS:g} frames a second')


def setup_minutes():
    import stagetime
    s, n, text = stagetime.estimate('cloud_setup', 1, path='cloud')
    return (s / 60, '[M]') if s is not None else (SETUP_MIN, '[E]')


def estimate(jobs, flavor='cpu-upgrade', price=None):
    """-> (usd, minutes per job list, basis text)"""
    price = price or PRICE[flavor]; mins = []; basis = ''; sm, tag = setup_minutes()
    for j in jobs:
        s, basis = fps_estimate(sum(c['n'] for c in j)); mins.append(sm + s / 60)
    basis += f'; setup {sm:.1f} min {tag}'
    return round(sum(m * price for m in mins), 4), mins, basis


def timeouts(mins):
    """per-job timeout = 1.5 x the estimate + 5 minutes, in seconds, never under 600"""
    return [max(600, int((m * 1.5 + 5) * 60)) for m in mins]


def settings():
    try: return json.loads((ROOT / 'ops/engine.json').read_text())
    except (OSError, ValueError): return {}


def guard(est, worst, jobs, tooling=False, spend_now=0.0):
    """-> (ok, lines). The run limit is checked on the ESTIMATE (Albert, 21 Dec 2026: "Estimated cost"); the worst case is always printed."""
    s = settings(); limit = float(s.get('run_limit_usd', 3)); lines = [f'estimate ${est:.4f} over {jobs} job(s); worst case ${worst:.4f}; run limit ${limit:g} on the estimate']; ok = True
    if est > limit: ok = False; lines.append(f'REFUSED: the estimate ${est:.2f} is over the ${limit:g} run limit; split the run or ask Albert')
    try:
        import spend as _sp; month = float(s.get('month_budget_usd', 40)); sofar = _sp.spend(month=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m'))
        if sofar + spend_now + worst > month: ok = False; lines.append(f'REFUSED: this month ${sofar:.2f} + worst case ${worst:.2f} is past the ${month:g} month budget')
    except Exception as e: ok = False; lines.append(f'REFUSED: the month-budget check could not run ({type(e).__name__}); nothing is launched without it')
    if tooling:
        import tooling_spend
        if not tooling_spend.room(worst + spend_now): ok = False; lines.append(f'REFUSED: tooling ${tooling_spend.total():.2f} + worst case ${worst:.2f} is past the ${tooling_spend.CAP:g} cap')
        else: lines.append(f'tooling so far ${tooling_spend.total():.2f} of ${tooling_spend.CAP:g}')
    return ok, lines


# ---------- bundles ----------
def needed_files(work, chunk_list):
    """relative paths under WORK a job's chunks load: the page, noise, fonts, and the pictures of each chunk's paragraph and the one before it."""
    import chunks, fingerprint
    work = pathlib.Path(work); beats, paras, total, th = chunks.page_data(work / 'page.html'); need = {'page.html', 'noise.png'}
    for c in chunk_list:
        for n in set(fingerprint.beat_images(beats, paras, c['i'])) | (set(fingerprint.beat_images(beats, paras, c['i'] - 1)) if c['i'] else set()): need.add(f'bg/{n}')
    for f in (work / 'fonts').glob('*'):
        if f.is_file(): need.add(f'fonts/{f.name}')
    missing = sorted(n for n in need if not (work / n).exists())
    if missing: raise FileNotFoundError(f'cloud_render: the page needs {missing[:5]} but WORK does not have them: build the page again')
    return sorted(need)


def bundle(work, chunk_list, out):
    work = pathlib.Path(work)
    with tarfile.open(out, 'w') as t:
        for n in needed_files(work, chunk_list): t.add(work / n, f'work/{n}')
        for n in ('shoot.py', 'heavylock.py', 'diskcheck.py'): t.add(ROOT / 'pipeline/render/engine' / n, f'work/{n}')      # shoot.py imports the lock (Q12)
    return out


# ---------- state and money ----------
def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def branch_of(video=None):
    if os.environ.get('YS_COST_BRANCH'): return os.environ['YS_COST_BRANCH']
    if video:
        st = pathlib.Path(video) / 'status.md'
        if st.exists():
            m = re.search(r'^\**Branch:?\**:?\s*`?([\w./-]+)`?', st.read_text(), re.M)
            if m: return m.group(1)
    return git('rev-parse', '--abbrev-ref', 'HEAD') or 'unknown'


def cost_row(what, est=None, actual=None, branch=None, tooling=False, costs=None):
    f = pathlib.Path(costs or ROOT / 'sessions/costs.csv')
    with f.open('a', newline='') as fh:
        csv.writer(fh).writerow([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), branch or branch_of(), 'youtube-studio', 'huggingface',
                                 ('tooling: ' if tooling and not what.startswith('tooling:') else '') + what, '' if est is None else est, '' if actual is None else actual,
                                 'Albert 21 Dec 2026 (up to $10 tooling)' if tooling else 'run limit $3 on the estimate'])


def _api():
    from huggingface_hub import HfApi
    return HfApi()


def state_file(work): return pathlib.Path(work) / 'cloud_runs.json'


def path_log(work, **kv):
    f = pathlib.Path(work) / 'path_log.json'
    try: d = json.loads(f.read_text())
    except (OSError, ValueError): d = []
    d.append(dict(kv, utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))); _atomic(f, json.dumps(d, indent=1))


TERMINAL = ('COMPLETED', 'ERROR', 'CANCELED', 'DELETED')


KNOWN = ('SCHEDULING', 'RUNNING', 'COMPLETED', 'ERROR', 'CANCELED', 'DELETED')
UNKNOWN_LIMIT = 1800      # a job that is not found, or has a stage nobody knows, for this many seconds is treated as DELETED (hf_rev5_N3)


def stage_of(j):
    s = j.status.stage if getattr(j, 'status', None) else 'UNKNOWN'
    return str(getattr(s, 'value', s))


def running_minutes(j):
    d = getattr(j, 'durations', None); s = getattr(d, 'running_secs', None) if d else None
    return round(s / 60, 2) if s is not None else None


def _inspect_stage(api, jid):
    try: return stage_of(api.inspect_job(job_id=jid))
    except Exception as e:
        if '404' in str(e) or getattr(getattr(e, 'response', None), 'status_code', 0) == 404: return 'DELETED'      # the job is gone
        return 'UNKNOWN'


def poll(api, tag, ids, seconds=540, every=15, sleep=time.sleep, now=time.time):
    """one list_jobs call per poll (the API allows 1,000 calls / 5 min). -> {job id: stage} when all are terminal, or after `seconds` whatever they are."""
    t0 = now()
    while True:
        by = {j.id: stage_of(j) for j in api.list_jobs(labels={'ys_run': tag})}
        got = {i: by.get(i) or _inspect_stage(api, i) for i in ids}      # an id the list does not return is inspected, never assumed to be running (hf_rev2_N11)
        if all(s in TERMINAL for s in got.values()) or now() - t0 >= seconds: return got
        sleep(every)


def fetch_job(api, tag, k, work, jobs):
    """download one job's tar and move each chunk with the right frame count into WORK/chunks. -> (ok count, problems, keys of chunks that came back wrong)"""
    import shutil, chunks
    from huggingface_hub import hf_hub_download
    work = pathlib.Path(work); cache = work / 'chunks'; cache.mkdir(exist_ok=True)
    p = hf_hub_download(REPO, f'cloud/{tag}/chunks_{k}.tar', repo_type='dataset', local_dir=str(work / '_cloud'))
    tmp = work / f'_cloud/x{k}'; tmp.mkdir(parents=True, exist_ok=True)
    with tarfile.open(p) as t: t.extractall(tmp, filter='data')
    ok, bad, bad_keys = 0, [], []
    pin = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text())['playwright']
    try: got = json.loads((tmp / 'out/env.json').read_text()).get('playwright')
    except (OSError, ValueError): got = None
    if got != pin:      # the job's own record of what it ran must equal the pin, or its chunks are not cached (hf_rev2_N6)
        shutil.rmtree(tmp, ignore_errors=True); keys = [c['key'] for c in jobs[k]]
        return 0, [f'job {k} ran playwright {got or "unknown (no env.json)"}, render_env.json pins {pin}: its chunks were not cached'], keys
    for c in jobs[k]:
        f = tmp / 'out' / f"{c['key']}.mp4"; have = chunks.nframes(f) if f.exists() else 0
        if have != c['n']: bad.append(f"chunk {c['i']}: {have} frames, expected {c['n']}: not cached"); bad_keys.append(c['key']); continue
        os.replace(f, cache / f"{c['key']}.mp4"); ok += 1
    if (tmp / 'out/env.json').exists(): (work / f'_cloud/env_{k}.json').write_text((tmp / 'out/env.json').read_text())
    if (tmp / 'out/result.json').exists(): (work / f'_cloud/result_{k}.json').write_text((tmp / 'out/result.json').read_text())
    shutil.rmtree(tmp, ignore_errors=True)
    return ok, bad, bad_keys


def settle(api, work, st, stages, tooling=None):
    """write the ACTUAL rows, fetch finished jobs; stop and log on any failure (NO fallback). -> exit code 0 done / 1 failed / 3 running"""
    import stagetime
    work = pathlib.Path(work); bad = 0; running = 0; tooling = st.get('tooling', False) if tooling is None else tooling
    for k, jid in enumerate(st['job_ids']):
        stage = stages.get(jid, 'UNKNOWN'); rec = st['jobs_meta'][k]
        if stage not in KNOWN:      # not found, or a stage nobody knows: after a time limit it counts as DELETED, so the run can settle (hf_rev5_N3)
            since = rec.setdefault('unknown_since', time.time())
            if time.time() - since > UNKNOWN_LIMIT: stage = 'DELETED'; print(f'job {jid}: not found or stage {stage!r} for over {UNKNOWN_LIMIT // 60} min: treated as DELETED')
        else: rec.pop('unknown_since', None)
        if stage not in TERMINAL: running += 1; continue
        if rec.get('settled') and (rec.get('fetched') or stage != 'COMPLETED'): bad += rec.get('bad', 0); continue
        mins = rec.get('minutes') if rec.get('settled') else None; price = st['price']
        if not rec.get('settled'):
            try: mins = running_minutes(api.inspect_job(job_id=jid))
            except Exception: mins = None      # a job that cannot be inspected is charged at its worst case (hf_rev5_N3)
        usd = round((mins if mins is not None else st['timeouts'][k] / 60 * ATTEMPTS) * price, 4)      # no running_secs: assume every attempt ran to its timeout (hf_rev2_N9)
        if not rec.get('settled'): cost_row(f"{st['tag']}_{k} ACTUAL ({stage}, {mins} min, job {jid})", actual=usd, branch=st.get('branch'), tooling=tooling)
        if not rec.get('settled'): rec.update(settled=True, actual_usd=usd, minutes=mins, stage=stage); save_state(work, st)      # saved BEFORE the fetch: a failed download never writes the ACTUAL row twice (review 4); running_secs covers every attempt of the job
        if stage != 'COMPLETED':
            if not rec.get('fail_noted'):      # an ERROR / TIMEOUT counts like a bad chunk: twice for the same reason and it is not paid for again (hf_rev4_R2)
                rec['fail_noted'] = True
                for c in st['jobs'][k]: note_failure(work, c['key'], 'job-' + stage); _INV['noted'].add(c['key'])
            bad += 1; rec['bad'] = 1; msg = f'cloud job {jid} ended {stage}: step STOPPED, nothing was filmed locally instead'
            print(msg); path_log(work, path='cloud', result='failed', run=st['tag'], job=jid, stage=stage, local_command=st.get('local_command', ''))
            try: print('last log lines:', ' | '.join(list(api.fetch_job_logs(job_id=jid, tail=5))[-5:])[:400])
            except Exception: pass
            continue
        bkeys = []
        try: ok, probs, bkeys = fetch_job(api, st['tag'], k, work, st['jobs'])
        except Exception as e:
            ok, probs = 0, [f'fetch of job {jid} failed ({type(e).__name__}: {str(e)[:100]}): run  python3 pipeline/render/cloud_render.py fetch --run {st["tag"]} --work {work}']
            path_log(work, path='cloud', result='fetch-failed', run=st['tag'], job=jid, local_command=st.get('local_command', ''))

        rec['bad'] = len(probs); rec['bad_keys'] = bkeys; rec['fetched'] = (not probs) or bool(bkeys);      # a wrong chunk closes the run: those keys go back to be filmed again (hf_rev2_N3); a download error stays open
        if bkeys and not rec.get('fail_noted'):      # a chunk that fails twice for the same reason is not paid for again (hf_rev3_P5)
            reason = 'env' if any('playwright' in m for m in probs) else 'frames'; rec['fail_noted'] = True
            for key in bkeys: note_failure(work, key, reason); _INV['noted'].add(key)
        bad += len(probs); save_state(work, st)
        for m in probs: print(m)
        rf = work / f'_cloud/result_{k}.json'
        if mins and ok and rf.exists():       # measured, never assumed: shoot seconds per frame, and the setup (pip, apt, download, upload) as the rest of the running time
            res = json.loads(rf.read_text()); shoot = sum(c['seconds'] for c in res['chunks']); fr = sum(c['frames'] for c in res['chunks'])
            mk = lambda stage, units, secs: dict(run_id=f"{stage}-{st['tag']}-{k}", stage=stage, video=st.get('video', ''), units=units, start_utc=st['created'], seconds=round(secs, 1), machine='hf-' + st['flavor'], path='cloud')
            stagetime._write(stagetime.rows() + [mk('cloud_film', fr, shoot), mk('cloud_setup', 1, max(0.0, mins * 60 - shoot))])
    st['bad'] = bad; save_state(work, st)
    if running: return 3
    if bad:
        print(f"STOPPED: {bad} problem(s) above. The local path for the missing chunks: {st.get('local_command', '')}  (not run: automatic fallback is not approved)"); return 1
    print(f"{sum(len(j) for j in st['jobs'])} chunks fetched into {pathlib.Path(work) / 'chunks'}; join them the normal way: {st.get('join_command', '')}"); return 0


def _atomic(path, text):
    """write a temp file, then rename: a crash mid-write never leaves a half file (hf_rev4_R5)"""
    path = pathlib.Path(path); tmp = path.with_name(f'.{path.name}.{os.getpid()}.tmp')
    with open(tmp, 'w') as fh: fh.write(text); fh.flush(); os.fsync(fh.fileno())      # on disk before the rename (hf_rev5_N6)
    os.replace(tmp, path)


def failures_file(work): return pathlib.Path(work) / 'cloud_failures.json'


def note_failure(work, key, reason):
    f = failures_file(work); d = json.loads(f.read_text()) if f.exists() else {}; d.setdefault(key, []).append(reason); _atomic(f, json.dumps(d))


def repeated_failures(work, keys):
    """-> chunk keys that have already failed twice for the same reason in a cloud run"""
    f = failures_file(work); d = json.loads(f.read_text()) if f.exists() else {}
    return sorted(k for k in keys if any(d.get(k, []).count(r) >= 2 for r in set(d.get(k, []))))


def load_state(work, tag=None):
    d = json.loads(state_file(work).read_text()) if state_file(work).exists() else {}
    return d.get(tag) if tag else d


def save_state(work, st):
    d = load_state(work) or {}; d[st['tag']] = st; _atomic(state_file(work), json.dumps(d, indent=1))


# ---------- one launch phase per invocation (pass 5) ----------
_INV = dict(phases=0, in_phase=False, launched=set(), noted=set())


def new_invocation():
    """one render_video --path cloud call, or one cloud_render run / resume call, is ONE invocation: it has at most one launch phase"""
    _INV.update(phases=0, in_phase=False, launched=set(), noted=set())


class launch_phase:
    """the only place where jobs are launched; entering it a second time in one invocation raises"""
    def __enter__(self):
        if _INV['in_phase']: return self
        if _INV['phases'] >= 1: raise RuntimeError('cloud_render: a second launch phase in one invocation (a chunk would be paid for twice)')
        _INV['phases'] += 1; _INV['in_phase'] = True; return self
    def __exit__(self, *a): _INV['in_phase'] = False


class LaunchPending(RuntimeError): pass


def launch(api, st, work, k, timeout_scheduling=SCHED_TIMEOUT):
    from huggingface_hub import get_token
    if not _INV['in_phase']: raise RuntimeError('cloud_render: launch outside the launch phase')
    if (st['tag'], k) in _INV['launched']: raise RuntimeError(f"cloud_render: job {k} of {st['tag']} launched twice in one invocation")
    _INV['launched'].add((st['tag'], k))
    return api.run_job(image=IMAGE, command=['python', '-c', JOB_PY], flavor=st['flavor'], env={'REPO': REPO, 'TAG': st['tag'], 'JOBK': str(k)}, secrets={'HF_TOKEN': get_token()},
                       timeout=st['timeouts'][k], scheduling_timeout=timeout_scheduling, attempts=ATTEMPTS, labels={'ys_run': st['tag'], 'video': st['video'][:50], 'stage': 'film', 'k': str(k), 'chunks': hashlib.sha1(''.join(c['key'] for c in st['jobs'][k]).encode()).hexdigest()[:12]})


def _failed_jobs(st):
    """job indices of this run that ended without good chunks: a stage other than COMPLETED, or COMPLETED with bad chunks / a wrong environment / a failed fetch (hf_rev5_N1)"""
    return [k for k, m in enumerate(st['jobs_meta']) if m.get('settled') and (m.get('stage') not in (None, 'COMPLETED') or m.get('bad') or m.get('bad_keys'))]


def _merge(rc, r):
    if r not in (0, 3): return r if rc in (0, 3) else rc
    return 3 if (r == 3 and rc == 0) else rc


import contextlib


@contextlib.contextmanager
def locked(work):
    """one cloud call per work folder at a time, for run AND for the status / fetch / resume commands (hf_rev4_R5, hf_rev5_N4). Yields True, or False when another call holds it."""
    import fcntl
    pathlib.Path(work).mkdir(parents=True, exist_ok=True)
    with open(pathlib.Path(work) / 'cloud_runs.lock', 'w') as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: print(f'REFUSED: another cloud render call is using {work} (cloud_runs.lock); wait for it, nothing was launched'); yield False; return
        yield True


def run(video, work, n, paras, flavor, timeout=None, tooling=False, fixture=False, wait=True, api=None, keep=None, launch=True):
    """ONE LAUNCH PHASE PER INVOCATION. launch=True starts an invocation (render_video calls it once); the calls the render_video loop makes while it answers 3 pass launch=False: they only settle and fetch."""
    require_enabled()
    if launch: new_invocation()
    import heavylock      # Q12: a job launch is a heavy entry point; the calls that only wait and fetch are not
    with (heavylock.held('cloud_render launch') if launch else contextlib.nullcontext()), locked(work) as got:
        if not got: return 2
        try: return _run(video, work, n, paras, flavor, timeout, tooling, fixture, wait, api, keep, launch)
        except LaunchPending as e: print(f'STOPPED: {e}'); return 1


def _report_missing(work, video, miss, opens_note=''):
    """every run is settled and chunks are still missing: record each once, stop, print the chunks and the exact rerun command. The only way to pay again is a deliberate rerun."""
    for c in miss:
        if c['key'] not in _INV['noted']: note_failure(work, c['key'], 'missing')
    again = repeated_failures(work, [c['key'] for c in miss])
    print(f"STOPPED: {len(miss)} chunk(s) are still missing after every cloud job settled (chunks {sorted(c['i'] for c in miss)}); nothing is launched again by this call and nothing was filmed locally instead. "
          f"Deliberate rerun: python3 pipeline/render/engine/render_video.py {video} {work} --chunks --path cloud   (local instead: python3 pipeline/render/engine/render_video.py {video} {work} --chunks --path local)"
          + (f"; {len(again)} of them failed twice for the same reason and will NOT be sent again until {work}/cloud_failures.json is cleared after the cause is fixed" if again else ''))
    path_log(work, path='cloud', result='missing-after-settle', keys=[c['key'] for c in miss]); return 1


def _run(video, work, n, paras, flavor, timeout=None, tooling=False, fixture=False, wait=True, api=None, keep=None, launch=True):
    import jobids
    video = pathlib.Path(video).resolve(); work = pathlib.Path(work).resolve(); api = api or _api()
    keep_arg = keep; rc = 0; opens = open_runs(work); failed = False
    if opens: print(f"{len(opens)} open run(s) hold chunks of this video: resuming each, nothing is paid for twice")
    for o in opens:      # 1: settle and fetch EVERY open run, without waiting and without launching (hf_rev3_P1; also when every chunk is cached, hf_rev4_R3)
        if len(o['job_ids']) == len(o['jobs']): r = finish(api, work, o, slice_s=0); failed |= (r == 1); rc = _merge(rc, r)
    failed |= any(_failed_jobs(st) for st in open_runs(work))
    pool_fn = lambda: todo(video, work, paras)[1] if keep_arg is None else [c for c in keep_arg if not (work / 'chunks' / f"{c['key']}.mp4").exists()]
    # 2: THE LAUNCH PHASE, at the start of the invocation and only there: chunks that are not done, not held by any open run, not failed twice for the same reason.
    #    Nothing is launched when any run has a failed job or a bad chunk: the healthy jobs finish first, then the call stops and reports (pass 5).
    if launch and not failed:
        with launch_phase():
            for o in open_runs(work):      # jobs a crash left unlaunched: guard, then upload, then launch
                if len(o['job_ids']) < len(o['jobs']):
                    ok, lines = guard(o['estimate'], o['worst'], len(o['jobs']), o.get('tooling', False), spend_now=-own_estimate_rows(o)); print('\n'.join(lines))
                    if not ok: return 2
                    launch_all(api, work, o)
            held = held_keys(work); blocked = set(repeated_failures(work, [c['key'] for c in pool_fn()]))
            keep = [c for c in pool_fn() if c['key'] not in held and c['key'] not in blocked]      # not done, not held, not failed twice
            if keep:
                r = _launch_new_run(api, video, work, n, flavor, timeout, tooling, keep, jobids)
                if r: return r
    # 3: the wait loop only settles and fetches
    if wait:
        left = open_runs(work)
        if left:
            r = finish(api, work, left[-1], slice_s=540); failed |= (r == 1); rc = _merge(rc, r)
            for o in open_runs(work):
                if o['tag'] != left[-1]['tag'] and len(o['job_ids']) == len(o['jobs']): r2 = finish(api, work, o, slice_s=0); failed |= (r2 == 1); rc = _merge(rc, r2)
            if rc == 1 and open_runs(work): return 1      # a wait limit, or a fetch that failed and stays open: stop and say so
    if open_runs(work): return 3
    miss = pool_fn()      # every run is settled: what is still missing is recorded, reported and stops the call
    if miss: return _report_missing(work, video, miss)
    if rc == 0 and not failed: print('every chunk is cached')
    return 0


def _launch_new_run(api, video, work, n, flavor, timeout, tooling, keep, jobids):
    n = min(n, int(settings().get('cloud_jobs_max', 8)))      # ops/engine.json cloud_jobs_max
    jobs = split(keep, n); price = price_of(flavor, api); est, mins, basis = estimate(jobs, flavor, price); tos = timeouts(mins)
    if timeout: tos = [min(t, int(timeout)) for t in tos]
    worst = round(sum(t / 60 * price for t in tos) * ATTEMPTS, 4)      # every attempt can run to its timeout (review 2)
    print(f'{len(keep)} chunks over {len(jobs)} job(s); basis {basis}')
    ok, lines = guard(est, worst, len(jobs), tooling); print('\n'.join(lines))
    if not ok: return 2
    tag = jobids.new_tag(video.name[11:] or video.name, 'film')
    local_cmd = f'python3 pipeline/render/engine/render_video.py {video.relative_to(ROOT) if video.is_relative_to(ROOT) else video} {work} --chunks --path local'
    st = dict(tag=tag, tooling=bool(tooling), video=video.name, branch=branch_of(video), flavor=flavor, price=price, estimate=est, worst=worst, timeouts=tos, created=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
              jobs=[[dict(c) for c in j] for j in jobs], job_ids=[], jobs_meta=[{} for _ in jobs], local_command=local_cmd,
              join_command=f'python3 pipeline/render/engine/render_video.py {video} {work} --chunks --path cloud')
    save_state(work, st)                                          # the intent BEFORE any upload or launch
    for k, j in enumerate(jobs): cost_row(f'{tag}_{k} ESTIMATE (cloud render, {len(j)} chunks, {flavor})', est=round(est / len(jobs), 4), branch=st['branch'], tooling=tooling)
    st['uploaded'] = []; st['spec_up'] = False; save_state(work, st)
    launch_all(api, work, st)
    return 0


def ensure_uploaded(api, work, st, k):
    """the jobspec and job k's bundle are on the hub (confirmed by upload_file returning) BEFORE job k is launched; a crash during uploads leads to a re-upload here, never to a job without its bundle (hf_rev2_N4)"""
    work = pathlib.Path(work); api.create_repo(REPO, repo_type='dataset', private=True, exist_ok=True); tag = st['tag']
    if not st.get('spec_up'):
        api.upload_file(path_or_fileobj=json.dumps({'jobs': st['jobs'], 'commit': git('rev-parse', '--short', 'HEAD')}).encode(), path_in_repo=f'cloud/{tag}/jobspec.json', repo_id=REPO, repo_type='dataset')
        st['spec_up'] = True; save_state(work, st)
    if k not in st.setdefault('uploaded', []):
        tmp = pathlib.Path(tempfile.mkdtemp()); t = bundle(work, st['jobs'][k], tmp / f'work_{k}.tar'); mb = t.stat().st_size / 1e6
        api.upload_file(path_or_fileobj=str(t), path_in_repo=f'cloud/{tag}/work_{k}.tar', repo_id=REPO, repo_type='dataset'); t.unlink()
        st['uploaded'].append(k); save_state(work, st); print(f"job {k}: sent {mb:.1f} MB for {len(st['jobs'][k])} chunks")


def launch_all(api, work, st):
    """launch every job of the run that has no job yet (found by labels first), each only after its own upload is confirmed; only inside the launch phase"""
    with launch_phase(): return _launch_all(api, work, st)


def _launch_all(api, work, st):
    have = {j.labels.get('k'): j.id for j in api.list_jobs(labels={'ys_run': st['tag']})}
    ids = []
    for k in range(len(st['jobs'])):
        if len(st['job_ids']) > k: ids.append(st['job_ids'][k]); continue
        if str(k) in have: ids.append(have[str(k)]); continue
        ensure_uploaded(api, work, st, k)
        mark = st.setdefault('launching', {}).get(str(k))      # saved BEFORE run_job: a lagging job list never makes a second launch (hf_rev5_N5)
        if mark and time.time() - mark < LAUNCH_LAG: raise LaunchPending(f"job {k} of run {st['tag']} was being launched {int(time.time() - mark)} s ago and is not in the job list yet: look (python3 pipeline/render/cloud_render.py status --run {st['tag']} --work {work}) and run again in 2 minutes")
        st['launching'][str(k)] = time.time(); save_state(work, st)
        job = launch(api, st, work, k); st.setdefault('launched_at', {})[str(k)] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); ids.append(job.id); st['job_ids'] = ids + st['job_ids'][len(ids):]; save_state(work, st); print('launched', k, job.id)
    st['job_ids'] = ids; save_state(work, st)


def _live_jobs(st):
    """job indices of a run that still hold their chunks: not a job that ended without chunks"""
    return [k for k in range(len(st['jobs'])) if not (k < len(st['jobs_meta']) and st['jobs_meta'][k].get('settled') and st['jobs_meta'][k].get('stage') not in (None, 'COMPLETED'))]


def run_is_open(st):
    return len(st['job_ids']) < len(st['jobs']) or any((not m.get('settled')) or (m.get('stage') == 'COMPLETED' and not m.get('fetched')) for m in st['jobs_meta'])


def open_runs(work):
    """EVERY saved run that is not settled (the one source of truth for which run holds which chunk)"""
    return [st for st in (load_state(work) or {}).values() if run_is_open(st)]


def held_keys(work):
    """chunk keys held by any open run (a chunk that came back wrong, or whose job failed, is not held)"""
    held = set()
    for st in open_runs(work):
        bad = {x for m in st['jobs_meta'] for x in m.get('bad_keys', [])}
        for k in _live_jobs(st): held |= {c['key'] for c in st['jobs'][k]} - bad
    return held


def open_run(work, keys):
    """the first open run holding any of these chunk keys, else None (kept for callers; run() uses open_runs and held_keys)"""
    for st in open_runs(work):
        if held_keys_of(st) & set(keys): return st
    return None


def held_keys_of(st):
    bad = {x for m in st['jobs_meta'] for x in m.get('bad_keys', [])}; out = set()
    for k in _live_jobs(st): out |= {c['key'] for c in st['jobs'][k]} - bad
    return out


def own_estimate_rows(st):
    """dollars of this run's ESTIMATE rows that are really in this month's spend (none after a crash before they were written, none in another month; hf_rev4_R4)"""
    try:
        import spend as _sp; rows = _sp.detail(month=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m'))
        return round(sum(_sp.dollars(r) for r in rows if st['tag'] in (r.get('what') or '') and 'ESTIMATE' in (r.get('what') or '')), 4)
    except Exception: return 0.0


def resume_open(api, work, st, wait=True, slice_s=540):
    """the CLI resume / status / fetch: ONE invocation under the same lock as run() (hf_rev5_N4), with its own single launch phase for jobs a crash left unlaunched; then settle one slice."""
    require_enabled(); new_invocation()
    with locked(work) as got:
        if not got: return 2
        try:
            if len(st['job_ids']) < len(st['jobs']):
                ok, lines = guard(st['estimate'], st['worst'], len(st['jobs']), st.get('tooling', False), spend_now=-own_estimate_rows(st)); print('\n'.join(lines))      # the run's own ESTIMATE rows are already in the spend (hf_rev3_P3)
                if not ok: return 2
                with launch_phase(): launch_all(api, work, st)
            return finish(api, work, st, slice_s=slice_s) if wait else 3
        except LaunchPending as e: print(f'STOPPED: {e}'); return 1


def finish(api, work, st, tooling=None, slice_s=540):
    stages = poll(api, st['tag'], st['job_ids'], slice_s)
    rc = settle(api, work, st, stages, tooling)
    if rc == 3:
        la = st.get('launched_at') or {}; stamp = max(la.values()) if la else st['created']      # from the latest launch, not from when the run was first saved (hf_rev3_P2)
        t0 = datetime.datetime.strptime(stamp, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc); limit = (max(st['timeouts']) + SCHED_TIMEOUT) * ATTEMPTS + 600
        if (datetime.datetime.now(datetime.timezone.utc) - t0).total_seconds() > limit:      # the jobs cannot still be inside their own timeouts: stop waiting; look before cancelling
            print(f"STOPPED waiting: the jobs of run {st['tag']} were launched more than {limit // 60} min ago and are not finished. Look first: python3 pipeline/render/cloud_render.py status --run {st['tag']} --work {work}; cancel only a job that is truly stuck: python3 pipeline/render/cloud_render.py cancel --run {st['tag']} --work {work}")
            path_log(work, path='cloud', result='wait-limit', run=st['tag'], local_command=st.get('local_command', '')); return 1
    if rc == 3: print(f"still running: python3 pipeline/render/cloud_render.py status --run {st['tag']} --work {work}")
    return rc


def smoke(tooling=False, api=None):
    """The production job script on a 1-chunk fixture page (a few frames of the real template). -> exit code"""
    work = pathlib.Path(tempfile.mkdtemp()); fixture_page(work)
    import chunks, fonts; fonts.install(work)
    video = work / 'content/zz-smoke'; video.mkdir(parents=True)
    plan = chunks.chunk_plan(work / 'page.html'); print('fixture:', len(plan), 'chunk(s),', sum(c['n'] for c in plan), 'frames')
    rc = run(video, work, 1, None, 'cpu-upgrade', timeout=600, tooling=tooling, api=api)
    if rc == 0:
        got = sorted((work / 'chunks').glob('*.mp4')); print('SMOKE OK:', [f.name for f in got], 'env:', (work / '_cloud/env_0.json').read_text().replace('\n', ' ')[:300] if (work / '_cloud/env_0.json').exists() else '')
    return rc


def fixture_page(work, paragraphs=2, seconds=0.5):
    """a small built page: the real template with two paper-background paragraphs (about 15 frames), noise.png"""
    work = pathlib.Path(work); work.mkdir(parents=True, exist_ok=True); tm = (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()
    paras = [dict(t0=round(i * seconds, 3), bg='paper', cam=[1, 1.1, 0, 0]) for i in range(paragraphs)]
    for k, v in (('__BEATS__', '[]'), ('__PARAS__', json.dumps(paras)), ('__FACES__', '{}'), ('__LOGO__', '""'), ('__TOTAL__', str(paragraphs * seconds))): tm = tm.replace(k, v)
    (work / 'page.html').write_text(tm); (work / 'bg').mkdir(exist_ok=True)
    import numpy as np; from PIL import Image
    Image.fromarray((np.random.default_rng(7).random((540, 960)) * 255).astype('uint8')).save(work / 'noise.png'); return work / 'page.html'


def compare(a, b):
    """-> (psnr dB, ssim) of two videos of the same frames (ffmpeg's psnr and ssim filters; the lowest frame counts, not the mean)."""
    out = {}
    for name, flt in (('psnr', 'psnr=stats_file={f}'), ('ssim', 'ssim=stats_file={f}')):
        f = tempfile.mktemp(suffix='.log'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(a), '-i', str(b), '-lavfi', flt.format(f=f), '-f', 'null', '-'], check=True)
        vals = []
        for l in open(f):
            m = re.search(r'psnr_avg:(\S+)' if name == 'psnr' else r'All:(\S+)', l)
            if m: vals.append(float('inf') if m.group(1) == 'inf' else float(m.group(1)))
        out[name] = min(vals) if vals else 0.0
    return out['psnr'], out['ssim']


PARITY_PSNR, PARITY_SSIM = 38.0, 0.98


def parity(video, work, frames=30, para=None, tooling=True, api=None):
    """film one sample chunk locally and in the cloud with the same shoot.py and page; PSNR >= 38 dB and SSIM >= 0.98 on the worst frame. -> exit code"""
    import chunks
    video = pathlib.Path(video).resolve(); work = pathlib.Path(work).resolve(); plan = chunks.chunk_plan(work / 'page.html'); i = para if para is not None else len(plan) // 2
    c = dict(plan[i]); c.update(key=f'parity{i}x{frames}', z=c['a'] + frames, n=frames)
    loc = work / f'parity_local_{i}.mp4'
    subprocess.run([chunks.render_python(), str(ROOT / 'pipeline/render/engine/shoot.py'), str(work / 'page.html'), str(loc), '--range', str(c['a']), str(c['z'])], check=True, cwd=work)
    (work / 'chunks').mkdir(exist_ok=True); (work / 'chunks' / f"{c['key']}.mp4").unlink(missing_ok=True)
    rc = run(video, work, 1, None, 'cpu-upgrade', tooling=tooling, api=api, keep=[c])
    if rc: return rc
    cl = work / 'chunks' / f"{c['key']}.mp4"; psnr, ssim = compare(loc, cl); ok = psnr >= PARITY_PSNR and ssim >= PARITY_SSIM
    print(f"PARITY {'PASS' if ok else 'FAIL'}: paragraph {i}, {frames} frames, worst-frame PSNR {psnr:.2f} dB (>= {PARITY_PSNR:g}), SSIM {ssim:.4f} (>= {PARITY_SSIM:g})")
    json.dump(dict(paragraph=i, frames=frames, psnr=psnr, ssim=ssim, passed=ok), open(work / 'parity.json', 'w')); return 0 if ok else 1


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a: sys.exit(__doc__)
    require_enabled()
    tooling = '--tooling' in a
    if a[0] == 'smoke': sys.exit(smoke(tooling))
    elif a[0] == 'parity' and len(a) >= 3: sys.exit(parity(a[1], a[2], int(flag('--frames', 30)), int(flag('--para')) if flag('--para') else None, tooling=True))
    elif a[0] in ('plan', 'run') and len(a) >= 3:
        r = flag('--paras'); paras = (int(r.split('-')[0]), int(r.split('-')[-1])) if r else None; n = int(flag('--jobs', 4)); fl = flag('--flavor', 'cpu-upgrade')
        if a[0] == 'plan':
            plan, keep = todo(a[1], a[2], paras); jobs = split(keep, n); est, mins, basis = estimate(jobs, fl)
            for k, j in enumerate(jobs): print(f'job {k}: chunks {[c["i"] for c in j]} ({sum(c["n"] for c in j)} frames)')
            print(f'{len(keep)} of {len(plan)} chunks to film; estimate ${est} ({basis}); worst case ${round(sum(t / 60 * PRICE[fl] for t in timeouts(mins)) * ATTEMPTS, 4)} (all {ATTEMPTS} attempts)')
        else: sys.exit(run(a[1], a[2], n, paras, fl, flag('--timeout'), tooling))
    elif a[0] in ('status', 'fetch', 'resume', 'cancel') and flag('--run'):
        work = flag('--work', '.'); st = load_state(work, flag('--run'))
        if not st: sys.exit(f'no run {flag("--run")} in {work}/cloud_runs.json')
        api = _api()
        if a[0] == 'cancel':
            for jid in st['job_ids']: api.cancel_job(job_id=jid); print('cancelled', jid)
            path_log(work, path='cloud', result='cancelled', run=st['tag']); sys.exit(0)
        sys.exit(resume_open(api, work, st))      # status, fetch and resume: settle what finished under the lock; jobs a crash left unlaunched are launched once (tooling flag from the saved state)
    else: sys.exit(__doc__)

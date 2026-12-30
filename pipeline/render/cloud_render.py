#!/usr/bin/env python3
"""cloud_render.py (v2, minimal): film a video's body chunks on Hugging Face CPU Jobs. Built to be unable to pay twice.

  python3 pipeline/render/cloud_render.py plan    content/<folder> WORK [--jobs 8] [--paras 45-53]     which chunks go to which job, estimate and worst case (nothing launched)
  python3 pipeline/render/cloud_render.py run     content/<folder> WORK [--jobs 8] [--paras A-B] [--flavor cpu-upgrade] [--timeout S] [--tooling]
        no open run -> start one; then wait a slice, fetch, close. Exit 0 all chunks ok, 1 some are not ok (listed), 2 refused, 3 still running (call again: it never starts a second run).
  python3 pipeline/render/cloud_render.py status  --work WORK                                           the run record, every job, unknown stages flagged
  python3 pipeline/render/cloud_render.py wait|fetch --work WORK                                        poll (never launches) / download and verify
  python3 pipeline/render/cloud_render.py abandon --run TAG --work WORK                                 a human's decision: cancel live jobs, charge unseen jobs at the worst case, close
  python3 pipeline/render/cloud_render.py smoke [--tooling] | parity content/<folder> WORK [--frames N] [--para N]   (default: the whole paragraph)

THE DESIGN (21 Dec 2026, after six review rounds on the multi-run version): ONE run record per work folder (WORK/cloud_run.json), one lock (cloud_runs.lock), atomic synced writes.
`start` runs only when no record is open (or continues the same start after a crash, adopting jobs by label); it creates the record (the intent and an ESTIMATE row per job before anything
is uploaded), then launches every job. `wait` only polls (growing sleeps) and never launches. `fetch` downloads and verifies, marks each chunk ok / bad / failed, writes each ACTUAL row once,
and closes the record when every job is terminal and fetched. After close, chunks that are not ok are LISTED with the rerun command; nothing relaunches by itself and nothing falls back to
local. A new start films only the chunks that are not cached and refuses a chunk that has failed twice for the same reason (cloud_failures.json). A stage that is unknown, or a job that
cannot be found, is never assumed deleted: the run stays open, status shows it, and only `abandon` closes it. The cloud path is ON (22 Dec 2026, docs/PIPELINE.md): ops/engine.json
default_path "cloud" sends a full render's body chunks here; the paid-job switch (paidjob.off_reason: "paid_jobs" must be "on"; YS_PAID_JOBS=off) stops every upload and launch, while
status, wait, fetch and abandon always work, so an open run can still be looked at and closed.
The python `huggingface_hub` API does everything. Each job gets ONLY the files its own chunks load, runs the engine's own shoot.py --range, writes env.json and result.json and uploads each chunk
as it finishes (several at once, sized from the job's CPU quota; ffmpeg / x264 are pinned and checked before filming); whatever was uploaded comes back after a frame count and a playwright check against render_env.json. Image mcr.microsoft.com/playwright/python:v1.66.1-noble; HF_TOKEN is a hidden job secret, never printed."""
import collections, concurrent.futures as cf, contextlib, csv, datetime, hashlib, json, math, os, pathlib, re, subprocess, sys, tarfile, tempfile, threading, time, traceback
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for d in ('..', 'engine', '../imagery', '../qa', '../../scripts'): sys.path.insert(0, str((HERE / d).resolve()))
import paidjob      # shared with every paid job: row writer, atomic write, job stages, "the hub refused", the off switch
import heavylock      # Q12: one heavy job on this machine at a time
from paidjob import TERMINAL, branch_of, cost_row, git, now_utc, running_minutes, stage_of
from paidjob import atomic as _atomic, inspect_stage as _inspect_stage, refused as _refused, no_credit
FPS = 30
IMAGE = 'mcr.microsoft.com/playwright/python:v1.66.1-noble'
REPO = 'Greattests/youtube-studio-media'
PRICE = {'cpu-basic': 0.000167, 'cpu-upgrade': 0.0005}      # $ a minute (HfApi().list_jobs_hardware(), 21 Dec 2026); price_of() reads the live figure
FPS_MEASURED = {1: 4.8, 2: 8.3, 3: 12.5, 4: 19.3, 6: 16.1}      # [M] frames a second ONE cpu-upgrade job films, by chunks filmed at once (benchmark of 22 Dec 2026, job 6b2b36231ba84414f28bc559; single runs); SETUP_MIN: pip + apt + download [E]
SETUP_MIN = 2.0
SCHED_TIMEOUT = 300
SLOWEST_FPS = 1.7      # [M] the slowest film PROCESS seen (1.68 frames a second, 23 Dec 2026). Planning uses FPS_MEASURED; a timeout must survive this one.
SLOW_MARGIN = 1.25      # over that slowest rate: the next slow machine may be slower than the slowest seen
TIMEOUT_FLOOR = 1800      # seconds, when ops/engine.json has no cloud_timeout_s
ATTEMPTS = 2
VCPUS = {'cpu-basic': 2, 'cpu-upgrade': 8}      # HfApi().list_jobs_hardware(), 22 Dec 2026; the job reads its own cgroup quota and takes the smaller

JOBS_DEFAULT = 8      # cloud film jobs a run (Albert, 29 Dec 2026: faster). v6, 58 chunks: filming is bounded by the longest chunk from about 6 jobs; the price is per minute (docs/PIPELINE.md)
FETCH_THREADS = 6      # downloads of one job's chunks side by side; each still counts against HUB_CALLS_PER_MIN
COMMIT_GAP = 45      # [s] between two commits of chunks by ONE job, for up to 4 jobs: with more jobs each waits longer, so the hub sees no more commits an hour
HUB_CALLS_PER_MIN = 30      # a hard cap in code on calls to the hub (review 1 row 1): every call goes through Throttled and waits when the last minute is full
_sleep = lambda s: time.sleep(s)      # looked up at call time, so a test can run on a virtual clock
_clock = lambda: time.time()
_CALLS = collections.deque()


SAY_EVERY = 50      # seconds between two lines while this process waits (a silent client looks stalled)


@contextlib.contextmanager
def saying(what):
    """one line every SAY_EVERY seconds for as long as the block runs"""
    done = threading.Event(); t0 = time.time()
    def tick():
        while not done.wait(SAY_EVERY): print(f'still waiting: {what} ({time.time() - t0:.0f} s)', flush=True)
    t = threading.Thread(target=tick, daemon=True); t.start()
    try: yield
    finally: done.set(); t.join()


_CALLS_LOCK = threading.Lock()      # downloads run in threads


def _throttle():
    while True:
        with _CALLS_LOCK:
            now = _clock()
            while _CALLS and now - _CALLS[0] >= 60: _CALLS.popleft()
            if len(_CALLS) < HUB_CALLS_PER_MIN: _CALLS.append(now); return
            wait = max(0.5, 60 - (now - _CALLS[0]))
        _sleep(wait)


class Throttled:
    """the api, with every call (downloads too: api.hf_hub_download) counted against HUB_CALLS_PER_MIN. The count is per process: a CLI wait and a render in two processes can each make that many (review 2 row 5)."""
    def __init__(self, api): self._api = api
    def __getattr__(self, name):
        f = getattr(self._api, name)
        if not callable(f): return f
        def call(*a, **k):
            with saying(f'the hub call {name}'): _throttle(); return f(*a, **k)      # an upload or a download that hangs prints a line too
        return call


def _hf_download(*a, **k):
    import huggingface_hub; return huggingface_hub.hf_hub_download(*a, **k)      # looked up at call time


def _download(self, *a, **k):
    with saying('a download from the hub'): _throttle(); return _hf_download(*a, **k)


Throttled.hf_hub_download = _download      # downloads go through the same object and the same count (review 2 row 5)


def throttled(api): return api if isinstance(api, Throttled) else Throttled(api)


JOB_PY = r'''
import concurrent.futures as cf, hashlib, json, os, pathlib, platform, random, re, subprocess, sys, tarfile, threading, time
def sh(cmd, **k): return subprocess.run(cmd, check=True, **k)
t_start = time.time(); K = int(os.environ['JOBK']); TAG = os.environ['TAG']; REPO = os.environ['REPO']
# a line at least every 30 s, whatever the job is doing (a silent paid job looks stalled): the stage, and frames done per chunk while filming
NOW = dict(stage='setting up', filming={}, done=0, total=0, frames=0, all_frames=0)      # filming: paragraph -> (frame counter file, its frames)
def counted(f):
    try: return int(pathlib.Path(f).read_text())
    except (OSError, ValueError): return 0
def progress():
    live = [(i, counted(f), n) for i, (f, n) in sorted(NOW['filming'].items())]
    text = 'progress %d s: %s' % (time.time() - t_start, NOW['stage'])
    if NOW['total']: text += '; %d/%d chunks, %d/%d frames' % (NOW['done'], NOW['total'], NOW['frames'] + sum(x[1] for x in live), NOW['all_frames'])
    if NOW.get('failed'): text += '; %d FAILED' % NOW['failed']
    print(text + ''.join('; chunk %d %d/%d' % x for x in live), flush=True)
def beat():
    every = float(os.environ.get('YS_PROGRESS_S', 25)); tick = threading.Event()
    while not tick.wait(every): progress()
threading.Thread(target=beat, daemon=True).start()
def stage(name): NOW['stage'] = name; progress()
stage('installing python packages')
sh([sys.executable, '-m', 'pip', 'install', '-q', 'playwright==1.66.1', 'pillow', 'numpy', 'huggingface_hub'], stdout=subprocess.DEVNULL)
from huggingface_hub import HfApi, hf_hub_download, CommitOperationAdd
api = HfApi()
def retry(what, fn, tries=8):
    gap = 5
    for a in range(tries):
        try: return fn()
        except Exception as e:
            if a == tries - 1: raise
            print('retry', what, a + 1, type(e).__name__, str(e)[:200], flush=True); time.sleep(gap + random.random() * gap); gap = min(120, gap * 2)
w = pathlib.Path(os.environ.get('YS_JOB_DIR', '/w')); w.mkdir(exist_ok=True)
stage('downloading the bundle')
for f in ('work_%d.tar' % K, 'jobspec.json'): retry(f, lambda: hf_hub_download(REPO, 'cloud/%s/%s' % (TAG, f), repo_type='dataset', local_dir=str(w)))
sh(['tar', 'xf', str(w / ('cloud/%s/work_%d.tar' % (TAG, K))), '-C', str(w)])
spec = json.load(open(w / ('cloud/%s/jobspec.json' % TAG))); pins = spec['pins']; out = w / 'out'; out.mkdir(exist_ok=True); work = w / 'work'
DEST = 'cloud/%s/out_%d' % (TAG, K)
# shoot.py takes the heavy lock (Q12): the job takes it once (a lock of its own, in the job folder), so the films it runs side by side are its children and pass
os.environ.setdefault('YS_HEAVY_LOCK', str(w / 'heavy.lock')); sys.path.append(str(work)); import heavylock
heavylock.acquire('cloud film job', min_gb=1.5)
def commit(files, message):
    retry(message, lambda: api.create_commit(repo_id=REPO, repo_type='dataset', commit_message=message, operations=[CommitOperationAdd(path_in_repo='%s/%s' % (DEST, pathlib.Path(f).name), path_or_fileobj=str(f)) for f in files]))
def stop(why):
    (out / 'stop.json').write_text(json.dumps(dict(reason=why))); print('STOPPED BEFORE FILMING:', why, flush=True); commit([out / 'stop.json'], 'stop %s %d' % (TAG, K)); sys.exit(3)
# ffmpeg is installed at the pinned version and checked BEFORE any filming: another build gives other bytes and every chunk would be thrown away after it was paid for
pathlib.Path(os.environ.get('YS_APT_DIR', '/etc/apt/preferences.d')).joinpath('ys-ffmpeg').write_text(spec['apt_preferences'])
stage('installing ffmpeg')
for a in range(3):      # a mirror fault (hash mismatch, timeout) usually passes
    r = subprocess.run('(apt-get update -qq && apt-get install -y -qq --allow-downgrades ffmpeg=%s) 2>&1' % pins['apt'], shell=True, capture_output=True, text=True)
    if not r.returncode: break
    print('retry apt', a + 1, r.stdout[-200:], flush=True)
    if a < 2: time.sleep(15 * (a + 1))
if r.returncode: stop('__APT_FAILED__ ffmpeg %s after 3 tries (a mirror fault, or that version has left the package index): %s' % (pins['apt'], r.stdout[-400:]))
stage('checking the encoder and browser')
def v(cmd): return subprocess.run(cmd, capture_output=True, text=True).stdout.strip().split('\n')[0]
ffline = v(['ffmpeg', '-version']); fftok = ffline.split()[2] if len(ffline.split()) > 2 else ffline
x = re.search(rb'x264 - core (\d+) (r\d+)', subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=64x64:d=0.1', '-frames:v', '1', '-c:v', 'libx264', '-f', 'h264', '-'], capture_output=True).stdout)
x264 = ('core %s %s' % (x.group(1).decode(), x.group(2).decode())) if x else None
playwright_v = __import__('importlib.metadata').metadata.version('playwright')
for name, got, want in (('ffmpeg', fftok, pins['ffmpeg']), ('x264', x264, pins['x264']), ('playwright', playwright_v, pins['playwright'])):
    if got != want: stop('the job has %s %s, render_env.json pins %s' % (name, got, want))
from playwright.sync_api import sync_playwright
with sync_playwright() as p: b = p.chromium.launch(); chrome = b.version; b.close()
def cpu_allowance():
    # what this job may really use: the cgroup quota, never os.cpu_count() (an 8 vCPU job sees the host's 64)
    for f in (os.environ.get('YS_CGROUP_CPU_MAX', '/sys/fs/cgroup/cpu.max'),):
        try:
            q, per = open(f).read().split()
            if q != 'max': return max(1, min(spec['vcpus'], int(int(q) / int(per))))
        except (OSError, ValueError): pass
    try:
        q = int(open('/sys/fs/cgroup/cpu/cpu.cfs_quota_us').read()); per = int(open('/sys/fs/cgroup/cpu/cpu.cfs_period_us').read())
        if q > 0 and 'YS_CGROUP_CPU_MAX' not in os.environ: return max(1, min(spec['vcpus'], q // per))
    except (OSError, ValueError): pass
    return max(1, spec['vcpus'])
cpus = cpu_allowance(); workers = max(1, min(spec['workers'], cpus))
sha = lambda f: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
env = dict(x264=x264, playwright=playwright_v, chromium=chrome, ffmpeg=ffline, python=platform.python_version(), machine=platform.machine(), cpu=next((l.split(':', 1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), None),
           fonts={f.name: sha(f) for f in sorted((work / 'fonts').glob('*')) if f.is_file()}, shoot_sha=sha(work / 'shoot.py'), page_sha=sha(work / 'page.html'), commit=spec.get('commit', ''), cpus=cpus, workers=workers)
(out / 'env.json').write_text(json.dumps(env, indent=1))
def listed():
    try: return {f.path.rsplit('/', 1)[1] for f in api.list_repo_tree(REPO, path_in_repo=DEST, repo_type='dataset')}
    except Exception as e:
        if 'EntryNotFound' in type(e).__name__: return set()
        raise
there = retry('list', listed)      # a second attempt of this job films only what the first did not upload
def frames(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip() or 0)
# shoot.py is NOT changed (its hash is part of every chunk key): it runs as it is, inside a few lines that count the screenshots it takes, for the progress line
COUNTING = """
import os, runpy, sys
count_file = sys.argv[1]; sys.argv = sys.argv[2:]
try:
    from playwright.async_api import Page
    shot = Page.screenshot; taken = [0]
    async def counting(self, *a, **k):
        picture = await shot(self, *a, **k); taken[0] += 1
        if taken[0] % 10 == 0:
            try:
                with open(count_file, 'w') as f: f.write(str(taken[0]))
            except OSError: pass      # a count that cannot be written must never fail a film
        return picture
    Page.screenshot = counting
except ImportError: print('no frame counts: playwright.async_api cannot be imported', flush=True)
runpy.run_path(sys.argv[0], run_name='__main__')
"""
def film(c):
    f = out / (c['key'] + '.mp4'); t0 = time.time(); count_file = out / (c['key'] + '.frames'); NOW['filming'][c['i']] = (count_file, c['n'])
    sh([sys.executable, '-c', COUNTING, str(count_file), str(work / 'shoot.py'), str(work / 'page.html'), str(f), '--range', str(c['a']), str(c['z'])], cwd=str(work))
    return f, dict(key=c['key'], i=c['i'], frames=frames(f), expected=c['n'], seconds=round(time.time() - t0, 1))
todo = sorted((c for c in spec['jobs'][K] if c['key'] + '.mp4' not in there), key=lambda c: -c['n'])      # longest first
GAP = float(os.environ.get('YS_COMMIT_GAP', 45))      # finished chunks are committed at once, or with the next ones when the last commit is under GAP seconds old (the hub limits commits an hour)
done = []; failed = []; pending = [out / 'env.json']; last = 0.0; t_film = time.time()
NOW.update(total=len(todo), all_frames=sum(c['n'] for c in todo)); stage('filming %d chunks, %d at once' % (len(todo), workers))
with cf.ThreadPoolExecutor(workers) as ex:
    left = {ex.submit(film, c): c for c in todo}
    while left:
        ready, _ = cf.wait(left, timeout=5, return_when=cf.FIRST_COMPLETED)
        for fut in ready:
            c = left.pop(fut); NOW['filming'].pop(c['i'], None)
            try: f, row = fut.result()
            except Exception as e:      # not counted as filmed; the line says how it ended and which frames (the command itself is long and says nothing)
                failed.append(c['i']); NOW['failed'] = len(failed); why = 'exit status %s' % e.returncode if isinstance(e, subprocess.CalledProcessError) else str(e)[:200]
                print('chunk', c['i'], 'FAILED:', why, '; frames', c['a'], 'to', c['z'], flush=True); continue
            NOW['done'] += 1; NOW['frames'] += c['n']; done.append(row); pending.append(f); print('chunk', c['i'], row['frames'], 'of', c['n'], 'frames,', row['seconds'], 's', flush=True)
        if any(str(f).endswith('.mp4') for f in pending) and (not left or time.time() - last >= GAP):
            commit(pending, 'chunks %s %d' % (TAG, K)); pending = []; last = time.time()
film_seconds = round(time.time() - t_film, 1); stage('uploading the result')
(out / 'result.json').write_text(json.dumps(dict(tag=TAG, k=K, chunks=done, failed=failed, workers=workers, cpus=cpus, film_seconds=film_seconds, seconds=round(time.time() - t_start, 1)), indent=1))
commit(pending + [out / 'result.json'], 'result %s %d' % (TAG, K))
print('UPLOADED', K, flush=True)
if failed: sys.exit(1)
'''
APT_FAILED = 'apt could not install'      # the job's stop reason when apt itself failed; not an 'env' failure (another encoder was never seen)
JOB_PY = JOB_PY.replace('__APT_FAILED__', APT_FAILED)


def failure_reason(problems, default):
    """the word noted in cloud_failures.json for a job's problems"""
    if any(APT_FAILED in m for m in problems): return 'apt'
    return 'env' if any('render_env.json pins' in m for m in problems) else default


def job_pins():
    """what the job must run, from render_env.json (the apt version of Ubuntu noble's release pocket, which stays in the index, is derived from the pinned ffmpeg version; nothing is added to
    render_env.json itself because it is part of every chunk key)"""
    pins = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text()); tok = pins['ffmpeg_version'].split()[2]
    return dict(ffmpeg=tok, apt='7:' + tok, x264=pins['x264'], playwright=pins['playwright'])


def apt_preferences():
    """ffmpeg's own libraries are held at the same version as ffmpeg, even when a newer one is in noble-updates"""
    return 'Package: ffmpeg libav* libsw* libpostproc*\nPin: version %s\nPin-Priority: 1001\n' % job_pins()['apt']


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
            if h.name == flavor and getattr(h, 'unit_cost_usd', None) is not None:
                v = float(h.unit_cost_usd) if getattr(h, 'unit_label', 'minute') == 'minute' else float(h.unit_cost_usd) / 60
                if 0 < v < float('inf'): return v      # a price of 0, below 0, NaN or inf is not a price: the table's figure stands (a $0 price made every worst case $0)
    except Exception: pass
    return PRICE[flavor]


def workers_per_job(flavor='cpu-upgrade'):
    """how many chunks one job films at once: ops/engine.json cloud_workers_per_job, never more than the flavour's vCPUs"""
    return max(1, min(whole_setting('cloud_workers_per_job', 1), VCPUS.get(flavor, 2)))


def fps_of(workers):
    """frames a second of one job with this many chunks at once (FPS_MEASURED; a count that was not measured takes the nearest measured one below it)"""
    return FPS_MEASURED[max([w for w in FPS_MEASURED if w <= workers] or [1])]


def fps_estimate(frames, longest=0, workers=1):
    """-> (seconds of filming in one job, basis). A job cannot finish before its longest chunk has been filmed by one process."""
    return max(frames / fps_of(workers), longest / fps_of(1)), f'[M] {fps_of(workers):g} frames a second a job with {workers} chunk(s) at once (cpu-upgrade benchmark, docs/PIPELINE.md)'


def setup_minutes():
    import stagetime
    s, n, text = stagetime.estimate('cloud_setup', 1, path='cloud')
    return (s / 60, '[M]') if s is not None else (SETUP_MIN, '[E]')


def estimate(jobs, flavor='cpu-upgrade', price=None, workers=None):
    """-> (usd, minutes per job list, basis text)"""
    price = price or PRICE[flavor]; mins = []; basis = ''; sm, tag = setup_minutes(); workers = workers or workers_per_job(flavor)
    for j in jobs:
        s, basis = fps_estimate(sum(c['n'] for c in j), max((c['n'] for c in j), default=0), min(workers, len(j) or 1)); mins.append(sm + s / 60)
    basis += f'; setup {sm:.1f} min {tag}'
    return round(sum(m * price for m in mins), 4), mins, basis


def slow_seconds(job, workers):
    """one job at the slowest measured rate: its longest chunk in one process, or all its frames over `workers` processes, whichever is longer; plus setup"""
    frames = [c['n'] for c in job]
    if not frames: return 0
    return SETUP_MIN * 60 + max(max(frames), sum(frames) / min(workers, len(frames))) / SLOWEST_FPS * SLOW_MARGIN


def timeouts(mins, jobs=None, workers=1):
    """per-job timeout in seconds: the largest of the floor (ops/engine.json cloud_timeout_s), 1.5 x the estimate + 5 minutes, and (with the jobs' chunks) the job at the slowest measured rate"""
    floor = whole_setting('cloud_timeout_s', TIMEOUT_FLOOR)
    slow = [slow_seconds(j, workers) for j in jobs] if jobs is not None else [0] * len(mins)
    return [max(floor, int((m * 1.5 + 5) * 60), math.ceil(t)) for m, t in zip(mins, slow)]


def settings():
    sys.path.insert(0, str(ROOT / 'scripts')); import engine      # the one reader of the settings file: an object, no key twice
    try: return engine.load_settings(ROOT / 'ops/engine.json')
    except (OSError, ValueError): return {}


def whole_setting(key, default, top=4 * 3600):
    """a whole number of ops/engine.json that sizes a paid run (a timeout in seconds, a number of jobs or of workers): 1 to `top`, or a named refusal. A word, a NaN or a
    negative there used to end in a raw ValueError, or to size the run by it."""
    import spend_guard
    spend_guard.settings()      # a settings file that cannot be read is a named refusal, never the built-in figure in silence
    v = settings().get(key, default)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not (1 <= v <= top) or v != int(v):      # NaN fails the range test; inf too, before int() is asked
        raise SystemExit(f'REFUSED: ops/engine.json {key} is {str(v)[:40]!r}: it must be a whole number from 1 to {top}. Nothing was launched.')
    return int(v)


def video_cap(video, base):
    """-> (the video's budget in $, where it comes from): scripts/engine.py video_budget(), the ONE answer every money guard uses."""
    import engine
    return engine.video_budget(video, base)[:2]


def video_guard(video, worst, spend_now=0.0):
    """-> (ok, line): what sessions/costs.csv (this worktree) already logs for this video, plus open paidjob jobs of other worktrees, plus this run's worst case, against the video's budget. An open CLOUD run of another worktree is not seen until its rows are merged"""
    import clock, spend_guard
    if not isinstance(video, (str, pathlib.PurePath)): return False, f'REFUSED: the video was handed to the video-budget check as a {type(video).__name__}, not a folder; nothing is launched without it'
    worst = spend_guard.amount_value(worst, "the cloud render's worst case"); spend_now = 0.0 + spend_now if isinstance(spend_now, (int, float)) and not isinstance(spend_now, bool) and -1e9 <= spend_now <= 1e9 else spend_guard.amount_value(None, 'the spend already counted for this run')
    name = pathlib.Path(video).name; bad = spend_guard.test_run_problem(name, None)
    if bad: return False, bad      # a render is never a repo test run: the test line's name is refused, not judged as a video
    vs, _, vb, _ = spend_guard.logged(name, clock.today()); rows = spend_guard.ledger()      # the rows logged() has just counted
    vs += sum(paidjob.not_in_ledger(r, rows) for r in paidjob.records() if r['video'] == name)      # open jobs at their worst case, and finished jobs whose ACTUAL row is not in this ledger at their cost (paidjob.guard's own rule)
    cap, why = video_cap(video, vb)
    if vs + spend_now + worst > cap + 1e-9: return False, f'REFUSED: ${vs + spend_now:.2f} already logged for video {name} plus this worst case ${worst:.2f} would pass its ${cap:.2f} video budget ({why}); ask Albert'
    return True, f'video {name}: ${vs:.2f} of ${cap:.2f} logged ({why})'


def guard(est, worst, jobs, tooling=False, spend_now=0.0, video=None):
    """-> (ok, lines). The run limit is checked on the ESTIMATE (Albert, 21 Dec 2026: "Estimated cost"); the worst case is always printed. A video's run is also held to the video budget."""
    import spend_guard
    est, worst = spend_guard.amount_value(est, "the cloud render's estimate"), spend_guard.amount_value(worst, "the cloud render's worst case")      # a NaN is over no limit and past no budget
    if isinstance(spend_now, bool) or not isinstance(spend_now, (int, float)) or not (-1e9 <= spend_now <= 1e9): raise SystemExit(f'REFUSED: the spend already counted for this run is {str(spend_now)[:40]!r}: not a finite amount. Nothing is launched.')
    spend_guard.settings()      # ops/engine.json must be readable, or a named refusal: settings() here reads an unreadable file as {}, and the two limits below would read as the built-in $3 and $40
    s = settings(); limit = spend_guard.limit_of(s, 'run_limit_usd', 3); lines = [f'estimate ${est:.4f} over {jobs} job(s); worst case ${worst:.4f}; run limit ${limit:g} on the estimate']; ok = True
    if est > limit: ok = False; lines.append(f'REFUSED: the estimate ${est:.2f} is over the ${limit:g} run limit; split the run or ask Albert')
    try:
        import spend as _sp; month = spend_guard.limit_of(s, 'month_budget_usd', 40); sofar = _sp.spend(month=spend_guard.month_now(), rows=spend_guard.ledger())      # a limit that is not a number, or a ledger that cannot be read, is a named refusal (SystemExit)
        if sofar + spend_now + worst > month: ok = False; lines.append(f'REFUSED: this month ${sofar:.2f} + worst case ${worst:.2f} is past the ${month:g} month budget')
    except Exception as e: ok = False; lines.append(f'REFUSED: the month-budget check could not run ({type(e).__name__}); nothing is launched without it')
    if video and not tooling:      # tooling rows are never charged to a video; they have their own cap below
        try: good, line = video_guard(video, worst, spend_now)
        except Exception as e: good, line = False, f'REFUSED: the video-budget check could not run ({type(e).__name__}: {str(e)[:100]}); nothing is launched without it'
        ok = ok and good; lines.append(line)
    if tooling:
        import tooling_spend
        if not tooling_spend.room(max(0.0, worst + spend_now)): ok = False; lines.append(f'REFUSED: tooling ${tooling_spend.total():.2f} + worst case ${worst:.2f} is past the ${tooling_spend.CAP:g} cap')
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
        for n in ('shoot.py', 'heavylock.py', 'diskcheck.py', 'pagefonts.py'): t.add(ROOT / 'pipeline/render/engine' / n, f'work/{n}')      # shoot.py imports the lock (Q12) and the font loader
    return out


# ---------- state and money ----------
def _api():
    from huggingface_hub import HfApi
    return HfApi()


def path_log(work, **kv):
    f = pathlib.Path(work) / 'path_log.json'
    try: d = json.loads(f.read_text())
    except (OSError, ValueError): d = []
    d.append(dict(kv, utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))); _atomic(f, json.dumps(d, indent=1))


KNOWN = ('SCHEDULING', 'RUNNING', 'COMPLETED', 'ERROR', 'CANCELED', 'DELETED')


FETCH_LOCK_WAIT, REGAIN_WAIT = 600, 3600      # seconds a fetch decode, and the render after the cloud step, wait for another heavy job here
class HeavyBusy(RuntimeError): pass      # another heavy job kept the lock: the job stays unfetched (waiting_lock), it is not a failed download, and neither fetch nor abandon may close the run over it


def acquire_waiting(what, seconds, **kw):
    """heavylock.acquire that waits up to `seconds` (or YS_HEAVY_WAIT if longer) for another heavy job instead of refusing at once, and says so while it waits (a silent client looks stalled)"""
    was = os.environ.get('YS_HEAVY_WAIT'); total = max(float(was or 0), seconds); t0 = time.time()
    try:
        while True:
            os.environ['YS_HEAVY_WAIT'] = str(max(0.0, min(SAY_EVERY, total - (time.time() - t0))))
            try: return heavylock.acquire(what, **kw)
            except SystemExit as e:
                if 'another heavy job' not in str(e) or time.time() - t0 >= total: raise
                print(f'{what}: still waiting for another heavy job on this machine ({time.time() - t0:.0f} s of up to {total:.0f} s)', flush=True)
    finally:
        if was is None: os.environ.pop('YS_HEAVY_WAIT', None)
        else: os.environ['YS_HEAVY_WAIT'] = was


@contextlib.contextmanager
def decode_lock(what):
    """the heavy lock around one downloaded chunk's decode check (ffmpeg, review C14), held only for that check"""
    try: mine = acquire_waiting(what, FETCH_LOCK_WAIT, release_at_exit=False)
    except SystemExit as e:
        if 'another heavy job' not in str(e): raise
        raise HeavyBusy(str(e))
    try: yield
    finally: heavylock.release(mine)


def fetch_job(api, tag, k, work, jobs):
    """take whatever job k has uploaded (cloud/<tag>/out_<k>/, one file a chunk) and move each chunk with the right frame count into WORK/chunks. A job that crashed late loses only the chunks it
    never uploaded. -> (ok count, problems, keys of chunks that are not here or came back wrong). Raises when the hub cannot be asked or a download fails: the next fetch takes the rest."""
    import shutil, chunks, media_safe
    api = throttled(api); work = pathlib.Path(work); cache = work / 'chunks'; cache.mkdir(exist_ok=True); d = f'cloud/{tag}/out_{k}'; keys = [c['key'] for c in jobs[k]]
    try: names = {f.path.rsplit('/', 1)[1] for f in api.list_repo_tree(REPO, path_in_repo=d, repo_type='dataset')}
    except Exception as e:
        if 'EntryNotFound' not in type(e).__name__: raise
        names = set()
    local = work / '_cloud'
    def get(name): return pathlib.Path(api.hf_hub_download(REPO, f'{d}/{name}', repo_type='dataset', local_dir=str(local)))
    def read(name):
        if name not in names: return {}
        f = get(name)
        try: data = json.loads(f.read_text())
        except (OSError, ValueError): data = {}
        (local / f'{name[:-5]}_{k}.json').write_text(json.dumps(data)); return data
    stopped = read('stop.json')
    if stopped and 'env.json' not in names and not any(n.endswith('.mp4') for n in names): return 0, [f"job {k} stopped before filming: {stopped.get('reason')}"], keys
    ej = read('env.json'); read('result.json'); pins = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text()); got = ej.get('playwright')
    if not any(n.endswith('.mp4') for n in names): return 0, [f'job {k} uploaded no chunk'], keys
    if got != pins['playwright']:      # the job's own record of what it ran must equal the pin, or its chunks are not cached (hf_rev2_N6)
        return 0, [f"job {k} ran playwright {got or 'unknown (no env.json)'}, render_env.json pins {pins['playwright']}: its chunks were not cached"], keys
    for key, want, same in (('ffmpeg', pins.get('ffmpeg_version'), lambda g, w: __import__('fingerprint').ffmpeg_token(g) == __import__('fingerprint').ffmpeg_token(w)), ('x264', pins.get('x264'), lambda g, w: g == w)):      # another ffmpeg / x264 gives other bits (review 5 row 6)
        if want and not same(ej.get(key), want): return 0, [f'job {k} ran {key} {ej.get(key) or "unknown"}, render_env.json pins {want}: its chunks were not cached'], keys
    ok, bad, bad_keys = 0, [], []
    pool = cf.ThreadPoolExecutor(FETCH_THREADS)      # the downloads run side by side; the decode checks stay one at a time (one heavy job)
    coming = {n: pool.submit(get, n) for c in jobs[k] if (n := f"{c['key']}.mp4") in names and not (cache / n).exists()}
    try:
        for c in jobs[k]:
            name = f"{c['key']}.mp4"; final = cache / name
            if final.exists(): ok += 1; continue      # taken by an earlier try of this fetch
            have = 0
            if name in names:
                f = coming[name].result(); have = chunks.nframes(f)
                if have == c['n']:
                    with decode_lock(f"cloud fetch decode {c['key']}"): why = media_safe.decode_problem(f)      # the right count can still hide damaged frames
                else: why = f"{have} frames, expected {c['n']}"
                if not why: os.replace(f, final); media_safe.stamp(final); ok += 1; print(f"job {k}: chunk {c['i']} downloaded and checked ({have} frames; {ok} of {len(jobs[k])})", flush=True); continue      # stamped: chunks.usable does not decode it a second time
                f.unlink(missing_ok=True)
            else: why = f"0 frames, expected {c['n']}"
            bad.append(f"chunk {c['i']}: {why}: not cached"); bad_keys.append(c['key'])
    finally: pool.shutdown(wait=True, cancel_futures=True)
    return ok, bad, bad_keys


def failures_file(work): return pathlib.Path(work) / 'cloud_failures.json'


def note_failure(work, key, reason):
    f = failures_file(work); d = json.loads(f.read_text()) if f.exists() else {}; d.setdefault(key, []).append(reason); _atomic(f, json.dumps(d))


def repeated_failures(work, keys):
    """-> chunk keys that have already failed twice for the same reason in a cloud run"""
    f = failures_file(work); d = json.loads(f.read_text()) if f.exists() else {}
    return sorted(k for k in keys if any(d.get(k, []).count(r) >= 2 for r in set(d.get(k, []))))


@contextlib.contextmanager
def locked(work):
    """one cloud call per work folder at a time, for run AND for the status / fetch / resume commands (pass 4 R5, pass 5 N4). Yields True, or False when another call holds it."""
    import fcntl
    pathlib.Path(work).mkdir(parents=True, exist_ok=True)
    with open(pathlib.Path(work) / 'cloud_runs.lock', 'w') as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: print(f'REFUSED: another cloud render call is using {work} (cloud_runs.lock); wait for it, nothing was launched'); yield False; return
        yield True


# ---------- the run record: ONE cloud run per work folder at a time ----------
STATE = 'cloud_run.json'; HISTORY = 'cloud_history.json'
LIVE = ('SCHEDULING', 'RUNNING')


def state_file(work): return pathlib.Path(work) / STATE


def load_run(work):
    f = state_file(work)
    return json.loads(f.read_text()) if f.exists() else None


def save_run(work, rec): _atomic(state_file(work), json.dumps(rec, indent=1))


def is_open(rec): return bool(rec) and rec.get('state') == 'open'


class LaunchPending(RuntimeError): pass
class LaunchRefused(RuntimeError): pass      # the hub refused to create the job (HTTP 400 / 422): no job exists (review 4 row 7)


def _spec(rec): return [j['chunks'] for j in rec['jobs']]


def ensure_uploaded(api, work, rec, ks):
    """the jobspec and the bundles of jobs `ks` are on the hub BEFORE any of them is launched: ONE commit, whose files the hub client sends side by side (23 Dec 2026; it was one upload after another)"""
    from huggingface_hub import CommitOperationAdd
    todo_jobs = [rec['jobs'][k] for k in ks if not rec['jobs'][k].get('uploaded')]
    if rec.get('spec_up') and not todo_jobs: return
    import shutil; tag = rec['tag']; t0 = _clock(); ops = []; sizes = []
    api.create_repo(REPO, repo_type='dataset', private=True, exist_ok=True)
    if not rec.get('spec_up'):
        ops.append(CommitOperationAdd(path_in_repo=f'cloud/{tag}/jobspec.json', path_or_fileobj=json.dumps({'jobs': _spec(rec), 'commit': git('rev-parse', '--short', 'HEAD'), 'pins': job_pins(), 'apt_preferences': apt_preferences(), 'workers': rec.get('workers', 1), 'vcpus': VCPUS.get(rec['flavor'], 2)}).encode()))
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        for job in todo_jobs:
            k = job['k']; t = bundle(work, job['chunks'], tmp / f'work_{k}.tar'); sizes.append(f"job {k}: {t.stat().st_size / 1e6:.1f} MB for {len(job['chunks'])} chunks")
            ops.append(CommitOperationAdd(path_in_repo=f'cloud/{tag}/work_{k}.tar', path_or_fileobj=str(t)))
        print(f'sending {len(todo_jobs)} bundle(s) side by side', flush=True)
        api.create_commit(repo_id=REPO, repo_type='dataset', commit_message=f'cloud film bundles {tag}', operations=ops)
    finally: shutil.rmtree(tmp, ignore_errors=True)      # also when the upload fails (review 2 row 8)
    rec['spec_up'] = True
    for job in todo_jobs: job['uploaded'] = True
    save_run(work, rec); print('\n'.join(sizes + [f'bundles sent in {_clock() - t0:.0f} s']), flush=True)


def take_in(api, work, rec):
    """The jobs of this run that are already out get their ids in the record. Launches and uploads nothing, so it comes before every refusal (off switch, money guard, empty account): a running, paid job is never left without its id. -> {k: job}"""
    have = {j.labels.get('k'): j for j in api.list_jobs(labels={'ys_run': rec['tag']})}
    for k, job in enumerate(rec['jobs']):
        if not job.get('job_id') and not job['terminal'] and str(k) in have: job['job_id'] = have[str(k)].id; job['stage'] = stage_of(have[str(k)]); save_run(work, rec); print(f'job {k}: adopted {job["job_id"]}')
    return have


def launch_jobs(api, work, rec):
    """THE ONLY PLACE A JOB IS CREATED. For each job: adopt the one that carries the run's label (ys_run) and its k, else upload and create it. A 'launching' mark that finds no job stops everything: a job may exist that the list does not show yet, so a human looks (status) and abandons if none."""
    from huggingface_hub import get_token
    have = take_in(api, work, rec)
    need = [k for k, job in enumerate(rec['jobs']) if not (job.get('job_id') or job['terminal'] or job.get('launching') or str(k) in have)]
    if need and not paidjob.off_reason():
        ok, line = paidjob.credit_left(api, rec['estimate'] * len(need) / len(rec['jobs'])); print(line)      # only the jobs that will really be created
        if not ok: raise LaunchRefused(f"{line} Run {rec['tag']} stays open and nothing of it is lost: do not abandon it; after the top-up run the same command again and it goes on.")
    if need and not paidjob.off_reason(): ensure_uploaded(api, work, rec, need)      # every bundle first, side by side; then the jobs are created one by one
    for k, job in enumerate(rec['jobs']):
        if job.get('job_id') or job['terminal']: continue      # a job that was never needed is not launched
        if paidjob.off_reason(): raise LaunchRefused(f"{paidjob.off_reason()}; job {k} of run {rec['tag']} was not uploaded or launched")
        if job.get('launching'): raise LaunchPending(f"job {k} of run {rec['tag']} was being launched and no job with its label is listed: it may exist. Look: python3 pipeline/render/cloud_render.py status --work {work}; if none exists: python3 pipeline/render/cloud_render.py abandon --run {rec['tag']} --work {work}")
        job['launching'] = time.time(); save_run(work, rec)      # BEFORE run_job
        try:
            j = api.run_job(image=IMAGE, command=['python', '-c', JOB_PY], flavor=rec['flavor'], env={'REPO': REPO, 'TAG': rec['tag'], 'JOBK': str(k), 'HF_HUB_DISABLE_PROGRESS_BARS': '1', **({'YS_COMMIT_GAP': '%g' % (COMMIT_GAP * len(rec['jobs']) / 4)} if len(rec['jobs']) > 4 else {})}, secrets={'HF_TOKEN': get_token()},
                            timeout=rec['timeouts'][k], scheduling_timeout=SCHED_TIMEOUT, attempts=ATTEMPTS,
                            labels={'ys_run': rec['tag'], 'video': rec['video'][:50], 'stage': 'film', 'k': str(k), 'chunks': job['label']})
        except Exception as e:
            if not _refused(e): raise      # any other error may be a lost reply: the mark stays and a human looks
            job['launching'] = None; job['terminal'] = job['fetched'] = job['actual_written'] = job['abandoned'] = True; job['stage'] = 'NEVER_LAUNCHED'; job['chunk_status'] = {c['key']: 'abandoned' for c in job['chunks']}
            job['problems'] = [f'the hub refused to create job {k}: {str(e)[:200]}']
            cost_row(f"{rec['tag']}_{k} ACTUAL (NEVER_LAUNCHED, $0: the hub refused the job at creation) [{rec['video']}]", actual=0, branch=rec.get('branch'), tooling=rec.get('tooling', False))
            if not any(x.get('job_id') for x in rec['jobs']): rec['state'] = 'closed'; rec['closed_reason'] = 'refused'; rec['closed_at'] = now_utc()
            save_run(work, rec); raise LaunchRefused(f"the hub refused to create job {k} of run {rec['tag']} ({type(e).__name__}); no job exists and $0 was charged. {str(e)[:300]}" + no_credit(e))
        job['job_id'] = j.id; job['stage'] = 'SCHEDULING'; job['launched_at'] = now_utc(); save_run(work, rec); print(f"launched {k} {j.id} (timeout {rec['timeouts'][k]} s)", flush=True)
    rec['phase'] = 'running'; save_run(work, rec)


def _cached(work, c): return (pathlib.Path(work) / 'chunks' / f"{c['key']}.mp4").exists()


def _write_estimates(work, rec):
    if rec.get('est_rows'): return
    n = len(rec['jobs']); upto = lambda k: round(rec['estimate'] * k / n, 4)      # the rows add up to the estimate that was shown
    for k, j in enumerate(rec['jobs']): cost_row(f"{rec['tag']}_{j['k']} ESTIMATE (cloud render, {len(j['chunks'])} chunks, {rec['flavor']}, timeout {rec['timeouts'][j['k']]} s, worst ${_worst_of(rec, j):.3f}) [{rec['video']}]", est=round(upto(k + 1) - upto(k), 4), branch=rec['branch'], tooling=rec.get('tooling', False))
    rec['est_rows'] = True; save_run(work, rec)


def _as_now(plan, c):
    """chunk `c` of an older record as the CURRENT page has it, or None when the page no longer holds it. A key says what a paragraph shows, not where it sits: a paragraph that got longer
    moves every later one, so a kept key with its old frame numbers would film another paragraph's pictures under this key, with the right frame count."""
    m = re.fullmatch(r'parity(\d+)x(\d+)s(\d+)', c['key'])      # parity's sample chunk has a key of its own: paragraph, frames, frames into it
    if m:
        i, frames, start = map(int, m.groups())
        return dict(c, a=plan[i]['a'] + start, z=plan[i]['a'] + start + frames, n=frames) if i < len(plan) and start + frames <= plan[i]['n'] else None
    same = [p for p in plan if p['key'] == c['key']]
    return dict(min(same, key=lambda p: abs(p['i'] - c['i']))) if same else None


def _continue_launch(api, work, rec, launch=True, timeout=None):
    """a record a crash left half launched (review 1 row 2). Before ANY launch: drop the chunks that are cached now, close what is no longer needed, check the budget again. -> 3 launching, 0 nothing left to film, 1 not launched (a waiting call), 2 refused"""
    api = throttled(api); tag = rec['tag']
    if not launch:
        print(f"run {tag} was left half launched by a crash; a call that only waits never launches. Call run (it re-checks the cache and the budget first) or abandon it: python3 pipeline/render/cloud_render.py abandon --run {tag} --work {work}"); return 1
    _write_estimates(work, rec)
    take_in(api, work, rec)
    import chunks; plan = chunks.chunk_plan(pathlib.Path(work) / 'page.html')
    for job in rec['jobs']:
        if job.get('job_id') or job.get('launching') or job['terminal']: continue      # only a job that never began launching can change
        # its frame numbers, its chunk list, its bundle and the jobspec all come from the page as it is NOW; the bundle goes up again, so that it and the frame numbers are of one page
        keep = [now for c in job['chunks'] if not _cached(work, c) and (now := _as_now(plan, c))]
        job['chunks'] = keep; job['uploaded'] = False; rec['spec_up'] = False
        job['label'] = hashlib.sha1((rec['video'] + ''.join(c['key'] for c in keep)).encode()).hexdigest()[:12]      # the label follows the chunks the job will film (review 4 row 9)
        if keep:      # a timeout saved under an older rule or older settings is raised to today's; never lowered
            w = rec.get('workers', 1); new = timeouts(estimate([keep], rec['flavor'], rec['price'], w)[1], [keep], w)[0]; new = min(new, int(timeout)) if timeout else new
            if new > rec['timeouts'][job['k']]: print(f"job {job['k']}: timeout raised from {rec['timeouts'][job['k']]} s to {new} s (the current rule; its ESTIMATE row names the old one)"); rec['timeouts'][job['k']] = new; rec['worst'] = round(sum(rec['timeouts']) / 60 * rec['price'] * ATTEMPTS, 4)
        if not keep:
            job['terminal'] = job['fetched'] = job['actual_written'] = True; job['stage'] = 'NOT_NEEDED'; job['chunk_status'] = {}
            cost_row(f"{tag}_{job['k']} ACTUAL (NOT_NEEDED: its chunks were filmed already or left the page, never launched) [{rec['video']}]", actual=0, branch=rec.get('branch'), tooling=rec.get('tooling', False))
    if not any(not j.get('job_id') and not j['terminal'] for j in rec['jobs']) and not any(j.get('job_id') for j in rec['jobs']):
        rec['state'] = 'closed'; rec['closed_reason'] = 'nothing-to-film'; rec['closed_at'] = now_utc(); save_run(work, rec); print(f'run {tag}: every chunk is cached now; closed, nothing launched, nothing to pay'); return 0
    save_run(work, rec)
    todo_jobs = [j for j in rec['jobs'] if not j.get('job_id') and not j['terminal']]
    if todo_jobs:
        worst = round(sum(rec['timeouts'][j['k']] / 60 * rec['price'] for j in todo_jobs) * ATTEMPTS, 4)
        share = rec['estimate'] / len(rec['jobs'])      # one ESTIMATE row a job; a launched job's row stays in the month, a NOT_NEEDED job's was replaced by its $0 ACTUAL: only the jobs launched now come out (review 2 row 4)
        ok, lines = guard(share * len(todo_jobs), worst, len(todo_jobs), rec.get('tooling', False), spend_now=-share * len(todo_jobs), video=rec.get('video_dir') or ROOT / 'content' / rec['video']); print('\n'.join(lines))
        if not ok: print(f'nothing was launched; run {tag} stays as it is: fix the cause and run the same command again. Jobs of it that are out were taken in: abandon only to give those up'); return 2
    print(f"continuing the launch of run {tag} (a crash left it half launched); jobs that already exist are adopted"); launch_jobs(api, work, rec)
    if all(j['terminal'] and j['fetched'] for j in rec['jobs']): rec['state'] = 'closed'; rec['closed_reason'] = 'nothing-to-film'; rec['closed_at'] = now_utc(); save_run(work, rec); return 0
    return 3


def start(api, video, work, n, flavor, timeout=None, tooling=False, keep=None, paras=None, launch=True):
    """create the record and launch every job. Only when there is no open record, except that a record still in its 'launching' phase (a crash in the middle of this same start) is continued.
    -> 3 launched, 0 nothing to film, 1 every missing chunk has failed twice, 2 refused"""
    api = throttled(api); video = pathlib.Path(video).resolve(); work = pathlib.Path(work).resolve()
    if launch and paidjob.off_reason():      # before any ESTIMATE row
        rec = load_run(work)
        if is_open(rec) and rec.get('phase') == 'launching':
            try: take_in(api, work, rec)
            except Exception as e: print(f'the hub could not be asked which jobs are out ({type(e).__name__}); look: python3 pipeline/render/cloud_render.py status --work {work}')
        print(f'REFUSED: {paidjob.off_reason()}; nothing was uploaded or launched'); return 2
    rec = load_run(work)
    if is_open(rec):
        if rec.get('phase') != 'launching': print(f"REFUSED: run {rec['tag']} is still open: wait / fetch / status, or abandon it (python3 pipeline/render/cloud_render.py abandon --run {rec['tag']} --work {work}); nothing was launched"); return 2
        return _continue_launch(api, work, rec, launch, timeout)
    import fingerprint; _ok, _msg = fingerprint.encoder_state()
    if not _ok: print(f'REFUSED: {_msg}'); return 2      # cloud chunks are cached under the local key: it must mean the pinned encoder (review 6 row 2)
    pool = todo(video, work, paras)[1] if keep is None else [c for c in keep if not (work / 'chunks' / f"{c['key']}.mp4").exists()]
    blocked = set(repeated_failures(work, [c['key'] for c in pool])); film = [c for c in pool if c['key'] not in blocked]
    if blocked:
        print(f"{len(blocked)} chunk(s) failed twice in the cloud for the same reason and are not sent again (chunks {sorted(c['i'] for c in pool if c['key'] in blocked)}); to try again after fixing the cause, delete {work}/cloud_failures.json")
    if not film: return 1 if blocked else 0
    n = min(n, whole_setting('cloud_jobs_max', 8), len(film)); price = price_of(flavor, api); workers = workers_per_job(flavor)
    for k in [n] + [x for x in (4, 2, 1) if x < n]:      # more jobs, a bigger worst case (each has its own timeout): when a limit refuses it, fewer jobs before no film
        jobs = split(film, k); est, mins, basis = estimate(jobs, flavor, price, workers); tos = timeouts(mins, jobs, workers)
        if timeout: tos = [min(t, int(timeout)) for t in tos]
        worst = round(sum(t / 60 * price for t in tos) * ATTEMPTS, 4)
        print(f'{len(film)} chunks over {len(jobs)} job(s); basis {basis}')
        ok, lines = guard(est, worst, len(jobs), tooling, video=video); print('\n'.join(lines))
        if ok: break
    if ok: ok, line = paidjob.credit_left(api, est); print(line)      # the account's own balance, before any record, row or upload
    if not ok: return 2
    import jobids; tag = jobids.new_tag(video.name[11:] or video.name, 'film')
    if rec:      # the closed record goes to the history
        hf = pathlib.Path(work) / HISTORY; hist = json.loads(hf.read_text()) if hf.exists() else []
        if rec.get('tag') not in [h.get('tag') for h in hist]: hist.append(rec); _atomic(hf, json.dumps(hist))      # not twice after a crash (review 1 row 11)
    rec = dict(tag=tag, state='open', phase='launching', video=video.name, video_dir=str(video), workers=workers, tooling=bool(tooling), branch=branch_of(video), flavor=flavor, price=price, estimate=est, worst=worst, timeouts=tos, created=now_utc(),
               rerun_command=f'python3 pipeline/render/engine/render_video.py {video} {work} --chunks --path cloud',
               jobs=[dict(k=k, label=hashlib.sha1((video.name + ''.join(c['key'] for c in j)).encode()).hexdigest()[:12], chunks=[dict(c) for c in j], job_id=None, stage=None, uploaded=False, launching=None,
                          terminal=False, fetched=False, actual_written=False, minutes=None, noted=False, chunk_status={}, problems=[]) for k, j in enumerate(jobs)])
    save_run(work, rec)      # the intent BEFORE any upload or launch
    _write_estimates(work, rec)      # marked in the record, so a crash between the save and the rows is repaired on continue (review 1 row 7)
    launch_jobs(api, work, rec); return 3


def _poll_once(api, rec):
    """one list_jobs call; a job the list does not return is inspected; a 404 or an error leaves it NOT_FOUND / UNKNOWN, never DELETED"""
    by = {j.id: j for j in api.list_jobs(labels={'ys_run': rec['tag']})}
    for job in rec['jobs']:
        if not job.get('job_id') or job['terminal']: continue
        j = by.get(job['job_id'])
        if j is not None: job['stage'] = stage_of(j)
        else:
            try: job['stage'] = stage_of(api.inspect_job(job_id=job['job_id']))
            except Exception as e: job['stage'] = 'NOT_FOUND' if getattr(getattr(e, 'response', None), 'status_code', 0) == 404 else 'UNKNOWN'
        job['terminal'] = job['stage'] in TERMINAL
        if job['terminal'] and job.get('cancel_failed') and job['stage'] in ('CANCELED', 'DELETED'): job['abandoned'] = True      # our own cancel landing late is not a chunk failure


def wait_for(api, work, seconds=540, first=10, cap=60, sleep=None, clock=None, early=False):
    """poll with growing sleeps (10, 20, 40, 60 s ...; far under the API limit) until every job is terminal or `seconds` pass. NEVER launches. -> True when every job is terminal.
    early: also come back (False) as soon as a job has ended during THIS call, so its chunks are fetched while the others still film; a job that had ended before the call does not (no hot loop)."""
    api = throttled(api); sleep = sleep or _sleep; clock = clock or _clock; rec = load_run(work); t0 = clock(); gap = first
    if not is_open(rec): return True      # no record (or a closed one): nothing to wait for (review 1 row 8)
    had = {j['k'] for j in rec['jobs'] if j['terminal']}
    while True:
        _poll_once(api, rec); save_run(work, rec)
        print(status_line(rec), flush=True)      # one line a poll, at most `cap` seconds apart (a silent client looks stalled)
        if all(j['terminal'] for j in rec['jobs']): return True
        if early and any(j['terminal'] and not j['fetched'] and j['k'] not in had for j in rec['jobs']): return False
        if clock() - t0 + gap > seconds: return False
        sleep(gap); gap = min(cap, gap * 2)


def status_line(rec):
    mins = (datetime.datetime.now(datetime.timezone.utc) - _launched_at(rec)).total_seconds() / 60
    return f"cloud film {rec['tag']}: {mins:.0f} min since launch; " + ', '.join(f"job {j['k']} {j['stage']} ({len(j['chunks'])} chunks)" for j in rec['jobs'])


def _actual(api, work, rec, job):
    """the ACTUAL row, once per job; a provisional worst-case row is replaced by the real one (the last ACTUAL of a job is the one spend counts; review 3 row 2)"""
    if job['actual_written'] and not job.get('provisional'): return
    mins = None
    if job.get('job_id'):
        try: mins = running_minutes(api.inspect_job(job_id=job['job_id']))
        except Exception: mins = None
    usd = round((mins if mins is not None else rec['timeouts'][job['k']] / 60 * ATTEMPTS) * rec['price'], 4)      # unknown running time: charged at the worst case
    cost_row(f"{rec['tag']}_{job['k']} ACTUAL ({job['stage']}, {mins} min, job {job.get('job_id')}) [{rec['video']}]", actual=usd, branch=rec.get('branch'), tooling=rec.get('tooling', False))
    job['actual_written'] = True; job['provisional'] = False; job['minutes'] = mins; save_run(work, rec)


def fetch(api, work):
    """for every terminal job not yet fetched: the ACTUAL row, then download and verify; each chunk is marked ok, bad or failed. A failed download leaves the job unfetched for the next call. Closes the record when every job is done. -> True when closed"""
    api = throttled(api); rec = load_run(work)
    if not is_open(rec): return True
    for job in rec['jobs']:
        if not job['terminal'] or job['fetched']: continue
        job.pop('waiting_lock', None)
        _actual(api, work, rec, job)
        ran = bool(job.get('job_id')) and job['stage'] not in ('NEVER_LAUNCHED', 'UNSEEN_LAUNCH', 'NOT_NEEDED'); completed = job['stage'] == 'COMPLETED'; probs, bad_keys = [], []
        if ran or completed:
            try: ok, probs, bad_keys = fetch_job(api, rec['tag'], job['k'], work, _spec(rec))
            except HeavyBusy as e:
                job['waiting_lock'] = True; job['fetch_fails'] = 0      # the hub answered: the run of failed downloads is over
                job['problems'] = [f"job {job['job_id']}: chunks not decoded yet ({str(e)[:160]}); the next fetch takes them"]; save_run(work, rec); print(job['problems'][0]); continue
            except Exception as e:
                job['fetch_fails'] = job.get('fetch_fails', 0) + 1
                job['problems'] = [f"fetch of job {job['job_id']} failed ({type(e).__name__}: {str(e)[:100]}); the next fetch tries again"]; save_run(work, rec); print(job['problems'][0]); continue
        cached = {c['key'] for c in job['chunks'] if _cached(work, c)}
        if completed:
            job['problems'] = probs; job['chunk_status'] = {c['key']: ('ok' if c['key'] in cached else 'bad') for c in job['chunks']}
            if bad_keys and not job['noted']:
                for key in bad_keys: note_failure(work, key, failure_reason(probs, 'frames'))
                job['noted'] = True
            for m in probs: print(m)
        else:
            by_us = bool(job.get('abandoned')) or job['stage'] in ('NEVER_LAUNCHED', 'UNSEEN_LAUNCH', 'NOT_NEEDED')      # a human's abandon is not a chunk failure (review 1 row 4)
            job['chunk_status'] = {c['key']: ('ok' if c['key'] in cached else 'abandoned' if by_us else 'failed') for c in job['chunks']}
            job['problems'] = [f"job {job['job_id']} ended {job['stage']}" + (f"; {len(cached)} of {len(job['chunks'])} chunks had been uploaded and are kept" if cached else '')] + [m for m in probs if failure_reason([m], None)]
            if not job['noted'] and not by_us:
                for c in job['chunks']:
                    if c['key'] not in cached: note_failure(work, c['key'], failure_reason(probs, 'job-' + job['stage']))
                job['noted'] = True
            for m in job['problems']: print(m)
        job['fetched'] = True; save_run(work, rec)
    if all(j['fetched'] for j in rec['jobs']): rec['state'] = 'closed'; rec['closed_reason'] = 'done'; rec['closed_at'] = now_utc(); save_run(work, rec); return True
    return False


def waiting_on_lock(rec):
    """-> the jobs whose uploaded (paid) chunks were not taken only because another heavy job held this machine's heavy lock"""
    return [j for j in rec['jobs'] if not j['fetched'] and j.get('waiting_lock')]


def fetch_command(work): return f'python3 pipeline/render/cloud_render.py fetch --work {work}'


def not_ok(rec):
    """-> [(chunk index, key, status)] of the chunks of a closed record that are not ok"""
    return sorted((c['i'], c['key'], j['chunk_status'].get(c['key'], 'missing')) for j in rec['jobs'] for c in j['chunks'] if j['chunk_status'].get(c['key']) != 'ok')


def report(work, rec, video=None):
    """after close: the chunks that are not ok, and the exact commands. No relaunch. -> 0 all ok, 1 some are not"""
    miss = not_ok(rec)
    if not miss: print(f"run {rec['tag']}: every chunk is ok and cached in {pathlib.Path(work) / 'chunks'}; join them the normal way: {rec.get('rerun_command', '')}"); return 0
    print(f"STOPPED: run {rec['tag']} is closed ({rec.get('closed_reason')}) and {len(miss)} chunk(s) are not ok: " + ', '.join(f'{i} {s}' for i, k, s in miss)
          + f". Nothing is launched again by itself. Fix the cause, then retry in the cloud (only these chunks are filmed; one that failed twice for the same reason is refused until {pathlib.Path(work) / 'cloud_failures.json'} is deleted): {rec.get('rerun_command', '')}")
    path_log(work, path='cloud', result='chunks-not-ok', run=rec['tag'], chunks=[i for i, k, s in miss]); return 1


def _hub_by_label(api, rec):
    """the jobs the hub shows with this run's label -> {k: job} (review 1 row 3). Raises when the hub cannot be asked."""
    return {j.labels.get('k'): j for j in api.list_jobs(labels={'ys_run': rec['tag']})}


def _worst_of(rec, job): return round(rec['timeouts'][job['k']] / 60 * rec['price'] * ATTEMPTS, 4)


def _charge_worst(rec, job, why, provisional=False):
    """an ACTUAL row at the job's worst case, once. provisional: the real cost replaces it when the job is next seen terminal (_actual)"""
    if job['actual_written']: return
    job['provisional'] = provisional
    cost_row(f"{rec['tag']}_{job['k']} ACTUAL ({why}, charged at the worst case, job {job.get('job_id')}) [{rec['video']}]", actual=_worst_of(rec, job), branch=rec.get('branch'), tooling=rec.get('tooling', False)); job['actual_written'] = True


def abandon(api, work, tag):
    """a human's decision. Asks the hub for every job that carries the run's label (a job that was created but is not in the record), cancels every live one and charges it, fetches what completed, closes the record.
    A job is marked terminal only when the hub confirms it (review 1 rows 3 and 5); a cancel that fails keeps the record open with the worst case charged. Never a chunk failure (row 4). -> 0/1 as report(), 1 when still open"""
    api = throttled(api); rec = load_run(work)
    if not rec or rec['tag'] != tag: print(f'no run {tag} in {work}'); return 2
    if not is_open(rec): print(f'run {tag} is already closed'); return 0
    try: hub = _hub_by_label(api, rec)
    except Exception as e: print(f"could not ask the hub for the jobs of run {tag} ({type(e).__name__}); nothing was changed: try again"); return 1
    still = []
    for job in rec['jobs']:
        if not job.get('job_id') and str(job['k']) in hub:      # created, reply lost, and the record never got the id
            job['job_id'] = hub[str(job['k'])].id; job['stage'] = stage_of(hub[str(job['k'])]); job['unseen'] = True; print(f"job {job['k']}: found on the hub as {job['job_id']} ({job['stage']})")
        if not job.get('job_id'):
            if job['terminal']: continue
            job['terminal'] = True; job['abandoned'] = True
            if job.get('launching'): job['stage'] = 'UNSEEN_LAUNCH'; _charge_worst(rec, job, 'a launch was started and no job is listed: it may exist')
            else: job['stage'] = 'NEVER_LAUNCHED'; job['actual_written'] = True; cost_row(f"{tag}_{job['k']} ACTUAL (NEVER_LAUNCHED, $0) [{rec['video']}]", actual=0, branch=rec.get('branch'), tooling=rec.get('tooling', False))
            continue
        if job['terminal']: continue
        if job.get('unseen'): _charge_worst(rec, job, 'found by label, never tracked')
        st = _inspect_stage(api, job['job_id'])      # inspect FIRST (review 2 rows 1, 2): a finished or vanished job is not cancelled
        if st not in TERMINAL:
            try: api.cancel_job(job_id=job['job_id']); print('cancel sent for', job['job_id'])
            except Exception as e:
                st = _inspect_stage(api, job['job_id'])      # a refused cancel of a job the hub no longer has (404) is a job that is gone
                if st not in TERMINAL:
                    print(f"COULD NOT CANCEL {job['job_id']} ({type(e).__name__}): it may still be running and billing; its worst case is charged and the run stays open: abandon again"); _charge_worst(rec, job, 'cancel failed', True); job['cancel_failed'] = True; still.append(job); continue
            else:
                for _ in range(CANCEL_POLLS):      # a slow hub is not a failure: ask a few times before calling the cancel unconfirmed (review 3 row 2)
                    st = _inspect_stage(api, job['job_id'])
                    if st in TERMINAL: break
                    _sleep(CANCEL_GAP)
        if st in TERMINAL:
            job['stage'] = st; job['terminal'] = True; job['abandoned'] = st in ('CANCELED', 'DELETED')      # an ERROR is a failure: fetch notes it, so the failed-twice refusal works (review 3 row 4)
            if st == 'DELETED': _charge_worst(rec, job, 'the hub no longer has the job')      # its running time cannot be read: the worst case, recorded
        else: print(f"the hub does not confirm that {job['job_id']} has stopped (stage {st}); the run stays open: abandon again"); _charge_worst(rec, job, 'cancel not confirmed', True); job['cancel_failed'] = True; still.append(job)
    save_run(work, rec)
    if still: return 1
    fetch(api, work); rec = load_run(work)
    busy = waiting_on_lock(rec)
    if busy:      # closing now would throw away paid chunks and film them again (cloudon_rev4_N1)
        rec['phase'] = 'running'; save_run(work, rec)
        print(f"NOT CLOSED YET: run {tag} stays open. The chunks of job(s) {[j['k'] for j in busy]} are on the hub and paid for, but another heavy job on this machine holds the heavy lock, so they could not be checked. "
              f"When that job ends: {fetch_command(work)} (if the run is still open after that, abandon it again)"); return 1
    for job in rec['jobs']:
        if not job['fetched']: job['fetched'] = True; job['chunk_status'] = job['chunk_status'] or {c['key']: 'abandoned' for c in job['chunks']}
    rec['state'] = 'closed'; rec['closed_reason'] = 'abandoned'; rec['closed_at'] = now_utc(); save_run(work, rec); path_log(work, path='cloud', result='abandoned', run=tag)
    return report(work, rec)


def status(work, api=None):
    rec = load_run(work)
    if not rec: print('no cloud run in', work); return 0
    print(f"run {rec['tag']}: {rec['state']} ({rec.get('phase')}), created {rec['created']}, estimate ${rec['estimate']}, worst case ${rec['worst']}")
    hub = {}; api = throttled(api) if api is not None else None
    if api is not None and is_open(rec):
        try: hub = _hub_by_label(api, rec)
        except Exception as e: print(f'(the hub could not be asked: {type(e).__name__})')
    for j in rec['jobs']:
        flag = ''
        if j['stage'] and j['stage'] not in KNOWN and not j['terminal']: flag = '   <-- UNKNOWN STAGE: stays open until a human abandons the run'
        if j['stage'] in ('NOT_FOUND', 'UNKNOWN'): flag = '   <-- the job cannot be found or read: stays open until a human abandons the run'
        h = hub.get(str(j['k']))
        if h is not None and not j.get('job_id'): flag = f'   <-- NOT IN THE RECORD but on the hub: {h.id} stage {stage_of(h)}; abandon cancels and charges it'
        elif h is not None: flag += f'   [hub: {stage_of(h)}]'
        print(f"  job {j['k']}: {j.get('job_id')} stage {j['stage']} terminal {j['terminal']} fetched {j['fetched']} chunks {[c['i'] for c in j['chunks']]} {j['chunk_status'] or ''}{flag}")
    return 0


def _launched_at(rec):
    ts = [j.get('launched_at') for j in rec['jobs'] if j.get('launched_at')]
    return datetime.datetime.strptime(max(ts) if ts else rec['created'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)


HUB_TRIES = 3
CANCEL_POLLS, CANCEL_GAP = 3, 5


def _hub_error(e):
    """a failure of the hub or the network (httpx / requests transport errors are not OSError): worth a retry, never a traceback"""
    return isinstance(e, (OSError, RuntimeError)) or type(e).__module__.split('.')[0] in ('httpx', 'httpx2', 'httpcore', 'h11', 'requests', 'urllib3', 'ssl', 'socket')


FETCH_GIVE_UP = 6      # consecutive failed downloads of one job before run() stops and names fetch / abandon (review 1 row 1)


def run(video, work, n, paras, flavor, timeout=None, tooling=False, fixture=False, wait=True, api=None, keep=None, launch=True):
    """the one call render_video makes (again and again while it answers 3): no open record -> start; then wait one slice, or until a job ends (its chunks are fetched while the others film), fetch, close when every job is done.
    -> 0 all chunks ok, 1 some chunks are not ok (closed, listed) or the run is open past its timeouts or a call failed (a human looks), 2 refused, 3 still running, 4 another call holds the lock (busy: try again).
    launch=False: a call that only waits. It never starts a run and never continues a half-launched one. A path that answers 3 has slept (wait_for, or a growing gap when only the download is failing), except the early return: a job ended, its chunks were fetched, and the next call waits."""
    api = throttled(api or _api()); work = pathlib.Path(work)
    with locked(work) as got:      # no heavy lock here: the wait below can last an hour (Q12 is taken around the launch and around each decode)
        if not got: return 4
        for attempt in range(HUB_TRIES):      # a network error is backed off and retried inside the cap, then stops cleanly (review 3 row 1)
            try:
                rec = load_run(work)
                if not is_open(rec) or rec.get('phase') == 'launching':
                    if not launch and not rec: print(f'no cloud run in {work}; a call that only waits never starts one'); return 2
                    if not launch and not is_open(rec): return report(work, rec)      # a waiting call never starts anything
                    mine = None
                    if launch:      # Q12: a job launch is a heavy entry point; released before the wait. It WAITS: a job already queued takes the lock the moment render_video lets it go (cloudon_rev4_N3)
                        other = heavylock.read()
                        if other and not heavylock.stale(other) and not heavylock.ours(other): print(f"waiting up to {REGAIN_WAIT // 60} min for another heavy job ({other['name']}, pid {other['pid']}) before the launch", flush=True)
                        mine = acquire_waiting('cloud_render launch', REGAIN_WAIT, release_at_exit=False)
                    try: rc = start(api, video, work, n, flavor, timeout, tooling, keep, paras, launch)
                    finally: heavylock.release(mine)
                    if rc != 3: return rc
                if not wait: return 3
                wait_for(api, work, early=True); fetch(api, work); rec = load_run(work)
                if not is_open(rec): return report(work, rec)
                busy = waiting_on_lock(rec)
                lock_only = all(j['terminal'] for j in rec['jobs']) and all(j in busy for j in rec['jobs'] if not j['fetched'])      # nothing is running and nothing is broken: only this machine is busy
                limit = (max(rec['timeouts']) + SCHED_TIMEOUT) * ATTEMPTS + 600
                if (datetime.datetime.now(datetime.timezone.utc) - _launched_at(rec)).total_seconds() > limit:
                    if lock_only: print(f"STOPPED waiting: every job of run {rec['tag']} has ended, but another heavy job on this machine holds the heavy lock, so the chunks could not be checked. Nothing is lost and the run stays open. When that job ends: {fetch_command(work)}")
                    else: print(f"STOPPED waiting: run {rec['tag']} is open {limit // 60} min after its launch. Look: python3 pipeline/render/cloud_render.py status --work {work}; then abandon it if it is stuck: python3 pipeline/render/cloud_render.py abandon --run {rec['tag']} --work {work}")
                    path_log(work, path='cloud', result='wait-limit', run=rec['tag']); return 1
                if any(j.get('fetch_fails', 0) >= FETCH_GIVE_UP and not j['fetched'] for j in rec['jobs']):
                    print(f"STOPPED: a download keeps failing ({FETCH_GIVE_UP} tries). The run stays open. Try: python3 pipeline/render/cloud_render.py fetch --work {work}; or give up: python3 pipeline/render/cloud_render.py abandon --run {rec['tag']} --work {work}"); return 1
                if all(j['terminal'] for j in rec['jobs']):      # nothing is running, so wait_for did not sleep: only a download is failing; back off before the caller asks again
                    gap = rec.get('fetch_gap', 10); rec['fetch_gap'] = min(60, gap * 2); save_run(work, rec)
                    print(f"{'waiting for the heavy lock (another heavy job runs on this machine)' if lock_only else 'the download failed'}; trying again in {gap} s"); _sleep(gap)
                print(f"still running: python3 pipeline/render/cloud_render.py status --work {work}"); return 3
            except (LaunchPending, LaunchRefused) as e: print(f'STOPPED: {e}'); return 1
            except Exception as e:
                if not _hub_error(e): raise
                if attempt < HUB_TRIES - 1: print(f'a call to the hub failed ({type(e).__name__}); trying again in {10 * 2 ** attempt} s'); _sleep(10 * 2 ** attempt); continue
                print(f"STOPPED: a call to the hub failed ({type(e).__name__}: {str(e)[:150]}). The record is saved. Look: python3 pipeline/render/cloud_render.py status --work {work}; call again, or abandon: python3 pipeline/render/cloud_render.py abandon --run <TAG> --work {work}"); return 1


def failed_chunks(video, work):
    """-> text naming the paragraphs that are still not filmed, with what the run record says about each. Never raises: it is part of a failure message."""
    try:
        miss = todo(video, work, None)[1]; rec = load_run(work) or {}
        why = {}
        for job in rec.get('jobs', []):
            for c in job['chunks']:
                s = job['chunk_status'].get(c['key']) or job.get('stage')
                if s: why[c['key']] = str(s) + (f" ({'; '.join(map(str, job['problems']))[:150]})" if job.get('problems') else '')
        return ', '.join(f"{c['i']}" + (f" [{why[c['key']]}]" if c['key'] in why else '') for c in miss) or 'none missing from the cache'
    except Exception as e: return f'unknown (the list could not be read: {type(e).__name__})'


def _jobs_wanted(): return int(os.environ.get('YS_CLOUD_JOBS', JOBS_DEFAULT))


def _stopped(video, work, why, retry_cmd):
    sys.exit(f'RENDER: the cloud step stopped ({why}). Chunks not filmed (paragraph numbers): {failed_chunks(video, work)}. Fix the cause (the lines above say what), then retry in the cloud: {retry_cmd}   '
             f'(an open run is continued, never launched twice; look at it: python3 pipeline/render/cloud_render.py status --work {work})')


def launch_step(video, work, retry_cmd):
    """create the cloud jobs and return at once, so the caller can film the hook here while they run; render_step then waits for the SAME run.
    -> True when a run is out (render_step must only continue it). A refusal or a failed launch stops the render here."""
    try: rc = run(video, work, _jobs_wanted(), None, 'cpu-upgrade', wait=False); why = f'exit {rc}' if rc in (1, 2) else ''
    except (Exception, SystemExit) as e:
        traceback.print_exc(); why = f'{type(e).__name__}: {str(e)[:200]}'
    if why: _stopped(video, work, why, retry_cmd)
    return rc == 3


@contextlib.contextmanager
def jobs_out(work, launched, retry_cmd):
    """around the work render_video does here while the cloud jobs run (the hook film): if it fails, the error says that paid jobs are out and what happens to them"""
    try: yield
    except (Exception, SystemExit, KeyboardInterrupt) as e:
        if not launched: raise
        traceback.print_exc()
        sys.exit(f"RENDER: a step on this machine failed ({type(e).__name__}: {str(e)[:150]}) while the cloud film jobs of run {(load_run(work) or {}).get('tag')} are OUT. They finish or time out by themselves and their chunks stay on the hub. "
                 f"Fix the cause and run the same command: it adopts that run and pays nothing twice: {retry_cmd}")


def render_step(video, work, retry_cmd, launched=False):
    """the body chunks of a full render (render_video.py --path cloud). Returns only when every chunk is ok; anything else STOPS the render, names the chunks and gives the command that retries IN THE CLOUD
    (Albert, 22 Dec 2026: a cloud failure is fixed and the cloud is run again until it works). Nothing here films locally or suggests it."""
    n = _jobs_wanted()
    try:
        rc = run(video, work, n, None, 'cpu-upgrade', launch=not launched)      # launched: launch_step made the run; this call only waits and fetches it
        busy = 0; held = launched or rc != 4      # launched: the run exists, so no answer ever makes this call ask to launch. Otherwise rc 4 = another cloud call (the CLI wait) holds the lock: sleep and ask again, not a stop. Until a call has had the lock, ask with launch=True (cloud review 1 row 10, review 2 row 6)
        relaunched = False; why = ''
        while True:
            while rc in (3, 4):
                if rc == 4:
                    busy += 1
                    if busy > 60: rc = 2; break
                    _sleep(20)
                rc = run(video, work, n, None, 'cpu-upgrade', launch=not held)      # the saved run is continued, never launched again (review 1)
                if rc != 4: held = True
            if rc: why = f'exit {rc}'; break
            left = todo(video, work)[1] if load_run(work) else []      # no record: there was nothing to film
            if not left: break
            if relaunched: why = 'chunks are still missing after a second run'; break
            # the run that was waited for was launched from an older page (it was still open when the page changed): its chunks are fetched and paid once; only what this page still lacks is launched now
            print(f"the finished run does not hold {len(left)} chunk(s) of this page (paragraphs {[c['i'] for c in left][:12]}): launching a run for those", flush=True)
            relaunched = True; rc = run(video, work, n, None, 'cpu-upgrade'); held = rc != 4
    except (Exception, SystemExit) as e:      # a crash in the cloud step still ends with the chunks and the retry command
        traceback.print_exc(); why = f'{type(e).__name__}: {str(e)[:200]}'
    if why: _stopped(video, work, why, retry_cmd)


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
    import media_safe
    out = {}
    for name, flt in (('psnr', 'psnr=stats_file={f}'), ('ssim', 'ssim=stats_file={f}')):
        fd, f = tempfile.mkstemp(suffix='.log'); os.close(fd)
        try:
            with media_safe.heavy('cloud parity compare'): subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(a), '-i', str(b), '-lavfi', flt.format(f=f), '-f', 'null', '-'], check=True)
            lines = open(f).read().splitlines()
        finally: os.unlink(f)      # the stats file does not stay in /tmp (review 4 row 10)
        vals = []
        for l in lines:
            m = re.search(r'psnr_avg:(\S+)' if name == 'psnr' else r'All:(\S+)', l)
            if m: vals.append(float('inf') if m.group(1) == 'inf' else float(m.group(1)))
        out[name] = min(vals) if vals else 0.0
    return out['psnr'], out['ssim']


PARITY_PSNR, PARITY_SSIM = 38.0, 0.98      # FALLBACK bar only (a warning): since the encoder is pinned (shoot.py X264_THREADS, 21 Dec 2026) a cloud chunk must be bit-identical to the local one


def frame_hashes(f):
    """the md5 of every decoded frame (ffmpeg framemd5): two films are identical when these lists are equal"""
    import media_safe
    with media_safe.heavy('cloud parity hashes'): r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(f), '-f', 'framemd5', '-'], capture_output=True, text=True, check=True)
    return [l.split(',')[-1].strip() for l in r.stdout.splitlines() if l and not l.startswith('#')]


def parity_verdict(identical, psnr, ssim):
    """-> (exit code, text). Identical frames pass. Anything else fails, even above the old 38 dB / 0.98 bar: that bar is kept only as a fallback WARNING that says how far off the chunk is."""
    if identical: return 0, 'PASS: every frame of the cloud chunk is bit-identical to the local one'
    above = psnr >= PARITY_PSNR and ssim >= PARITY_SSIM
    return 1, f"FAIL: the cloud chunk is NOT bit-identical (the pinned encoder should make it so). WARNING only: it {'is' if above else 'is not'} above the fallback bar {PARITY_PSNR:g} dB / {PARITY_SSIM:g}; look at the thread pin, the ffmpeg and Chromium versions in env_0.json first"


def parity(video, work, frames=None, para=None, tooling=True, api=None, start=0):
    """film one sample chunk locally and in the cloud with the same shoot.py and page; the pinned encoder must make every frame identical (the old 38 dB / 0.98 bar is only a fallback warning). -> exit code"""
    import chunks
    video = pathlib.Path(video).resolve(); work = pathlib.Path(work).resolve(); plan = chunks.chunk_plan(work / 'page.html'); i = para if para is not None else len(plan) // 2
    c = dict(plan[i]); frames = frames or c['n'] - start; c.update(key=f'parity{i}x{frames}s{start}', a=c['a'] + start, z=c['a'] + start + frames, n=frames)      # start: frames into the paragraph, to film a busy part and not only its first frames
    loc = work / f'parity_local_{i}.mp4'
    subprocess.run([chunks.render_python(), str(ROOT / 'pipeline/render/engine/shoot.py'), str(work / 'page.html'), str(loc), '--range', str(c['a']), str(c['z'])], check=True, cwd=work)
    (work / 'chunks').mkdir(exist_ok=True); (work / 'chunks' / f"{c['key']}.mp4").unlink(missing_ok=True)
    rc = run(video, work, 1, None, 'cpu-upgrade', tooling=tooling, api=api, keep=[c])
    if rc: return rc
    cl = work / 'chunks' / f"{c['key']}.mp4"
    try:
        identical = frame_hashes(loc) == frame_hashes(cl); psnr, ssim = compare(loc, cl)
        import hashlib as _h; sha_l, sha_c = (_h.sha256(f.read_bytes()).hexdigest() for f in (loc, cl))
    finally: cl.unlink(missing_ok=True); loc.unlink(missing_ok=True)      # the sample chunk must not stay in the cache or the work folder (review 4 row 10)
    code, text = parity_verdict(identical, psnr, ssim)
    print(f"PARITY {text}: paragraph {i} from frame +{start}, {frames} frames, worst-frame PSNR {psnr:.2f} dB, SSIM {ssim:.6f}, frame hashes {'equal' if identical else 'DIFFER'}; files {'BYTE-IDENTICAL' if sha_l == sha_c else 'differ'} (sha256 local {sha_l[:16]}, cloud {sha_c[:16]})")
    json.dump(dict(paragraph=i, start=start, frames=frames, psnr=psnr, ssim=ssim, identical=identical, sha256_local=sha_l, sha256_cloud=sha_c, bytes_identical=sha_l == sha_c, passed=code == 0), open(work / 'parity.json', 'w')); return code


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a: sys.exit(__doc__)
    tooling = '--tooling' in a
    if a[0] == 'smoke': sys.exit(smoke(tooling))
    elif a[0] == 'parity' and len(a) >= 3: sys.exit(parity(a[1], a[2], int(flag('--frames', 0)) or None, int(flag('--para')) if flag('--para') else None, tooling=True))
    elif a[0] in ('plan', 'run') and len(a) >= 3:
        r = flag('--paras'); paras = (int(r.split('-')[0]), int(r.split('-')[-1])) if r else None; n = int(flag('--jobs', JOBS_DEFAULT)); fl = flag('--flavor', 'cpu-upgrade')
        if a[0] == 'plan':
            plan, keep = todo(a[1], a[2], paras); jobs = split(keep, n); est, mins, basis = estimate(jobs, fl)
            for k, j in enumerate(jobs): print(f'job {k}: chunks {[c["i"] for c in j]} ({sum(c["n"] for c in j)} frames)')
            print(f'{len(keep)} of {len(plan)} chunks to film; estimate ${est} ({basis}); worst case ${round(sum(t / 60 * PRICE[fl] for t in timeouts(mins, jobs, workers_per_job(fl))) * ATTEMPTS, 4)} (all {ATTEMPTS} attempts)')
        else: sys.exit(run(a[1], a[2], n, paras, fl, flag('--timeout'), tooling))
    elif a[0] in ('status', 'wait', 'fetch', 'abandon'):
        work = flag('--work', '.')
        if a[0] == 'status': sys.exit(status(work, throttled(_api())))
        api = throttled(_api())
        with locked(work) as got:
            if not got: sys.exit(4)      # the same answer as run(): busy
            if a[0] == 'wait': wait_for(api, work); rc = 3 if is_open(load_run(work)) else 0
            elif a[0] == 'fetch': fetch(api, work); rc = 0
            else:
                if not flag('--run'): sys.exit('abandon needs --run TAG (status shows it)')
                rc = abandon(api, work, flag('--run'))
        sys.exit(rc)
    else: sys.exit(__doc__)

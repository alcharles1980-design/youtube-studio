"""Launch / fetch the voice HF Job (Chatterbox voice D, rule R13) for one video.
usage: A VOICE ROUND (the default, R13; its in-job scores are the reference, Albert 23 Dec 2026; docs/VOICE_SPEED.md):
       python pipeline/voice/launch_job.py PREFIX LINES.json [--status PATH] [--hook-only] [--jobs-per-seed 3] [--go]   (4 takes a line, up to 12 jobs, each scores its own takes)
       python pipeline/voice/launch_job.py PREFIX LINES.json --collect PICK_DIR [--wait]           (ACTUAL costs; PICK_DIR/wav/NNN.wav + takes.json)
       python pipeline/voice/launch_job.py --settle          (fill the actual cost of finished jobs in sessions/costs.csv)
      ONE JOB, not scored, not a voice round (test takes, e.g. a NAMES test): add --single
      (full options) PREFIX LINES.json [--seeds 2000,3000,4000] [--only N] [--timeout 1800] [--again]
                                          [--go] [--approval "<words from the box column of ONE row of memory/APPROVALS.md>"] [--what "<video folder / note>"]
       python pipeline/voice/launch_job.py --fetch JOB_ID PREFIX [--into DIR] [--video content/<folder>]   (after the job: actual cost -> sessions/costs.csv, and the takes
                                          PREFIX/wav.tar or wav_seeds.tar downloaded and unpacked into DIR/wav/; default /tmp/cu_takes/PREFIX)
Without --go it only prints what it would do and the worst-case cost (dry run). With --go it uploads LINES.json, job_full.py and
fenrir_ref.wav to the private dataset Greattests/cu-tts-test under PREFIX/ and starts a t4-small job.
A round is known by WHAT IT VOICES (each line's text, row, seeds, settings, clip, engine), not by PREFIX, split, video folder or clone: finished audio is
never voiced or paid again (not with --again either; other --seeds voice anew). A scorer change re-scores the finished audio in a score-only job. --collect takes the
same LINES, --seeds, --exag, --cfg and --hook-only as the launch. --again is only for a job that failed twice.
--single starts one job that only synthesises (PREFIX/wav.tar or wav_seeds.tar, --fetch): its takes are not scored and no video's picks come from it.
STAGE GUARD (post-mortem 6.4): a BODY voice job is refused while the video's gate 4 (script cold review, status.md section 4) has an open box or Albert has not
approved the opening (section 4b); `--hook-only` voices only the hook rows and needs gate 4 done. The state is read from content/<video>/status.md (found from the
lines file, or --status PATH) with scripts/engine.py's parse_status. On 14 Dec 2026 four body jobs (~$1.20) ran with gate 4 open and 94 of 139 lines no longer matched.
MONEY (review 05 #13; Albert's rule: "A compute run that costs up to $1 may go ahead. Anything above $1: state the cost and wait for approval"; raised on 19 Dec 2026,
05:02 ET: "Update the limit to $3 going forward" - the limit is ops/engine.json run_limit_usd, read by pipeline/spend_guard.py):
the worst case (price x timeout x jobs) is worked out BEFORE anything is uploaded, and counted for the WHOLE voice round: R13 is four takes a
line, so FOUR jobs (R13_JOBS). The number of jobs is not the caller's to choose: it is that fixed number, and --round-jobs can only raise it
(0 or less is refused). Whether four jobs are one run or four is Albert's to say; until he does, the round is one run (14 Dec 2026).
Above the per-run limit (spend_guard.LIMIT, $3 from 19 Dec 2026) the launcher needs a RECORDED approval, not free text: --approval "<words>" must match ONE row of memory/APPROVALS.md for THIS
video whose box text names a spend at or above the worst case and whose date is today or yesterday (scripts/clock.py, US Eastern). With no such
row it refuses and prints the approve.py lines the showrunner uses after Albert answers. The row must also hold up under scripts/approve.py's own check (the same words on that video's status.md in his written form): a row typed into the ledger alone is refused. There is no environment override of the ledger or the costs file. The launch is also refused when this launch's worst case plus the spend already logged for the video or the month would pass the budgets in ops/engine.json (pipeline/spend_guard.py; the three numbers are printed). This file never writes to memory/APPROVALS.md.
An empty, placeholder or unvoiced lines file is refused. A row goes into sessions/costs.csv before the launch (estimate) and when the job has ended (actual: --fetch, or pipeline/paidjob.py reconcile).
LAUNCH ONCE (pipeline/paidjob.py): one run record a job; the same command again adopts the job that is out and never launches a second one; a finished job needs --again; the off switch is ops/engine.json "paid_jobs".
--hook-only finds the hook from the video's own files (hookcount.py: HOOK_PARAGRAPHS in visuals/spec.py and the Hook rows) and refuses when
it cannot; it voices exactly the rows of the hook paragraphs, never the whole script."""
import os, sys, json, argparse, hashlib, csv, datetime, math, pathlib, re, time
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'pipeline'))
import paidjob          # the run record, launch once, off switch, ESTIMATE / ACTUAL rows (every paid job)
import spend_guard      # the one money guard (also pipeline/hf_wan_launch.py): worst case, budgets, recorded approvals checked by approve.py's own function
REPO = 'Greattests/cu-tts-test'; IMAGE = 'pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime'; FLAVOR = 't4-small'; PRICE_H = 0.40
LIMIT = spend_guard.LIMIT
R13_JOBS = 4            # R13: four takes a line = four jobs, one take each. The round is counted as this many, whatever the caller types.
MAX_TIMEOUT = 4 * 3600  # a job never runs longer than 4 h (worst case $1.60 a job); a longer wait is a different decision
COSTS = ROOT / 'sessions/costs.csv'      # no environment override (final fixes G14/G15): the engine reads this same file for its budgets


def hf():
    """The huggingface_hub module, imported only when a launch / fetch / settle really talks to Hugging Face (a dry run and the tests never do)."""
    try: import huggingface_hub
    except ImportError: raise SystemExit('LAUNCH: huggingface_hub is not installed: pip install huggingface_hub')
    return huggingface_hub


def read_lines(path):
    """The lines file, or a one-line reason it must not be sent to a paid job."""
    try: rows = json.load(open(path))
    except (OSError, ValueError) as e: raise SystemExit(f'LAUNCH: cannot read {path} ({e}): run prep_lines.py first')
    if not isinstance(rows, list) or not rows: raise SystemExit(f'LAUNCH: {path} has no sentences: run prep_lines.py on the script first (nothing was uploaded)')
    bad = [i for i, r in enumerate(rows) if not isinstance(r, dict) or not str(r.get('say', '')).strip()]
    if bad: raise SystemExit(f'LAUNCH: {len(bad)} lines have no "say" text (first: row {bad[0]}): run prep_lines.py again')
    if any(('<' in r['say'] and '>' in r['say']) or 'TODO' in r['say'] or 'PLACEHOLDER' in r['say'].upper() for r in rows):
        raise SystemExit('LAUNCH: the lines file looks like a placeholder (<...>, TODO or PLACEHOLDER in the spoken text): voice the real script')
    return rows


def contract_voice(video_dir, lines_file=None):
    """`contract_check.py <video> --stage voice` -> (exit code, its output). 17 Dec 2026 (audit of video 2): the lines can disagree with the script, or say a date as a bare
    number (V14), and the voice job was still paid for; the contract check before a voice job is no longer a box someone may forget."""
    import subprocess
    extra = ['--lines', str(lines_file)] if lines_file else []      # 17 Dec 2026 review: the gate checks the file being voiced, not only voice/lines.json
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(video_dir), '--stage', 'voice'] + extra, capture_output=True, text=True, timeout=900, cwd=ROOT)
    return p.returncode, (p.stdout + p.stderr).strip()


def bare_date_hits(rows, video_dir):
    """-> [(row, phrase)] for every bare-number date ("twenty-two January") in the `say` of the rows about to be voiced (V14). A video on splitter v1 keeps its lines as voiced."""
    pj = pathlib.Path(video_dir) / 'voice/pronounce.json'
    try: v1 = pj.exists() and json.load(open(pj)).get('splitter', 'v2') == 'v1'
    except ValueError: v1 = False
    if v1: return []
    sys.path.insert(0, str(ROOT / 'pipeline/qa'))
    try: import contract_check
    except ImportError: return []      # no checker here: the contract_check.py subprocess above fails too (script missing), so --go is refused anyway
    return [(i, ph) for i, r in enumerate(rows) for ph in contract_check.bare_dates(str(r.get('say', '')))]


def round_jobs(given=None):
    """The number of jobs the round is counted as: R13's four, raised (never lowered) by --round-jobs. 0 or less is refused (review C 1)."""
    if given is not None and given < 1: raise SystemExit(f'REFUSED: --round-jobs {given}: a round has at least 1 job, and it is counted as at least {R13_JOBS} (R13, four takes a line). Leave the option out.')
    return max(R13_JOBS, given or 0)


# Every time and money ESTIMATE of this file comes from these figures and the two functions under them (a figure typed twice
# drifted: a score-only job was checked at 17 s a take and estimated at 4 s, so no real video could be scored again).
TAKE_S = 17                         # synthesis + scoring of one take on a T4 (13 Dec 2026; again 23 Dec: 24 takes ran 7.5-8.2 min)
SCORE_TAKE_S = 4                    # scoring one finished take (23 Dec 2026: 252 takes scored in 1021 s on one t4-small)
SINGLE_SETUP_MIN, SETUP_MIN = 5, 3  # install and model load: a --single job (also packs its tar), a round job
TIME_MARGIN = 1.2                   # an estimate must fit the timeout with this much to spare
ADOPT_EST_SHARE = 0.25              # estimate share of the timeout for a job found on the hub without a record


def worst_usd(timeout, price=PRICE_H): return timeout / 3600 * price


def job_minutes(j):
    """estimated minutes of one job of a round"""
    return SETUP_MIN + len(j['rows']) * j['takes'] * (SCORE_TAKE_S if j['score_only'] else TAKE_S) / 60


def costs(n, takes, timeout, jobs, price=PRICE_H):
    """-> dict(est_min, est, worst_job, worst_round, jobs). est is this job; worst_round = price x timeout x jobs for the WHOLE round."""
    if jobs < 1: raise SystemExit(f'REFUSED: a round of {jobs} job(s): the number of jobs must be at least 1')
    est_min = SINGLE_SETUP_MIN + n * takes * TAKE_S / 60
    worst_job = worst_usd(timeout, price)
    return dict(est_min=est_min, est=est_min / 60 * price, worst_job=worst_job, worst_round=worst_job * jobs, jobs=jobs)


approval_problem = spend_guard.approval_problem      # one function for every launcher (it also asks scripts/approve.py whether the row holds up)


def approval_howto(video, worst, timeout, jobs):
    box = f'Albert approves the voice-round spend of up to ${worst:.2f} ({jobs} jobs x timeout {timeout // 60} min)'
    return (f'  1. put this box in content/{video}/status.md (section 4 or 4b): "- [ ] **{box}**"\n'
            f'  2. python3 scripts/approve.py ask content/{video} --box "{box}" --question "May I spend up to ${worst:.2f} on the voice round ({jobs} voice jobs, counted as one run; this is the worst case if every job ran to its time limit)?"\n'
            f'  3. send Albert exactly what it prints, and wait for his answer\n'
            f'  4. python3 scripts/approve.py record content/{video} --box "{box}" --words "<his exact words>" --source "<where and when he said it>"\n'
            f'  5. run this launch again with --approval "voice-round spend of up to ${worst:.2f}"')


def check_money(c, approval, timeout, video='', rows=None, today=None, verify=None, spent=None):
    """Exit text when the money rule forbids the launch, else None. Above the per-run limit, or past the video or month budget (what sessions/costs.csv already logs plus this launch's worst case),
    only a recorded approval (spend_guard.approval_problem) lets it go. The three numbers are printed by main()."""
    if timeout < 60 or timeout > MAX_TIMEOUT: return f'REFUSED: --timeout {timeout} s: between 60 s and {MAX_TIMEOUT} s (4 h)'
    if c['est_min'] * TIME_MARGIN > timeout / 60: return 'WILL NOT FINISH before the timeout: use one seed per job, each on its own prefix, or raise --timeout.'
    msg, nums = spend_guard.check(c['worst_round'], video, approval, rows=rows, today=today, verify=verify, spent=spent)
    if msg:
        return msg + f"\n(The worst case is for the whole voice round of {c['jobs']} job(s), counted as one run.)\n{nums}\n" + approval_howto(video, c['worst_round'], timeout, c['jobs']) + '\n(Or lower --timeout so the round fits, if the job will still finish.)'
    return None


def hook_rows(rows, video_dir):
    """How many leading rows are the hook, from the video's OWN files (hookcount.py), never from a section name alone. Stops when the hook cannot be found."""
    from hookcount import hook_count
    try: h = hook_count(video_dir, rows=rows)
    except SystemExit as e: raise SystemExit(f'LAUNCH: --hook-only cannot find the hook of this video ({e}). Nothing was uploaded.')
    n = sum(1 for r in rows if r.get('p', 10 ** 9) < h)
    if n == 0 or n == len(rows) or any(r.get('p', 10 ** 9) < h for r in rows[n:]):
        raise SystemExit(f'LAUNCH: --hook-only: the hook is {h} paragraph(s) but the lines file gives {n} leading hook rows of {len(rows)}; it must be a non-empty first part of the file, not all of it. Nothing was uploaded.')
    return n


def stage_problem(status_path, hook_only):
    """Reason a voice job must not start from this status page, or None."""
    sp = pathlib.Path(status_path)
    if not sp.exists(): return f'STAGE GUARD: no status page at {sp}: pass --status content/<video>/status.md (a voice job is not launched without knowing the video\'s gate state)'
    import engine
    _, boxes = engine.parse_status(sp)
    g4 = [b for b in boxes if b['label'] == '4' and b['state'] == 'open']
    if g4: return f"STAGE GUARD: gate 4 (script cold review) still has {len(g4)} open box(es), first: {g4[0]['text'][:90]!r}: finish it before voicing anything"
    # (19 Dec 2026) the rounds rule, as the engine reads it: a review kind of gate 4 at its round limit without Albert's decision holds the script,
    # whatever the boxes say (a tick cannot stand in for his word; the SpaceX viewer test reached 7 rounds on 19 Dec)
    try: gd = engine.gate_decision(sp.parent, '4')
    except Exception as e: return f'STAGE GUARD: the rounds rule could not be read ({type(e).__name__}: {e}): a voice job is not launched without it'
    if gd.get('blocked'): return f"STAGE GUARD: gate 4's {', '.join(gd['blocked'])} review reached its round limit without Albert's decision: ask him (ops/asks.yaml) and record his words with scripts/approve.py before voicing anything"
    if hook_only: return None
    op = [b for b in boxes if b['label'] == '4b' and 'approved the opening' in b['text']]
    if not op or op[0]['state'] != 'done': return 'STAGE GUARD: Albert has not approved the opening (status.md 4b): a body voice job waits for it; use --hook-only for the hook'
    return None


def settle(path=None):
    """Fill the actual cost of every launched voice job whose row has a job id and no actual cost (post-mortem N23). -> number of rows filled."""
    path = pathlib.Path(path or COSTS); rows = list(csv.reader(open(path))); n = 0
    import re
    for r in rows[1:]:
        if len(r) >= 8 and re.search(r' (ESTIMATE|ACTUAL) \(', r[4]): continue      # a job with a run record: paidjob.py reconcile writes its ACTUAL
        m = re.search(r'job ([0-9a-f]{24})', r[4]) if len(r) >= 8 else None
        if m and r[3] == 'huggingface' and not r[6] and 'ACTUAL' not in r[4]:
            try:
                j = hf().HfApi().inspect_job(job_id=m.group(1)); sec = getattr(getattr(j, 'durations', None), 'running_secs', None)
                if sec and getattr(j.status, 'stage', '') in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT'): r[6] = f'{sec / 3600 * PRICE_H:.2f}'; n += 1
            except Exception as e: print(f'SETTLE: job {m.group(1)}: {type(e).__name__}, left blank')
    with open(path, 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    return n


def log_cost(what, est, actual='', approved=f'Claude (under ${LIMIT:g})', branch=None, path=None):
    """Append one row to sessions/costs.csv (the file the cost brake in scripts/engine.py reads)."""
    path = pathlib.Path(path or COSTS); new = not path.exists() or path.stat().st_size == 0
    if branch is None:
        import subprocess
        branch = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True, cwd=ROOT, timeout=30).stdout.strip() or 'chat'
    with open(path, 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        if new: w.writerow(['utc', 'branch', 'project', 'service', 'what', 'est_usd', 'actual_usd', 'approved_by'])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), branch, 'youtube-studio', 'huggingface', what,
                    f'{est:.2f}' if est != '' else '', f'{actual:.2f}' if actual != '' else '', approved])


def sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


TARS = ('wav.tar', 'wav_seeds.tar')        # what job_full.py uploads under PREFIX/ (one take: wav.tar; --seeds: wav_seeds.tar)


def unpack(tar_path, into):
    """Unpack a voice job's tar into INTO (-> INTO/wav/NNN.wav, the take folder pick_takes.py wants). Only plain files and folders
    inside INTO are taken (the tar is a download: no absolute paths, no '..', no links). -> the number of wav files."""
    import tarfile
    into = pathlib.Path(into); into.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path) as t:
        for m in t.getmembers():
            if m.name.startswith('/') or '..' in pathlib.PurePosixPath(m.name).parts or not (m.isfile() or m.isdir()):
                raise SystemExit(f'FETCH: {tar_path} holds an unsafe entry {m.name!r}: not unpacked')
        t.extractall(into, filter='data')
    return len(list(into.glob('wav/*.wav')))


def naming(job, job_id, prefix, video, costs_path=None):
    """for a job with no record: -> (what of its ACTUAL row, naming the video) or None. From the job's labels, else the launch row in costs.csv that holds its id, else --video."""
    labels = getattr(job, 'labels', None) or {}; name = labels.get('video'); tag = labels.get('ys_run')
    f = pathlib.Path(costs_path or COSTS)
    if not name and f.exists():
        for r in csv.reader(open(f)):
            m = re.search(r'\b(\d{4}-\d{2}-\d{2}-[\w-]+)', r[4]) if len(r) > 4 and job_id in r[4] else None
            if m: name = m.group(1)
    if not name and video: name = pathlib.Path(video).resolve().name
    if not name: return None
    return (f'{tag} ACTUAL' if tag else f'voice job {prefix} ACTUAL', f'job {job_id}) [{name}]')


def fetch(job_id, prefix, price=PRICE_H, into=None, H=None, costs_path=None, video=None):
    """After a voice job: log its actual cost AND download and unpack its takes (16 Dec 2026, PILOT_LESSONS 73: --fetch used to log the
    cost and download nothing; the takes are PREFIX/wav.tar or PREFIX/wav_seeds.tar in the dataset). -> (actual cost, take folder or None)."""
    H = H or hf(); api = H.HfApi(); j = api.inspect_job(job_id=job_id)
    stage = getattr(j.status, 'stage', str(j.status))
    if stage not in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT', 'FAILED'): raise SystemExit(f'FETCH: job {job_id} is {stage}, not finished: wait, then run again')
    dsec = getattr(getattr(j, 'durations', None), 'running_secs', None)
    if getattr(j, 'started_at', None) and getattr(j, 'finished_at', None): hours = (j.finished_at - j.started_at).total_seconds() / 3600
    elif dsec: hours = dsec / 3600
    else: raise SystemExit('FETCH: the job record has no run time: work the actual cost out by hand and add it to sessions/costs.csv')
    actual = hours * price
    print(f'job {job_id} {stage}: {hours * 60:.0f} min, about ${actual:.2f}')
    with paidjob.locked():
        rec = paidjob.find(job_id=job_id) if costs_path is None else None
        if rec: rec = paidjob.refresh(api, rec)      # the ACTUAL row, once, naming the video
        else:
            n = naming(j, job_id, prefix, video, costs_path)
            if not n: raise SystemExit(f'FETCH: job {job_id} has no run record and nothing says which video it is for: run again with --video content/<folder> (nothing was logged or downloaded)')
            log_cost(f'{n[0]} ({stage}, {hours * 60:.0f} min, {n[1]}', '', actual, 'actual from the job record', path=costs_path)
    into = pathlib.Path(into or f'/tmp/cu_takes/{prefix}')
    names = list(TARS) + [f'partial_{t}' for t in TARS]           # a job that timed out leaves a partial tar
    for name in names:
        try: tar = H.hf_hub_download(REPO, f'{prefix}/{name}', repo_type='dataset')
        except Exception: continue
        n = unpack(tar, into)
        if rec and not name.startswith('partial_'):
            with paidjob.locked():
                rec = paidjob.find(job_id=job_id)
                if rec and rec['state'] == 'open': paidjob.done(rec)
        print(f'takes: {prefix}/{name} -> {into}/wav ({n} wav files){"  PARTIAL: the job did not finish every line" if name.startswith("partial_") else ""}')
        print("these takes are not scored: listen to them. A video's picks come from a voice round (launch_job.py PREFIX LINES.json, then --collect).")
        return actual, into
    print(f'FETCH: no {" / ".join(TARS)} under {prefix}/ in {REPO}: the job saved no takes (read its log)')
    return actual, None


# ---------- a voice ROUND (23 Dec 2026; docs/VOICE_SPEED.md) ----------
# A job is what it VOICES, never its place in a split, a local file or one download. Every line has an AUDIO key (spoken text, row number
# because the seed depends on it, take seeds, voice settings, clip, engine); its takes live on the dataset under cas/voice/<key>/. Its
# scores are filed beside them under a SCORE key (the scoring code, its pinned versions, and what this line's text makes it listen for),
# so old and new scores are never mixed. What is finished is asked of the dataset, what is out is asked of the hub's job list, money is
# booked from the hub's record: from any clone, any folder, any split. THE STANDARD (Albert, 23 Dec 2026, question card: "Cloud picks
# (Recommended)"): the job's scores are the reference; nothing here re-scores them, and the listen-back check still gates every take.
ROUND_SEEDS = '2000,3000,4000'      # plus the base take: R13's four
ROUND_NOTE = 'VOICE ROUND: takes are scored in the jobs and those picks are the reference; the listen-back check still gates every take (docs/VOICE_SPEED.md).'
JOBS_PER_SEED = 3                   # 4 takes x 3 = 12 jobs
ROUND_TIMEOUT = 1800                # 12 x 30 min x $0.40/h = $2.40 worst case, what four 90-minute jobs cost before
SCORE_LINES = 48                    # most lines in one score-only job (252 takes scored in 1021 s on one t4-small)
PICKER = ('pick_takes.py', 'spoken_forms.py', 'known_names.txt')
CAS = 'cas/voice'
CB_VERSION, CB_REPO, CB_REV = '0.1.7', 'ResembleAI/chatterbox', '5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18'      # job_full.py's pins, passed to the job
NUMBERS = ('acc', 'clar', 'lastw', 'med', 'live', 'endr', 'tail')
INPUTS = ('job_full.py', 'fenrir_ref.wav') + PICKER
MARKS = ('# >>> synthesis', '# <<< synthesis')      # job_full.py between these is what makes a take: its bytes are part of every audio key


class Refused(SystemExit):
    """a score file that was read and is not usable (damaged or wrong): never a download that failed"""


def snapshot():
    """every file a job reads, read ONCE: the keys are made from these bytes and these bytes are uploaded"""
    return {x: (HERE / x).read_bytes() for x in INPUTS}


def synthesis(job_src):
    a, b = MARKS
    if job_src.count(a) != 1 or job_src.count(b) != 1: raise SystemExit(f'STOPPED: job_full.py must mark its synthesis once with "{a}" and "{b}": without them no take can be keyed')
    return job_src.split(a, 1)[1].split(b, 1)[0]


def parse_seeds(text):
    got = [x.strip() for x in text.split(',')]
    if not all(re.fullmatch(r'\d{1,9}', x) for x in got) or len({int(x) for x in got}) != len(got): sys.exit(f'REFUSED: --seeds {text!r}: whole numbers, each once, with commas between')
    return ','.join(str(int(x)) for x in got)


def pick_pins(job_src):
    """the scoring versions, read from job_full.py itself (one list)"""
    import ast
    body = ast.parse(job_src).body
    got = {x.targets[0].id: ast.literal_eval(x.value) for x in body if isinstance(x, ast.Assign) and getattr(x.targets[0], 'id', '') in ('PICK_PY', 'PICK_PINS')}
    return [got['PICK_PY']] + got['PICK_PINS']


def take_file(n, seed):
    """pick_takes.py's name for a take: wav/NNN.wav (base) or wav/NNN_SEED.wav"""
    return f'{n:03d}.wav' if seed == 'base' else f'{n:03d}_{seed}.wav'


def line_keys(rows, seeds, exag, cfg, files):
    """-> (takes, [dict(n, say, audio, score)]) of every line, from the snapshot's bytes"""
    import spoken_forms
    takes = ['base'] + [x for x in seeds.split(',') if x]
    sha = lambda x: hashlib.sha256(files[x]).hexdigest()
    code = [sha(x) for x in ('pick_takes.py', 'spoken_forms.py')]; job = files['job_full.py'].decode()
    pins, made_by, ref_sha = pick_pins(job), hashlib.sha256(synthesis(job).encode()).hexdigest(), sha('fenrir_ref.wav')
    out = []
    for n, r in enumerate(rows):
        audio = paidjob.key_of('voice-audio', made_by, CB_VERSION, CB_REPO, CB_REV, IMAGE, FLAVOR, float(exag), float(cfg), ref_sha, sorted(takes), n, r['say'])
        score = paidjob.key_of('voice-score', audio, code, pins, r.get('text', ''), spoken_forms.expected(r.get('text', '')))
        out.append(dict(n=n, say=r['say'], audio=audio, score=score))
    return takes, out


def audio_paths(k, takes): return [f"{CAS}/{k['audio']}/take_{s}.wav" for s in takes]


def score_path(k): return f"{CAS}/{k['audio']}/score_{k['score']}.json"


def asked(what, fn, tries=3, wait=None):
    """a question to the hub: tried again, then a stop. 'Could not read' is never read as 'it is not there'."""
    wait = float(os.environ.get('VOICE_RETRY_S', '10')) if wait is None else wait
    for i in range(1, tries + 1):
        try: return fn()
        except Exception as e:
            if i == tries: raise SystemExit(f'STOPPED: could not read {what} ({type(e).__name__}: {str(e)[:120]}). Nothing was launched or changed by this step: run the same command again.')
            time.sleep(wait * i)


def voice_jobs(api):
    return asked("the hub's job list", lambda: list(api.list_jobs(labels={'stage': 'voice'})))


def keys_of(job): return {x for x in (getattr(job, 'environment', None) or {}).get('AUDIO_KEYS', '').split(',') if x}


def live(job): return paidjob.stage_of(job) not in paidjob.TERMINAL


def present(api, paths):
    paths = list(paths); found = set()
    for i in range(0, len(paths), 100):      # asked in blocks: a path left out of one long answer would read as "not there" and be paid again
        found |= {f.path for f in asked('the voice files on the dataset', lambda: api.get_paths_info(REPO, paths[i:i + 100], repo_type='dataset'))}
    return found


def survey(api, takes, keys):
    """-> (lines with a job out, lines whose audio is finished, lines whose scores are finished), as sets of line numbers. The job list is
    read FIRST: a job that ends between the two questions has already uploaded what it made."""
    out = [j for j in voice_jobs(api) if live(j)]
    busy = set().union(*[keys_of(j) for j in out]) if out else set()
    have = present(api, [p for k in keys for p in audio_paths(k, takes) + [score_path(k)]])
    audio = {k['n'] for k in keys if all(p in have for p in audio_paths(k, takes))}
    return {k['n'] for k in keys if k['audio'] in busy}, audio, {k['n'] for k in keys if k['n'] in audio and score_path(k) in have}


def book(api, keys, timeout):
    """one ESTIMATE and one ACTUAL for every job that ever worked on these lines, from the hub's own record: also in a clone that never
    launched it. Changes no job."""
    want = {k['audio'] for k in keys}
    mine = [j for j in voice_jobs(api) if keys_of(j) & want]
    with paidjob.locked():
        for j in mine:
            rec = paidjob.find(job_id=j.id)
            if rec: paidjob.refresh(api, rec); continue
            env, labels = j.environment or {}, j.labels or {}
            seconds = int(env.get('TIMEOUT') or timeout)
            paidjob.adopt(api, j, kind='voice', video=labels.get('video', 'unknown'), key=labels.get('ys_key', j.id), items=sorted(keys_of(j)), flavor=FLAVOR, price_h=PRICE_H,
                          timeout=seconds, est=round(worst_usd(seconds) * ADOPT_EST_SHARE, 2), what='voice job found on the hub', fetches=False)


def plan_shards(weights, n_jobs):
    """{line: weight} split into at most n_jobs lists of about equal work"""
    out = [[] for _ in range(min(n_jobs, len(weights)))]; load = [0] * len(out)
    for i in sorted(weights, key=lambda i: (-weights[i], i)):
        k = load.index(min(load)); out[k].append(i); load[k] += weights[i]
    return [sorted(x) for x in out]


def plan_round(keys, takes, todo_audio, todo_score, jobs_per_seed):
    """-> the jobs for what is missing: dict(rows, score_only, takes, key, keys). As many lines a job as in the whole video's plan: a
    round that was cut short gets the few jobs its remaining lines need, not another full set (each job pays its setup again)."""
    n_jobs = math.ceil(len(todo_audio) * jobs_per_seed * len(takes) / max(1, len(keys)))
    shards = [(sh, False) for sh in plan_shards({n: len(keys[n]['say']) for n in todo_audio}, n_jobs)]
    rest = sorted(todo_score)
    shards += [(rest[i:i + SCORE_LINES], True) for i in range(0, len(rest), SCORE_LINES)]
    return [dict(rows=sh, score_only=only, takes=len(takes), keys=[keys[n] for n in sh],
                 key=paidjob.key_of('voice-job', only, [(keys[n]['audio'], keys[n]['score'] if only else '') for n in sh])) for sh, only in shards]


def job_usd(job):
    """what a hub job of this round holds against the run limit: its worst case while it is out, its running time once it has ended"""
    seconds = int((job.environment or {}).get('TIMEOUT') or ROUND_TIMEOUT)
    mins = None if live(job) else paidjob.running_minutes(job)
    return worst_usd(seconds) if mins is None else mins / 60 * PRICE_H


def round_money(jobs, video, timeout, approval, before=0.0):
    """Exit text when the jobs may not start, else None. ONE round, one rule, before the first launch: what the hub's jobs of these lines
    already hold (`before`) plus the worst case of every job about to start against the run limit; the new jobs against the video and month
    budgets by the rule every single job is held to (paidjob.guard)."""
    if not jobs: return None
    est_min = max(job_minutes(j) for j in jobs)
    if timeout < 60 or timeout > MAX_TIMEOUT: return f'REFUSED: --timeout {timeout} s: between 60 s and {MAX_TIMEOUT} s (4 h)'
    if est_min * TIME_MARGIN > timeout / 60: return f'WILL NOT FINISH before the timeout (about {est_min:.0f} min a job): raise --jobs-per-seed or --timeout.'
    new = worst_usd(timeout) * len(jobs); total = before + new
    msg, nums = spend_guard.check(total, video, approval, spent=(0.0, 0.0, 1e9, 1e9))      # the run limit alone: the budgets come next
    if msg: return (f'{msg}\n{nums}\n(The worst case is for the whole voice round: ${before:.2f} already held by its jobs plus {len(jobs)} new job(s).) Nothing was uploaded or launched.\n'
                    + approval_howto(video, total, timeout, len(jobs)))
    try: print('MONEY: ' + paidjob.guard(new, video, approval))
    except paidjob.Stop as e: return f'{e}\n(The worst case is for the {len(jobs)} job(s) about to start, counted as one run.)\n' + approval_howto(video, new, timeout, len(jobs))
    return None


def launch_job_of_round(api, H, j, files, video, env, timeout, approval, again, what):
    folder = lambda tag: f"voice-run/{j['key']}/{tag}"      # one folder a launch: another machine's upload never replaces the scorer this job reads
    env = dict(env, ROWS=','.join(map(str, j['rows'])), AUDIO_KEYS=','.join(k['audio'] for k in j['keys']),
               SCORE_KEYS=','.join(k['score'] for k in j['keys']), SCORE_ONLY='1' if j['score_only'] else '', TIMEOUT=str(timeout))
    def prepare(tag):
        import tempfile
        run = folder(tag)
        with tempfile.TemporaryDirectory() as t:      # one upload, one commit, of the bytes the keys were made from
            for name, data in files.items(): (pathlib.Path(t) / name).write_bytes(data)
            api.upload_folder(folder_path=t, path_in_repo=run, repo_id=REPO, repo_type='dataset', commit_message=f'{run} voice job input')

    def create(tag, labels):
        run = folder(labels['ys_run'])
        cmd = ['bash', '-c', f'pip install -q huggingface_hub && hf download {REPO} {run}/job_full.py --repo-type dataset --local-dir /work && cd /work && python -u {run}/job_full.py']
        for i in (1, 2, 3, None):
            try: return api.run_job(image=IMAGE, command=cmd, flavor=FLAVOR, env=dict(env, VOICE_PREFIX=run, RUN_TAG=labels['ys_run']), secrets={'HF_TOKEN': H.get_token()}, timeout=timeout, labels=labels)
            except Exception as e:      # 429 = too many requests: no job was made; wait and ask again
                if i is None or getattr(getattr(e, 'response', None), 'status_code', 0) != 429: raise
                time.sleep(float(os.environ.get('VOICE_RETRY_S', '20')) * i)

    return paidjob.start(api, kind='voice', video=video, key=j['key'], items=[k['audio'] for k in j['keys']], flavor=FLAVOR, price_h=PRICE_H, timeout=timeout, est=round(job_minutes(j) / 60 * PRICE_H, 2),
                         what=f"{what} {video}, {len(j['rows'])} lines x {j['takes']} takes{', score only' if j['score_only'] else ''}", approval=approval, again=again, block_done=True, fetches=False,
                         approved_by=('recorded approval: ' + approval) if approval else f'Claude (round worst case under ${LIMIT:g} and inside the budgets)', prepare=prepare, create=create)


def launch_round(api, H, video, rows, seeds, exag, cfg, jobs_per_seed, timeout, approval='', again=False, what='voice round'):
    """Launch only what is missing: a line with a job out is waited for, a line whose audio is finished is never voiced again (with
    --again too), a line whose audio is finished but not scored by this scorer gets a score-only job. A line whose jobs have failed
    twice waits for --again, however the lines are split."""
    paidjob.require_on()
    files = dict(snapshot(), **{'lines.json': json.dumps(rows).encode()})      # the rows in memory, never the file as it is by now
    takes, keys = line_keys(rows, seeds, exag, cfg, files)
    env = {'VOICE_REPO': REPO, 'EXAG': exag, 'CFG': cfg, 'REF_SHA256': hashlib.sha256(files['fenrir_ref.wav']).hexdigest(), 'SEEDS': ','.join(takes),
           'CHATTERBOX_VERSION': CB_VERSION, 'CHATTERBOX_WEIGHTS': CB_REPO, 'CHATTERBOX_REV': CB_REV}
    with paidjob.locked():      # one client at a time on this machine, from the question to the last launch
        for r in paidjob.records(kind='voice'):
            if r['state'] == 'open': paidjob.resolve(api, r)
        busy, audio, scored = survey(api, takes, keys)
        book(api, keys, timeout)
        if again:      # a score file that is damaged would otherwise count as finished for ever
            for k in keys:
                if k['n'] not in scored: continue
                try: read_scores(H, k, takes)
                except Refused as e: print(f'{e}\n  -> scoring line {k["n"]} again'); scored.discard(k['n'])
        todo_audio = [k['n'] for k in keys if k['n'] not in audio and k['n'] not in busy]
        todo_score = [k['n'] for k in keys if k['n'] in audio and k['n'] not in scored and k['n'] not in busy]
        print(f'{len(keys)} lines: {len(scored)} finished, {len(busy)} with a job out, {len(todo_audio)} to voice, {len(todo_score)} voiced and to score again (no new synthesis)')
        mine_on_hub = [j for j in voice_jobs(api) if keys_of(j) & {k['audio'] for k in keys}]
        failed = [j for j in mine_on_hub if not live(j) and paidjob.stage_of(j) not in ('COMPLETED', 'CANCELED', 'DELETED')]
        stuck = [n for n in sorted(todo_audio + todo_score) if sum(keys[n]['audio'] in keys_of(j) for j in failed) >= 2]
        if stuck and not again:
            raise SystemExit(f"REFUSED: line(s) {stuck[:8]} have been in two failed jobs ({', '.join(j.id for j in failed if keys[stuck[0]]['audio'] in keys_of(j))}): "
                             'read a job log, fix the cause, then add --again. Nothing was launched.')
        jobs = plan_round(keys, takes, todo_audio, todo_score, jobs_per_seed)
        msg = round_money(jobs, video, timeout, approval, before=sum(job_usd(j) for j in mine_on_hub))
        if msg: raise SystemExit(msg)
        mine = []
        for j in jobs:
            rec = launch_job_of_round(api, H, j, files, video, env, timeout, approval, again, what)
            print(f"job {rec['job_id']}: {len(j['rows'])} lines{' (score only)' if j['score_only'] else ''}"); mine.append(rec)
        try: yield_to_older(api, mine)
        except SystemExit as e: print(f'{e}\nNOTE: the {len(mine)} job(s) above ARE launched; only the check for another machine\'s jobs on the same lines did not run.')
    return mine


def yield_to_older(api, mine):
    """two machines that asked at the same moment both launch: the younger job of any line cancels itself (seconds after it was made)"""
    if not mine: return
    out = {j.id: j for j in voice_jobs(api) if live(j)}
    order = lambda j: (str(j.created_at), j.id)
    for rec in mine:
        me = out.get(rec['job_id'])
        if me and any(o.id != me.id and order(o) < order(me) and keys_of(o) & keys_of(me) for o in out.values()):
            print(f"job {me.id}: an older job from elsewhere has these lines; cancelling this one"); paidjob.abandon(api, rec['tag'])


def read_scores(H, k, takes):
    """one line's scores, refused unless they are complete and every number is a number"""
    path = asked(f"the scores of line {k['n']}", lambda: H.hf_hub_download(REPO, score_path(k), repo_type='dataset'))
    names = {take_file(k['n'], x): x for x in takes}
    bad = None
    try:
        s = json.loads(pathlib.Path(path).read_text())
        if s.get('line') != k['n'] or s.get('scorer') != k['score']: bad = 'they are for another line or scorer'
        elif s.get('n_takes') != len(takes) or not s.get('takes'): bad = f"{s.get('n_takes')} takes, the round makes {len(takes)}"
        elif any(c.get('path') not in names for c in s['takes']): bad = 'a take that is not one of this line'
        elif any(not c.get('sha256') for c in s['takes']): bad = 'a take without the hash of its audio'
        elif any(not isinstance(c.get(x), (int, float)) or not math.isfinite(c[x]) for c in s['takes'] for x in NUMBERS) or any(c['med'] <= 0 for c in s['takes']): bad = 'a score that is not a number (no measurement is never a pass)'
    except (ValueError, TypeError, KeyError, AttributeError) as e: bad = f'the file is damaged ({type(e).__name__})'
    if bad: raise Refused(f"COLLECT: line {k['n']}: its scores are refused: {bad} ({score_path(k)}). Nothing was written; the launch command with --go --again scores it again.")
    return [dict(c, path=f"{CAS}/{k['audio']}/take_{names[c['path']]}.wav") for c in s['takes']]


def collect(H, lines, rows, seeds, exag, cfg, pick_dir, wait=False, poll=30, timeout=ROUND_TIMEOUT):
    """After a round: book every job's rows, choose the best path over the scores (pick_takes.choose), write the picked wavs and takes.json.
    Questions and downloads only: it never changes or closes a job, so a failed download costs nothing. Safe to repeat."""
    import shutil, pick_takes
    api = H.HfApi()
    takes, keys = line_keys(rows, seeds, exag, cfg, snapshot())
    while True:
        busy, audio, scored = survey(api, takes, keys)
        if not (busy and wait): break
        print(f'waiting: {len(busy)} line(s) with a job still out', flush=True); time.sleep(poll)
    book(api, keys, timeout)
    missing = [k['n'] for k in keys if k['n'] not in scored]
    if missing:
        if busy: raise SystemExit(f'COLLECT: not ready, {len(busy)} line(s) have a job still out (add --wait)')
        no_audio = [n for n in missing if n not in audio]
        raise SystemExit(f'COLLECT: {len(missing)} line(s) have no scores (first: {missing[:8]}): {len(no_audio)} not voiced, {len(missing) - len(no_audio)} voiced but not scored by this scorer. '
                         'Run the same launch command with --go again: it launches only what is missing and never voices finished audio again. '
                         '(Lines, seeds, --exag and --cfg must be as launched; add --hook-only if the round was the hook.) If a job failed, read its log first.')
    got = [read_scores(H, k, takes) for k in keys]
    path = pick_takes.choose([rows[n]['text'] for n in range(len(keys))], got)
    pick_dir = pathlib.Path(pick_dir); (pick_dir / 'wav').mkdir(parents=True, exist_ok=True)
    (pick_dir / 'takes.json').unlink(missing_ok=True)      # a cut-off run leaves no takes.json beside half-replaced wavs
    out = []
    for n, k in enumerate(path):
        c = got[n][k]
        tmp = pick_dir / 'wav' / f'.{n:03d}.part'
        shutil.copyfile(asked(f'the picked take of line {n}', lambda: H.hf_hub_download(REPO, c['path'], repo_type='dataset')), tmp)
        if sha256(tmp) != c['sha256']: tmp.unlink(); raise SystemExit(f"COLLECT: line {n}: the take on the dataset is not the audio that was scored ({c['path']}): damaged or written over. No takes.json was written.")
        os.replace(tmp, pick_dir / 'wav' / f'{n:03d}.wav')
        out.append(dict(pick_takes.record(n, c, got[n]), scored='cloud', scorer=keys[n]['score']))      # pick_takes.py never writes over these
    paidjob.atomic(pick_dir / 'takes.json', json.dumps(out, indent=1))
    want = {k['audio'] for k in keys}
    running = [j.id for j in voice_jobs(api) if live(j) and keys_of(j) & want]
    if running: print(f"NOTE: job {', '.join(running)} is still running, so its ACTUAL row is not written yet: run the same --collect command again when it has ended.")
    close = [o['line'] for o in out if o['forms_missing']]
    print(f'{len(out)} picks -> {pick_dir}/wav and takes.json' + (f'; CLOSE-LISTEN lines {close}' if close else '') + '. The listen-back has not run yet: assemble, then the listen check (pipeline/voice/README.md).')
    return out


def main(argv):
    a = argparse.ArgumentParser(description='voice job launcher'); a.add_argument('prefix', nargs='?'); a.add_argument('lines', nargs='?'); a.add_argument('--seeds', default='')
    a.add_argument('--only', type=int, default=0); a.add_argument('--timeout', type=int, default=None); a.add_argument('--go', action='store_true')
    a.add_argument('--exag', default='0.65'); a.add_argument('--cfg', default='0.35'); a.add_argument('--round-jobs', type=int, default=None)
    a.add_argument('--status', default=''); a.add_argument('--hook-only', action='store_true'); a.add_argument('--settle', action='store_true')
    a.add_argument('--approval', default=''); a.add_argument('--what', default=''); a.add_argument('--fetch', default='')
    a.add_argument('--into', default=''); a.add_argument('--again', action='store_true'); a.add_argument('--video', default='')
    a.add_argument('--round', action='store_true'); a.add_argument('--single', action='store_true'); a.add_argument('--jobs-per-seed', type=int, default=JOBS_PER_SEED)
    a.add_argument('--collect', default=''); a.add_argument('--wait', action='store_true')
    o = a.parse_args(argv)
    if o.round and o.single: sys.exit('REFUSED: --round (the default) and --single exclude each other')
    o.round = not o.single      # a voice round is the default path (Albert, 23 Dec 2026)
    if o.timeout is None: o.timeout = ROUND_TIMEOUT if o.round else 5400
    if o.collect:
        if not (o.prefix and o.lines): sys.exit('usage: launch_job.py PREFIX LINES.json --collect PICK_DIR [--wait]')
        rows = read_lines(o.lines)
        n = hook_rows(rows, pathlib.Path(o.lines).resolve().parent.parent) if o.hook_only else (o.only or len(rows))
        collect(hf(), o.lines, rows[:n], parse_seeds(o.seeds or ROUND_SEEDS), o.exag, o.cfg, o.collect, wait=o.wait, timeout=o.timeout); return
    if o.round:
        if o.jobs_per_seed < 1: sys.exit('REFUSED: --jobs-per-seed: at least 1')
        o.seeds = parse_seeds(o.seeds or ROUND_SEEDS)
        if len([x for x in o.seeds.split(',') if x]) < R13_JOBS - 1: sys.exit(f'REFUSED: --seeds {o.seeds}: R13 is {R13_JOBS} takes a line, the base take and {R13_JOBS - 1} seeds (a voice round, the default, makes all four: leave --seeds out; one test job: add --single)')
    if o.settle:
        if paidjob.records(): paidjob.reconcile(hf().HfApi())
        print('SETTLE: filled', settle(), 'actual cost(s) in', COSTS); return
    if o.fetch:
        if not o.prefix: sys.exit('usage: launch_job.py --fetch JOB_ID PREFIX')
        fetch(o.fetch, o.prefix, into=o.into or None, video=o.video or None); return
    if not (o.prefix and o.lines): sys.exit(__doc__)
    jobs = round_jobs(o.round_jobs)
    rows = read_lines(o.lines)
    video_dir = pathlib.Path(o.lines).resolve().parent.parent
    sp = pathlib.Path(o.status).resolve() if o.status else video_dir / 'status.md'
    if sp.parent != video_dir: sys.exit(f"STAGE GUARD: --status {sp} is not this video's own status page ({video_dir / 'status.md'}): another video's ticked boxes do not clear this one")
    msg = stage_problem(sp, o.hook_only)
    if msg: sys.exit(msg)
    if o.hook_only: o.only = hook_rows(rows, video_dir)
    n = len(rows); n = min(n, o.only) if o.only else n
    takes = len([x for x in o.seeds.split(',') if x]) or 1
    if o.round:
        if not (HERE / 'fenrir_ref.wav').exists(): sys.exit('LAUNCH: pipeline/voice/fenrir_ref.wav (the channel voice) is missing: restore it from git')
        all_takes, keys = line_keys(rows[:n], o.seeds, o.exag, o.cfg, snapshot())
        plan = plan_round(keys, all_takes, range(n), [], o.jobs_per_seed)      # the plan if nothing is finished yet; --go asks the hub first
        c = dict(worst_round=worst_usd(o.timeout) * len(plan), jobs=len(plan))
        print(ROUND_NOTE)
        print(f"{n} lines x {takes + 1} takes on {len(plan)} jobs, scored in the jobs; about ${sum(job_minutes(j) for j in plan) / 60 * PRICE_H:.2f}, worst case for the whole round ${c['worst_round']:.2f} (less when lines are finished or out already)")
    else: c = costs(n, takes, o.timeout, jobs)
    if not o.round: print(f"{n} lines x {takes} take(s): about {c['est_min']:.0f} min, about ${c['est']:.2f}; worst case this job (timeout {o.timeout // 60} min) ${c['worst_job']:.2f}; "
          f"worst case for the whole round of {c['jobs']} job(s) ${c['worst_round']:.2f}")
    if o.round:
        msg = None if o.go else round_money(plan, video_dir.name, o.timeout, o.approval)
    else:
        print('MONEY: ' + spend_guard.check(c['worst_round'], video_dir.name, o.approval)[1])
        msg = check_money(c, o.approval, o.timeout, video_dir.name)
    if msg: sys.exit(msg)
    crc, cout = contract_voice(video_dir, o.lines)
    bare = bare_date_hits(rows, video_dir)
    if bare:
        crc = crc or 1; cout += '\n' + f'FAIL DATES: {len(bare)} line(s) of {o.lines} say a date as a bare number before the month (V14), e.g. ' + '; '.join(f'row {i} "{ph}"' for i, ph in bare[:4])
    cfail = [l for l in cout.splitlines() if l.startswith('FAIL') or 'contract_check:' in l]
    print('CONTRACT (contract_check.py --stage voice): ' + ('PASS' if not crc else f'{max(len(cfail), 1)} FAIL'))
    for l in cfail[:8]: print('  ' + l[:240])
    if crc and o.go: sys.exit('REFUSED: contract_check.py --stage voice has a FAIL, so nothing was uploaded and no job was started. Fix the lines or the script (python3 pipeline/qa/contract_check.py ' + str(video_dir) + ' --stage voice), then launch again.')
    if not o.go: print('dry run: add --go to upload and launch' + ('' if not crc else ' (--go would be REFUSED: the contract check above fails)') + (f' ({paidjob.off_reason()})' if paidjob.off_reason() else '')); return
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import heavylock; heavylock.acquire(f'HF voice job {o.prefix}')      # Q12
    H = hf(); api = H.HfApi(); get_token, hf_hub_download = H.get_token, H.hf_hub_download
    if o.round:
        if read_lines(o.lines) != rows: sys.exit(f'REFUSED: {o.lines} changed while it was being checked: run the same command again. Nothing was uploaded or launched.')
        launch_round(api, H, video_dir.name, rows[:n], o.seeds, o.exag, o.cfg, o.jobs_per_seed, o.timeout, o.approval, o.again, o.what or 'voice round')
        print(f'estimates logged in sessions/costs.csv; then: python pipeline/voice/launch_job.py {o.prefix} {o.lines} --collect PICK_DIR --wait'); return
    REF = HERE / 'fenrir_ref.wav'   # the channel voice's reference clip (in git since 13 Dec 2026; copies on Hugging Face)
    if not REF.exists():            # an old clone without it: fetch the copy the jobs use
        import shutil; shutil.copyfile(hf_hub_download(REPO, 'fenrir_ref.wav', repo_type='dataset'), REF)
    ref_sha = sha256(REF)
    env = {'VOICE_REPO': REPO, 'VOICE_PREFIX': o.prefix, 'EXAG': o.exag, 'CFG': o.cfg, 'REF_SHA256': ref_sha}
    if o.seeds: env['SEEDS'] = o.seeds
    if o.only: env['ONLY'] = str(o.only)
    cmd = ['bash', '-c', f'pip install -q huggingface_hub && hf download {REPO} {o.prefix}/job_full.py --repo-type dataset --local-dir /work && cd /work && python {o.prefix}/job_full.py']

    def prepare(tag):
        for src, dst in [(o.lines, f'{o.prefix}/lines.json'), (str(HERE / 'job_full.py'), f'{o.prefix}/job_full.py'), (str(REF), f'{o.prefix}/fenrir_ref.wav')]:
            api.upload_file(path_or_fileobj=src, path_in_repo=dst, repo_id=REPO, repo_type='dataset', commit_message=f'{o.prefix} voice job input')

    key = paidjob.key_of('voice', video_dir.name, env, sha256(o.lines), sha256(HERE / 'job_full.py'))
    rec = paidjob.start(api, kind='voice', video=video_dir.name, key=key, items=[o.prefix], flavor=FLAVOR, price_h=PRICE_H, timeout=o.timeout, est=round(c['est'], 2),
                        what=f"{o.what or 'voice job'} {video_dir.name} {o.prefix}, {n} lines x {takes} take, worst case round ${c['worst_round']:.2f}", approval=o.approval, again=o.again, block_done=True,
                        approved_by=('recorded approval: ' + o.approval) if o.approval else f'Claude (round worst case under ${LIMIT:g} and inside the budgets)',
                        prepare=prepare, create=lambda tag, labels: api.run_job(image=IMAGE, command=cmd, flavor=FLAVOR, env=env, secrets={'HF_TOKEN': get_token()}, timeout=o.timeout, labels=labels))
    print('job', rec['job_id'], f"; estimate logged in sessions/costs.csv; when it finishes: python pipeline/voice/launch_job.py --fetch {rec['job_id']} {o.prefix}  (one unscored job: test takes, not a voice round)")


if __name__ == '__main__':
    main(sys.argv[1:])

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
A round's jobs that are done are never launched again (not even with --again: use another prefix to voice anew); --again is for a job that failed twice.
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
import os, sys, json, argparse, hashlib, csv, datetime, pathlib, re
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


def costs(n, takes, timeout, jobs, price=PRICE_H):
    """-> dict(est_min, est, worst_job, worst_round, jobs). est is this job; worst_round = price x timeout x jobs for the WHOLE round."""
    if jobs < 1: raise SystemExit(f'REFUSED: a round of {jobs} job(s): the number of jobs must be at least 1')
    est_min = 5 + n * takes * 17 / 60         # measured 13 Dec 2026: ~17 s a take on a T4, plus install and model load
    worst_job = timeout / 3600 * price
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
    if c['est_min'] * 1.2 > timeout / 60: return 'WILL NOT FINISH before the timeout: use one seed per job, each on its own prefix, or raise --timeout.'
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


# ---------- a voice ROUND (23 Dec 2026, speed audit #7; docs/VOICE_SPEED.md) ----------
# One command: the lines are split over jobs, each job makes EVERY take of its own lines and scores them (pick_takes.py, the same code and
# versions as here); --collect chooses over all scores and downloads only the picked wavs. THE STANDARD (Albert, 23 Dec 2026, question
# card: "Cloud picks (Recommended)"): the job's scores are the reference, although its CPU scores differently from the workspace (10 of 63
# picks on the same wavs); nothing here re-scores them, and the listen-back check still gates every take.
ROUND_SEEDS = '2000,3000,4000'      # plus the base take: R13's four
ROUND_NOTE = 'VOICE ROUND: takes are scored in the jobs and those picks are the reference; the listen-back check still gates every take (docs/VOICE_SPEED.md).'
JOBS_PER_SEED = 3                   # as many jobs as each seed's lines split in three: 4 takes x 3 = 12 jobs
ROUND_TIMEOUT = 1800                # 12 x 30 min x $0.40/h = $2.40 worst case, what four 90-minute jobs cost before
SETUP_MIN, TAKE_S = 3, 17           # estimate: install and model load, then synthesis + scoring of one take (23 Dec 2026: 24 takes ran 7.5-8.2 min)
PICKER = ('pick_takes.py', 'spoken_forms.py', 'known_names.txt')


def plan_shards(rows, n_jobs):
    """Lines 0..len(rows)-1 split into at most n_jobs lists of about equal work (a date / known-name line is heard twice). Same lines,
    same plan: a restart must ask for the same jobs."""
    import spoken_forms
    weight = [len(r['say']) * (2 if spoken_forms.expected(r.get('text', '')) else 1) for r in rows]
    out = [[] for _ in range(min(n_jobs, len(rows)))]; load = [0] * len(out)
    for i in sorted(range(len(rows)), key=lambda i: (-weight[i], i)):
        k = load.index(min(load)); out[k].append(i); load[k] += weight[i]
    return [sorted(x) for x in out]


def plan_round(prefix, lines, n, seeds, jobs_per_seed, exag, cfg, ref_sha):
    """-> the jobs of a round: dict(prefix, rows, env, key-parts) each"""
    rows = json.load(open(lines))[:n]
    takes = ['base'] + [x for x in seeds.split(',') if x]
    shards = plan_shards(rows, jobs_per_seed * len(takes))
    out = []
    for k, sh in enumerate(shards):
        p = f'{prefix}-p{k + 1:02d}of{len(shards):02d}'
        env = {'VOICE_REPO': REPO, 'VOICE_PREFIX': p, 'EXAG': exag, 'CFG': cfg, 'REF_SHA256': ref_sha, 'SEEDS': ','.join(takes), 'ROWS': ','.join(map(str, sh))}
        out.append(dict(prefix=p, rows=sh, takes=len(takes), env=env))
    return out


def round_key(video, env, lines):
    """what makes a round job the same job: its lines, rows, seeds, settings and voice clip. NOT job_full.py's bytes: a fix there after a
    failed job must not pay again for the jobs already done (another prefix voices anew)."""
    return paidjob.key_of('voice', video, env, sha256(lines))


def shard_record(prefix):
    """the newest voice run record of one job prefix, or None"""
    rs = [r for r in paidjob.records(kind='voice') if r['items'] == [prefix]]
    return rs[-1] if rs else None


def plan_clash(video, prefix, n_jobs):
    """the same round prefix split another way is still out or done: launching this plan would pay for the same takes twice"""
    for r in paidjob.records(kind='voice', video=video):
        m = re.fullmatch(re.escape(prefix) + r'-p\d+of(\d+)', r['items'][0])
        if m and int(m.group(1)) != n_jobs and (r['state'] == 'open' or r.get('stage') == 'COMPLETED'): return r
    return None


def round_money(jobs, keys, video, timeout, approval):
    """Exit text when the round may not start, else None. The run limit holds for the WHOLE round; the video and month budgets for the
    jobs still to be launched (those already out are in sessions/costs.csv)."""
    one = timeout / 3600 * PRICE_H
    est_min = SETUP_MIN + max(len(j['rows']) * j['takes'] for j in jobs) * TAKE_S / 60
    if timeout < 60 or timeout > MAX_TIMEOUT: return f'REFUSED: --timeout {timeout} s: between 60 s and {MAX_TIMEOUT} s (4 h)'
    if est_min * 1.2 > timeout / 60: return f'WILL NOT FINISH before the timeout (about {est_min:.0f} min a job): raise --jobs-per-seed or --timeout.'
    total = one * len(jobs)
    msg, nums = spend_guard.check(total, video, approval, spent=(0, 0, 1e9, 1e9))      # the per-run limit alone
    if not msg:
        have = {r['key'] for r in paidjob.records(kind='voice', video=video) if r['state'] == 'open' or r.get('stage') == 'COMPLETED'}
        new = len([k for k in keys if k not in have])      # out or done: not paid again; a failed one is
        if new: msg, nums = spend_guard.check(one * new, video, approval)
    if msg: return msg + f'\n(The worst case is for the whole voice round of {len(jobs)} job(s), counted as one run.)\n{nums}\n' + approval_howto(video, total, timeout, len(jobs))
    return None


def launch_round(api, H, prefix, lines, video, jobs, timeout, approval='', again=False, what='voice round'):
    """Launch (or adopt) every job of a round. A job that is out is adopted, one that is done is left alone (with --again too), a failed
    one is launched again: the same command after a restart pays nothing twice. -> [record or None]"""
    keys = [round_key(video, j['env'], lines) for j in jobs]
    msg = round_money(jobs, keys, video, timeout, approval)
    if msg: raise SystemExit(msg)
    paidjob.require_on()
    manifest = dict(lines_sha=sha256(lines), takes=jobs[0]['takes'], shards=[dict(prefix=j['prefix'], rows=j['rows']) for j in jobs])
    api.upload_file(path_or_fileobj=json.dumps(manifest, indent=1).encode(), path_in_repo=f'{prefix}/round.json', repo_id=REPO, repo_type='dataset', commit_message=f'{prefix} voice round plan')
    out = []
    for j, key in zip(jobs, keys):
        p = j['prefix']
        same = [paidjob.resolve(api, r) if r['state'] == 'open' else r for r in paidjob.records(kind='voice', video=video) if r['key'] == key]
        done = [r for r in same if r.get('stage') == 'COMPLETED']
        if done: print(f"{p}: done already (job {done[-1]['job_id']}), not launched again"); out.append(done[-1]); continue
        redo = again and any(r['state'] == 'closed' for r in same)      # --again reaches only a job that failed: never one out, done or unknown here
        takes = len(j['rows']) * j['takes']
        cmd = ['bash', '-c', f'pip install -q huggingface_hub && hf download {REPO} {p}/job_full.py --repo-type dataset --local-dir /work && cd /work && python -u {p}/job_full.py']

        def prepare(tag, p=p):
            for src, name in [(lines, 'lines.json'), (HERE / 'job_full.py', 'job_full.py'), (HERE / 'fenrir_ref.wav', 'fenrir_ref.wav')] + [(HERE / x, x) for x in PICKER]:
                api.upload_file(path_or_fileobj=str(src), path_in_repo=f'{p}/{name}', repo_id=REPO, repo_type='dataset', commit_message=f'{p} voice job input')

        def create(tag, labels, env=j['env'], cmd=cmd):
            return api.run_job(image=IMAGE, command=cmd, flavor=FLAVOR, env=dict(env, RUN_TAG=labels['ys_run']), secrets={'HF_TOKEN': H.get_token()}, timeout=timeout, labels=labels)

        rec = paidjob.start(api, kind='voice', video=video, key=key, items=[p], flavor=FLAVOR, price_h=PRICE_H, timeout=timeout, est=round((SETUP_MIN + takes * TAKE_S / 60) / 60 * PRICE_H, 2),
                            what=f"{what} {video} {p}, {len(j['rows'])} lines x {j['takes']} takes", approval=approval, again=redo, block_done=True,
                            approved_by=('recorded approval: ' + approval) if approval else f'Claude (round worst case under ${LIMIT:g} and inside the budgets)', prepare=prepare, create=create)
        print(f"{p}: job {rec['job_id']}"); out.append(rec)
    return out


def _shard_scores(H, shard, rec, lines_sha):
    """the scores a job uploaded, or None; scores of an earlier run or another lines file do not count"""
    try: f = H.hf_hub_download(REPO, f"{shard['prefix']}/scores.json", repo_type='dataset')
    except Exception as e:
        if type(e).__name__ not in ('EntryNotFoundError', 'RemoteEntryNotFoundError', 'FileNotFoundError'): print(f"{shard['prefix']}: scores not read ({type(e).__name__})")
        return None
    s = json.load(open(f))
    if s.get('lines_sha') != lines_sha or (rec and s.get('run') != rec['tag']): return None
    return s


def collect(H, prefix, lines, pick_dir, wait=False, poll=30):
    """After a round: the ACTUAL rows, the best path over every job's scores (pick_takes.choose), the picked wavs and takes.json into
    pick_dir. Downloads and arithmetic only. A job without scores stops it: the cure is to run that job again in the cloud. Safe to repeat."""
    import shutil, time, pick_takes
    api = H.HfApi()
    man = json.load(open(H.hf_hub_download(REPO, f'{prefix}/round.json', repo_type='dataset')))
    if man['lines_sha'] != sha256(lines): raise SystemExit(f'COLLECT: {lines} is not the lines file round {prefix} voiced: give the file that was launched')
    rows = json.load(open(lines))
    got = {}
    while True:
        waiting, failed = [], []
        for sh in man['shards']:
            p = sh['prefix']
            if p in got: continue
            rec = shard_record(p)
            if rec and rec.get('job_id'):
                with paidjob.locked(): rec = paidjob.refresh(api, paidjob.find(tag=rec['tag']))
            s = _shard_scores(H, sh, rec, man['lines_sha'])
            if s: got[p] = (s, rec); continue
            stage = (rec or {}).get('stage')
            if rec and rec['state'] == 'open' and stage not in paidjob.TERMINAL: waiting.append(f'{p} ({stage})')
            else: failed.append((p, rec, stage))
        if failed or not waiting or not wait: break
        print(f"waiting for {len(waiting)} job(s): {', '.join(waiting[:4])}", flush=True); time.sleep(poll)
    if failed:
        for p, rec, stage in failed:
            if rec and rec['state'] == 'open' and stage == 'COMPLETED':
                with paidjob.locked(): paidjob.done(rec, ok=False, why='ended without scores')
        raise SystemExit('COLLECT: no scores from ' + ', '.join(f'{p} ({stage or "no run record here"})' for p, _, stage in failed)
                         + ': read the job log, fix the cause, then run the same launch command with --go again (it launches only what failed).')
    if waiting: raise SystemExit(f"COLLECT: not ready, {len(waiting)} job(s) still out: {', '.join(waiting)} (add --wait)")
    takes, where = {}, {}
    for sh in man['shards']:
        for line in got[sh['prefix']][0]['lines']:
            n = line['line']
            if line['n_takes'] != man['takes'] or not line['takes']: raise SystemExit(f"COLLECT: line {n} has {line['n_takes']} takes, the round makes {man['takes']}: run that job again")
            takes[n] = [dict(c, path=f"{sh['prefix']}/wav/{c['path']}") for c in line['takes']]
    n_lines = sum(len(sh['rows']) for sh in man['shards'])
    miss = [n for n in range(n_lines) if n not in takes]
    if miss: raise SystemExit(f'COLLECT: lines {miss[:8]} were scored by no job: run the round again')
    path = pick_takes.choose([rows[n]['text'] for n in range(n_lines)], [takes[n] for n in range(n_lines)])
    pick_dir = pathlib.Path(pick_dir); (pick_dir / 'wav').mkdir(parents=True, exist_ok=True)
    (pick_dir / 'takes.json').unlink(missing_ok=True)      # a cut-off run leaves no takes.json beside half-replaced wavs
    out = []
    for n, k in enumerate(path):
        c = takes[n][k]
        tmp = pick_dir / 'wav' / f'.{n:03d}.part'
        shutil.copyfile(H.hf_hub_download(REPO, c['path'], repo_type='dataset'), tmp); os.replace(tmp, pick_dir / 'wav' / f'{n:03d}.wav')
        out.append(dict(pick_takes.record(n, c, takes[n]), scored='cloud', round=prefix))      # pick_takes.py never writes over these
    paidjob.atomic(pick_dir / 'takes.json', json.dumps(out, indent=1))
    for s, rec in got.values():
        if rec:
            with paidjob.locked():
                rec = paidjob.find(tag=rec['tag'])
                if rec['state'] == 'open': paidjob.done(rec)
    close = [o['line'] for o in out if o['forms_missing']]
    print(f'{len(out)} picks -> {pick_dir}/wav and takes.json' + (f'; CLOSE-LISTEN lines {close}' if close else ''))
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
        collect(hf(), o.prefix, o.lines, o.collect, wait=o.wait); return
    if o.round:
        if o.jobs_per_seed < 1: sys.exit('REFUSED: --jobs-per-seed: at least 1')
        o.seeds = o.seeds or ROUND_SEEDS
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
        plan = plan_round(o.prefix, o.lines, n, o.seeds, o.jobs_per_seed, o.exag, o.cfg, sha256(HERE / 'fenrir_ref.wav'))
        hit = plan_clash(video_dir.name, o.prefix, len(plan))
        if hit and not o.again: sys.exit(f"REFUSED: round {o.prefix} is out or done with another split (run {hit['tag']}, {hit['items'][0]}): use the same --jobs-per-seed, or another prefix")
        c = dict(worst_round=o.timeout / 3600 * PRICE_H * len(plan), jobs=len(plan))
        print(ROUND_NOTE)
        print(f"{n} lines x {takes + 1} takes on {len(plan)} jobs, scored in the jobs; worst case for the whole round ${c['worst_round']:.2f}")
    else: c = costs(n, takes, o.timeout, jobs)
    if not o.round: print(f"{n} lines x {takes} take(s): about {c['est_min']:.0f} min, about ${c['est']:.2f}; worst case this job (timeout {o.timeout // 60} min) ${c['worst_job']:.2f}; "
          f"worst case for the whole round of {c['jobs']} job(s) ${c['worst_round']:.2f}")
    print('MONEY: ' + spend_guard.check(c['worst_round'], video_dir.name, o.approval)[1])
    keys = [round_key(video_dir.name, j['env'], o.lines) for j in plan] if o.round else []
    msg = round_money(plan, keys, video_dir.name, o.timeout, o.approval) if o.round else check_money(c, o.approval, o.timeout, video_dir.name)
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
        launch_round(api, H, o.prefix, o.lines, video_dir.name, plan, o.timeout, o.approval, o.again, o.what or 'voice round')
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

"""Launch / fetch the voice HF Job (Chatterbox voice D, rule R13) for one video.
usage: python pipeline/voice/launch_job.py PREFIX LINES.json [--status PATH] [--hook-only]
       python pipeline/voice/launch_job.py --settle          (fill the actual cost of finished jobs in sessions/costs.csv)
      (full options) PREFIX LINES.json [--seeds 2000,3000,4000] [--only N] [--timeout 5400] [--round-jobs 4]
                                          [--go] [--albert-ok "<Albert's words>"] [--what "<video folder / note>"]
       python pipeline/voice/launch_job.py --fetch JOB_ID PREFIX [--price-per-hour 0.40]     (after the job: actual cost -> sessions/costs.csv)
Without --go it only prints what it would do and the worst-case cost (dry run). With --go it uploads LINES.json, job_full.py and
fenrir_ref.wav to the private dataset Greattests/cu-tts-test under PREFIX/ and starts a t4-small job.
R13 = four takes a line: FOUR jobs, one take each, each on its own prefix: PREFIX (no --seeds), PREFIXs2000 --seeds 2000, PREFIXs3000
--seeds 3000, PREFIXs4000 --seeds 4000. Each is ~50 min and ~$0.35 on a T4 for ~170 lines; they run in parallel.
STAGE GUARD (post-mortem 6.4): a BODY voice job is refused while the video's gate 4 (script cold review, status.md section 4) has an open box or Albert has not
approved the opening (section 4b); `--hook-only` voices only the hook rows and needs gate 4 done. The state is read from content/<video>/status.md (found from the
lines file, or --status PATH) with scripts/engine.py's parse_status. On 14 Dec 2026 four body jobs (~$1.20) ran with gate 4 open and 94 of 139 lines no longer matched.
MONEY (review 05 #13; Albert's rule: "A compute run that costs up to $1 may go ahead. Anything above $1: state the cost and wait for approval"):
the worst case (price x timeout) is worked out BEFORE anything is uploaded, and counted for the WHOLE voice round (--round-jobs, default 4),
because whether four jobs are one run or four is Albert's to say; above $1.00 it refuses unless --albert-ok "<his words>" is given (the
words go in the cost row). An empty, placeholder or unvoiced lines file is refused. A row goes into sessions/costs.csv at launch (estimate)
and at --fetch (actual)."""
import os, sys, json, argparse, hashlib, csv, datetime, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
REPO = 'Greattests/cu-tts-test'; IMAGE = 'pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime'; FLAVOR = 't4-small'; PRICE_H = 0.40
LIMIT = 1.00
COSTS = pathlib.Path(os.environ.get('COSTS_CSV', ROOT / 'sessions/costs.csv'))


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


def costs(n, takes, timeout, round_jobs, price=PRICE_H):
    """-> dict(est_min, est, worst_job, worst_round). est is this job; worst_round counts every job of the round at its timeout."""
    est_min = 5 + n * takes * 17 / 60         # measured 13 Dec 2026: ~17 s a take on a T4, plus install and model load
    worst_job = timeout / 3600 * price
    return dict(est_min=est_min, est=est_min / 60 * price, worst_job=worst_job, worst_round=worst_job * round_jobs)


def check_money(c, albert_ok, timeout):
    """Exit text when the money rule forbids the launch, else None."""
    if c['est_min'] * 1.2 > timeout / 60: return 'WILL NOT FINISH before the timeout: use one seed per job, each on its own prefix, or raise --timeout.'
    if c['worst_round'] > LIMIT + 1e-9 and not (albert_ok or '').strip():
        return (f"REFUSED: the worst case for the whole voice round is ${c['worst_round']:.2f} (above the $1.00 limit). State it to Albert and wait for his yes, "
                f"then run again with --albert-ok \"<his words>\". (Lower --timeout or --round-jobs only if that is true.)")
    return None


def stage_problem(status_path, hook_only):
    """Reason a voice job must not start from this status page, or None."""
    sp = pathlib.Path(status_path)
    if not sp.exists(): return f'STAGE GUARD: no status page at {sp}: pass --status content/<video>/status.md (a voice job is not launched without knowing the video\'s gate state)'
    import engine
    _, boxes = engine.parse_status(sp)
    g4 = [b for b in boxes if b['label'] == '4' and b['state'] == 'open']
    if g4: return f"STAGE GUARD: gate 4 (script cold review) still has {len(g4)} open box(es), first: {g4[0]['text'][:90]!r}: finish it before voicing anything"
    if hook_only: return None
    op = [b for b in boxes if b['label'] == '4b' and 'approved the opening' in b['text']]
    if not op or op[0]['state'] != 'done': return 'STAGE GUARD: Albert has not approved the opening (status.md 4b): a body voice job waits for it; use --hook-only for the hook'
    return None


def settle(path=None):
    """Fill the actual cost of every launched voice job whose row has a job id and no actual cost (post-mortem N23). -> number of rows filled."""
    path = pathlib.Path(path or COSTS); rows = list(csv.reader(open(path))); n = 0
    import re
    for r in rows[1:]:
        m = re.search(r'job ([0-9a-f]{24})', r[4]) if len(r) >= 8 else None
        if m and r[3] == 'huggingface' and not r[6] and 'ACTUAL' not in r[4]:
            try:
                from huggingface_hub import HfApi
                j = HfApi().inspect_job(job_id=m.group(1)); sec = getattr(getattr(j, 'durations', None), 'running_secs', None)
                if sec and getattr(j.status, 'stage', '') in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT'): r[6] = f'{sec / 3600 * PRICE_H:.2f}'; n += 1
            except Exception as e: print(f'SETTLE: job {m.group(1)}: {type(e).__name__}, left blank')
    with open(path, 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    return n


def log_cost(what, est, actual='', approved='Claude (under $1)', branch=None, path=None):
    """Append one row to sessions/costs.csv (the file the cost brake in scripts/engine.py reads)."""
    from clock import now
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


def fetch(job_id, prefix, price=PRICE_H):
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(); j = api.inspect_job(job_id=job_id)
    stage = getattr(j.status, 'stage', str(j.status))
    if stage not in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT', 'FAILED'): raise SystemExit(f'FETCH: job {job_id} is {stage}, not finished: wait, then run again')
    dsec = getattr(getattr(j, 'durations', None), 'running_secs', None)
    if getattr(j, 'started_at', None) and getattr(j, 'finished_at', None): hours = (j.finished_at - j.started_at).total_seconds() / 3600
    elif dsec: hours = dsec / 3600
    else: raise SystemExit('FETCH: the job record has no run time: work the actual cost out by hand and add it to sessions/costs.csv')
    actual = hours * price
    print(f'job {job_id} {stage}: {hours * 60:.0f} min, about ${actual:.2f}')
    log_cost(f'voice job {prefix} ACTUAL ({stage}, {hours * 60:.0f} min, job {job_id})', '', actual, 'actual from the job record')
    return actual


def main(argv):
    a = argparse.ArgumentParser(description='voice job launcher'); a.add_argument('prefix', nargs='?'); a.add_argument('lines', nargs='?'); a.add_argument('--seeds', default='')
    a.add_argument('--only', type=int, default=0); a.add_argument('--timeout', type=int, default=5400); a.add_argument('--go', action='store_true')
    a.add_argument('--exag', default='0.65'); a.add_argument('--cfg', default='0.35'); a.add_argument('--round-jobs', type=int, default=4)
    a.add_argument('--status', default=''); a.add_argument('--hook-only', action='store_true'); a.add_argument('--settle', action='store_true')
    a.add_argument('--albert-ok', default=''); a.add_argument('--what', default=''); a.add_argument('--fetch', default='')
    o = a.parse_args(argv)
    if o.settle: print('SETTLE: filled', settle(), 'actual cost(s) in', COSTS); return
    if o.fetch:
        if not o.prefix: sys.exit('usage: launch_job.py --fetch JOB_ID PREFIX')
        fetch(o.fetch, o.prefix); return
    if not (o.prefix and o.lines): sys.exit(__doc__)
    rows = read_lines(o.lines)
    sp = o.status or (pathlib.Path(o.lines).resolve().parent.parent / 'status.md')
    msg = stage_problem(sp, o.hook_only)
    if msg: sys.exit(msg)
    if o.hook_only: o.only = sum(1 for r in rows if r.get('sec') == 'Hook')
    n = len(rows); n = min(n, o.only) if o.only else n
    takes = len([x for x in o.seeds.split(',') if x]) or 1
    c = costs(n, takes, o.timeout, o.round_jobs)
    print(f"{n} lines x {takes} take(s): about {c['est_min']:.0f} min, about ${c['est']:.2f}; worst case this job (timeout {o.timeout // 60} min) ${c['worst_job']:.2f}; "
          f"worst case for the whole round of {o.round_jobs} job(s) ${c['worst_round']:.2f}")
    msg = check_money(c, o.albert_ok, o.timeout)
    if msg: sys.exit(msg)
    if not o.go: print('dry run: add --go to upload and launch'); return
    from huggingface_hub import HfApi, get_token, hf_hub_download
    api = HfApi()
    REF = HERE / 'fenrir_ref.wav'   # the channel voice's reference clip (in git since 13 Dec 2026; copies on Hugging Face)
    if not REF.exists():            # an old clone without it: fetch the copy the jobs use
        import shutil; shutil.copyfile(hf_hub_download(REPO, 'fenrir_ref.wav', repo_type='dataset'), REF)
    ref_sha = sha256(REF)
    for src, dst in [(o.lines, f'{o.prefix}/lines.json'), (str(HERE / 'job_full.py'), f'{o.prefix}/job_full.py'), (str(REF), f'{o.prefix}/fenrir_ref.wav')]:
        api.upload_file(path_or_fileobj=src, path_in_repo=dst, repo_id=REPO, repo_type='dataset', commit_message=f'{o.prefix} voice job input')
    env = {'VOICE_REPO': REPO, 'VOICE_PREFIX': o.prefix, 'EXAG': o.exag, 'CFG': o.cfg, 'REF_SHA256': ref_sha}
    if o.seeds: env['SEEDS'] = o.seeds
    if o.only: env['ONLY'] = str(o.only)
    cmd = ['bash', '-c', f'pip install -q huggingface_hub && hf download {REPO} {o.prefix}/job_full.py --repo-type dataset --local-dir /work && cd /work && python {o.prefix}/job_full.py']
    job = api.run_job(image=IMAGE, command=cmd, flavor=FLAVOR, env=env, secrets={'HF_TOKEN': get_token()}, timeout=o.timeout)
    log_cost(f"{o.what or 'voice job'} {o.prefix} ({n} lines x {takes} take, {FLAVOR}, timeout {o.timeout // 60} min, job {job.id}; worst case round ${c['worst_round']:.2f})", c['est'], '',
             ('Albert: ' + o.albert_ok) if o.albert_ok else 'Claude (round worst case under $1)')
    print('job', job.id, f"; estimate logged in sessions/costs.csv; when it finishes: python pipeline/voice/launch_job.py --fetch {job.id} {o.prefix}")


if __name__ == '__main__':
    main(sys.argv[1:])

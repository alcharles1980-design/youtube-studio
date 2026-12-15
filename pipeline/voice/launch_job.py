"""Launch / fetch the voice HF Job (Chatterbox voice D, rule R13) for one video.
usage: python pipeline/voice/launch_job.py PREFIX LINES.json [--status PATH] [--hook-only]
       python pipeline/voice/launch_job.py --settle          (fill the actual cost of finished jobs in sessions/costs.csv)
      (full options) PREFIX LINES.json [--seeds 2000,3000,4000] [--only N] [--timeout 5400]
                                          [--go] [--approval "<words from the box column of ONE row of memory/APPROVALS.md>"] [--what "<video folder / note>"]
       python pipeline/voice/launch_job.py --fetch JOB_ID PREFIX [--price-per-hour 0.40]     (after the job: actual cost -> sessions/costs.csv)
Without --go it only prints what it would do and the worst-case cost (dry run). With --go it uploads LINES.json, job_full.py and
fenrir_ref.wav to the private dataset Greattests/cu-tts-test under PREFIX/ and starts a t4-small job.
R13 = four takes a line: FOUR jobs, one take each, each on its own prefix: PREFIX (no --seeds), PREFIXs2000 --seeds 2000, PREFIXs3000
--seeds 3000, PREFIXs4000 --seeds 4000. Each is ~50 min and ~$0.35 on a T4 for ~170 lines; they run in parallel.
STAGE GUARD (post-mortem 6.4): a BODY voice job is refused while the video's gate 4 (script cold review, status.md section 4) has an open box or Albert has not
approved the opening (section 4b); `--hook-only` voices only the hook rows and needs gate 4 done. The state is read from content/<video>/status.md (found from the
lines file, or --status PATH) with scripts/engine.py's parse_status. On 14 Dec 2026 four body jobs (~$1.20) ran with gate 4 open and 94 of 139 lines no longer matched.
MONEY (review 05 #13; Albert's rule: "A compute run that costs up to $1 may go ahead. Anything above $1: state the cost and wait for approval"):
the worst case (price x timeout x jobs) is worked out BEFORE anything is uploaded, and counted for the WHOLE voice round: R13 is four takes a
line, so FOUR jobs (R13_JOBS). The number of jobs is not the caller's to choose: it is that fixed number, and --round-jobs can only raise it
(0 or less is refused). Whether four jobs are one run or four is Albert's to say; until he does, the round is one run (14 Dec 2026).
Above $1.00 the launcher needs a RECORDED approval, not free text: --approval "<words>" must match ONE row of memory/APPROVALS.md for THIS
video whose box text names a spend at or above the worst case and whose date is today or yesterday (scripts/clock.py, US Eastern). With no such
row it refuses and prints the approve.py lines the showrunner uses after Albert answers. This file never writes to memory/APPROVALS.md.
An empty, placeholder or unvoiced lines file is refused. A row goes into sessions/costs.csv at launch (estimate) and at --fetch (actual).
--hook-only finds the hook from the video's own files (hookcount.py: HOOK_PARAGRAPHS in visuals/spec.py and the Hook rows) and refuses when
it cannot; it voices exactly the rows of the hook paragraphs, never the whole script."""
import os, sys, json, argparse, hashlib, csv, datetime, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(HERE))
REPO = 'Greattests/cu-tts-test'; IMAGE = 'pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime'; FLAVOR = 't4-small'; PRICE_H = 0.40
LIMIT = 1.00
R13_JOBS = 4            # R13: four takes a line = four jobs, one take each. The round is counted as this many, whatever the caller types.
MAX_TIMEOUT = 4 * 3600  # a job never runs longer than 4 h (worst case $1.60 a job); a longer wait is a different decision
COSTS = pathlib.Path(os.environ.get('COSTS_CSV', ROOT / 'sessions/costs.csv'))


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


def _row_date(text):
    m = re.match(r'^(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})$', text.strip())
    if not m: return None
    return datetime.date(int(m.group(3)), 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m.group(2)) + 1, int(m.group(1)))


def approval_problem(video, phrase, worst, rows, today):
    """None when ONE ledger row (memory/APPROVALS.md) is for this video, matches `phrase` in its box text, names a spend of at least `worst` dollars
    in that box text, and is dated today or yesterday; else the reason. rows = approve.ledger_rows(); today = clock.today()."""
    if not (phrase or '').strip(): return 'no approval named'
    norm = lambda t: ' '.join(str(t).lower().split())
    every = [r for r in rows if r['video'] == video and norm(phrase) in norm(r['box'])]
    mine = [r for r in every if r.get('yn') == 'yes']                      # only a row marked yes is an approval (a "no" row is his refusal)
    if every and not mine: return f'the row of memory/APPROVALS.md for {video} that has "{phrase}" in its box text is marked no: Albert said no, so this is not approved'
    if not mine: return f'no row of memory/APPROVALS.md for {video} has "{phrase}" in its box text'
    if len(mine) > 1: return f'{len(mine)} rows of memory/APPROVALS.md for {video} match "{phrase}": name one (use more of its box text)'
    r = mine[0]; d = _row_date(r['date'])
    if d is None: return f"the row's date {r['date']!r} is not written like 14 Dec 2026"
    if not (today - datetime.timedelta(days=1) <= d <= today): return f"the row is dated {r['date']}: Albert's yes counts today and yesterday only ({today.isoformat()}), ask again"
    sums = [float(x.replace(',', '')) for x in re.findall(r'\$\s*(\d[\d,]*(?:\.\d+)?)', r['box'])]
    if not sums: return f"the row's box text ({r['box']!r}) names no spend (a $ amount): the box must say what he approved spending"
    if max(sums) + 1e-9 < worst: return f"the row approves ${max(sums):.2f} but the worst case for this round is ${worst:.2f}: ask for the larger amount"
    return None


def approval_howto(video, worst, timeout, jobs):
    box = f'Albert approves the voice-round spend of up to ${worst:.2f} ({jobs} jobs x timeout {timeout // 60} min)'
    return (f'  1. put this box in content/{video}/status.md (section 4 or 4b): "- [ ] **{box}**"\n'
            f'  2. python3 scripts/approve.py ask content/{video} --box "{box}" --question "May I spend up to ${worst:.2f} on the voice round (four voice jobs, counted as one run; this is the worst case if every job ran to its time limit)?"\n'
            f'  3. send Albert exactly what it prints, and wait for his answer\n'
            f'  4. python3 scripts/approve.py record content/{video} --box "{box}" --words "<his exact words>"\n'
            f'  5. run this launch again with --approval "voice-round spend of up to ${worst:.2f}"')


def check_money(c, approval, timeout, video='', rows=None, today=None):
    """Exit text when the money rule forbids the launch, else None. Above $1 only a recorded approval (see approval_problem) lets it go."""
    if timeout < 60 or timeout > MAX_TIMEOUT: return f'REFUSED: --timeout {timeout} s: between 60 s and {MAX_TIMEOUT} s (4 h)'
    if c['est_min'] * 1.2 > timeout / 60: return 'WILL NOT FINISH before the timeout: use one seed per job, each on its own prefix, or raise --timeout.'
    if c['worst_round'] > LIMIT + 1e-9:
        if rows is None:
            import approve
            if os.environ.get('APPROVALS_MD'): approve.LEDGER = pathlib.Path(os.environ['APPROVALS_MD'])   # tests only: a ledger of their own
            rows = approve.ledger_rows()
        if today is None:
            import clock; today = clock.today()
        why = approval_problem(video, approval, c['worst_round'], rows, today)
        if why:
            return (f"REFUSED: the worst case for the whole voice round ({c['jobs']} jobs) is ${c['worst_round']:.2f}, above the $1.00 limit, and there is no recorded approval ({why}).\n"
                    f"Albert's rule: \"A compute run that costs up to $1 may go ahead. Anything above $1: state the cost and wait for approval.\" Until he says whether a four-job round is one run, it is counted as one.\n"
                    + approval_howto(video, c['worst_round'], timeout, c['jobs']) + '\n(Or lower --timeout so the round fits under $1.00, if the job will still finish.)')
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
                j = hf().HfApi().inspect_job(job_id=m.group(1)); sec = getattr(getattr(j, 'durations', None), 'running_secs', None)
                if sec and getattr(j.status, 'stage', '') in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT'): r[6] = f'{sec / 3600 * PRICE_H:.2f}'; n += 1
            except Exception as e: print(f'SETTLE: job {m.group(1)}: {type(e).__name__}, left blank')
    with open(path, 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    return n


def log_cost(what, est, actual='', approved='Claude (under $1)', branch=None, path=None):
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


def fetch(job_id, prefix, price=PRICE_H):
    H = hf(); api = H.HfApi(); j = api.inspect_job(job_id=job_id)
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
    a.add_argument('--exag', default='0.65'); a.add_argument('--cfg', default='0.35'); a.add_argument('--round-jobs', type=int, default=None)
    a.add_argument('--status', default=''); a.add_argument('--hook-only', action='store_true'); a.add_argument('--settle', action='store_true')
    a.add_argument('--approval', default=''); a.add_argument('--what', default=''); a.add_argument('--fetch', default='')
    o = a.parse_args(argv)
    if o.settle: print('SETTLE: filled', settle(), 'actual cost(s) in', COSTS); return
    if o.fetch:
        if not o.prefix: sys.exit('usage: launch_job.py --fetch JOB_ID PREFIX')
        fetch(o.fetch, o.prefix); return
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
    c = costs(n, takes, o.timeout, jobs)
    print(f"{n} lines x {takes} take(s): about {c['est_min']:.0f} min, about ${c['est']:.2f}; worst case this job (timeout {o.timeout // 60} min) ${c['worst_job']:.2f}; "
          f"worst case for the whole round of {c['jobs']} job(s) ${c['worst_round']:.2f}")
    msg = check_money(c, o.approval, o.timeout, video_dir.name)
    if msg: sys.exit(msg)
    if not o.go: print('dry run: add --go to upload and launch'); return
    H = hf(); api = H.HfApi(); get_token, hf_hub_download = H.get_token, H.hf_hub_download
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
             ('recorded approval: ' + o.approval) if c['worst_round'] > LIMIT + 1e-9 else 'Claude (round worst case under $1)')
    print('job', job.id, f"; estimate logged in sessions/costs.csv; when it finishes: python pipeline/voice/launch_job.py --fetch {job.id} {o.prefix}")


if __name__ == '__main__':
    main(sys.argv[1:])

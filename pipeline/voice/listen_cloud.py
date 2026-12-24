"""The listen-back check as a Hugging Face CPU job (plan item P14, 23 Dec 2026; docs/VOICE_SPEED.md). Its reports are the record.
usage: python3 pipeline/voice/listen_cloud.py content/<video> [--audio DIR] [--parts hook,body] [--go] [--wait S] [--timeout S] [--again]
  After the takes are collected and assembled: DIR (default content/<video>/voice) holds hook.wav + hook_sentences.json and body.wav + body_sentences.json.
  Without --go a dry run. With --go the narration and the checker go to the dataset and ONE cpu-upgrade job runs pipeline/qa/listen_check.py on them (full pass and
  close listen of each part). The same command again adopts that job and, when it has ended, collects: audits/<date>_listen_{hook,body}.md/.json,
  audits/<date>_listen_hook_close.md/.json and audits/<date>_listen_close.md/.json, the names contract_check and qa_report already read.
  Exit 0 collected (or dry run); 3 the job is still running: run the same command again; 1 refused or failed (nothing is written to audits/).
Launch once, ESTIMATE / ACTUAL rows, the money guard and the off switch are pipeline/paidjob.py's. The job's CPU is not this machine's: flags can move a little."""
import argparse, json, os, pathlib, re, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _d in ('scripts', 'pipeline', 'pipeline/qa', 'pipeline/voice'): sys.path.insert(0, str(ROOT / _d))
import clock, listen_check, paidjob
from listen_job import REPO, report_name

KIND = 'listen'
IMAGE = 'python:3.13-slim'
FLAVOR = 'cpu-upgrade'; PRICE_H = 0.03      # $0.0005 a minute (HfApi().list_jobs_hardware(), 23 Dec 2026)
TIMEOUT, EST_MIN = 2400, 15                 # worst case $0.02
# two passes run at once on 8 virtual CPUs: without this numpy starts 8 spinning threads in each beside the 4 the speech model uses
THREADS = {'OMP_NUM_THREADS': '4', 'OPENBLAS_NUM_THREADS': '1'}
# the workspace's versions, the same list as job_full.py PICK_PINS (tests/test_listen_cloud.py holds them equal)
PINS = ['numpy==2.5.3', 'scipy==1.18.1', 'librosa==1.0.1', 'numba==0.68.1', 'soxr==1.2.0', 'soundfile==0.14.0', 'av==19.0.2',
        'faster-whisper==1.2.1', 'ctranslate2==4.9.2', 'onnxruntime==1.29.0', 'tokenizers==0.23.3', 'huggingface_hub==2.7.0']
CODE = ['pipeline/qa/listen_check.py', 'pipeline/voice/listen_job.py', 'pipeline/voice/spoken_forms.py', 'pipeline/voice/known_names.txt',
        '.claude/skills/capital-unwrapped-brand/scripts/say.py']


def plan(video, audio, parts):
    """-> (spec for the job, {file name: local path}, {part: sentence rows}); stops on anything missing or out of step"""
    spec, files, rows = dict(parts={}, sha={}), {}, {}
    for part in parts:
        for name in (f'{part}.wav', f'{part}_sentences.json'):
            f = audio / name
            if not f.is_file() or not f.stat().st_size: raise SystemExit(f'LISTEN: {f} is missing: assemble the narration first (or name its folder with --audio)')
            files[name] = f; spec['sha'][name] = paidjob.hashlib.sha256(f.read_bytes()).hexdigest()
        rows[part] = json.loads(files[f'{part}_sentences.json'].read_text())
        if not rows[part]: raise SystemExit(f'LISTEN: {files[f"{part}_sentences.json"]} has no sentences')
        kept = video / 'voice' / f'{part}_sentences.json'
        if kept.exists() and kept.read_bytes() != files[f'{part}_sentences.json'].read_bytes():
            raise SystemExit(f'LISTEN: {kept} is not the timings file beside the audio in {audio}: copy the assembled files into voice/ first, or the report would not count')
        spec['parts'][part] = ['full'] + (['close'] if listen_check.close_targets(rows[part]) else [])
    return spec, files, rows


def saved_name(day, part, mode):
    return f'{day}_listen_close' if (part, mode) == ('body', 'close') else f"{day}_listen_{part}{'_close' if mode == 'close' else ''}"


def launch(api, hub, video, spec, files, key, timeout, approval, again):
    """the run's record: the one already out or done, else a new job"""
    name = video.name; run = f'videos/{name}/voice/listen/{key}'
    mine = [r for r in paidjob.records(KIND, name) if r['key'] == key]
    last = mine[-1] if mine else None
    if last and last['state'] == 'open': last = paidjob.resolve(api, last)
    if last and not again and (last['stage'] == 'COMPLETED' or last['state'] == 'open'): return last, run

    def prepare(tag):
        for n, f in files.items(): api.upload_file(path_or_fileobj=str(f), path_in_repo=f'{run}/in/{n}', repo_id=REPO, repo_type='dataset', commit_message=f'listen-back input {name} {n}')
        for c in CODE: api.upload_file(path_or_fileobj=str(ROOT / c), path_in_repo=f'{run}/code/{c}', repo_id=REPO, repo_type='dataset', commit_message=f'listen-back checker {name}')

    boot = ('apt-get update -qq && apt-get install -y -qq ffmpeg >/dev/null && pip install -q %s && mkdir -p /work && cd /work && '
            'python -c "from huggingface_hub import snapshot_download as d; d(\'%s\', repo_type=\'dataset\', allow_patterns=[\'%s/code/*\', \'%s/code/.claude/*\'], local_dir=\'/work\')" && '
            'python -u %s/code/pipeline/voice/listen_job.py') % (' '.join(PINS), REPO, run, run, run)

    def create(tag, labels):
        return api.run_job(image=IMAGE, command=['bash', '-c', boot], flavor=FLAVOR, env=dict(THREADS, RUN_DIR=run, SPEC=json.dumps(spec), RUN_TAG=labels['ys_run']),
                           secrets={'HF_TOKEN': hub.get_token()}, timeout=timeout, labels=labels)

    rec = paidjob.start(api, kind=KIND, video=name, key=key, items=[f'listen:{key}'], flavor=FLAVOR, price_h=PRICE_H, timeout=timeout, est=round(EST_MIN / 60 * PRICE_H, 4),
                        what=f"listen-back {name} ({', '.join(spec['parts'])})", create=create, prepare=prepare, approval=approval, again=again, block_done=True,
                        approved_by=('recorded approval: ' + approval) if approval else None)
    if not rec['adopted']: print(f"launched job {rec['job_id']} (run {rec['tag']}): {FLAVOR}, timeout {timeout} s")
    return rec, run


def collect(hub, video, run, rec, spec, files, rows):
    """verify every expected report against the local files, then write them all into audits/. -> the lines to print"""
    def get(n): return pathlib.Path(hub.hf_hub_download(REPO, f'{run}/out/{n}', repo_type='dataset'))
    result = json.loads(get('result.json').read_text())
    if result.get('sha') != spec['sha']: raise SystemExit('LISTEN: the reports on the dataset are for other files than these: nothing is written')
    day = clock.today().isoformat(); out, said = [], []
    for part, modes in spec['parts'].items():
        want = listen_check.sha16(files[f'{part}_sentences.json'])
        for mode in modes:
            n = report_name(part, mode); md = get(f'{n}.md').read_text(); js = get(f'{n}.json').read_text()
            stamp = listen_check.read_stamp(md)
            total = len(listen_check.close_targets(rows[part]) if mode == 'close' else rows[part])
            head = re.match(r'# [^\n]*?: \d+ of (\d+) ', md)
            if not result['reports'].get(n, {}).get('ok') or not stamp or stamp['sha'] != want or stamp['mode'] != mode or not head or int(head.group(1)) != total:
                raise SystemExit(f'LISTEN: the {part} {mode} report is not a complete report of these timings ({total} sentences): nothing is written')
            flags = [x.get('flags', '') for x in json.loads(js)]
            name = saved_name(day, part, mode); out += [(f'{name}.md', md), (f'{name}.json', js)]
            bad = sum(('FORM?' if mode == 'close' else 'NUMBER?') in f for f in flags)
            said.append(f"  audits/{name}.md: {md.splitlines()[0].lstrip('# ')}; {bad} {'FORM?' if mode == 'close' else 'NUMBER?'}")
    (video / 'audits').mkdir(exist_ok=True)
    for name, text in out: paidjob.atomic(video / 'audits' / name, text)
    return [f"LISTEN: collected from job {rec['job_id']} ({result.get('cpu')}, {result.get('seconds')} s in the job)"] + said


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--audio'); ap.add_argument('--parts', default='hook,body'); ap.add_argument('--go', action='store_true')
    ap.add_argument('--wait', type=int, default=480); ap.add_argument('--timeout', type=int, default=TIMEOUT); ap.add_argument('--again', action='store_true'); ap.add_argument('--approval', default='')
    a = ap.parse_args(argv)
    video = pathlib.Path(a.video).resolve()
    if not video.is_dir(): raise SystemExit(f'LISTEN: no video folder {video}')
    parts = [p for p in a.parts.split(',') if p]
    if not parts or set(parts) - {'hook', 'body'}: raise SystemExit('LISTEN: --parts is hook, body or hook,body')
    if not 600 <= a.timeout <= 4 * 3600: raise SystemExit('LISTEN: --timeout between 600 s and 4 h')
    spec, files, rows = plan(video, pathlib.Path(a.audio).resolve() if a.audio else video / 'voice', parts)
    key = paidjob.key_of(KIND, video.name, spec, IMAGE, PINS, THREADS, *[(ROOT / c).read_bytes() for c in CODE])
    print(f"listen-back of {video.name}: {', '.join(f'{p} ({len(rows[p])} sentences: ' + ' + '.join(spec['parts'][p]) + ')' for p in spec['parts'])}; {FLAVOR}, worst ${a.timeout / 3600 * PRICE_H:.3f}")
    have = any(r['key'] == key for r in paidjob.records(KIND, video.name))
    if not a.go and not have: print('dry run: add --go to launch'); return 0
    import huggingface_hub as hub
    api = hub.HfApi()
    if not a.go:      # a record exists and nothing may be launched: collect only
        rec = [r for r in paidjob.records(KIND, video.name) if r['key'] == key][-1]; run = f'videos/{video.name}/voice/listen/{key}'
    else: rec, run = launch(api, hub, video, spec, files, key, a.timeout, a.approval, a.again)
    end = time.time() + a.wait
    while True:
        if rec['state'] == 'open': rec = paidjob.resolve(api, rec)
        if rec['state'] == 'closed' or rec['stage'] in paidjob.TERMINAL: break
        if time.time() >= end: print(f"LISTEN: job {rec['job_id']} is {rec['stage']}: run the same command again to collect (nothing is launched twice)"); return 3
        time.sleep(min(15, max(1, end - time.time())))
    if rec['stage'] != 'COMPLETED':
        print(f"LISTEN: job {rec['job_id']} ended {rec['stage']}: nothing is written. Read its log (hf jobs logs {rec['job_id']}), fix the cause, then run the same command with --go."); return 1
    print('\n'.join(collect(hub, video, run, rec, spec, files, rows)))
    with paidjob.locked():
        rec = paidjob.find(tag=rec['tag'])
        if rec and rec['state'] == 'open': paidjob.done(rec)
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""The heavy part of the body's take work on a Hugging Face CPU job (this machine has 2 CPUs): directed.analyse on every take, one process a take folder,
and (hear) a medium.en transcript of every take. Nothing is picked or joined there. Cost: cpu-upgrade, about $0.03 an hour.
  python3 content/<video>/voice/body_cloud.py analyse TAKES_DIR     (TAKES_DIR/j*/{rows.json,words.json,wav/}; writes j*/analysis.json back)
  python3 content/<video>/voice/body_cloud.py hear TAKES_DIR        (writes TAKES_DIR/heard.json)"""
import json, os, pathlib, shutil, subprocess, sys, tarfile, tempfile, time

V = pathlib.Path(__file__).resolve().parent
ROOT = V.parents[2]
REPO = 'Greattests/cu-tts-test'


def to_pauses(jd):
    """The job's word times run late at a sentence break: each break moves to the real pause (0.1 s or more, within 0.5 s) before anything is measured.
    Done once: the corrected words.json is kept beside words_as_heard.json."""
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import directed as d, soundfile as sf
    f = jd / 'words.json'; keep = jd / 'words_as_heard.json'
    if keep.exists() or not f.exists(): return
    shutil.copyfile(f, keep); (jd / 'analysis.json').unlink(missing_ok=True)
    W = d.load(keep); rows = d.load(jd / 'rows.json')
    for stem, w in W.items():
        if len(rows[int(stem.split('_')[0])]['idx']) < 2: continue
        a, sr = sf.read(jd / 'wav' / f'{stem}.wav', dtype='float32'); e, _ = d.envelope(a, sr); q = e < -35; runs, i = [], 0
        while i < len(q):
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 20: runs.append((i * .005, j * .005))
            i = j + 1
        for k in range(len(w) - 1):
            if not w[k][0].rstrip().endswith(('.', '?')): continue
            near = [r for r in runs if min(abs(r[0] - w[k][2]), abs(r[1] - w[k + 1][1])) <= .5 and r[0] > w[k][1]]
            if near:
                r = min(near, key=lambda r: abs(r[1] - w[k + 1][1])); w[k][2] = round(r[0] + .05, 3); w[k + 1][1] = round(r[1], 3)
    f.write_text(json.dumps(W))


def remote(mode, root):
    """Runs INSIDE the job: root holds code/ (the repo's layout) and takes/."""
    root = pathlib.Path(root); td = root / 'takes'; code = root / 'code'
    if mode == 'hear':
        from faster_whisper import WhisperModel
        m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=8); out = {}
        for f in sorted(td.glob('j*/wav/*.wav')):
            segs, _ = m.transcribe(str(f), language='en', beam_size=5, condition_on_previous_text=False)
            out[f'{f.parts[-3]}/{f.stem}'] = ' '.join(s.text.strip() for s in segs)
        (root / 'out').mkdir(); (root / 'out/heard.json').write_text(json.dumps(out, indent=1)); return
    sys.path.insert(0, str(code / 'pipeline/voice'))
    import multiprocessing as mp
    folders = [p.name for p in sorted(td.glob('j*'))]
    with mp.Pool(min(len(folders), 6)) as p: p.map(_one, [(str(root), f) for f in folders])
    (root / 'out').mkdir()
    for f in folders:
        (root / 'out' / f'{f}.analysis.json').write_text((td / f / 'analysis.json').read_text())


def _one(a):
    root, folder = map(str, a); root = pathlib.Path(root)
    sys.path.insert(0, str(root / 'code/pipeline/voice'))
    import directed as d
    v = root / 'code/video/voice'
    lines = d.load(v / 'lines.json'); J = d.load(v / 'joined.json')
    d.analyse(root / 'takes', J, lines, only=folder)
    print('analysed', folder, flush=True)


def main(mode, takes_dir):
    from huggingface_hub import HfApi, get_token, hf_hub_download
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import launch_job as L
    td = pathlib.Path(takes_dir).resolve(); api = HfApi(); tag = f'anth-body-{mode}-{int(time.time())}'
    if mode == 'analyse':      # first, locally: sentence breaks in the job's word times move to the real pause (it drops the cached measures)
        for f in sorted(td.glob('j*')): to_pauses(f)
    tmp = pathlib.Path(tempfile.mkdtemp()); tar = tmp / 'in.tar'
    with tarfile.open(tar, 'w') as t:
        for f in sorted(td.glob('j*')):
            for g in [f / 'rows.json', f / 'words.json', *sorted((f / 'wav').glob('*.wav'))]:
                if g.exists(): t.add(g, f'takes/{g.relative_to(td)}')
        for d in ('pipeline/voice', 'pipeline/qa', '.claude/skills/capital-unwrapped-brand/scripts'):
            for g in sorted((ROOT / d).rglob('*')):
                if g.is_file() and g.suffix in ('.py', '.json', '.txt'): t.add(g, f'code/{g.relative_to(ROOT)}')
        t.add(V / 'lines.json', 'code/video/voice/lines.json'); t.add(V / 'anth2_joined_lines.json', 'code/video/voice/joined.json')
        t.add(__file__, 'code/video/voice/body_cloud.py')
    api.upload_file(path_or_fileobj=str(tar), path_in_repo=f'{tag}/in.tar', repo_id=REPO, repo_type='dataset')
    pkgs = 'faster-whisper==1.2.1 av==15.1.0' if mode == 'hear' else 'numpy scipy soundfile num2words onnxruntime'
    boot = ('apt-get update -qq && apt-get install -y -qq ffmpeg >/dev/null && ' if mode == 'analyse' else '') + (
        f'pip install -q huggingface_hub {pkgs} && mkdir -p /w && cd /w && hf download {REPO} {tag}/in.tar --repo-type dataset --local-dir dl && tar xf dl/{tag}/in.tar && '
        f'OMP_NUM_THREADS=1 python code/video/voice/body_cloud.py remote {mode} /w && tar cf out.tar out && hf upload {REPO} out.tar {tag}/out.tar --repo-type dataset')
    job = api.run_job(image='python:3.11-slim', command=['bash', '-c', boot], flavor='cpu-upgrade', timeout=2400, secrets={'HF_TOKEN': get_token()})
    print('job', job.id, flush=True)
    while True:
        j = api.inspect_job(job_id=job.id); st = str(getattr(j.status, 'stage', j.status))
        if st in ('COMPLETED', 'ERROR', 'CANCELED', 'TIMEOUT', 'FAILED'): break
        time.sleep(20)
    sec = getattr(getattr(j, 'durations', None), 'running_secs', None) or 0
    L.log_cost(f'voice takes {mode} on cpu-upgrade ({st}, {sec / 60:.1f} min, job {job.id}) [{V.parent.name}]', '', sec / 3600 * 0.03, 'actual from the job record')
    if st != 'COMPLETED':
        print('\n'.join(str(l) for l in list(api.fetch_job_logs(job_id=job.id))[-30:])); raise SystemExit(f'CLOUD: job {st}')
    p = hf_hub_download(REPO, f'{tag}/out.tar', repo_type='dataset')
    with tarfile.open(p) as t: t.extractall(tmp, filter='data')
    if mode == 'hear': (td / 'heard.json').write_text((tmp / 'out/heard.json').read_text()); print('heard.json written'); return
    for f in sorted((tmp / 'out').glob('*.analysis.json')):
        folder = f.name.split('.')[0]; A = json.loads(f.read_text())
        for r in A.values(): r['path'] = str(td / folder / 'wav' / pathlib.Path(r['path']).name)
        (td / folder / 'analysis.json').write_text(json.dumps(A)); print(folder, len(A), 'takes measured')


if __name__ == '__main__':
    if sys.argv[1] == 'remote': remote(sys.argv[2], sys.argv[3])
    else: main(sys.argv[1], sys.argv[2])

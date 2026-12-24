"""The listen-back INSIDE a Hugging Face CPU job (started by pipeline/voice/listen_cloud.py; plan item P14, docs/VOICE_SPEED.md). It runs the repo's own
pipeline/qa/listen_check.py, unchanged, over the narration the launcher uploaded to the dataset: the full pass and the close listen of each part.
It fails the job (never a partial pass) when a file is not the one that was launched, the pitch tool is missing, or any report is not written.
Env: RUN_DIR (the run's folder on the dataset), SPEC (json: parts, {part: [modes]}; sha, {file name: sha256}), RUN_TAG."""
import concurrent.futures, hashlib, json, os, pathlib, shutil, subprocess, sys, time

REPO = 'Greattests/youtube-studio-media'
AT_ONCE = 2      # passes at once: each model uses 4 threads, the flavour has 8 CPUs
OUT = pathlib.Path('out')


def report_name(part, mode): return f"{part}_{'close' if mode == 'close' else 'full'}"


def check_pitch_tool():
    """listen_check.py skips its ENDS RISING? / ENDS FLAT? flags silently when librosa is missing: in this job that is a failure, not a pass."""
    import numpy as np, librosa
    f0, _, _ = librosa.pyin(np.sin(2 * np.pi * 120 * np.arange(8000) / 16000).astype('float32'), fmin=60, fmax=300, sr=16000)
    if not len(f0): raise SystemExit('LISTEN JOB: the pitch tool gives nothing: the ending flags would be skipped')


def one(code, part, mode):
    t0 = time.time(); out = OUT / f'{report_name(part, mode)}.md'
    p = subprocess.run([sys.executable, str(code / 'pipeline/qa/listen_check.py'), f'in/{part}.wav', f'in/{part}_sentences.json', str(out)] + (['--close'] if mode == 'close' else []),
                       capture_output=True, text=True)
    ok = p.returncode == 0 and out.exists() and out.with_suffix('.json').exists()
    print(f'--- {part} {mode}: {"written" if ok else "FAILED"} in {time.time() - t0:.0f} s\n{(p.stdout + p.stderr)[-4000:]}', flush=True)
    return report_name(part, mode), dict(ok=ok, rc=p.returncode, seconds=round(time.time() - t0, 1))


def main():
    from huggingface_hub import hf_hub_download, upload_folder
    run = os.environ['RUN_DIR']; spec = json.loads(os.environ['SPEC']); t0 = time.time()
    check_pitch_tool()
    pathlib.Path('in').mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
    for name, want in spec['sha'].items():
        got = hf_hub_download(REPO, f'{run}/in/{name}', repo_type='dataset', local_dir='dl')
        if hashlib.sha256(pathlib.Path(got).read_bytes()).hexdigest() != want: raise SystemExit(f'LISTEN JOB: {name} on the dataset is not the file that was launched')
        shutil.copyfile(got, f'in/{name}')
    code = pathlib.Path(__file__).resolve().parents[2]
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        done = dict(f.result() for f in [pool.submit(one, code, part, mode) for part, modes in spec['parts'].items() for mode in modes])
    cpu = next((l.split(':', 1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), 'unknown')
    (OUT / 'result.json').write_text(json.dumps(dict(run=os.environ.get('RUN_TAG'), sha=spec['sha'], reports=done, cpu=cpu, seconds=round(time.time() - t0, 1)), indent=1))
    upload_folder(folder_path=str(OUT), path_in_repo=f'{run}/out', repo_id=REPO, repo_type='dataset', commit_message=f'listen-back reports {os.environ.get("RUN_TAG")}')
    bad = [k for k, v in done.items() if not v['ok']]
    if bad: raise SystemExit(f'LISTEN JOB: no report from {", ".join(bad)}')


if __name__ == '__main__':
    main()

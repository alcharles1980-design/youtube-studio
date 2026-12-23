"""Voice tool gaps found on video 2's first joined body (PILOT_LESSONS 73; 16 Dec 2026):
  1. launch_job.py --fetch logged the cost and downloaded nothing: now it downloads PREFIX/wav.tar (or wav_seeds.tar, or a partial
     tar) and unpacks it into a named take folder (DIR/wav/NNN.wav); a stubbed hub, no network; an unsafe tar is refused.
  2. pick_takes.py given a take's wav/ subfolder found no takes: now it says to give the parent folder, before loading Whisper.
  3. the combined voice/sentences.json was joined by hand: assemble_joined.py body now writes it (hook rows + body rows).
Run: python3 tests/test_pipeline_voice_tools.py"""
import io, json, pathlib, subprocess, sys, tarfile, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import launch_job, assemble_joined as aj
fails = []
def expect(c, m):
    if not c: fails.append(m)

def make_tar(path, names, evil=None):
    with tarfile.open(path, 'w') as t:
        for n in names:
            b = b'RIFF0000'; ti = tarfile.TarInfo(n); ti.size = len(b); t.addfile(ti, io.BytesIO(b))
        if evil:
            ti = tarfile.TarInfo(evil); ti.size = 1; t.addfile(ti, io.BytesIO(b'x'))

def stub_hub(files):
    """A fake huggingface_hub: one finished job (30 min) and a dataset holding `files` {path_in_repo: local file}."""
    job = types.SimpleNamespace(status=types.SimpleNamespace(stage='COMPLETED'), durations=types.SimpleNamespace(running_secs=1800), started_at=None, finished_at=None)
    class Api:
        def inspect_job(self, job_id): return job
    def dl(repo, name, repo_type=None):
        if name not in files: raise FileNotFoundError(name)
        return str(files[name])
    return types.SimpleNamespace(HfApi=Api, hf_hub_download=dl)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); costs = d / 'costs.csv'
    # 1a. a seeds job: wav_seeds.tar is fetched and unpacked into the named folder
    tar = d / 'seeds.tar'; make_tar(tar, ['wav/000_2000.wav', 'wav/001_2000.wav'])
    actual, into = launch_job.fetch('a' * 24, 'nvb5ds2000', H=stub_hub({'nvb5ds2000/wav_seeds.tar': tar}), into=d / 'takes/s2000', costs_path=costs, video='content/2026-01-01-fixture')
    expect(abs(actual - 0.20) < 1e-6, f'actual cost of 30 min at $0.40/h should be $0.20, got {actual}')
    expect(into == d / 'takes/s2000' and sorted(p.name for p in (into / 'wav').glob('*.wav')) == ['000_2000.wav', '001_2000.wav'], f'takes not unpacked into the named folder: {list((d / "takes").rglob("*"))}')
    expect(costs.exists() and 'ACTUAL' in costs.read_text(), 'the actual cost was not logged (to the given costs file)')
    # 1b. a plain job: wav.tar
    tar2 = d / 'plain.tar'; make_tar(tar2, ['wav/000.wav'])
    _, into2 = launch_job.fetch('b' * 24, 'nvb5d', H=stub_hub({'nvb5d/wav.tar': tar2}), into=d / 'takes/plain', costs_path=costs, video='content/2026-01-01-fixture')
    expect(into2 and (into2 / 'wav/000.wav').exists(), 'wav.tar of a plain job was not unpacked')
    # 1c. nothing saved: no folder, no crash
    _, into3 = launch_job.fetch('c' * 24, 'empty', H=stub_hub({}), into=d / 'takes/none', costs_path=costs, video='content/2026-01-01-fixture')
    expect(into3 is None, 'a job with no tar should give no take folder')
    # 1d. a tar with a path outside the folder is refused, nothing written outside
    bad = d / 'bad.tar'; make_tar(bad, ['wav/000.wav'], evil='../escape.wav')
    try: launch_job.unpack(bad, d / 'takes/bad'); ok = False
    except SystemExit as e: ok = 'unsafe' in str(e)
    expect(ok and not (d / 'takes/escape.wav').exists(), 'an unsafe tar entry was not refused')
    expect('--into' in (ROOT / 'pipeline/voice/launch_job.py').read_text(), 'launch_job.py has no --into option')

    # 2. pick_takes: a wav folder gets a clear message (and no Whisper is loaded)
    (d / 'take1/wav').mkdir(parents=True); (d / 'take1/wav/000.wav').write_bytes(b'x')
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/voice/pick_takes.py'), 'lines.json', str(d / 'pick'), str(d / 'take1/wav')], capture_output=True, text=True, timeout=60)
    expect(p.returncode != 0 and 'is a wav folder, not a take folder' in (p.stdout + p.stderr) and str(d / 'take1') in (p.stdout + p.stderr),
           f'pick_takes did not explain a wav folder:\n{p.stdout}{p.stderr}')

    # 3. the combined sentences.json
    out = d / 'out'; out.mkdir(); voice = d / 'voice'; voice.mkdir()
    hook = [dict(p=0, s=0, text='h1', t0=0.0, dur=2.0), dict(p=0, s=1, text='h2', t0=2.0, dur=2.0)]
    body = [dict(p=1, s=0, text='b1', t0=0.0, dur=3.0)]
    (voice / 'hook_sentences.json').write_text(json.dumps(hook))
    f = aj.combine(out, voice, 2, body)
    expect(f and json.load(open(f)) == hook + body, 'sentences.json is not hook rows then body rows')
    try: aj.combine(out, voice, 3, body); ok = False
    except SystemExit as e: ok = 'hook sentences' in str(e)
    expect(ok, 'a hook file with the wrong number of rows was not refused')
    import inspect
    expect('combine(' in inspect.getsource(aj.main_body), 'assemble_joined.py body does not write the combined sentences.json')
    readme = (ROOT / 'pipeline/voice/README.md').read_text()
    expect('Joined body: the full command sequence' in readme and '--fetch JOB_ID' in readme and '--into' in readme, 'pipeline/voice/README.md lacks the joined-body command sequence')
print('\n'.join(fails) if fails else 'voice job tools test (PILOT_LESSONS 73): all good'); sys.exit(1 if fails else 0)

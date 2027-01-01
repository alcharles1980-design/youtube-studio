"""Every ffmpeg caller takes the heavy lock or is named here as light, with the reason (docs/QUALITY_SYSTEM.md Q12, PILOT_LESSONS 223); the three checkers a
render could overlap with really refuse. Run: python3 tests/test_heavy_wiring.py"""
import os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
LIGHT = {'pipeline/render/engine/voice_sound.py': 'audio only: the narration wav, a few seconds; its callers in the render hold the lock',
         '.claude/skills/capital-unwrapped-brand/scripts/voice.py': 'audio only: one wav to mp3',
         'pipeline/audio/sfx.py': 'audio only',
         'pipeline/cloudjobs/run_check.py': 'runs only inside the Hugging Face job container, never on this machine',
         'pipeline/qa/listen_check.py': 'audio only',
         'pipeline/qa/seam_stills.py': 'single frames',
         'pipeline/qa/sound_check.py': 'audio only: decodes one narration file to samples',
         'pipeline/render/engine/fingerprint.py': 'ffmpeg -version'}
CALL = re.compile(r"""['"]ffmpeg['"]\s*[,\]]""")
LOCK = re.compile(r'heavylock\.(acquire|held)\(')


def callers():
    return {str(f.relative_to(ROOT)): f.read_text(errors='replace') for d in ('pipeline', 'scripts', '.claude/skills') for f in (ROOT / d).rglob('*.py') if CALL.search(f.read_text(errors='replace'))}


def unlocked(sources): return sorted(f for f, t in sources.items() if f not in LIGHT and not LOCK.search(t))


def test_every_ffmpeg_caller_is_locked_or_named_light():
    c = callers(); assert len(c) >= 15, sorted(c)
    assert not unlocked(c), f'calls ffmpeg with no heavy lock (lock it, or name it in LIGHT with the reason): {unlocked(c)}'
    assert not set(LIGHT) - set(c), f'LIGHT names a file that no longer calls ffmpeg: {set(LIGHT) - set(c)}'
    assert unlocked({**c, 'pipeline/new_encoder.py': "subprocess.run(['ffmpeg', '-i', x])"}) == ['pipeline/new_encoder.py'], 'a new caller is caught'


def test_the_whole_video_tools_refuse_while_the_lock_is_held():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
    p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(120)', str(ROOT / 'pipeline/render/engine')], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert p.stdout.readline().strip() == 'held'
        for f in ('pipeline/qa/review_pack.py', 'pipeline/qa/motion_check.py', 'scripts/export_video.py', 'pipeline/qa/pace_check.py', 'pipeline/qa/opening_check.py', 'scripts/preview.py'):
            r = subprocess.run([sys.executable, str(ROOT / f), *(['video'] if f == 'scripts/export_video.py' else []), str(d / 'no-such-input'), str(d)], capture_output=True, text=True, env=env, timeout=90, cwd=d)
            assert r.returncode != 0 and 'another heavy job is running' in r.stdout + r.stderr, f'{f} did not refuse: ' + (r.stdout + r.stderr)[-300:]
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/voice/directed.py'), 'assemble', str(d / 'no-such-input'), '--version', 'A', '--takes-dir', str(d)], capture_output=True, text=True, env=env, timeout=90, cwd=d)
        assert r.returncode != 0 and 'another heavy job is running' in r.stdout + r.stderr, 'directed.py assemble did not refuse: ' + (r.stdout + r.stderr)[-300:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'heavy wiring test: all good'); sys.exit(1 if fails else 0)

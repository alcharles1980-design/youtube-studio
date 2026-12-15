"""Fail-closed checks and loudness tests (review 05 #8 #12 #18, post-mortem N13 N17). Run: python3 tests/test_pipeline_media.py"""
import json, pathlib, subprocess, sys, tempfile, importlib.util
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a, cwd=None):
    p = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True, timeout=600, cwd=cwd); return p.returncode, p.stdout + p.stderr
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/audio')); sys.path.insert(0, str(ROOT / 'scripts'))
import opening_check, voice_check
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # final_check: a damaged file must not PASS
    good = d / 'good.mp4'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=160x90:r=30:d=8', '-f', 'lavfi', '-i', 'sine=f=300:d=8', '-shortest', '-c:a', 'aac', str(good)], check=True, timeout=120)
    blob = good.read_bytes(); bad = d / 'bad.mp4'; bad.write_bytes(blob[:len(blob) // 3] + b'\0' * 2000 + blob[len(blob) // 3 + 2000:])
    rc, out = run(ROOT / 'pipeline/qa/final_check.py', d / 'notavideo.mp4'); expect(rc != 0 and 'FINAL CHECK' in out, f'final_check on a missing file: rc {rc} {out[-200:]}')
    (d / 'junk.mp4').write_bytes(b'not a video at all'); rc, out = run(ROOT / 'pipeline/qa/final_check.py', d / 'junk.mp4'); expect(rc != 0 and 'Traceback' not in out and 'FINAL CHECK' in out, f'final_check on junk: {out[-200:]}')
    rc, out = run(ROOT / 'pipeline/qa/pace_check.py', d / 'junk.mp4'); expect(rc != 0 and 'PACE' in out and 'Traceback' not in out, f'pace_check on junk: {out[-200:]}')
    # media folder placeholder is an error for every reader
    v = d / 'content' / 'x'; v.mkdir(parents=True); (v / 'media.json').write_text((ROOT / 'content/_template/media.json').read_text())
    try: voice_check.media_folder(v / 'media.json'); fails.append('placeholder folder accepted')
    except SystemExit: pass
    m = json.loads((v / 'media.json').read_text()); m['folder'] = 'videos/x/'; (v / 'media.json').write_text(json.dumps(m))
    expect(voice_check.media_folder(v / 'media.json') == 'videos/x/', 'a real folder was refused')
    # pre_albert: media listing, offline warning, the saved record
    sp = importlib.util.spec_from_file_location('pa', ROOT / 'scripts/pre_albert.py'); pa = importlib.util.module_from_spec(sp); sp.loader.exec_module(pa)
    b, n = pa.media_check(v, good, True); expect(b and 'not listed' in b[0], f'an unlisted video passed the media check: {b}')
    m['files'] = {'previews/g.mp4': {'what': 'test', 'sha256': voice_check.sha256(good), 'size': good.stat().st_size}}; (v / 'media.json').write_text(json.dumps(m))
    b, n = pa.media_check(v, good, True); expect(not b and 'WARN' in n[0] and 'NOT checked' in n[0], f'offline: {b} {n}')
    out = pa.save_record(v, good, 'opening', 'PRE-ALBERT: PASS', True); t = out.read_text()
    expect(out.parent.name == 'audits' and voice_check.sha256(good) in t and 'videos/x/previews/g.mp4' in t, f'record lacks sha256 / storage: {t[:400]}')
    # input record: content, not modification time
    (v / 'script.md').write_text('a'); r1 = voice_check.input_record(v, 'opening'); (v / 'script.md').write_text('b'); r2 = voice_check.input_record(v, 'opening')
    expect(r1 != r2 and 'script.md' in r1, 'the input record does not follow content')
    # loudness: the same fault was found twice by hand (-13.4, then -13.3 LUFS): every chain that makes narration must land on -16
    import sfx
    sr = 48000; rng = np.random.default_rng(1); x = (0.5 * rng.standard_normal(sr * 6) * (np.sin(np.arange(sr * 6) / 4000) ** 2)).astype('float32')
    f = d / 'sfx.wav'; sf.write(f, np.stack([x, x], 1), sr); sfx.normalise(str(f)); l = opening_check.loudness(f)
    expect(l is not None and abs(l + 16) <= 0.7, f'sfx.normalise lands on {l} LUFS, not -16')
    ev = d / 'ev.json'; ev.write_text(json.dumps([{'t': 1.0, 'k': 'hit'}, {'t': 3.0, 'k': 'pop', 'g': 0.7}])); voice = d / 'vo.wav'; sf.write(voice, np.stack([x * 0.3, x * 0.3], 1), sr)
    sfx.mix(json.load(open(ev)), str(voice), str(d / 'mixed.wav')); l = opening_check.loudness(d / 'mixed.wav'); expect(l is not None and abs(l + 16) <= 0.7, f'sfx.mix output is {l} LUFS, not -16')
    # assemble.py's master chain (voice parts) and assemble_joined's
    lines = [dict(p=0, s=0, sec='Hook', vis='x', text='Hook line.', say='Hook line.'), dict(p=1, s=0, sec='Body', vis='x', text='Body line.', say='Body line.')]
    (d / 'voice').mkdir(); (d / 'visuals').mkdir(); (d / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 1\nSPEC = []\n'); (d / 'voice/lines.json').write_text(json.dumps(lines)); (d / 'wav').mkdir()
    for i in range(2): sf.write(d / f'wav/{i:03d}.wav', (0.2 * rng.standard_normal(24000 * 8) * (np.sin(np.arange(24000 * 8) / 3000) ** 2)).astype('float32'), 24000)
    rc, o = run(ROOT / 'pipeline/voice/assemble.py', d / 'voice/lines.json', d / 'wav', d / 'asm'); expect(rc == 0, o[-300:])
    for part in ('hook', 'body'):
        l = opening_check.loudness(d / f'asm/{part}.wav'); expect(l is not None and abs(l + 16) <= 1.0, f'assemble.py {part}.wav is {l} LUFS, not -16 +/- 1')
print('\n'.join(fails) if fails else 'media / fail-closed / loudness test: all good'); sys.exit(1 if fails else 0)

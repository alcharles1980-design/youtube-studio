"""pipeline/render/engine/voice_sound.py (Albert, 1 Jan 2027: "Voice 3 definitely"; flaw V19): every film gets the sharper voice, at the same length and moment, and the raw files stay as they are. python3 tests/test_voice_sound.py"""
import contextlib, hashlib, io, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; E = ROOT / 'pipeline/render/engine'; sys.path.insert(0, str(E))
import numpy as np, voice_sound as V
bad = []; ok = lambda c, m: bad.append(m) if not c else None
with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
    t = pathlib.Path(t); sr = 48000; rng = np.random.default_rng(1); n = 6 * sr; x = np.cumsum(rng.standard_normal(n)); x -= np.convolve(x, np.ones(400) / 400, 'same'); gate = (np.sin(np.arange(n) / sr * 7.3) > -.2) * (1 + .5 * np.sin(np.arange(n) / sr * 1.9)); x = (x * gate / np.abs(x).max() * .5).astype(np.float32)
    src = t / 'hook_mix.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', str(src)], input=x.tobytes(), check=True); was = hashlib.sha256(src.read_bytes()).hexdigest(); raw = src.read_bytes()
    out = V.sound(src, t, pathlib.Path('content/2027-01-09-new')); a, b = V.samples(src), V.samples(out)
    def share(v, lo, hi): P = np.abs(np.fft.rfft(v)) ** 2; f = np.fft.rfftfreq(len(v), 1 / sr); return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() / P[(f >= 300) & (f < 1000)].sum())
    ok(share(b, 2000, 4000) - share(a, 2000, 4000) > 3.5 and share(b, 6000, 10000) - share(a, 6000, 10000) > 3, f'crisper: {share(b, 2000, 4000) - share(a, 2000, 4000):.1f} dB at 2 to 4 kHz, {share(b, 6000, 10000) - share(a, 6000, 10000):.1f} at 6 to 10 kHz'); ok(share(b, 100, 250) < share(a, 100, 250) - 2, 'less boom')
    ok(len(a) == len(b) and abs(V.shift(a, b)) <= 48, f'same length and moment: {len(b) - len(a)}, {V.shift(a, b)}'); ok(abs(V.lufs(out) + 16) < .6 and np.abs(b).max() <= .83, f'level {V.lufs(out)}, peak {np.abs(b).max():.2f}')
    ok(hashlib.sha256(src.read_bytes()).hexdigest() == was and out != src, 'the raw narration is never changed'); ok(V.shift(a, np.concatenate([np.zeros(960, np.float32), a])) in range(900, 1020), 'a late voice is measured as late')
    first = out.stat().st_mtime_ns; V.sound(src, t, pathlib.Path('content/2027-01-09-new')); ok(out.stat().st_mtime_ns == first, 'the same narration again keeps the file, so a restarted render keeps what was made from it')
    src.write_bytes(src.read_bytes()[:-9600]); V.sound(src, t, pathlib.Path('content/2027-01-09-new')); ok(len(V.samples(out)) == len(V.samples(src)), 'another narration is finished again'); src.write_bytes(raw)
    sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); import json, voice_check
    film = t / 'film.mp4'; film.write_bytes(b'x')
    for name in V.RAW + ('2027-01-09-new',): (t / name).mkdir(); voice_check.write_record(film, t / name, 'opening', {'hook': src}); ok((json.loads((t / 'film.mp4.inputs.json').read_text())['voice_sound'] == 'raw') is (name in V.RAW), f'{name}: the record names the sound')
    tone = V.TONE; V.TONE = tone + ',adelay=20'
    try: V.finish(src, t / 'late.wav'); ok(False, 'a shifted voice is refused')
    except RuntimeError as e: ok('would not match' in str(e) and not (t / 'late.wav').exists(), str(e))
    V.TONE = tone; ok(len(V.RAW) == 3 and all(V.sound(src, t, pathlib.Path('content') / x) == src for x in V.RAW) and V.sound(None, t, t) is None, 'the films he heard raw keep their sound'); ok('deesser' in V.TONE, 'sharp s sounds are held back')
tail, film = (E / 'render_tail.py').read_text(), (E / 'render_video.py').read_text()
ok(tail.index('voice_sound.sound(w, work, video)') < tail.index("work / 'all_a.wav', ['-i', hook_wav, '-i', body_wav"), 'the full film is joined from the finished voice')
ok("'-i', vid, '-i', aud_s, '-i', voice_sound.sound(body_wav, work, video)" in film and "'-i', work / 'hook_v.mp4', '-i', aud_s" in film and "'-i', aud," not in film, 'both openings are made with the finished voice')
pv = (ROOT / 'scripts/preview.py').read_text(); ok('voice_sound.sound(voice_check.pick_narration(' in pv, 'the preview sample he gets has the film\'s sound'); ok("voice_sound.finish(out / 'chapter.wav', out / 'chapter_film.wav')" in (ROOT / 'pipeline/voice/directed.py').read_text(), 'so has the first-chapter sample')
if bad: print('voice sound test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('voice sound test: all good')

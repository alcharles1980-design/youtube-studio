"""pipeline/qa/join_check.py: the V13 join measurement (coach, 15 Dec 2026). Run: python3 tests/test_join_check.py
Builds its own audio with numpy (no voice files needed):
  join-glide   one voice-like tone gliding smoothly across a join with a 0.05 s gap -> "joined-like", step under 1 semitone;
  join-jump    two tones with a 5-semitone jump and a 0.5 s gap -> "pasted-like", names V13, step about +5 st, gap about 0.5 s;
  join-short   a 5-semitone reset behind a short 0.05 s gap is still "pasted-like" (the pitch, not only the pause, decides);
  join-warn    the verdict is a WARN line and the command exits 0 (no standard from Albert yet), and the reference file says it is thin."""
import json, pathlib, subprocess, sys, tempfile, wave
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import join_check

SR = 16000
fails = []
def expect(cond, msg):
    if not cond: fails.append(msg)


def voice(f0, dur, phase=0.0):
    """A voice-like tone: f0 (Hz) may be an array per sample (a glide); five harmonics, a gentle loudness wobble."""
    n = int(dur * SR); f = np.broadcast_to(np.asarray(f0, float), (n,)) if np.ndim(f0) == 0 else np.asarray(f0, float)
    ph = phase + 2 * np.pi * np.cumsum(f) / SR
    a = sum(np.sin(k * ph) / k for k in range(1, 6))
    env = 0.6 + 0.4 * np.sin(2 * np.pi * 3 * np.arange(n) / SR) ** 2
    return (0.25 * a * env).astype(np.float32), ph[-1]


def write(path, a):
    with wave.open(str(path), 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())


def case(d, name, parts, gap):
    """parts = two (audio) chunks; writes NAME.wav and NAME.json (assemble.py's rows: t0, dur incl. the pause after)."""
    noise = (np.random.default_rng(1).normal(0, 0.0008, int(gap * SR))).astype(np.float32)   # room tone in the pause
    a = np.concatenate([parts[0], noise, parts[1]])
    d1 = len(parts[0]) / SR + gap
    rows = [dict(p=0, s=0, sec='Hook', text='one', t0=0.0, dur=round(d1, 3)), dict(p=1, s=0, sec='Hook', text='two', t0=round(d1, 3), dur=round(len(parts[1]) / SR, 3))]
    write(d / f'{name}.wav', a); (d / f'{name}.json').write_text(json.dumps(rows))
    return d / f'{name}.wav', d / f'{name}.json'


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # join-glide: 140 -> 146 Hz over 4 s, the join in the middle, a 0.05 s gap; phase carries across (one generation)
    g = np.linspace(140, 146, int(4 * SR)); h = len(g) // 2
    p1, ph = voice(g[:h], 2.0); p2, _ = voice(g[h:], 2.0, ph)
    wav, js = case(d, 'glide', (p1, p2), 0.05)
    label, text = join_check.report(wav, js)
    j = join_check.measure(wav, json.loads(js.read_text()))[0]
    expect(label == 'joined-like', f'join-glide: a smooth glide with a 0.05 s gap came out {label}:\n{text}')
    expect(j['step_st'] is not None and abs(j['step_st']) < 1.0, f'join-glide: edge step should be under 1 st, got {j["step_st"]}')
    expect(j['level_step_st'] is not None and abs(j['level_step_st']) < 1.0, f'join-glide: level step should be under 1 st, got {j["level_step_st"]}')
    expect(j['gap_s'] < 0.15, f'join-glide: gap should be about 0.05 s, got {j["gap_s"]}')
    expect('flaw V13' not in text, 'join-glide: a joined read must not be called flaw V13')

    # join-jump: 140 Hz then 140 * 2^(5/12) = 187 Hz, a 0.5 s gap (two generations pasted)
    p1, _ = voice(140.0, 2.0); p2, _ = voice(140.0 * 2 ** (5 / 12), 2.0)
    wav, js = case(d, 'jump', (p1, p2), 0.5)
    label, text = join_check.report(wav, js)
    j = join_check.measure(wav, json.loads(js.read_text()))[0]
    expect(label == 'pasted-like', f'join-jump: a 5 st jump with a 0.5 s gap came out {label}:\n{text}')
    expect('flaw V13' in text.splitlines()[-1] and text.splitlines()[-1].startswith('WARN'), f'join-jump: the verdict line must be a WARN naming V13:\n{text}')
    expect(j['step_st'] is not None and 4.0 < j['step_st'] < 6.0, f'join-jump: edge step should be about +5 st, got {j["step_st"]}')
    expect(j['level_step_st'] is not None and 4.0 < j['level_step_st'] < 6.0, f'join-jump: level step should be about +5 st, got {j["level_step_st"]}')
    expect(0.4 < j['gap_s'] < 0.6, f'join-jump: gap should be about 0.5 s, got {j["gap_s"]}')

    # join-short: the same reset behind a short gap: still pasted (the pitch measure carries the verdict)
    wav, js = case(d, 'short', (p1, p2), 0.05)
    label, text = join_check.report(wav, js)
    expect(label == 'pasted-like', f'join-short: a 5 st reset behind a 0.05 s gap came out {label} (is the pitch measured?):\n{text}')

    # join-warn: never a failure until Albert sets a standard
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/join_check.py'), str(wav), str(js)], capture_output=True, text=True, timeout=120)
    expect(p.returncode == 0 and 'WARN join_check' in p.stdout and 'FAIL' not in p.stdout, f'join-warn: exit {p.returncode}, must be 0 with a WARN line:\n{p.stdout}{p.stderr}')
    refs = json.loads((ROOT / 'pipeline/qa/join_refs.json').read_text())
    expect('thin' in refs['basis'] and all(refs[k].get('what') and refs[k].get('measured') for k in ('pasted', 'joined')), 'join-warn: join_refs.json must say what each reference was measured on, when, and that it is a thin basis')

if fails:
    print('FAIL test_join_check:'); [print(' -', f) for f in fails]; sys.exit(1)
print('PASS test_join_check (join-glide, join-jump, join-short, join-warn)')

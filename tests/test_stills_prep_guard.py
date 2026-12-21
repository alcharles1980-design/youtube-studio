"""stills_prep.py timings never overwrites a recorded body voice's timings (19 Dec 2026: the SpaceX pictures review r2 pack
was built on 2.6 words/s estimates, a 924 s body against the recorded 834.7 s, so every hold in the map read ~10% long).
Run: python3 tests/test_stills_prep_guard.py"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a):
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/stills_prep.py')] + [str(x) for x in a], capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr
def rows(n_hook, n_body):
    out = [dict(p=i, s=0, sec='Hook', vis='x', text=f'Hook {i}.', say=f'Hook {i}.') for i in range(n_hook)]
    return out + [dict(p=n_hook + i, s=0, sec='Chapter 1', vis='x', text=f'Body {i} words here.', say=f'Body {i} words here.') for i in range(n_body)]

with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'zz-copy'; (v / 'voice').mkdir(parents=True); (v / 'visuals').mkdir()
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 2\nSPEC = []\n'); (v / 'voice/lines.json').write_text(json.dumps(rows(2, 3)))
    sj = v / 'voice/sentences.json'
    # 1. nothing recorded: estimates are written, and their rows carry no "say"
    rc, out = run('timings', v); expect(rc == 0, f'timings failed on an unvoiced copy:\n{out[-300:]}')
    est = json.loads(sj.read_text()); expect(len(est) == 5 and not any('say' in r for r in est), f'estimated rows wrong: {est[:2]}')
    # 2. only the hook was recorded (hook rows with "say"): estimates still allowed for the body
    sj.write_text(json.dumps([dict(r, t0=0.0, dur=1.0) for r in rows(2, 0)]))
    rc, out = run('timings', v); expect(rc == 0, f'timings refused when only the hook was recorded:\n{out[-300:]}')
    # 3. recorded body rows in sentences.json: refused, file untouched
    real = json.dumps([dict(r, t0=float(i), dur=1.0) for i, r in enumerate(rows(2, 3))]); sj.write_text(real)
    rc, out = run('timings', v)
    expect(rc != 0 and 'recorded body voice' in out and '--force-estimate' in out, f'recorded body rows not protected:\n{out[-300:]}')
    expect(sj.read_text() == real, 'the recorded sentences.json was changed by a refused run')
    # 4. the voice round's files: refused even with an estimate-looking sentences.json
    sj.write_text(json.dumps(est))
    for f in ('body_sentences.json', 'body.wav'):
        (v / 'voice' / f).write_text('[]' if f.endswith('.json') else '')
        rc, out = run('timings', v); expect(rc != 0 and f in out, f'{f} present but timings ran:\n{out[-300:]}')
        (v / 'voice' / f).unlink()
    # 5. --force-estimate overrides, in any position
    (v / 'voice/body.wav').write_text('')
    rc, out = run('timings', '--force-estimate', v); expect(rc == 0 and 'estimated' in out, f'--force-estimate did not override:\n{out[-300:]}')
    rc, out = run('timings', v, '--force-estimate'); expect(rc == 0, f'--force-estimate after the folder did not override:\n{out[-300:]}')
print('\n'.join(fails) if fails else 'stills_prep guard test: all good'); sys.exit(1 if fails else 0)

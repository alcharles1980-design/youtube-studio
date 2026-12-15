"""The hook paragraph count comes from the video's own files, never a default of 9 (review 05 #1), and build.py stops when a paragraph's step
count and sentence count differ (#5). Run: python3 tests/test_pipeline_hook_count.py"""
import json, os, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a, **k):
    p = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True, timeout=300, **k); return p.returncode, p.stdout + p.stderr
sys.path.insert(0, str(ROOT / 'pipeline/voice')); from hookcount import hook_count, HookCountError
def rows(n_hook, n_body, per=1):
    out = []; p = 0
    for i in range(n_hook):
        for s in range(per): out.append(dict(p=p, s=s, sec='Hook', vis='x', text=f'Hook {i} line {s}.', say=f'Hook {i} line {s}.'))
        p += 1
    for i in range(n_body):
        for s in range(per): out.append(dict(p=p, s=s, sec='Chapter 1', vis='x', text=f'Body {i} line {s}.', say=f'Body {i} line {s}.'))
        p += 1
    return out
# the function
expect(hook_count(rows=rows(4, 3)) == 4, 'count from Hook rows')
for bad, why in ((dict(), 'nothing says the count'), (dict(rows=rows(4, 3), override=9), 'an argument that disagrees')):
    try: hook_count(**bad); fails.append(f'no stop when {why}')
    except HookCountError as e: expect('HOOK COUNT' in str(e), f'unclear message when {why}: {e}')
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'v'; (v / 'voice').mkdir(parents=True); (v / 'visuals').mkdir()
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 5\nSPEC = []\n'); (v / 'voice/lines.json').write_text(json.dumps(rows(4, 3)))
    try: hook_count(v); fails.append('spec says 5, lines say 4: no stop')
    except HookCountError as e: expect('disagree' in str(e), f'message: {e}')
    # assemble.py: no default of 9, hook sentences of 2 paragraphs x 2 sentences give 'pdurs' per paragraph
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 2\nSPEC = []\n'); r = rows(2, 2, per=2); (v / 'voice/lines.json').write_text(json.dumps(r))
    wav = d / 'wav'; wav.mkdir()
    for i in range(len(r)):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'sine=f={300 + 20 * i}:d=0.6', '-ar', '24000', str(wav / f'{i:03d}.wav')], check=True, timeout=60)
    rc, out = run(ROOT / 'pipeline/voice/assemble.py', v / 'voice/lines.json', wav, d / 'out', 7)
    expect(rc != 0 and 'HOOK COUNT' in out, f'assemble accepted a count of 7 against 2:\n{out[-300:]}')
    rc, out = run(ROOT / 'pipeline/voice/assemble.py', v / 'voice/lines.json', wav, d / 'out')
    expect(rc == 0, f'assemble failed with the count read from the files:\n{out[-400:]}')
    if rc == 0:
        hd = json.load(open(d / 'out/hook_durs.json'))
        expect(len(hd['durs']) == 4 and len(hd['pdurs']) == 2 and abs(sum(hd['pdurs']) - sum(hd['durs'])) < 1e-6, f'hook_durs.json durs/pdurs wrong: {hd}')
        sents = json.load(open(d / 'out/sentences.json')); expect(all('say' in x for x in sents), 'sentences.json records no say')
    # empty lines file: loud
    (d / 'empty.json').write_text('[]'); rc, out = run(ROOT / 'pipeline/voice/assemble.py', d / 'empty.json', wav, d / 'o2')
    expect(rc != 0 and 'no sentences' in out, f'assemble on an empty lines file did not stop:\n{out[-200:]}')
    # stills_prep timings: no default
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 3\nSPEC = []\n')
    rc, out = run(ROOT / 'pipeline/qa/stills_prep.py', 'timings', v)
    expect(rc != 0 and 'HOOK COUNT' in out, f'stills_prep timings accepted a spec that says 3 against 2 Hook paragraphs:\n{out[-300:]}')
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 2\nSPEC = []\n')
    rc, out = run(ROOT / 'pipeline/qa/stills_prep.py', 'timings', v); expect(rc == 0, f'stills_prep timings failed:\n{out[-300:]}')
    # build.py: steps vs sentences
    spec = "HOOK_PARAGRAPHS = 2\nSPEC = [dict(bg='paper', steps=[[{'k':'kin','t':'A'}],[{'k':'kin','t':'B'}]]), dict(bg='paper', steps=[[{'k':'kin','t':'C'}],[{'k':'kin','t':'D'}]])]\n"
    (v / 'visuals/spec.py').write_text(spec); (v / 'visuals/backgrounds').mkdir()
    rc, out = run(ROOT / 'pipeline/render/engine/build.py', v, d / 'w'); expect(rc == 0, f'build.py failed on a consistent video:\n{out[-400:]}')
    spec2 = spec.replace("[[{'k':'kin','t':'C'}],[{'k':'kin','t':'D'}]]", "[[{'k':'kin','t':'C'}]]")
    (v / 'visuals/spec.py').write_text(spec2); rc, out = run(ROOT / 'pipeline/render/engine/build.py', v, d / 'w')
    expect(rc != 0 and 'paragraph 3' in out and '2 sentences' in out and '1 picture steps' in out, f'build.py did not stop on 2 sentences vs 1 step:\n{out[-300:]}')
    # build.py with a wrong hook count in the spec (body clock restarts) must stop
    (v / 'visuals/spec.py').write_text(spec.replace('HOOK_PARAGRAPHS = 2', 'HOOK_PARAGRAPHS = 3'))
    rc, out = run(ROOT / 'pipeline/render/engine/build.py', v, d / 'w'); expect(rc != 0 and 'HOOK COUNT' in out, f'build.py accepted HOOK_PARAGRAPHS 3 against 2 Hook paragraphs:\n{out[-300:]}')
print('\n'.join(fails) if fails else 'hook count test: all good'); sys.exit(1 if fails else 0)

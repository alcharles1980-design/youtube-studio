"""pipeline/qa/pictures_pack.py: it picks the recorded timings when the body is voiced and estimates otherwise, never copies
status.md into its check copy, and lists the attachments a pictures review needs in a fixed order (19 Dec 2026).
The render steps are not run here (they need Chrome); --plan stops before them. Run: python3 tests/test_pictures_pack.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import json, pathlib, subprocess, sys, tempfile, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import pictures_pack as pp
fails = []
def expect(c, m):
    if not c: fails.append(m)
def rows(n_hook, n_body):
    out = [dict(p=i, s=0, sec='Hook', vis='x', text=f'Hook {i}.', say=f'Hook {i}.') for i in range(n_hook)]
    return out + [dict(p=n_hook + i, s=0, sec='Chapter 1', vis='x', text=f'Body {i}.', say=f'Body {i}.') for i in range(n_body)]
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'content' / '2099-01-01-test'; (v / 'voice').mkdir(parents=True); (v / 'visuals/backgrounds').mkdir(parents=True)
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 2\nSPEC = []\n'); (v / 'voice/lines.json').write_text(json.dumps(rows(2, 2)))
    (v / 'script.md').write_text('# T\n\n## Hook\n\n[x] Hook 0.\n\n[x] Hook 1.\n\n## Chapter 1\n\n[x] Body 0.\n\n[x] Body 1.\n')  # matches rows(2, 2): the stale-lines guard (19 Dec 2026) reads it
    (v / 'status.md').write_text('boxes'); (v / 'media.json').write_text('{}')
    p = pp.plan(v); expect(p['timings'] == 'estimates' and not p['hook_real'], f'unvoiced: {p}')
    expect(p['copy'].name == 'zz-2099-01-01-test-pics', f'copy name: {p["copy"]}')
    (v / 'voice/hook_durs.json').write_text('{"durs": [1, 1]}'); (v / 'voice/hook.wav').write_text('')
    p = pp.plan(v); expect(p['timings'] == 'estimates' and p['hook_real'], f'hook voiced only: {p}')
    (v / 'voice/body_sentences.json').write_text('[]')
    p = pp.plan(v); expect(p['timings'] == 'recorded' and 'body_sentences.json' in p['why'], f'body voiced: {p}')
    pp.make_copy(p); c = p['copy']
    expect((c / 'script.md').exists() and (c / 'voice/lines.json').exists() and (c / 'visuals/spec.py').exists(), 'copy is missing text files')
    expect(not (c / 'status.md').exists() and not (c / 'media.json').exists(), 'status.md or media.json copied into a check copy')
    expect((c / 'visuals/backgrounds').is_symlink(), 'backgrounds not linked')
    shutil.rmtree(c)
    out = pathlib.Path(d) / 'out'; (out / 'seams').mkdir(parents=True)
    for n in ['map.md', 'seams/seams.md', 'hook.jpg', 'hook_every_0.5s_01.jpg', 'hook_every_0.5s_00.jpg', 'break_10.jpg', 'break_2.jpg', 'early_00.jpg', 'late_00.jpg']:
        (out / n).write_text('x')
    names = [str(x.relative_to(out)) for x in pp.attach_list(out)]
    expect(names == ['map.md', 'seams/seams.md', 'hook.jpg', 'hook_every_0.5s_00.jpg', 'hook_every_0.5s_01.jpg', 'break_2.jpg', 'break_10.jpg', 'early_00.jpg', 'late_00.jpg'], f'attach order: {names}')
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pictures_pack.py'), str(v), str(out / 'pack'), '--plan'], capture_output=True, text=True, timeout=60)
    expect(r.returncode == 0 and 'RECORDED voice' in r.stdout and not p['copy'].exists(), f'--plan: rc {r.returncode}\n{r.stdout[-300:]}{r.stderr[-300:]}')
print('\n'.join(fails) if fails else 'pictures pack test: all good'); sys.exit(1 if fails else 0)

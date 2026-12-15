"""The approved pilot (Buffett, version 6) must stay rebuildable, and no new video may borrow its exceptions (review C 5 and 7, 14 Dec 2026).
Builds everything it needs in a temp folder or from files git holds (no media needed, no network). Run: python3 tests/test_pipeline_pilot.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
PILOT = ROOT / 'content/2026-12-12-buffett-real-engine'
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import legacy_exceptions, opening_check, voice_check
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a):
    p = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True, timeout=300); return p.returncode, p.stdout + p.stderr
REASON = 'rendered and approved as version 6 on 13 Dec 2026'

# ---- the exception file is pinned to EXACTLY its present entries: adding one needs a change to this test too (and so a reviewer's eyes)
PINNED = [('build_step_count', 27, 18, 4, 3), ('build_step_count', 71, 62, 3, 2), ('number_holds', None, None, None, None), ('voice_length', None, 'hook', 0.51, None)]
ex = legacy_exceptions.load(PILOT)
got = [(e['check'], e['paragraph'], e.get('spec_entry', e.get('part')), e.get('sentences', e.get('allow_diff_s')), e.get('steps')) for e in ex]
expect(got == PINNED, f'the pilot\'s legacy_exceptions.json is not exactly the four pinned entries: {got}')
expect(all(e['reason'] == REASON and e['date'] and e['what'] for e in ex), 'an exception lacks what / the reason "rendered and approved as version 6 on 13 Dec 2026" / the date')
expect(sorted(p.name for p in ROOT.glob('content/*/legacy_exceptions.json')) == ['legacy_exceptions.json'] and [p.parent.name for p in ROOT.glob('content/*/legacy_exceptions.json')] == [PILOT.name], f'another video carries legacy exceptions: {list(ROOT.glob("content/*/legacy_exceptions.json"))}')

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # ---- (a) preparing the pilot's lines reproduces its saved lines.json byte for byte
    rc, out = run(ROOT / 'pipeline/voice/prep_lines.py', PILOT / 'script.md', d / 'lines.json'); expect(rc == 0, out)
    expect((d / 'lines.json').read_bytes() == (PILOT / 'voice/lines.json').read_bytes(), 'preparing the pilot script does not reproduce its saved voice/lines.json')
    pj = json.load(open(PILOT / 'voice/pronounce.json')); expect(pj.get('splitter') == 'v1' and 'GEICO' in pj['respell'] and 'General Re' in pj['respell'], 'the pilot pronounce.json lost its splitter or its GEICO / General Re respellings')
    src = (ROOT / 'pipeline/voice/prep_lines.py').read_text(); expect('GEICO' not in src and 'General Re' not in src and 'Geicos' not in src, 'shared prep_lines.py still holds the pilot\'s names')
    tj = json.load(open(ROOT / 'content/_template/voice/pronounce.json')); expect('splitter' not in tj, 'the template must get the NEW splitter (no "splitter" key)')
    # a NEW video (same script, no pronounce.json) gets the new behaviour, not the pilot's: 175 rows, the colon sentence in one row
    new = d / 'newvideo'; (new / 'voice').mkdir(parents=True); shutil.copy(PILOT / 'script.md', new / 'script.md')
    rc, out = run(ROOT / 'pipeline/voice/prep_lines.py', new / 'script.md', new / 'voice/lines.json'); rows = json.load(open(new / 'voice/lines.json'))
    expect(len(rows) == 175 and any('letter: "Float' in r['text'] for r in rows), f'a new video did not get the new splitter ({len(rows)} rows)')
    # ---- (b) the pilot's build completes and says so on every run
    work = d / 'work'; rc, out = run(ROOT / 'pipeline/render/engine/build.py', PILOT, work)
    expect(rc == 0 and 'body page:' in out, f'the pilot no longer builds:\n{out[-500:]}')
    expect(out.count('NOTE legacy exception (build_step_count') == 2 and 'paragraph 27' in out and 'paragraph 71' in out and REASON in out, f'the build did not print a NOTE for each declared difference:\n{out[-700:]}')
    # ---- (c) a NEW video with the same fault is stopped
    nb = d / 'nb'; (nb / 'voice').mkdir(parents=True); (nb / 'visuals').mkdir()
    shutil.copy(PILOT / 'visuals/spec.py', nb / 'visuals/spec.py'); shutil.copy(PILOT / 'voice/sentences.json', nb / 'voice/sentences.json'); shutil.copy(PILOT / 'voice/lines.json', nb / 'voice/lines.json')
    rc, out = run(ROOT / 'pipeline/render/engine/build.py', nb, d / 'work2'); expect(rc != 0 and 'paragraph 27' in out and 'picture steps' in out, f'a new video with the pilot\'s step-count fault was not stopped:\n{out[-400:]}')
    shutil.copy(PILOT / 'legacy_exceptions.json', nb / 'legacy_exceptions.json')      # G17: the pilot's file copied unchanged into another video's folder is NOT honoured
    rc, out = run(ROOT / 'pipeline/render/engine/build.py', nb, d / 'work2'); expect(rc != 0 and 'pinned to the video' in out, f'G17: the pilot file copied into another folder was honoured or stopped for another reason:\n{out[-400:]}')
    for k, v in (('sentences', 5), ('steps', 2)):     # a changed script / plan no longer matches the declared figures
        e = json.load(open(PILOT / 'legacy_exceptions.json')); e['video'] = 'nb'; e['exceptions'][0][k] = v; json.dump(e, open(nb / 'legacy_exceptions.json', 'w'))
        rc, out = run(ROOT / 'pipeline/render/engine/build.py', nb, d / 'work2'); expect(rc != 0 and 'paragraph 27' in out, f'an exception whose {k} no longer matches still let the build through:\n{out[-300:]}')
    # the number-hold check: the pilot's hook shows numbers and declares no holds
    ok, lines = opening_check.check_holds(d / 'none.mp4', PILOT); expect(ok and 'NOTE legacy exception (number_holds)' in lines[0], f'the pilot\'s hook-hold exception was not applied and printed: {lines}')
    (nb / 'visuals/hook_page.py').write_text((PILOT / 'visuals/hook_page.py').read_text()); (nb / 'legacy_exceptions.json').unlink()
    ok, lines = opening_check.check_holds(d / 'none.mp4', nb); expect(not ok and 'declares no NUMBER_HOLDS' in lines[0], f'a new video with numbers and no declared holds was not stopped: {lines}')
    # the voice length: +0.51 s on the hook passes ONLY with the declared exception
    sr = 24000
    def hookvideo(folder, extra, with_exc, parent=''):
        v = d / parent / folder; (v / 'voice').mkdir(parents=True)
        end = max(r['t0'] + r['dur'] for r in json.load(open(PILOT / 'voice/hook_sentences.json')))
        sf.write(v / 'voice/hook.wav', np.zeros(int((end + extra) * sr), 'float32'), sr)
        shutil.copy(PILOT / 'voice/hook_sentences.json', v / 'voice/hook_sentences.json'); shutil.copy(PILOT / 'voice/hook_durs.json', v / 'voice/hook_durs.json')
        if with_exc: shutil.copy(PILOT / 'legacy_exceptions.json', v / 'legacy_exceptions.json')
        return v
    ok, lines = voice_check.check(hookvideo(PILOT.name, 0.51, True, 'p1'), None, 'opening'); expect(ok and any(l.startswith('NOTE legacy exception (voice_length)') for l in lines), f'the declared +0.51 s was not accepted with a NOTE: {lines}')
    try: voice_check.check(hookvideo('h4', 0.51, True), None, 'opening'); expect(False, 'G17: the pilot file copied into ANOTHER folder was honoured')
    except SystemExit as e: expect('pinned to the video' in str(e), f'G17: a copied exception file must stop with the pinned-folder reason: {e}')
    ok, lines = voice_check.check(hookvideo('h2', 0.51, False), None, 'opening'); expect(not ok, f'+0.51 s on a video with no exception passed: {lines}')
    ok, lines = voice_check.check(hookvideo(PILOT.name, 0.60, True, 'p3'), None, 'opening'); expect(not ok, f'+0.60 s passed on the strength of a +0.51 s exception: {lines}')
    # ---- 7. the README names the path in a form the repo check can find
    rd = (ROOT / 'pipeline/voice/README.md').read_text(); expect('content/<video>/voice/pronounce.json' in rd and ' `voice/pronounce.json`' not in rd, 'README.md must name content/<video>/voice/pronounce.json, not a bare voice/pronounce.json')
    for v in ('2026-12-12-buffett-real-engine', '2026-12-14-nvidia-jensen-huang', '_template'): expect((ROOT / 'content' / v / 'voice/pronounce.json').is_file(), f'{v} has no voice/pronounce.json')
print('\n'.join(fails) if fails else 'pilot tests: all good'); sys.exit(1 if fails else 0)

"""Round-2 pipeline fixes (review C findings 4, 6, 8, 9, 10, 11, 12, 13; 14 Dec 2026). Everything is built here: a second of tone, a few-line script, a 5-second
clip. No media files, no network. Run: python3 tests/test_pipeline_round2.py"""
import datetime, importlib.util, json, os, pathlib, subprocess, sys, tempfile
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import listen_check as L, voice_check as vc, opening_check as oc, hookcount
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a, cwd=None):
    p = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True, cwd=cwd, timeout=300); return p.returncode, p.stdout + p.stderr
sp_ = importlib.util.spec_from_file_location('pre_albert', ROOT / 'scripts/pre_albert.py'); pa = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(pa)

# ---- 12. numbers: real lines from BOTH videos must not alarm; swapped and doubled numbers must
for v in ('2026-12-12-buffett-real-engine', '2026-12-14-nvidia-jensen-huang'):
    rows = json.load(open(ROOT / 'content' / v / 'voice/lines.json'))
    bad = [(r['text'][:60], L.number_check(r['text'], r['say'])[1]) for r in rows if L.number_check(r['text'], r['say'])[0]]
    expect(not bad, f'{v}: the number gate alarms on lines whose transcript is right (the voiced say text): {bad[:4]}')
chk = lambda a, b: L.number_check(a, b)[0]
expect(chk('It fell 13 percent in 31 days.', 'It fell 31 percent in 13 days.'), 'swapped numbers were not flagged')
expect(chk('It rose 31 times.', 'It rose 31 31 times.'), 'a doubled number was not flagged')
expect(chk('It reached $215.9 billion.', 'It reached $76 billion.'), 'a wrong number was not flagged')
for a, b in (('On 31 May.', 'On the thirty-first of May.'), ('In the 1990s.', 'In the nineties.'), ('In the 1960s.', 'In the nineteen sixties.'), ('3.5 points.', 'three and a half points.'),
             ('A $1 million fund.', 'A one million dollar fund.'), ('A 1,000,000 fund.', 'A million dollar fund.'), ('RIVA 128 came out.', 'Riva one twenty-eight came out.'), ('The 8th.', 'The eighth.')):
    expect(not chk(a, b), f'a right transcript was flagged: {a!r} heard {b!r}')

# ---- 11 / 10. hook count: ast reads the value, no default of 9 anywhere
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'visuals').mkdir(); (d / 'voice').mkdir()
    rows = [dict(p=i, s=0, sec='Hook', text='x.') for i in range(5)] + [dict(p=5, s=0, sec='Body', text='y.')]
    json.dump(rows, open(d / 'voice/lines.json', 'w'))
    for line, want in (('HOOK_PARAGRAPHS = 5', 5), ('HOOK_PARAGRAPHS: int = 5', 5), ('HOOK_PARAGRAPHS = 4 + 1', 5)):
        (d / 'visuals/spec.py').write_text(line + '\nSPEC = []\n'); expect(hookcount.hook_count(d) == want, f'{line!r} did not read as {want}')
    (d / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 4 + 1\n'); expect(hookcount.from_spec(d / 'visuals/spec.py') == 5, '"4 + 1" was read as 4')
    (d / 'visuals/spec.py').write_text('N = 5\nHOOK_PARAGRAPHS = N\n')
    try: hookcount.from_spec(d / 'visuals/spec.py'); fails.append('a HOOK_PARAGRAPHS that is a name was accepted')
    except SystemExit: pass
    (d / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 6\n')
    try: hookcount.hook_count(d); fails.append('spec 6 against rows 5 was not refused')
    except SystemExit: pass
    src = (ROOT / 'pipeline/publish/publish_prep.py').read_text()
    expect("else 9" not in src and "HOOK_PARAGRAPHS', 9" not in src, 'publish_prep.py still defaults the hook count to 9')
    (d / 'visuals/spec.py').unlink(); (d / 'voice/lines.json').unlink(); (d / 'x').mkdir(exist_ok=True)
    spec_pp = importlib.util.spec_from_file_location('publish_prep', ROOT / 'pipeline/publish/publish_prep.py'); pp = importlib.util.module_from_spec(spec_pp); spec_pp.loader.exec_module(pp)
    try: pp.hook_paragraphs(d); fails.append('publish_prep.hook_paragraphs gave a count for a video whose files do not say')
    except SystemExit as e: expect('HOOK COUNT' in str(e), str(e))
    (d / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 4 + 1\n'); expect(pp.hook_paragraphs(d) == 5, 'publish_prep did not read 4 + 1 as 5')

# ---- 9. a hold declared as the same figure: a cut inside is a NOTE with the reason; undeclared still fails; the length rule still applies
ev = [(6.0, 0.38)]; nts = []
expect(oc.hold_problems([(3.8, 7.02, '215.9', {'same_figure': 'counter then the same number huge'})], ev, notes=nts) == [] and len(nts) == 1 and 'counter then the same number huge' in nts[0], f'a declared same-figure cut was not a NOTE with its reason: {nts}')
expect(len(oc.hold_problems([(3.8, 7.02, '215.9')], ev)) == 1, 'an undeclared hold with a full cut did not fail')
expect(len(oc.hold_problems([(3.8, 5.8, '215.9', {'same_figure': 'why'})], [], notes=[])) == 1, 'the 2.5 s length rule no longer applies to a same_figure hold')
expect(len(oc.hold_problems([(3.8, 7.02, 'x', {'same_figure': ' '})], ev, notes=[])) == 1, 'a same_figure hold with no written reason was accepted')
with tempfile.TemporaryDirectory() as d:
    hp = pathlib.Path(d) / 'hook_page.py'; hp.write_text("NUMBER_HOLDS = [(3.8, 7.02, 'a', {'same_figure': 'same 215.9'}), (7.02, 10.3, 'b')]\n")
    h = oc.read_holds(hp); expect(len(h) == 2 and h[0][3] == {'same_figure': 'same 215.9'}, f'read_holds lost the 4th field: {h}')

# ---- 8. body pace is a WARN with both numbers; the opening pace is a FAIL
out = '30 visible changes in 600.0 s = 3.0 a minute (target 15+)\nPACE: FAIL'
b, n = pa.pace_verdict(False, 1, out); expect(b is None and n and '3.0 a minute' in n and '4.9 a minute' in n and 'not a failure' in n, f'body pace was not a WARN with both numbers: {b} {n}')
b, n = pa.pace_verdict(True, 1, out); expect(b and b.startswith('PACE: FAIL') and n is None, 'the opening pace rule is no longer a FAIL')
expect(pa.pace_verdict(False, 0, out) == (None, None), 'a pass produced a message')
pt = json.load(open(ROOT / 'pipeline/qa/pace_targets.json')); expect('two files only' in json.dumps(pt['measured_on']).lower() and 'body_rule' in pt, 'pace_targets.json lacks the measured_on lines')

# ---- 4 and 13. the inputs record is named for the film, carries its sha256 and the narration used; 6. stale voice
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'content' / '2026-01-01-case'
    for s_ in ('voice', 'visuals', 'audits'): (v / s_).mkdir(parents=True)
    script = '# t\n\n## Hook\n[x] It sold 5 dollars. It then fell.\n\n## Sources\n- none\n'
    (v / 'script.md').write_text(script)
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import prep_lines
    prep_lines.load_pron(None); lines = prep_lines.prep(script); json.dump(lines, open(v / 'voice/lines.json', 'w'))
    (v / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 1\nSPEC = []\n')
    json.dump([dict(p=r['p'], text=r['text'], say=r['say'], t0=i * 2.0, dur=2.0) for i, r in enumerate(lines)], open(v / 'voice/hook_sentences.json', 'w'))
    (v / 'voice/hook_durs.json').write_text(json.dumps({'durs': [4.0], 'lines': 2})); (v / 'voice/hook_words.json').write_text('[]'); (v / 'visuals/hook_page.py').write_text('x = 1\n')
    sr = 24000; sf.write(v / 'voice/hook_mix.wav', (0.2 * np.sin(2 * np.pi * 300 * np.arange(4 * sr) / sr)).astype('float32'), sr)
    vid = d / 'film.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=15:d=4', '-i', str(v / 'voice/hook_mix.wav'), '-shortest', '-c:a', 'aac', str(vid)], check=True, timeout=120)
    gate = lambda: run(ROOT / 'scripts/pre_albert.py', v, '--opening', vid, '--offline')[1]
    out = gate(); expect('MADE-FROM: no film.mp4.inputs.json' in out, f'a film with no record was not stopped:\n{out[-600:]}')
    other = d / 'some-newer-opening.mp4'; other.write_bytes(b'newer'); vc.write_record(other, v, 'opening', {'hook': v / 'voice/hook_mix.wav'})
    out = gate(); expect('MADE-FROM: no film.mp4.inputs.json' in out and 'was made from exactly' not in out, f"another film's record in the same folder was accepted:\n{out[-600:]}")
    rec = vc.write_record(vid, v, 'opening', {'hook': v / 'voice/hook_mix.wav'}); r = json.load(open(rec))
    expect(r['film'] == 'film.mp4' and r['film_sha256'] == vc.sha256(vid) and r['narration']['hook']['file'] == 'hook_mix.wav' and r['narration']['hook']['from'].startswith('the video folder') and r['narration']['hook']['sha256'], f'record lacks film name / sha256 / narration and where it came from: {r}')
    out = gate(); expect('MADE-FROM' not in out.replace('NOTE', '') .split('PRE-ALBERT')[0].split('FAIL MADE-FROM')[0] or 'FAIL MADE-FROM' not in out, f'a right record failed:\n{out[-700:]}')
    expect('was made from exactly' in out and 'narration used for the hook: hook_mix.wav' in out, f'the gate did not print the record and the narration:\n{out[-900:]}')
    r['film_sha256'] = '0' * 64; json.dump(r, open(rec, 'w')); out = gate(); expect('FAIL MADE-FROM' in out and 'describes another film' in out, f'a record with the wrong film sha256 passed:\n{out[-500:]}')
    r['film_sha256'] = vc.sha256(vid); r['film'] = 'other.mp4'; json.dump(r, open(rec, 'w')); out = gate(); expect('describes another film' in out, 'a record naming another film passed')
    vc.write_record(vid, v, 'opening', {'hook': v / 'voice/hook_mix.wav'}); (v / 'voice/hook_mix.wav').write_bytes((v / 'voice/hook_mix.wav').read_bytes() + b'\0')
    out = gate(); expect('MADE-FROM: voice/hook_mix.wav changed after the video was made' in out, f'a changed narration did not fail made-from:\n{out[-500:]}')
    rec = vc.write_record(vid, v, 'opening', {'hook': v / 'voice/hook_mix.wav'}); r = json.load(open(rec)); r.pop('voice_sound'); json.dump(r, open(rec, 'w')); out = gate(); expect('does not have the sound in force' in out, f'a film with the old voice sound passed:\n{out[-500:]}')
    # 13: no hook_mix: the hook.wav actually used is recorded
    (v / 'voice/hook.wav').write_bytes(b'plain'); (v / 'voice/hook_mix.wav').unlink(); ir = vc.input_record(v, 'opening'); expect('voice/hook.wav' in ir, f'the narration used (hook.wav, no hook_mix) is not in the record: {list(ir)}')
    # 6. stale voice: the script changes after voicing
    sf.write(v / 'voice/hook_mix.wav', (0.2 * np.sin(2 * np.pi * 300 * np.arange(4 * sr) / sr)).astype('float32'), sr)
    ok, line = vc.stale_line(v, 'hook', json.load(open(v / 'voice/hook_sentences.json'))); expect(ok, line)
    (v / 'script.md').write_text(script.replace('It then fell.', 'It then rose a lot. Then it fell. And rose.'))
    ok, line = vc.stale_line(v, 'hook', json.load(open(v / 'voice/hook_sentences.json')))
    expect(not ok and 'stale voice: ' in line and 'lines changed since voicing' in line and 'It then rose a lot' in line, f'a changed script was not reported as stale voice: {line}')
    expect(line.count(' | ') <= 2, 'more than the first three changed lines were named')
    ok, lines_ = vc.check(v, None, 'opening'); expect(not ok and any('stale voice' in l for l in lines_), f'voice_check.check did not FAIL on a stale voice: {lines_}')
print('\n'.join(fails) if fails else 'round-2 tests: all good'); sys.exit(1 if fails else 0)

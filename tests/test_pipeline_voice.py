"""Voice tools (review 05, 14 Dec 2026): prep_lines (H100, commas after numbers, a colon before a quote, per-video pronounce.json), voice_check
(narration against timings), assemble_joined on synthetic audio, launch_job's money rules. No network. Run: python3 tests/test_pipeline_voice.py"""
import json, os, pathlib, subprocess, sys, tempfile
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(*a, **k):
    p = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True, timeout=300, **k); return p.returncode, p.stdout + p.stderr
sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # ---- prep_lines
    v = d / 'v'; (v / 'voice').mkdir(parents=True)
    (v / 'script.md').write_text('# T\n\n## Hook\n[x] The H100, its new chip, cost 30000 dollars. The B200 followed. Huang said later: "We nearly died." Then came the NV1, a flop. See 3M and 401k.\n\n## Sources\n- none\n')
    rc, out = run(ROOT / 'pipeline/voice/prep_lines.py', v / 'script.md', v / 'voice/lines.json'); expect(rc == 0, out)
    rows = json.load(open(v / 'voice/lines.json')); say = ' '.join(r['say'] for r in rows)
    expect('Ha hundred' not in say and 'H one hundred, its new chip' in say, f'H100 / comma after a number: {say}')
    expect('B two hundred followed' in say, f'B200: {say}')
    expect('later: "We nearly died."' in ' '.join(r['text'] for r in rows) and len(rows) == 4, f'a colon before a quote must not split: {[r["text"] for r in rows]}')
    expect('NV one, a flop' in say, f'a comma after a number is dropped: {say}')
    expect('three M' in say and 'four hundred and one k' in say, f'3M / 401k: {say}')
    (v / 'voice/pronounce.json').write_text(json.dumps({'respell': {'Huang': 'Wong'}, 'after': {'NV one': 'N-V one'}}))
    rc, out = run(ROOT / 'pipeline/voice/prep_lines.py', v / 'script.md', v / 'voice/lines.json'); say = ' '.join(r['say'] for r in json.load(open(v / 'voice/lines.json')))
    expect('Wong' in say and 'N-V one, a flop' in say, f"the video's pronounce.json was not applied: {say}")
    (d / 'empty.md').write_text('# T\n\n## Notes\nnothing\n'); rc, out = run(ROOT / 'pipeline/voice/prep_lines.py', d / 'empty.md', d / 'x.json')
    expect(rc != 0 and 'no spoken paragraphs' in out, f'a script with nothing to voice exited 0: {out}')
    # shared code holds no NVIDIA names
    src = (ROOT / 'pipeline/voice/prep_lines.py').read_text()
    for w in ('NVone', 'RIVA', 'DGX', 'cuda-convnet', 'SGI'): expect(w not in src, f'shared prep_lines.py still holds the video-specific {w}')
    # ---- voice_check
    import voice_check as vc
    sr = 24000
    def tone(path, secs): sf.write(path, (0.3 * np.sin(2 * np.pi * 300 * np.arange(int(secs * sr)) / sr)).astype('float32'), sr)
    w = d / 'w'; (w / 'voice').mkdir(parents=True); (w / 'voice').mkdir(exist_ok=True)
    tone(w / 'voice/hook.wav', 10.0); tone(w / 'voice/body.wav', 20.0)
    json.dump([dict(p=0, t0=0, dur=4.0), dict(p=0, t0=4.0, dur=6.2)], open(w / 'voice/hook_sentences.json', 'w'))
    json.dump([dict(p=1, t0=0, dur=20.2)], open(w / 'voice/body_sentences.json', 'w'))
    json.dump({'durs': [4.0, 6.2]}, open(w / 'voice/hook_durs.json', 'w'))
    ok, lines = vc.check(w, None, 'render'); expect(not ok and sum('listed nowhere' in l for l in lines) == 2, f'a narration media.json does not list went into a full render: {lines}')
    json.dump({'files': {f'voice/{n}': {'sha256': vc.sha256(w / 'voice' / n)} for n in ('hook.wav', 'body.wav')}}, open(w / 'media.json', 'w'))      # a full render takes listed bytes only
    ok, lines = vc.check(w, None, 'render'); expect(ok, f'a matching narration failed: {lines}')
    json.dump([dict(p=1, t0=0, dur=34.6)], open(w / 'voice/body_sentences.json', 'w'))    # the pilot's case: the wav is 14 s shorter than its timings
    ok, lines = vc.check(w, None, 'render'); expect(not ok and any('body' in l and '-14.6' in l for l in lines), f'a 14.6 s drift was not caught: {lines}')
    rc, out = run(ROOT / 'pipeline/qa/voice_check.py', w, '--stage', 'render'); expect(rc == 1 and 'VOICE CHECK: FAIL' in out, f'voice_check.py exit code on a drift: {rc}')
    tone(w / 'voice/hook_mix.wav', 10.0); expect(vc.pick_narration(w, None, 'hook').name == 'hook_mix.wav', 'hook_mix.wav is not preferred over hook.wav')
    os.remove(w / 'voice/hook_mix.wav'); expect(vc.pick_narration(w, None, 'hook').name == 'hook.wav', 'hook.wav fallback')
    try: vc.media_folder(ROOT / 'content/_template/media.json'); fails.append('the template placeholder folder was accepted')
    except SystemExit as e: expect('placeholder' in str(e), str(e))
    # ---- assemble_joined on synthetic audio (words given by a stub instead of Whisper)
    import assemble_joined as aj
    def passage(path, parts):      # parts = [(speech_s, gap_s)]; returns the words as Whisper would give them
        chunks, words, t = [], [], 0.0
        for k, (sp, gp) in enumerate(parts):
            chunks.append((0.3 * np.sin(2 * np.pi * (200 + 40 * k) * np.arange(int(sp * sr)) / sr)).astype('float32')); chunks.append(np.zeros(int(gp * sr), np.float32))
            words.append((f' end{k}.', t + sp - 0.3, t + sp)); words.append((f' start{k + 1}', t + sp + gp, t + sp + gp + 0.3)); t += sp + gp
        sf.write(path, np.concatenate(chunks), sr); return words
    wa = passage(d / 'A.wav', [(2.0, 0.2), (1.5, 0.2), (1.0, 0.0)]); wb = passage(d / 'B.wav', [(2.5, 0.2), (1.0, 0.0)])
    rows_h = [dict(p=i, s=0, sec='Hook', vis='x', text=f'Line {i} end{i}.', say=f'Line {i} said end{i}.') for i in range(5)]
    stub = lambda a, sr_: wa if abs(len(a) / sr_ - len(np.concatenate([np.zeros(1)]))) >= 0 and len(a) / sr_ > 4.5 else wb
    recs, hookd, info = aj.assemble(rows_h, [0.15, 0.3, 0.3, 0.3, 0.0], [(str(d / 'A.wav'), 3, ['end0', 'end1']), (str(d / 'B.wav'), 2, ['end0'])], str(d / 'joined'), words_fn=stub, master=False)
    expect(len(recs) == 5 and all('say' in r for r in recs), 'assemble_joined did not record say for every sentence')
    expect(abs(sum(hookd) - recs[-1]['t0'] - recs[-1]['dur']) < 5e-3 and recs[0]['t0'] == 0, 'assemble_joined timings do not chain')
    expect(abs(info[2]['gap_after'] - 0.3) < 1e-6, f'the join gap by meaning was not used: {info[2]}')
    hd = json.load(open(d / 'joined/hook_durs.json')); expect(len(hd['durs']) == 5 and len(hd['pdurs']) == 5, 'hook_durs.json durs / pdurs')
    try: aj.assemble(rows_h, [0.1] * 5, [(str(d / 'A.wav'), 3, None)], str(d / 'j2'), words_fn=stub, master=False); fails.append('passages that do not cover the hook were accepted')
    except SystemExit as e: expect('hook has 5' in str(e), str(e))
    # ---- launch_job money rules
    import launch_job as lj
    c = lj.costs(139, 1, 5400, 4); expect(abs(c['worst_job'] - 0.60) < 1e-9 and abs(c['worst_round'] - 2.40) < 1e-9, f'worst case wrong: {c}')
    cb = lj.costs(139, 1, 7200, 4)      # $3.20: above the $3 limit (19 Dec 2026; a $2.40 round now goes ahead, tests/test_pipeline_launch.py)
    expect('REFUSED' in (lj.check_money(cb, '', 7200, 'zz-no-such-video', rows=[]) or ''), 'a $3.20 round was not refused without a recorded approval (the recorded-approval rules are in tests/test_pipeline_launch.py)')
    c2 = lj.costs(20, 1, 1800, 1); expect(lj.check_money(c2, '', 1800, 'zz-no-such-video', rows=[]) is None, f'a $0.20 job was refused: {c2}')
    (d / 'e.json').write_text('[]'); rc, out = run(ROOT / 'pipeline/voice/launch_job.py', 'p', d / 'e.json'); expect(rc != 0 and 'no sentences' in out, f'an empty lines file was not refused: {out}')
    (d / 'ph.json').write_text(json.dumps([dict(p=0, say='<the spoken line>')])); rc, out = run(ROOT / 'pipeline/voice/launch_job.py', 'p', d / 'ph.json'); expect(rc != 0 and 'placeholder' in out, f'a placeholder lines file was not refused: {out}')
    (d / 'vid/voice').mkdir(parents=True); okj = d / 'vid/voice/ok.json'   # the status page must sit in the video's own folder (review C 15)
    okj.write_text(json.dumps([dict(p=0, sec='Hook', say='A real line.')] * 3 + [dict(p=1, sec='Chapter 1', say='A body line.')] * 7))
    st = d / 'vid/status.md'; stat = lambda g4, op: '## 4. Script cold review (gate 4)\n- [' + g4 + '] fresh review\n\n## 4b. Opening (hook only)\n- [' + op + '] **Albert approved the opening** (date)\n'
    L = ROOT / 'pipeline/voice/launch_job.py'
    st.write_text(stat(' ', ' ')); rc, out = run(L, 'p', okj, '--status', st, '--hook-only'); expect(rc != 0 and 'gate 4' in out, f'a hook job with gate 4 open was not refused: {out}')
    st.write_text(stat('x', ' ')); rc, out = run(L, 'p', okj, '--status', st, '--timeout', '1800'); expect(rc != 0 and 'approved the opening' in out, f'a body job before the opening was approved was not refused: {out}')
    rc, out = run(L, 'p', okj, '--status', st, '--hook-only', '--timeout', '1800'); expect(rc == 0 and '3 lines' in out, f'--hook-only after gate 4 should voice only the 3 hook rows: {out}')
    st.write_text(stat('x', 'x')); rc, out = run(L, 'p', okj, '--status', st, '--timeout', '14400')   # 19 Dec 2026: the run limit is $3, so the 4 x 90 min round ($2.40) now goes ahead; 4 x 4 h ($6.40) must not
    expect(rc != 0 and 'REFUSED' in out and 'whole voice round' in out, f'a round over the $3 limit (4 x 4 h) was not refused: {out}')
    rc, out = run(L, 'p', okj, '--status', st, '--timeout', '1800'); expect(rc == 0 and 'dry run' in out, f'a cheap dry run failed: {out}')
    lj.log_cost('test job', 0.2, '', 'Albert: ok', path=d / 'costs.csv'); lj.log_cost('test job ACTUAL', '', 0.11, 'actual', path=d / 'costs.csv')      # a path argument, never an environment variable (G14)
    rowsc = (d / 'costs.csv').read_text().strip().splitlines(); expect(rowsc[0].startswith('utc,branch') and len(rowsc) == 3 and rowsc[1].split(',')[-3] == '0.20' and rowsc[2].split(',')[-2] == '0.11', f'cost rows: {rowsc}')
print('\n'.join(fails) if fails else 'voice tools test: all good'); sys.exit(1 if fails else 0)

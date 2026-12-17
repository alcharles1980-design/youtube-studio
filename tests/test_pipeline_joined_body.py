"""Joined-passage BODY (15 Dec 2026): assemble_joined.py body on a fake job output (3 passages of 2, 1 and 3 sentences, numpy tones, fake word times).
No network, no Whisper. Run: python3 tests/test_pipeline_joined_body.py"""
import json, pathlib, sys, tempfile
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import assemble_joined as aj
fails = []
def expect(c, m):
    if not c: fails.append(m)
SR = 24000
SENT = [  # (p, sec, text): hook row first, then 6 body sentences in 3 passages (2, 1, 3)
    (0, 'Hook', 'Hook line one.'),
    (1, 'Story', 'Alpha starts here today now.'), (1, 'Story', 'Bravo follows right after it.'),
    (2, 'Story', 'Charlie stands alone here today?'),
    (3, 'Close', 'Delta opens the last part.'), (3, 'Close', 'Echo comes second.'), (3, 'Close', 'Foxtrot ends it all now.')]
PASS = [2, 1, 3]; TONE = 0.7; PAUSE = 0.40; LEAD = 0.3   # tone seconds per sentence, the voice's own pause, silence before the first word
def clip(path, n):
    parts = [np.zeros(int(LEAD * SR), np.float32)]; words = []; t = LEAD
    for j in range(n):
        f = 200 + 50 * j
        parts.append((0.3 * np.sin(2 * np.pi * f * np.arange(int(TONE * SR)) / SR)).astype(np.float32)); words += [(f' w{j}a', t, t + TONE / 2), (f' end{j}', t + TONE / 2, t + TONE)]
        t += TONE
        if j < n - 1: parts.append(np.zeros(int(PAUSE * SR), np.float32)); t += PAUSE
    parts.append(np.zeros(int(0.3 * SR), np.float32)); sf.write(path, np.concatenate(parts), SR); return words
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'v/voice').mkdir(parents=True); (d / 'v/visuals').mkdir(); (d / 'v/visuals/spec.py').write_text('HOOK_PARAGRAPHS = 1\n')
    rows = []
    for i, (p, sec, text) in enumerate(SENT):
        # 'say' ends in 'endJ' = the word the fake Whisper hears closing sentence J of its passage
        rows.append(dict(p=p, s=0, sec=sec, vis='v', text=text, say=text.rstrip('.?') + ' endX'))
    # the last word of each sentence's say must match the fake transcript: end0 / end1 by position in the passage
    pos = [None, 0, 1, 0, 0, 1, 2]
    for r, k in zip(rows, pos):
        if k is not None: r['say'] = r['text'].rstrip('.?') + f' end{k}'
    json.dump(rows, open(d / 'v/voice/lines.json', 'w'))
    jr, k0 = [], 1
    for n in PASS:
        jr.append(dict(p=rows[k0]['p'], say=' '.join(rows[k0 + j]['say'] for j in range(n)), idx=list(range(k0, k0 + n)), text=' '.join(rows[k0 + j]['text'] for j in range(n)), sec=rows[k0]['sec'])); k0 += n
    json.dump(jr, open(d / 'v/voice/body_joined_lines.json', 'w'))
    (d / 'wav').mkdir(); words = {}
    for k, n in enumerate(PASS): words[k] = clip(d / f'wav/{k:03d}.wav', n)
    calls = iter(range(10)); order = [k for k, n in enumerate(PASS) if n > 1]
    def fake_words(a, sr):   # called once per multi-sentence passage, in order
        return words[order[next(calls)]]
    out = d / 'out'
    aj.main_body([str(d / 'v/voice/body_joined_lines.json'), str(d / 'v/voice/lines.json'), str(d / 'wav'), str(out)], words_fn=fake_words)
    for f in ('body.wav', 'body_raw.wav', 'body_sentences.json', 'body_joins.json', 'body_passages.json'): expect((out / f).exists(), f'{f} was not written')
    recs = json.load(open(out / 'body_sentences.json'))
    expect(len(recs) == 6, f'6 body sentences expected, got {len(recs)}')
    expect(recs[0]['t0'] == 0.0, f"body time starts at 0 (voice time), got {recs[0]['t0']}")
    expect([r['text'] for r in recs] == [x[2] for x in SENT[1:]], 'text / order of the sentences')
    expect(all('say' in r and r['say'].endswith(f'end{k}') for r, k in zip(recs, pos[1:])), 'say not recorded per sentence')
    expect(all(abs(recs[i]['t0'] + recs[i]['dur'] - recs[i + 1]['t0']) < 2e-3 for i in range(5)), 'sentences are not contiguous')
    # sentence 1 inside passage 0: speech ~0.7 s, kept own pause 0.40 (inside 0.30-0.50); the gap after the passage = assemble.py's rule
    expect(abs(recs[0]['dur'] - (TONE + 0.04 + PAUSE)) < 0.12, f"inside-passage sentence 0 duration {recs[0]['dur']}")
    info = json.load(open(out / 'body_joins.json'))
    expect('own pause' in info[0]['how'] and 'passages joined' in info[1]['how'] and 'end' == info[5]['how'], f"joins: {[x['how'] for x in info]}")
    rb = aj.body_gap([dict(r) for r in rows[1:]], 1); expect(abs(info[1]['gap_after'] - rb) < 0.002 and abs(rb - 0.75) < 1e-9, f'gap after the paragraph end {info[1]["gap_after"]} vs {rb}')
    expect(abs(info[2]['gap_after'] - (0.30 + 0.15 + 0.15 + 0.30 + 0.75)) < 0.002, f"? + short + paragraph + section turn gap {info[2]['gap_after']}")
    total = sum(r['dur'] for r in recs); n_samples = len(sf.read(out / 'body_raw.wav')[0]) / SR
    expect(abs(total - n_samples) < 0.01, f'body_raw length {n_samples} vs timings {total}')
    m = sf.info(out / 'body.wav'); expect(abs(m.duration - total) < 0.5 and m.samplerate == 48000, f'mastered body {m.duration} vs {total}')
    # voice_check accepts the files (length vs timings)
    import voice_check as vc
    expect(abs(vc.sentences_end(out / 'body_sentences.json') - total) < 0.01, 'voice_check.sentences_end disagrees with the timings')
    # a lines file whose passages skip a line is refused
    bad = json.loads(json.dumps(jr)); bad[1]['idx'] = [4]; json.dump(bad, open(d / 'bad.json', 'w'))
    try: aj.main_body([str(d / 'bad.json'), str(d / 'v/voice/lines.json'), str(d / 'wav'), str(d / 'o2')], words_fn=fake_words); expect(False, 'bad idx accepted')
    except SystemExit as e: expect('idx' in str(e), f'bad idx message: {e}')
print('FAIL' if fails else 'PASS', *fails, sep='\n  ' if fails else ' ')
if fails: sys.exit(1)

# 16 Dec 2026: a sentence-end name the transcript spells differently ("Priem" heard as "Priam") still cuts in the right place
import importlib.util as _u, numpy as _np
_s = _u.spec_from_file_location('aj', str(ROOT / 'pipeline/voice/assemble_joined.py')); _aj = _u.module_from_spec(_s); _s.loader.exec_module(_aj)
_sr = 16000; _a = _np.concatenate([_np.sin(_np.arange(_sr) / 5.0) * .3, _np.zeros(_sr // 2), _np.sin(_np.arange(_sr) / 5.0) * .3]).astype('float32')
_ws = [('Curtis', .2, .5), ('Priam.', .6, .95), ('Huang', 1.55, 1.9), ('lived', 2.0, 2.3)]
_c = _aj.cut_points(_a, _sr, _ws, ['priem'])
if not (len(_c) == 1 and .9 <= _c[0][0] <= 1.55): print('FAIL: a close spelling of the end word did not cut between the sentences:', _c); sys.exit(1)
print('close spelling of a sentence-end name: cut found')
# 16 Dec 2026: a year said as words ("nineteen ninety-five") that the transcript writes as digits
_ws2 = [('May', .2, .5), ('1995.', .6, .95), ('NVIDIA', 1.55, 1.9), ('built', 2.0, 2.3)]
_c2 = _aj.cut_points(_a, _sr, _ws2, [('ninetyfive', '1995')])
if not (len(_c2) == 1 and .9 <= _c2[0][0] <= 1.55): print('FAIL: the written form of the end word was not used:', _c2); sys.exit(1)
print('written form of a sentence-end number: cut found')
# 16 Dec 2026: two words heard as one, spelt the US way ("data centre" heard as "datacenter")
_ws3 = [('the', .2, .5), ('datacenter.', .6, .95), ('In', 1.55, 1.9), ('the', 2.0, 2.3)]
_c3 = _aj.cut_points(_a, _sr, _ws3, [('centre', 'datacentre')])
if not (len(_c3) == 1 and .9 <= _c3[0][0] <= 1.55): print('FAIL: two words heard as one were not matched:', _c3); sys.exit(1)
print('two words heard as one: cut found')
# 16 Dec 2026: one word heard as two ("year-end" heard as "year -end")
_ws4 = [('last', .2, .4), ('year', .45, .7), ('-end.', .72, .95), ('Next', 1.55, 1.9), ('came', 2.0, 2.3)]
_c4 = _aj.cut_points(_a, _sr, _ws4, [('yearend', 'lastyearend')])
if not (len(_c4) == 1 and .9 <= _c4[0][0] <= 1.55): print('FAIL: one word heard as two was not matched:', _c4); sys.exit(1)
print('one word heard as two: cut found')
# 16 Dec 2026: no spelling matches ("billion dollars" heard as "$13.5 billion"): cut by word count at the clearest pause
_ws5 = [('sales', .1, .3), ('were', .32, .5), ('$13.5', .52, .75), ('billion.', .77, .95), ('Next', 1.55, 1.9), ('came', 2.0, 2.3)]
_c5 = _aj.cut_points(_a, _sr, _ws5, [('dollars', 'billiondollars')], [5, 2])
if not (len(_c5) == 1 and .9 <= _c5[0][0] <= 1.55): print('FAIL: the word-count fallback did not cut at the pause:', _c5); sys.exit(1)
print('word-count fallback: cut found')
# 16 Dec 2026: the end word also appears earlier in the sentence ("six years to ... the same years."): the right one, not the first
_ws6 = [('the', .05, .1), ('six', .12, .2), ('years', .22, .3), ('to', .32, .38), ('January', .4, .5), ('2012', .52, .6), ('the', .62, .66), ('same', .68, .75), ('years.', .77, .95), ('Divide', 1.55, 1.9), ('one', 2.0, 2.3)]
_c6 = _aj.cut_points(_a, _sr, _ws6, [('years',)], [9, 2])
if not (len(_c6) == 1 and .9 <= _c6[0][0] <= 1.55): print('FAIL: a repeated end word cut at its first appearance:', _c6); sys.exit(1)
print('repeated end word: the right one')


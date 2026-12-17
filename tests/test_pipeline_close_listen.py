"""Dates and names must be HEARD in their spoken form, and the body's listen-back must be saved (17 Dec 2026, NVIDIA v2 fix;
channel/PILOT_LESSONS.md rows 78-79, flaw V14; it also locks PILOT_LESSONS 77, "CUDA" heard as "cootie"). Run: python3 tests/test_pipeline_close_listen.py
1. pipeline/voice/spoken_forms.py: Whisper small's "22 January 1999" does NOT prove "the twenty-second of January"; medium.en's "the 22nd of
   January" does; "cootie" for CUDA is missing the name; a month with a year only expects nothing.
2. pick_takes.py's rule (spoken_forms.prefer): the takes heard saying the form are kept; when none is, all stay and the line is marked
   (passage 57 on 17 Dec: the pick was heard "cootie" while other takes said CUDA). pick_takes.py calls it on its close-heard text.
3. pipeline/qa/listen_check.py: --close is a mode (medium.en, the date / name sentences only); every report carries a Stamp of the
   sentences file by content; read_stamp reads it back.
4. pipeline/qa/contract_check.py LISTEN-BODY (stage render): FAIL with no saved report, FAIL with a report stamped on other timings,
   PASS with both saved and current, WARN on a FORM? left in the close report; a splitter v1 video is a PASS note.
Without spoken_forms.missing() the first block fails; without prefer() the second; without check_listen_body() the fourth (no LISTEN-BODY line)."""
import inspect, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import spoken_forms as sf, listen_check, contract_check
fails = []
def expect(c, m):
    if not c: fails.append(m)

NAMES = {'NVIDIA', 'CUDA', 'GeForce'}
T = 'Its shares began trading on 22 January 1999, and later that year came the GeForce 256.'
# 1. what small writes cannot prove the date; what medium writes can
expect(sf.missing(T, 'Its shares began trading on 22 January 1999, and later that year came the GeForce 256.', NAMES) == ['date: the 22nd of January'],
       'Whisper small\'s "22 January" was taken as proof of "the twenty-second of January"')
expect(sf.missing(T, 'Its shares began trading on the 22nd of January 1999 and later that year came the GeForce 256', NAMES) == [], 'medium.en\'s "the 22nd of January" was not accepted')
expect(sf.missing(T, 'its shares began trading on the twenty-second of January 1999 and later that year came the GeForce 256', NAMES) == [], '"twenty-second of January" in words was not accepted')
expect(sf.missing('It ends on 31 January 2027.', 'It ends on thirty one January 2027.', NAMES) == ['date: the 31st of January'], '"thirty one January" (Albert\'s "said as thirty one") was accepted')
expect(sf.missing('On January 22, it rose.', 'On January the 22nd, it rose.', NAMES) == [], '"January the 22nd" was not accepted')
expect(sf.missing('NVIDIA built CUDA in 2006.', 'Nvidia built cootie in 2006.', NAMES) == ['name: CUDA'], '"cootie" for CUDA was not caught')
expect(sf.missing("NVIDIA's chips sold.", 'Nvidia\'s chips sold.', NAMES) == [], 'a possessive name heard in another case was flagged')
expect(sf.missing('It filed with the US regulator and built the DGX-1.', 'It filed with the U.S. regulator and built the DG-X1.', NAMES | {'US', 'DGX'}) == [], '"U.S." or "DG-X1" (spelling, not saying) was flagged')
expect(sf.expected('In January 2012 it grew.', NAMES) == [], 'a month with a year only expected a date form')
expect(sf.ordinal_words(23) == 'twenty-third' and sf.ordinal_words(9) == 'ninth' and sf.ordinal_words(31) == 'thirty-first', 'ordinal words wrong')

# 2. pick_takes' preference
cands = [dict(id='a', heard_close='NVIDIA built cootie in 2006.'), dict(id='b', heard_close='NVIDIA built CUDA in 2006.')]
kept, why = sf.prefer(cands, 'NVIDIA built CUDA in 2006.', NAMES, key='heard_close')
expect([c['id'] for c in kept] == ['b'] and why is None, f'prefer kept {[c["id"] for c in kept]} (the "cootie" take must go when a CUDA take exists)')
kept, why = sf.prefer(cands[:1], 'NVIDIA built CUDA in 2006.', NAMES, key='heard_close')
expect(len(kept) == 1 and why == ['name: CUDA'], 'with no take heard saying CUDA the line was not marked for a close listen')
kept, why = sf.prefer(cands, 'It grew fast.', NAMES, key='heard_close')
expect(len(kept) == 2 and why is None, 'a line with no date or name lost takes')
src = (ROOT / 'pipeline/voice/pick_takes.py').read_text()
expect('spoken_forms.prefer(' in src and "key='heard_close'" in src and 'medium.en' in src, 'pick_takes.py does not prefer takes heard (by medium.en) saying the date or name')

# 3. listen_check: --close mode and the stamp
expect(callable(getattr(listen_check, 'close_main', None)) and listen_check.CLOSE_MODEL == 'medium.en', 'listen_check.py has no --close mode on medium.en')
expect("'--close'" in (ROOT / 'pipeline/qa/listen_check.py').read_text(), 'listen_check.py does not take --close')
with tempfile.TemporaryDirectory() as d:
    sj = pathlib.Path(d) / 'body_sentences.json'; sj.write_text(json.dumps([dict(text=T, t0=0, dur=3)]))
    st = listen_check.stamp(str(sj), 'medium.en', 'close'); rs = listen_check.read_stamp('# title\n\n' + st + '\n')
    expect(rs and rs['sha'] == listen_check.sha16(sj) and rs['mode'] == 'close' and rs['model'] == 'medium.en', f'the stamp does not read back: {st!r} -> {rs}')
    expect(listen_check.read_stamp('# an old report\n- 1:00 ...') is None, 'a report with no stamp was read as stamped')

# 4. contract_check LISTEN-BODY
def run(v):
    out = []; contract_check.check_listen_body(v, lambda l, m: out.append((l, m))); return out
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / '2026-12-30-test'; (v / 'voice').mkdir(parents=True); (v / 'audits').mkdir()
    bs = v / 'voice/body_sentences.json'; bs.write_text(json.dumps([dict(text='NVIDIA listed on 22 January 1999.', t0=0, dur=3), dict(text='It grew.', t0=3, dur=1)]))
    o = run(v); expect(sum(l == 'FAIL' for l, _ in o) == 2 and all('LISTEN-BODY' in m for _, m in o), f'no saved listen-back did not FAIL twice: {o}')
    (v / 'audits/2026-12-17_listen_body.md').write_text('# Listen-back check\n\nStamp: sentences body_sentences.json sha256 0000000000000000; model small.en; mode full\n')
    o = run(v); expect(any(l == 'FAIL' and 'other timings' in m for l, m in o), f'a report stamped on other timings was accepted: {o}')
    sha = listen_check.sha16(bs)
    (v / 'audits/2026-12-17_listen_body.md').write_text(f'# Listen-back check\n\nStamp: sentences body_sentences.json sha256 {sha}; model small.en; mode full\n')
    (v / 'audits/2026-12-17_listen_close.md').write_text(f'# Close listen\n\nStamp: sentences body_sentences.json sha256 {sha}; model medium.en; mode close\n\n- 0:00.0 OK\n')
    o = run(v); expect([l for l, _ in o] == ['PASS', 'PASS'], f'both reports saved and current did not PASS: {o}')
    (v / 'audits/2026-12-17_listen_close.md').write_text(f'# Close listen\n\nStamp: sentences body_sentences.json sha256 {sha}; model medium.en; mode close\n\n- 0:00.0 FORM? date: the 22nd of January\n')
    o = run(v); expect(any(l == 'WARN' and 'FORM?' in m for l, m in o), f'a FORM? left in the close report was not a WARN: {o}')
    (v / 'voice/pronounce.json').write_text('{"splitter": "v1"}')
    o = run(v); expect([l for l, _ in o] == ['PASS'] and 'splitter v1' in o[0][1], f'a splitter v1 video was not a PASS note: {o}')
expect('check_listen_body(v, add)' in inspect.getsource(contract_check.main), 'contract_check main() does not run LISTEN-BODY at the render stage')
print('\n'.join(fails) if fails else 'close listen and saved listen-back test (PILOT_LESSONS 78-79): all good'); sys.exit(1 if fails else 0)

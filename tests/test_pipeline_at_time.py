"""Albert's times are VIDEO times (17 Dec 2026; channel/PILOT_LESSONS.md row 81). Run: python3 tests/test_pipeline_at_time.py
pipeline/qa/at_time.py maps a video time to the sentence playing: the hook's sentences first, then body_sentences.json shifted by the hook's
length. voice/sentences.json alone restarts at 0 for the body (voice time), so reading it lands one hook-length early.
On video 2 (17 Dec 2026, by hand) his "2 mins 46 second - 22nd jan" mapped to the 22 January sentence and "12:50" to the 31 January one; the
test uses a made-up folder so a later re-voice cannot break it.
Without the hook shift (body t0 read as video time) the first block fails."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import at_time
fails = []
def expect(c, m):
    if not c: fails.append(m)

expect(at_time.seconds('2:46') == 166 and at_time.seconds('1:02:03') == 3723 and at_time.seconds('75') == 75, 'time parsing wrong')
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d); (v / 'voice').mkdir()
    (v / 'voice/hook_durs.json').write_text(json.dumps(dict(durs=[10.0, 15.0])))
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(text='Hook one.', t0=0, dur=9, sec='Hook'), dict(text='Hook two.', t0=10, dur=14, sec='Hook')]))
    (v / 'voice/body_sentences.json').write_text(json.dumps([dict(text='Body one.', t0=0, dur=5, sec='C1'), dict(text='Body two.', t0=5, dur=5, sec='C1')]))
    for t, want in [(3, 'Hook one.'), (12, 'Hook two.'), (26, 'Body one.'), (31, 'Body two.'), (6, 'Hook one.')]:
        got = at_time.at(v, t)[1]['text']
        expect(got == want, f'video time {t} s -> {got!r}, want {want!r} (body rows start after the 25 s hook)')
print('\n'.join(fails) if fails else 'video time to sentence test (PILOT_LESSONS 81): all good'); sys.exit(1 if fails else 0)

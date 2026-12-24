"""The monotony gate (pipeline/qa/monotony_gate.py): a flat narration fails with the flat times listed, a varied one passes, and anything
it cannot measure is exit 2, never a pass. Synthetic audio is made here; the numbers of the three real narrations are in
tests/fixtures/monotony/real.json. Run: python3 tests/test_monotony_gate.py"""
import contextlib, hashlib, io, json, pathlib, shutil, sys, tempfile

import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import monotony_gate as g

SR = 16000
TMP = pathlib.Path(tempfile.mkdtemp(prefix='monotony-'))


def voice(name, sentences):
    """sentences: (pitch offset st, speech s, pause s, letters, gain, glide st) -> (wav, sentences.json). A buzzy tone, like a voiced sound."""
    rng = np.random.default_rng(1)
    parts, rows, t = [], [], 0.0
    for st, d, pause, letters, gain, glide in sentences:
        n = int(d * SR)
        f = 140 * 2 ** ((st + np.linspace(-glide, glide, n)) / 12)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = gain * 0.15 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph))
        parts += [y, np.zeros(int(pause * SR))]
        rows.append({'t0': round(t, 4), 'dur': round((n + int(pause * SR)) / SR, 4), 'text': 'a' * letters})
        t += (n + int(pause * SR)) / SR
    y = np.concatenate(parts); y = y + rng.normal(0, 1e-4, len(y))
    wav, js = TMP / f'{name}.wav', TMP / f'{name}.json'
    sf.write(wav, y.astype('float32'), SR); js.write_text(json.dumps(rows))
    return wav, js


FLAT = [(0.0, 3.0, 0.35, 42, 1.0, 0.0)] * 14
# the failure Albert heard: pitch moves inside every sentence, but each sentence sounds like the one before
SAME = [(0.0, 3.0, 0.35, 42, 1.0, 6.0)] * 14
VARIED = [(st, 3.0, p, n, a, 6.0) for st, p, n, a in zip(
    [0, 3, -2, 1, -3, 2, -1, 3, -3, 0, 2, -2, 3, -1], [.35, .9, .3, .4, .9, .3, .5, .35, .9, .3, .4, .35, .3, .3],
    [42, 52, 38, 46, 36, 50, 40, 54, 38, 48, 36, 50, 42, 46], [1, 1.3, .8, 1.1, .75, 1.25, .9, 1.3, .8, 1, 1.2, .8, 1.25, .9])]


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): code = g.main([str(a) for a in args])
    return code, out.getvalue()


def test_flat_fails_and_says_where():
    for name, spec in (('flat', FLAT), ('same', SAME)):
        wav, js = voice(name, spec)
        out_json = TMP / f'{name}_res.json'
        code, out = run(wav, js, '--json', out_json)
        assert code == 1, (name, code, out)
        res = json.loads(out_json.read_text())
        assert res['metrics']['flat_runs'] == 1 and res['stretches'][0]['sentences'] == [1, 14], res['stretches']
        assert '0:00.0 to 0:46.' in out and 'sentences 1-14' in out, out


def test_varied_passes():
    wav, js = voice('varied', VARIED)
    code, out = run(wav, js, '--out', TMP / 'varied.md')
    assert code == 0, out
    assert (TMP / 'varied.md').read_text() == out and '\nVerdict: PASS\n' in out


def test_offset_moves_listed_times():
    wav, js = voice('flat', FLAT)
    assert '1:00.0 to 1:46.' in run(wav, js, '--offset', 60)[1]


def test_nothing_measurable_is_exit_2():
    wav, js = voice('varied', VARIED)
    (TMP / 'corrupt.wav').write_bytes(b'RIFF\x00\x00not audio')
    sf.write(TMP / 'silent.wav', np.zeros(int(sf.info(wav).duration * SR), 'float32'), SR)
    (TMP / 'bad.json').write_text('{"half": ')
    sf.write(TMP / 'faint.wav', sf.read(wav)[0] * 0.003, SR, subtype='FLOAT')      # a real voice, far too quiet to be a narration
    short_w, short_j = voice('short', VARIED[:6])
    long_rows = json.loads(js.read_text()) + [{'t0': 60.0, 'dur': 9.0, 'text': 'more'}]
    (TMP / 'other_take.json').write_text(json.dumps(long_rows))
    (TMP / 'no_dur.json').write_text(json.dumps([{'t0': 0}]))
    (TMP / 'cfg_bad.json').write_text('{}')
    for args in ([TMP / 'silent.wav', js], [TMP / 'faint.wav', js], [TMP / 'corrupt.wav', js], [TMP / 'gone.wav', js], [wav, TMP / 'gone.json'], [wav, TMP / 'bad.json'],
                 [wav, TMP / 'no_dur.json'], [wav, TMP / 'other_take.json'], [short_w, short_j], [wav, js, '--config', TMP / 'cfg_bad.json'],
                 [wav, js, '--config', TMP / 'gone_cfg.json']):
        code, out = run(*args)
        assert code == 2 and 'COULD NOT MEASURE' in out, (args, code, out)


def test_a_failed_run_leaves_no_older_report():
    wav, js = voice('varied', VARIED)
    rep = TMP / 'old_report.md'
    assert run(wav, js, '--out', rep)[0] == 0 and rep.exists()
    assert run(TMP / 'gone.wav', js, '--out', rep)[0] == 2 and not rep.exists()


def test_a_missing_package_is_exit_2_and_out_never_removes_another_file():
    wav, js = voice('varied', VARIED)
    real = sys.modules.get('soundfile')
    sys.modules['soundfile'] = None
    try: code, out = run(wav, js)
    finally: sys.modules['soundfile'] = real
    assert code == 2 and 'COULD NOT MEASURE' in out, out
    assert run(wav, js, '--out', js)[0] == 2 and js.exists()


def test_measure_mode_writes_no_report():
    wav, js = voice('flat', FLAT)
    code, _ = run(wav, js, '--measure', '--out', TMP / 'measure.md')
    assert code == 0 and not (TMP / 'measure.md').exists()


WORDS = 'that one is fine, keep the calm reading for this video'


def corrections(tmp):
    f = tmp / 'CORRECTIONS.md'
    f.write_text(f"# C\n\n## Albert's exact words\n- 2027-01-01 \"{WORDS}\"\n\n## Not from Albert\n- \"an agent thinks flat narration is perfectly good here\"\n")
    return f


def test_only_his_recorded_words_accept_a_flat_narration():
    wav, js = voice('flat', FLAT)
    words = corrections(TMP); ex = TMP / 'ex.json'
    good = {'wav_sha256': g.sha256(wav), 'albert_words': WORDS, 'reason': 'he listened to this file and kept it'}
    old = g.ROOT
    g.ROOT = TMP / 'repo'; (g.ROOT / 'memory').mkdir(parents=True, exist_ok=True); shutil.copy(words, g.ROOT / 'memory/CORRECTIONS.md')
    try:
        ex.write_text(json.dumps([good]))
        code, out = run(wav, js, '--exceptions', ex)
        assert code == 0 and 'Verdict: ACCEPTED' in out, out
        for bad in (dict(good, wav_sha256='0' * 64), dict(good, albert_words='the builder says this is good enough'),
                    dict(good, albert_words='an agent thinks flat narration is perfectly good here'), dict(good, albert_words='keep'), dict(good, reason='')):
            ex.write_text(json.dumps([bad]))
            code, out = run(wav, js, '--exceptions', ex)
            assert code == 1 and 'exception not used' in out, (bad, out)
        for text in ('{', '{"a": 1}'):
            ex.write_text(text); assert run(wav, js, '--exceptions', ex)[0] == 1
        ex.write_text(json.dumps([good])); (g.ROOT / 'memory/CORRECTIONS.md').unlink()
        assert run(wav, js, '--exceptions', ex)[0] == 1
    finally: g.ROOT = old


def video(name, spec):
    v = TMP / 'content' / name
    shutil.rmtree(v, ignore_errors=True); (v / 'voice').mkdir(parents=True); (v / 'audits').mkdir()
    wav, js = voice(name, spec)
    shutil.copy(wav, v / 'voice/body.wav'); shutil.copy(js, v / 'voice/body_sentences.json')
    return v


def measured(v, *extra):
    return run(v / 'voice/body.wav', v / 'voice/body_sentences.json', '--out', v / 'audits/2027-01-01_monotony_body.md', *extra)[0]


def test_voice_stage_wants_a_current_measurement():
    v = video('vid', VARIED)
    level, msg = g.check_saved(v)
    assert level == 'FAIL' and 'has not been measured' in msg and 'monotony_gate.py' in msg, msg
    assert measured(v) == 0 and g.check_saved(v)[0] == 'PASS', g.check_saved(v)
    # a new voicing (same timings), new timings, or new thresholds: the saved report is stale
    (v / 'voice/body.wav').write_bytes(voice('flat', FLAT)[0].read_bytes())
    assert g.check_saved(v)[0] == 'FAIL'
    (v / 'voice/body.wav').unlink()
    assert g.check_saved(v)[0] == 'PASS'                       # the audio is not in git: timings and thresholds still bind the report
    bs = v / 'voice/body_sentences.json'; bs.write_text(bs.read_text() + '\n')
    assert g.check_saved(v)[0] == 'FAIL'
    v = video('vid', VARIED); measured(v)
    cfg = TMP / 'cfg_new.json'; cfg.write_text(g.CONFIG.read_text() + '\n')
    assert g.check_saved(v, config=cfg)[0] == 'FAIL'
    assert g.check_saved(v, config=TMP / 'gone_cfg.json')[0] == 'FAIL'
    (v / 'audits/2027-01-01_monotony_body.md').write_text('Verdict: PASS\n')
    assert g.check_saved(v)[0] == 'FAIL'                       # typed by hand: no stamp
    (v / 'voice/body_sentences.json').unlink()
    assert g.check_saved(v)[0] == 'WARN'


def test_voice_stage_on_a_flat_narration():
    v = video('vid2', FLAT)
    assert measured(v) == 1
    level, msg = g.check_saved(v)
    assert level == 'WARN' and 'provisional' in msg, msg       # until Albert confirms the thresholds
    rep = v / 'audits/2027-01-01_monotony_body.md'
    rep.write_text(rep.read_text().replace('Verdict: FLAT', 'Verdict: PASS'))
    assert g.check_saved(v)[0] == 'WARN'                       # the numbers are judged again, not the verdict line
    confirmed = TMP / 'cfg_confirmed.json'
    confirmed.write_text(json.dumps(dict(json.loads(g.CONFIG.read_text()), confirmed_by_owner='his words')))
    assert measured(v, '--config', confirmed) == 1 and g.check_saved(v, config=confirmed)[0] == 'FAIL'
    rep.write_text(rep.read_text().split('| measure')[0])
    assert g.check_saved(v, config=confirmed)[0] == 'FAIL'     # a report cut short


def test_the_three_real_narrations():
    cfg = g.load_config()
    real = json.loads((ROOT / 'tests/fixtures/monotony/real.json').read_text())
    failed = {k: {f.split()[0] for f in g.judge(v['metrics'], cfg)} for k, v in real.items()}
    # SpaceX v4: Albert called it too monotone. It must fail on pitch, pace, loudness and pauses, and name its flat places
    assert {'pitch_level_sd_st', 'pitch_step_median_st', 'rate_cv', 'loudness_sd_db', 'long_pause_share', 'flat_runs'} <= failed['spacex_v4'], failed
    assert len(real['spacex_v4']['stretches']) == 3
    # said plainly: pitch level does NOT separate it from the two narrations he approved, which read flatter still
    for ref in ('buffett_v6', 'nvidia_v2'):
        assert real[ref]['metrics']['pitch_level_sd_st'] < real['spacex_v4']['metrics']['pitch_level_sd_st']
        assert 'pitch_level_sd_st' in failed[ref]


def test_only_the_three_old_narrations_are_from_before_the_rule():
    cfg = g.load_config()
    real = json.loads((ROOT / 'tests/fixtures/monotony/real.json').read_text())
    assert sorted(cfg['before_rule']) == sorted(v['sentences_sha16'] for v in real.values())


def test_numbers_are_counted_as_said():
    assert g.spoken_letters({'text': '$176 billion'}) == g.spoken_letters({'text': ' dollars one hundred and seventy-six billion'})
    assert g.spoken_letters({'text': 'x', 'say': 'twenty two'}) == 9


if __name__ == '__main__':
    try:
        for name, fn in list(globals().items()):
            if name.startswith('test_'): fn(); print('ok', name)
    finally: shutil.rmtree(TMP, ignore_errors=True)

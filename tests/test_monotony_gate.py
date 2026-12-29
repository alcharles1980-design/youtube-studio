"""The monotony gate (pipeline/qa/monotony_gate.py): a flat narration fails with the flat times listed, a varied one passes, and anything
it cannot measure is exit 2, never a pass. Synthetic audio is made here; the numbers of the three real narrations are in
tests/fixtures/monotony/real.json. Run: python3 tests/test_monotony_gate.py"""
import contextlib, hashlib, io, json, pathlib, shutil, sys, tempfile

import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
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
    assert (TMP / 'varied.md').read_text() == out and '\nResult: VARIED\n' in out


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


def video(name, spec):
    v = TMP / 'content' / name
    shutil.rmtree(v, ignore_errors=True); (v / 'voice').mkdir(parents=True); (v / 'audits').mkdir()
    wav, js = voice(name, spec)
    shutil.copy(wav, v / 'voice/body.wav'); shutil.copy(js, v / 'voice/body_sentences.json')
    return v


def report_of(v): return v / 'audits/2027-01-01_monotony_body.md'


def measured(v, *extra):
    return run(v / 'voice/body.wav', v / 'voice/body_sentences.json', '--out', report_of(v), *extra)[0]


def test_voice_stage_wants_a_current_measurement():
    v = video('vid', VARIED)
    level, msg = g.check_saved(v)
    assert level == 'FAIL' and 'no current report' in msg and 'monotony_gate.py' in msg, msg
    assert measured(v) == 0 and g.check_saved(v)[0] == 'PASS', g.check_saved(v)
    # a new voicing (same timings), new timings, new limits: the saved report is stale
    (v / 'voice/body.wav').write_bytes(voice('flat', FLAT)[0].read_bytes())
    assert g.check_saved(v)[0] == 'FAIL'
    v = video('vid', VARIED); measured(v)
    bs = v / 'voice/body_sentences.json'; bs.write_text(bs.read_text() + '\n')
    assert g.check_saved(v)[0] == 'FAIL'
    v = video('vid', VARIED); measured(v)
    cfg = TMP / 'cfg_new.json'; cfg.write_text(g.CONFIG.read_text() + '\n')
    assert g.check_saved(v, config=cfg)[0] == 'FAIL'
    assert g.check_saved(v, config=TMP / 'gone_cfg.json')[0] == 'FAIL'
    rep = report_of(v); good = rep.read_text()
    rep.write_text(good.replace('tool=', 'tool=0', 1))
    assert g.check_saved(v)[0] == 'FAIL'                       # another tool version
    rep.write_text('Result: VARIED\n')
    assert g.check_saved(v)[0] == 'FAIL'                       # typed by hand: no stamp
    rep.write_text(good)
    (v / 'voice/body.wav').unlink()
    level, msg = g.check_saved(v)
    assert level == 'FAIL' and 'no body narration' in msg, msg  # no audio: a saved report alone proves nothing
    (v / 'voice/body_sentences.json').unlink()
    assert g.check_saved(v)[0] == 'WARN'


def test_invented_numbers_under_a_correct_stamp_are_refused():
    v = video('vid3', FLAT)
    assert measured(v) == 1
    fake = video('vid4', VARIED); measured(fake)
    real = report_of(v).read_text()
    head = real.split('\n', 1)[0]
    body = report_of(fake).read_text().split('\n', 1)[1]
    report_of(v).write_text(head + '\n' + body)               # the right stamp, a varied narration's numbers
    level, msg = g.check_saved(v)
    assert level == 'FAIL' and 'does not match its audio' in msg, msg
    report_of(v).write_text(real.split('| measure')[0])        # cut short
    assert g.check_saved(v)[0] == 'FAIL'


def test_a_flat_narration_warns_and_lists_its_stretches_in_video_time():
    v = video('vid2', FLAT)
    (v / 'voice/hook_sentences.json').write_text(json.dumps([{'t0': 0, 'dur': 60.0}]))
    assert measured(v) == 1
    level, msg = g.check_saved(v)
    assert level == 'WARN' and 'flat stretches at 1:00.0-1:46.' in msg and 'provisional, ours, 24 Dec 2026' in msg, msg
    text = report_of(v).read_text()
    assert 'Result: FLAT' in text and 'provisional, ours, 24 Dec 2026' in text


def test_only_a_recorded_approval_for_this_voice_file_accepts_it():
    import approve
    v = video('vid5', FLAT)
    wav_sha = g.sha256(v / 'voice/body.wav')
    ledger = TMP / 'APPROVALS.md'; ledger.unlink(missing_ok=True)
    box = g.ACCEPT_BOX.format(wav_sha[:12]).replace('Albert', '**Albert**', 1)
    (v / 'status.md').write_text(f'# vid5\n\n## 7. Voice\n- [ ] {box}\n')
    old = approve.LEDGER; approve.LEDGER = ledger
    try:
        def state(): return g.check_saved(v, ledger=ledger)
        assert state()[0] == 'FAIL'                             # nothing recorded, nothing measured
        with contextlib.redirect_stdout(io.StringIO()):
            approve.record([str(v), '--box', f'narration voice {wav_sha[:12]}', '--words', 'Yes, keep that voice', '--source', 'chat, 24 Dec 2026 10:00 ET'])
        level, msg = state()
        assert level == 'PASS' and 'Yes, keep that voice' in msg, msg
        row = ledger.read_text().strip().split('\n')[-1]
        base = ledger.read_text().replace(row, '')
        for bad in (row.replace('| vid5 |', '| another-video |'), row.replace(wav_sha[:12], '0' * 12), row.replace('| yes |', '| no |'),
                    row.replace('Albert accepts narration voice', 'Albert approves the thumbnail for voice')):
            ledger.write_text(base + bad + '\n')
            assert state()[0] == 'FAIL', bad
        ledger.write_text(base + row + '\n' + row.replace('| yes |', '| no |') + '\n')
        assert state()[0] == 'FAIL'                             # a later "no" takes it back
        ledger.unlink()
        assert state()[0] == 'FAIL'
    finally: approve.LEDGER = old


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

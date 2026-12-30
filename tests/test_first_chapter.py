"""The first-chapter voice check (pipeline/qa/first_chapter.py; P71, P89): chapter 1 of a new voice is measured and the advice says when it sounds
flatter or more distant than the voice Albert accepted. Advice only: nothing is held unless the switch is on. The limits are tried on the numbers
of the recordings he judged, the measuring on made sound."""
import json, pathlib, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'pipeline/voice')]
import numpy as np, soundfile as sf
import first_chapter as F, directed as X, launch_job as L, paidjob

SR = 24000
fails = []
SHIPPED = F.CONFIG


def switch(d, on):
    """Point the check at a copy of the shipped settings with the block switch on or off."""
    p = d / f'cfg_{on}.json'; p.write_text(json.dumps(dict(json.loads(SHIPPED.read_text()), block=on))); F.CONFIG = p


def advice_only(d):
    """As shipped: loud advice, recorded, nothing held, not even what could not be measured or a retake on a voiced video."""
    cfg = json.loads(SHIPPED.read_text())
    expect(cfg['block'] is False and 'two more recordings' in cfg['turn_block_on_only_when'] and 'yes' in cfg['turn_block_on_only_when'], 'the switch is on, or its condition is gone')
    v = d / 'video'; (v / 'voice').mkdir(parents=True)
    code, text = F.check(v, *speech(d, 'flat', lively=False), 'k1')
    expect(code == 0 and 'it sounds flatter than the voice he accepted: listen before voicing the rest' in text and 'nothing is held' in text and 'WARN ' in text and 'STOPS' not in text, f'flat advice: {text}')
    expect(F.read_record(v)['result'] == F.OUTSIDE, 'the outcome is not recorded')
    code, text = F.check(v, *speech(d, 'far', noise=.7), 'k1')
    expect(code == 0 and 'more distant' in text, f'distant advice: {text}')
    code, text = F.check(v, *speech(d, 'short', secs=('Chapter 1: One',) * 3), 'k1')
    expect(code == 0 and 'COULD NOT MEASURE' in text and F.read_record(v)['result'] == F.UNMEASURED, f'unmeasured advice: {text}')
    film, fv, lines = video(d)
    expect(F.hold(lines, film) is None and F.concern(lines, film), 'advice only, yet held or silent')
    X.main(['prepare', str(film), '--version', 'A', '--takes', '1', '--jobs', '4'])
    jobs = [json.loads(f.read_text()) for f in X.jobfiles(fv, 'A')]
    first = [n + 1 for n, j in enumerate(jobs) if not F.beyond(j)]
    ran = []
    class R: returncode, stdout, stderr = 0, 'job ok', ''
    real, X.subprocess.run = X.subprocess.run, lambda cmd, **k: ran.append(cmd) or R()
    voiced = lambda: [int(pathlib.Path(c[3]).stem.rsplit('job', 1)[1]) for c in ran if 'launch_job.py' in str(c[1])]
    try:
        X.main(['launch', str(film), '--version', 'A', '--go']); expect(voiced() == [1, 2, 3, 4], f'advice only, yet only {voiced()} launched')
        ran.clear(); X.main(['launch', str(film), '--version', 'A', '--go', '--first-only']); expect(voiced() == first, f'--first-only launched {voiced()}')
    finally: X.subprocess.run = real
    got = []
    H = types.SimpleNamespace(HfApi=lambda: types.SimpleNamespace(list_jobs=lambda: []), hf_hub_download=lambda repo, f, **k: got.append(f) or str(fv / 'lines.json'))
    keep = L.hf, L.unpack
    L.hf, L.unpack = lambda: H, lambda *a: 0
    try:
        X.main(['fetch', str(film), '--version', 'A', '--into', str(d / 'takes'), '--first-only'])
        expect([f for f in got if f.endswith('wav.tar')] == [f'spxv5a{j}/wav.tar' for j in first], f'--first-only fetched {got}')
    finally: L.hf, L.unpack = keep


def expect(ok, why):
    if not ok: fails.append(why)


def judged_recordings():
    """The numbers of what he heard, kept in the config: every refused one stops, every accepted one passes, weak measures never stop."""
    cfg = F.load_config(); M = cfg['measured']
    base = {n: (0 if x['worse'] == 'higher' else 99) for n, x in cfg['measures'].items()}
    flat = lambda v: dict(base, pitch_step_median_st=v[0], rate_cv=v[1], loudness_sd_db=v[2])
    for n, v in M['refused_flat'].items(): expect('pitch_step_median_st' in F.judge(flat(v), cfg)[0], f'refused {n} is not stopped as flat')
    for n, v in M['accepted'].items(): expect(F.judge(dict(flat(v), clarity_db=v[3]), cfg)[0] == [], f'accepted {n} is stopped')
    for n, v in M['refused_distant'].items(): expect(F.judge(dict(base, clarity_db=v), cfg)[0] == ['clarity_db'], f'refused {n} is not stopped as distant')
    held, lines = F.judge(dict(base, rate_cv=0.05), cfg)
    expect(held == [] and any('not enough on its own' in l for l in lines), 'one flat measure alone decided')
    weak = dict(base, breaths_before_words_per_min=9, long_pause_share=0, fade_ms=900, pitch_within_st=0, pitch_level_sd_st=0)
    expect(F.judge(weak, cfg)[0] == [], 'a measure that does not separate accepted from refused stopped the voice')
    try: F.judge({k: v for k, v in base.items() if k != 'clarity_db'}, cfg); fails.append('a missing number passed')
    except KeyError: pass


def speech(d, name, lively=True, noise=0.0, secs=('Chapter 1: One',) * 10):
    """Made 'speech': syllables of a buzzing tone. lively: pitch, pace and loudness change from sentence to sentence."""
    rng = np.random.default_rng(1)
    parts, rows, t = [], [], 0.0
    for i, sec in enumerate(secs):
        k = i % 3 if lively else 0
        hz, amp, n_syl = (110, 130, 98)[k], (.3, .45, .2)[k], 8
        step = (.20, .26, .17)[k]
        syl = []
        for j in range(n_syl):
            x = np.arange(int(step * SR)) / SR
            f = hz * (1 + .12 * np.sin(2 * np.pi * (j / n_syl)))
            tone = sum(np.sin(2 * np.pi * f * h * x) / h for h in range(1, 12))
            env = np.minimum(1, np.minimum(x, x[::-1]) / .02)
            syl.append(amp * .4 * (tone + noise * rng.standard_normal(len(x))) * env)
        s = np.concatenate(syl)
        parts += [s, np.zeros(int(.5 * SR))]
        rows.append(dict(sec=sec, text='abcdefghij ' * 3, t0=round(t, 3), dur=round(len(s) / SR + .5, 3)))
        t += len(s) / SR + .5
    a = np.concatenate(parts)
    wav, js = d / f'{name}.wav', d / f'{name}.json'
    sf.write(wav, a.astype('float32'), SR, subtype='FLOAT'); js.write_text(json.dumps(rows))
    return wav, js


def measured_sound(d):
    v = d / 'video'; (v / 'voice').mkdir(parents=True)
    good = speech(d, 'good'); flat = speech(d, 'flat', lively=False); far = speech(d, 'far', noise=.7)
    code, text = F.check(v, *good, 'k1'); expect(code == 0 and F.read_record(v)['result'] == F.INSIDE, f'a lively close voice was stopped: {text}')
    expect(F.cleared(v, 'k1')[0] and not F.cleared(v, 'k2')[0], 'a check of one voice cleared another')
    code, text = F.check(v, *flat, 'k1'); expect(code == 1 and 'flatter in pitch' in text and 'continue content/video --reason' in text, f'a flat voice was not stopped: {text}')
    expect(not F.cleared(v, 'k1')[0], 'a stopped voice is cleared')
    code, text = F.check(v, *far, 'k1'); expect(code == 1 and 'more distant' in text, f'a noisy, far voice was not stopped: {text}')
    try: F.carry_on(v, 'ok'); fails.append('continue without a real reason')
    except SystemExit: pass
    expect(not F.cleared(v, 'k1')[0], 'a refused reason cleared the voice')
    F.main(['continue', str(v), '--reason', 'He heard the sample and said it is fine'])
    ok, why = F.cleared(v, 'k1'); expect(ok and 'He heard' in why, f'continue did not clear: {why}')
    code, _ = F.check(v, *speech(d, 'short', secs=('Chapter 1: One',) * 3), 'k1')
    expect(code == 2 and not F.cleared(v, 'k1')[0], 'too little to measure passed, or an old reason carried over')
    v2 = d / 'none'; (v2 / 'voice').mkdir(parents=True)
    try: F.carry_on(v2, 'a reason that is long enough'); fails.append('continue with no check at all')
    except SystemExit: pass
    wav, js = speech(d, 'two', secs=('Hook',) * 3 + ('Chapter 1: One',) * 7 + ('Chapter 2: Two',) * 5)
    expect(F.measure(wav, js)[1]['sentences'] == 7, 'more than chapter 1 was measured')


SECS = ['Hook', 'Promise', 'Chapter 1: One', 'Chapter 1: One', 'Chapter 2: Two', 'Chapter 2: Two', 'Payoff', 'Close']


def video(d):
    v = d / 'film/voice'; v.mkdir(parents=True)
    lines = [dict(p=p, s=0, sec=s, vis='', text=f'Line number {w}.', say=f'Line number {w}.') for p, (s, w) in enumerate(zip(SECS, 'abcdefgh'))]
    (v / 'lines.json').write_text(json.dumps(lines))
    (v / 'v5_settings.json').write_text(json.dumps({'categories': {'warm': {'A': [.6, .36], 'B': [.8, .3], 'level': 0}}, 'paragraphs': {str(i): 'warm' for i in range(8)}}))
    (v / 'v5_direction.json').write_text(json.dumps({'paragraphs': [{'p': p, 'sentences': [{'s': 0, 'text': l['text'], 'tone': 'x', 'pace': 1, 'pause_after_s': .4}]} for p, l in enumerate(lines)]}))
    return d / 'film', v, lines


def voice_step(d):
    (d / 'runs').mkdir(); keep_dir, paidjob.state_dir = paidjob.state_dir, lambda: d / 'runs'
    try: _voice_step(d)
    finally: paidjob.state_dir = keep_dir


def _voice_step(d):
    film, v, lines = video(d)
    X.main(['prepare', str(film), '--version', 'A', '--takes', '1', '--jobs', '4'])
    jobs = [json.loads(f.read_text()) for f in X.jobfiles(v, 'A')]
    kinds = [F.beyond(j) for j in jobs]
    expect(len(jobs) == 4 and kinds == sorted(kinds) and kinds[0] is False and True in kinds, f'chapter 1 has no jobs of its own, numbered first: {kinds}')
    first = [n + 1 for n, k in enumerate(kinds) if not k]; rest = [n + 1 for n, k in enumerate(kinds) if k]
    ran = []
    class R: returncode, stdout, stderr = 0, 'job ok', ''
    real, X.subprocess.run = X.subprocess.run, lambda cmd, **k: ran.append(cmd) or R()
    voiced = lambda: [int(pathlib.Path(c[3]).stem.rsplit('job', 1)[1]) for c in ran if 'launch_job.py' in str(c[1])]
    go = ['launch', str(film), '--version', 'A', '--go']
    try:
        X.main(go); expect(voiced() == first, f'before the check, jobs {voiced()} were launched, not only {first}')
        key = F.key_of(film, 'v5', 'A')
        F.write_record(film, dict(voice=key, result=F.OUTSIDE, why=['flatter'], continued=None))
        ran.clear(); X.main(go); expect(voiced() == first, f'a stopped voice launched {voiced()}')
        F.carry_on(film, 'He heard it and said carry on')
        bought(film, [f for f in X.jobfiles(v, 'A') if not F.beyond(json.loads(f.read_text()))])
        ran.clear(); X.main(go); expect(voiced() == rest, f'after continue, {voiced()} launched, not the rest {rest}')
        (v / 'v5_settings.json').write_text((v / 'v5_settings.json').read_text().replace('0.6', '0.9'))
        ran.clear(); X.main(go); expect(voiced() == first, f'other settings are another voice, yet {voiced()} launched')
    finally: X.subprocess.run = real
    later = jobs[kinds.index(True)]
    expect(F.hold([dict(r, new_only=True) for r in later], film) is None, 'passages added to a voiced narration are held')
    # fetch: a held job is never fetched (an older film's takes may sit under the same prefix)
    got = []
    H = types.SimpleNamespace(HfApi=lambda: types.SimpleNamespace(list_jobs=lambda: []), hf_hub_download=lambda repo, f, **k: got.append(f) or str(v / 'lines.json'))
    keep = L.hf, L.unpack
    L.hf, L.unpack = lambda: H, lambda *a: 0
    try:
        X.main(['fetch', str(film), '--version', 'A', '--into', str(d / 'takes')])
        expect([f for f in got if f.endswith('wav.tar')] == [f'spxv5a{j}/wav.tar' for j in first], f'fetched {got}')
    finally: L.hf, L.unpack = keep
    # the launcher itself refuses the rest of a new voice, whatever calls it; --only through chapter 1 is the sample
    plain = v / 'lines.json'
    keep = L.stage_problem, L.check_money, L.contract_voice, L.hf, L.bare_date_hits
    L.stage_problem = L.check_money = lambda *a, **k: None
    L.contract_voice = lambda *a: (0, ''); L.bare_date_hits = lambda *a: []
    def no_hub(): raise AssertionError('reached Hugging Face')
    L.hf = no_hub
    def launch(*a):
        try: L.main(['p', str(plain), *a])
        except SystemExit as e: return str(e)
        except AssertionError as e: return str(e)
        return ''
    try:
        expect('first-chapter check' in launch('--go'), 'a full new voice was not refused by launch_job')
        expect('first-chapter check' in launch('--only', '5', '--go'), '--only past chapter 1 was not refused')
        expect(launch('--only', '4') == '', 'the sample through chapter 1 is refused')
        (v / 'body_sentences.json').write_text('[]')
        expect(F.hold(lines, film) is None, 'a retake on a voiced video is held')
        (v / 'body_sentences.json').unlink()
    finally: L.stage_problem, L.check_money, L.contract_voice, L.hf, L.bare_date_hits = keep


def assemble_step(d):
    film, v, lines = video(d)
    X.main(['prepare', str(film), '--version', 'A', '--takes', '1', '--jobs', '4'])
    wav, js = speech(d, 'ch', lively=False, secs=['Hook', 'Promise'] + ['Chapter 1: One'] * 8)
    a, sr = sf.read(wav, dtype='float32')
    seen = {}
    keep = X.analyse, X.by_words, X.pick, X.join_raw
    X.analyse = lambda td, J, l: seen.update(J=J) or {}
    X.by_words = lambda res, J: res
    X.pick = lambda *a: []
    X.join_raw = lambda *a, **k: (a_, sr, json.loads(js.read_text()))
    a_ = a
    had = sys.modules.get('heavylock'); sys.modules['heavylock'] = types.SimpleNamespace(acquire=lambda *a: None)
    (d / 'takes').mkdir()
    try:
        try: X.main(['assemble', str(film), '--version', 'A', '--takes-dir', str(d / 'takes'), '--first-chapter']); fails.append('a flat sample assembled without a stop')
        except SystemExit as e: expect(e.code == 1, f'exit {e.code}')
    finally:
        X.analyse, X.by_words, X.pick, X.join_raw = keep
        if had: sys.modules['heavylock'] = had
        else: del sys.modules['heavylock']
    expect([r['sec'] for r in seen['J']] == SECS[:4], f'the sample is not hook to chapter 1: {[r["sec"] for r in seen["J"]]}')
    rec = F.read_record(film)
    expect(rec and rec['result'] == F.OUTSIDE and rec['voice'] == F.key_of(film, 'v5', 'A'), f'no record of the sample: {rec}')
    expect(not (d / 'takes/out/body.wav').exists() and (d / 'takes/out/chapter.wav').exists(), 'the sample step made more than the sample')


def bought(film, files, name='v5'):
    """The run records of these job files as really voiced and fetched under --name (what paidjob keeps)."""
    for f in files:
        j = int(f.stem.rsplit('job', 1)[1]); prefix = f'spx{name}a{j}'
        key = L.job_key(film.name, prefix, f) if hasattr(L, 'job_key') else 'none'
        n = len(list(paidjob.state_dir().glob('*.json')))
        paidjob.save(dict(tag=f't{n}', kind='voice', video=film.name, key=key, items=[prefix], state='closed', stage='COMPLETED', fetched=True, actual_written=True, worst=0, est=0, created=f'2027-01-01T00:00:{n:02d}Z'))


def skip_only_what_was_voiced(d):
    """flat_review1:F1: chapter 1 jobs are left out only when the very same job file was voiced and fetched under this name."""
    film, v, lines = video(d)
    (d / 'runs').mkdir(); keep_dir, paidjob.state_dir = paidjob.state_dir, lambda: d / 'runs'
    ran = []
    class R: returncode, stdout, stderr = 0, 'job ok', ''
    real, X.subprocess.run = X.subprocess.run, lambda cmd, **k: ran.append(cmd) or R()
    def launched(*extra):
        ran.clear(); X.main(['launch', str(film), '--version', 'A', '--go', *extra])
        return [int(pathlib.Path(c[3]).stem.rsplit('job', 1)[1]) for c in ran if 'launch_job.py' in str(c[1])]
    st = json.loads((v / 'v5_settings.json').read_text()); st['categories']['lively'] = {'A': [.9, .3], 'B': [1, .3], 'level': 0}
    (v / 'v5_settings.json').write_text(json.dumps(st))
    prep = lambda *a: X.main(['prepare', str(film), '--version', 'A', '--takes', '1', '--jobs', '4', *a])
    def checked():      # a first-chapter record of this voice and these words, as `assemble --first-chapter` leaves it
        F.write_record(film, dict(voice=F.key_of(film, 'v5', 'A'), result=F.OUTSIDE, why=['flatter'], continued=None))
    try:
        prep(); first = [f for f in X.jobfiles(v, 'A') if not F.beyond(json.loads(f.read_text()))]
        checked()
        expect(launched() == [1, 2, 3, 4], 'a check on record, nothing bought: a chapter job was left out')
        bought(film, first)
        expect(launched() == [3, 4], 'the honest skip: chapter jobs voiced and fetched were launched again')
        expect(launched('--first-only') == [1, 2], 'nothing left to launch is reported as success instead of going to the launcher, as main does')
        bought(film, X.jobfiles(v, 'A'))
        expect(launched() == [3, 4], 'jobs past chapter 1 are never left out, voiced or not')
        for r in (d / 'runs').glob('*.json'): r.write_text(r.read_text().replace('"fetched": true', '"fetched": false'))
        expect(launched() == [1, 2, 3, 4], 'takes never fetched, yet the job was left out')
        st['paragraphs'].update({'2': 'lively', '3': 'lively'}); (v / 'v5_settings.json').write_text(json.dumps(st)); prep()
        moved = {int(f.stem.rsplit('job', 1)[1]) for f in X.jobfiles(v, 'A') if any(r['para'] in (2, 3) for r in json.loads(f.read_text()))}
        expect(moved <= set(launched()), 'chapter 1 moved to a livelier category: the new takes are not voiced')
        changed = [f for f in X.jobfiles(v, 'A') if not F.beyond(json.loads(f.read_text()))]
        bought(film, changed); checked()
        lines[0].update(text='A new hook.', say='A new hook.'); (v / 'lines.json').write_text(json.dumps(lines))
        D = json.loads((v / 'v5_direction.json').read_text()); D['paragraphs'][0]['sentences'][0]['text'] = 'A new hook.'; (v / 'v5_direction.json').write_text(json.dumps(D))
        prep()
        hook = [int(f.stem.rsplit('job', 1)[1]) for f in X.jobfiles(v, 'A') if 'A new hook.' in f.read_text()]
        expect(hook[0] in launched(), 'a rewritten hook is never voiced')
        bought(film, [f for f in X.jobfiles(v, 'A') if not F.beyond(json.loads(f.read_text()))]); checked()
        prep('--name', 'v7')
        (v / 'v7_direction.json').write_text((v / 'v5_direction.json').read_text())
        expect(launched('--name', 'v7') == [1, 2, 3, 4], 'another --name: its chapter 1 has no takes, yet it was left out')
        prep(); bought(film, [f for f in X.jobfiles(v, 'A') if not F.beyond(json.loads(f.read_text()))])
        paidjob.save(dict(tag='later', kind='voice', video='other', key='x', items=['spxv5a1'], state='closed', stage='COMPLETED', fetched=True, actual_written=True, worst=0, est=0, created='2027-02-01T00:00:00Z'))
        expect(1 in launched(), 'a later job under the same prefix wrote over the takes, yet the job was left out')
    finally: X.subprocess.run = real; paidjob.state_dir = keep_dir


def changed_job_drops_cached_measures(d):
    """A job fetched again with other words or settings must be measured again, not read from the cache of the old takes."""
    film, v, lines = video(d)
    X.main(['prepare', str(film), '--version', 'A', '--takes', '1', '--jobs', '4'])
    old = d / 'takes/j1'; old.mkdir(parents=True); (old / 'rows.json').write_text('[]'); (old / 'analysis.json').write_text('{}')
    H = types.SimpleNamespace(HfApi=lambda: types.SimpleNamespace(list_jobs=lambda: []), hf_hub_download=lambda repo, f, **k: str(v / 'lines.json'))
    keep = L.hf, L.unpack
    L.hf, L.unpack = lambda: H, lambda *a: 0
    try:
        go = ['fetch', str(film), '--version', 'A', '--into', str(d / 'takes')]
        X.main(go); expect(not (old / 'analysis.json').exists(), 'measures of the old takes were kept')
        (old / 'analysis.json').write_text('{}'); X.main(go); expect((old / 'analysis.json').exists(), 'the cache of unchanged takes was dropped')
    finally: L.hf, L.unpack = keep


def main():
    judged_recordings()
    expect(F.beyond([dict(sec='Chapter 10: Ten')]) and not F.beyond([dict(sec='Chapter 1: One')]), 'chapter 10 counts as chapter 1')
    for f in (skip_only_what_was_voiced, changed_job_drops_cached_measures):
        with tempfile.TemporaryDirectory() as d: f(pathlib.Path(d))
    with tempfile.TemporaryDirectory() as d: advice_only(pathlib.Path(d))
    for f in (measured_sound, voice_step, assemble_step):      # the switch turned on: it must still hold
        with tempfile.TemporaryDirectory() as d:
            switch(pathlib.Path(d), True)
            try: f(pathlib.Path(d))
            finally: F.CONFIG = SHIPPED
    print('\n'.join('FAIL ' + f for f in fails) if fails else 'first chapter voice check tests: all good')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())

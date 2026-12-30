#!/usr/bin/env python3
"""First-chapter voice check: is the first chapter of a new voice flatter, more distant or breathier than the voice Albert accepted?
(P71, P89, PILOT_LESSONS 225; Albert, 27-28 Dec 2026: "too monotonous", "some kind of distant sounding voice", "like someone's taking a breath
before speaking"; 29 Dec: the present voice stays.) It reads the audio only and changes none of it. His ear decides.

ADVICE ONLY: the limits rest on very few recordings, so nothing is held, not even a chapter that could not be measured. The switch
"block" in first_chapter.json (off) would hold the rest of a new voice; turn it on only when at least two more recordings have been judged
by Albert and he says yes.

  python3 pipeline/qa/first_chapter.py check content/<video> WAV SENTENCES.json     measures chapter 1, records the result, prints it
  python3 pipeline/qa/first_chapter.py continue content/<video> --reason "why"      records why the voice went on (needed only when block is on)
  python3 pipeline/qa/first_chapter.py show WAV SENTENCES.json                      the numbers only, records nothing
Exit of check: 0 always while advice only. With block on: 1 clearly outside, 2 could not measure.

The record is content/<video>/voice/first_chapter.json and is tied to the VOICE (section settings and reference clip).
The limits and the recordings they rest on are in first_chapter.json beside this file.
Built on monotony_gate.py (pitch, pace, loudness, pauses), sound_check.py (clarity, fade, breaths). One CPU, no model, a few seconds."""
import argparse, datetime, hashlib, json, os, pathlib, re, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
CONFIG = HERE / 'first_chapter.json'
RECORD = 'voice/first_chapter.json'
REF = ROOT / 'pipeline/voice/fenrir_ref.wav'
MIN_SENTENCES = 6
INSIDE, OUTSIDE, UNMEASURED = 'INSIDE', 'OUTSIDE', 'NOT MEASURED'
BREATH_PAUSE_S, BREATH_BEFORE_S, BREATH_PEAK_DB = 0.25, 0.35, -31      # V17: a sound 24-31 dB under speech in a pause, just before a word


def first_chapter(rows):
    """The sentences of the first chapter; a file with no chapter sections (a sample) is taken whole."""
    secs = [str(r.get('sec', '')) for r in rows]
    first = next((s for s in secs if s.lower().startswith('chapter')), None)
    return [r for r, s in zip(rows, secs) if first is None or s == first]


def said(lines):
    """The words of these lines, plain, to tell later whether a job's passages are the ones that were measured."""
    return ' ' + ' '.join(w for t in lines for w in re.findall(r"[a-z0-9']+", str(t).lower())) + ' '


def breaths_before_words(a, sr):
    """-> times (s) of a breath or mouth noise standing in a pause, loud enough to hear, with a word right after it (V17)."""
    from directed import islands, is_breath
    I = islands(a, sr, -45)
    out = []
    for k, x in enumerate(I):
        if not is_breath(x, sr) or x['pk'] < BREATH_PEAK_DB: continue
        nxt = next((y for y in I[k + 1:] if not is_breath(y, sr)), None)
        before = (x['i0'] - I[k - 1]['i1']) / sr if k else BREATH_PAUSE_S
        if nxt is None or (nxt['i0'] - x['i1']) / sr > BREATH_BEFORE_S or before + (nxt['i0'] - x['i1']) / sr < BREATH_PAUSE_S: continue
        out.append(round(x['i0'] / sr, 2))
    return out


def measure(wav, sentences):
    """-> (metrics, extra). Raises rather than guessing."""
    import numpy as np, soundfile as sf
    import monotony_gate as G, sound_check as S
    rows = G.load_sentences(sentences)
    part = first_chapter(rows)
    if len(part) < MIN_SENTENCES: raise G.CannotMeasure(f'the first chapter has {len(part)} sentences; at least {MIN_SENTENCES} are needed')
    y = S.load(wav)
    t0, end = float(part[0]['t0']), float(part[-1]['t0']) + float(part[-1]['dur'])
    if end > len(y) / S.SR + 2.0: raise G.CannotMeasure(f'the audio is {len(y) / S.SR:.1f} s long but the chapter ends at {end:.1f} s: they are not from the same take')
    a = y[int(t0 * S.SR):int(end * S.SR)]
    cfg = dict(G.load_config(), min_sentences=MIN_SENTENCES)
    with tempfile.TemporaryDirectory() as tmp:
        w, s = pathlib.Path(tmp) / 'chapter.wav', pathlib.Path(tmp) / 'chapter.json'
        sf.write(w, a, S.SR, subtype='FLOAT')
        s.write_text(json.dumps([dict(r, t0=float(r['t0']) - t0) for r in part]))
        res = G.measure(w, s, cfg)
        f0, db = G.frames(G.read_audio(w))
    voiced = (f0 > 0) & (db > np.percentile(db, 95) - 30)
    inside = []
    for r in res['rows']:
        hz = f0[int(r['t0'] * G.SR / G.HOP):int(r['t1'] * G.SR / G.HOP)][voiced[int(r['t0'] * G.SR / G.HOP):int(r['t1'] * G.SR / G.HOP)]]
        inside.append(float(12 * np.log2(np.percentile(hz, 90) / np.percentile(hz, 10))))
    clarity, fade = S.clarity(a), S.fade(a)
    if clarity is None or fade is None: raise G.CannotMeasure('no voiced speech or no phrase end to measure the distance from')
    breaths = breaths_before_words(a, S.SR)
    m = res['metrics']
    metrics = {'clarity_db': clarity, 'fade_ms': fade, 'breaths_before_words_per_min': round(len(breaths) / (len(a) / S.SR / 60), 2),
               'pitch_within_st': round(float(np.median(inside)), 2), 'pitch_level_sd_st': m['pitch_level_sd_st'], 'pitch_step_median_st': m['pitch_step_median_st'],
               'rate_cv': m['rate_cv'], 'loudness_sd_db': m['loudness_sd_db'], 'long_pause_share': m['long_pause_share']}
    return metrics, {'sentences': len(part), 'seconds': round(len(a) / S.SR, 1), 'breaths_at_s': [round(t + t0, 2) for t in breaths],
                     'said': said(r.get('say') or r.get('text') for r in part)}


def load_config(path=None):
    """-> the settings; raises when no measure is marked as deciding."""
    c = json.loads(pathlib.Path(path or CONFIG).read_text())
    if not any(x.get('blocks') for x in c['measures'].values()): raise ValueError('first_chapter.json marks no measure as blocking')
    return c


def judge(metrics, cfg):
    """-> (held, lines). One line a measure, in plain words. A group (flatter, more distant) holds only when as many of its blocking
    measures as cfg['groups'] asks are past their limits; other measures past a limit are advice."""
    over = [n for n, x in cfg['measures'].items() if x.get('blocks') and x.get('limit') is not None and
            (metrics[n] < x['limit'] if x['worse'] == 'lower' else metrics[n] > x['limit'])]
    stop = {g for g, need in cfg['groups'].items() if sum(cfg['measures'][n]['group'] == g for n in over) >= need}
    held, lines = [], []
    for name, x in cfg['measures'].items():
        v, lim = metrics[name], x.get('limit')      # a metric that is missing raises: never a pass
        past = lim is not None and (v < lim if x['worse'] == 'lower' else v > lim)
        if past and x.get('blocks') and x['group'] in stop:
            held.append(name); word = f'{"STOPS" if cfg.get("block") is True else "WARN "}  {x["outside"]}: '
        elif past and x.get('blocks'): word = f'note   {x["outside"]} (not enough on its own): '
        elif past: word = f'note   {x["outside"]} (this measure never decides): '
        else: word = 'ok     ' if x.get('blocks') else 'shown  '
        limit = '' if lim is None else f' ({"not under" if x["worse"] == "lower" else "not over"} {lim})'
        lines.append(f'{word}{x["label"]}: {v}{limit}; accepted voice {x["accepted"]}')
    return held, lines


def voice_key(settings, ref=None):
    """A voice = its section settings and its reference clip. settings: any JSON value."""
    h = hashlib.sha256(json.dumps(settings, sort_keys=True).encode())
    h.update(pathlib.Path(ref or REF).read_bytes())
    return h.hexdigest()[:12]


def key_of(video, name=None, version=None, exag='0.65', cfg='0.35'):
    """The voice of a video's job: a directed narration (name v5 / v6, version A / B) reads its settings file; else the two job settings."""
    if not name: return voice_key([float(exag), float(cfg)])
    v = pathlib.Path(video) / 'voice'
    f = v / f'{name}_settings.json'
    st = json.loads((f if f.exists() else v / 'v5_settings.json').read_text())
    return voice_key([st.get('categories'), st.get('chain', 'raw'), version])


def key_of_rows(rows, video, exag='0.65', cfg='0.35'):
    r = rows[0]
    if not r.get('takes'): return key_of(video, exag=exag, cfg=cfg)
    return key_of(video, r.get('name') or 'v5', r['takes'][0].get('ver'))


def read_record(video):
    try: return json.loads((pathlib.Path(video) / RECORD).read_text())
    except (OSError, ValueError): return None


def write_record(video, rec):
    p = pathlib.Path(video) / RECORD; p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f'.tmp{os.getpid()}'); tmp.write_text(json.dumps(rec, indent=1) + '\n'); os.replace(tmp, p)


def cont_cmd(video):
    return f'python3 pipeline/qa/first_chapter.py continue content/{pathlib.Path(video).name} --reason "<why: his words, or what you checked>"'


def blocking(config=None):
    """The switch: only an explicit true in first_chapter.json holds anything. Off, or unreadable, means advice only."""
    try: return load_config(config).get('block') is True
    except Exception: return False


def cleared(video, key):
    """-> (True, note) when this voice's first chapter was checked and passed (or a reason was recorded), else (False, what is wrong)."""
    rec = read_record(video)
    how = f'python3 pipeline/qa/first_chapter.py check content/{pathlib.Path(video).name} CHAPTER.wav CHAPTER_sentences.json'
    if not rec: return False, f'the first chapter of this voice has not been checked: voice chapter 1 first, listen, and run {how}'
    if rec.get('voice') != key: return False, f'the saved first-chapter check is of another voice (settings or reference clip changed): check this one: {how}'
    if rec.get('result') == INSIDE: return True, 'first chapter checked: not clearly outside the accepted voice'
    c = rec.get('continued') or {}
    if str(c.get('reason', '')).strip(): return True, f'first chapter {rec.get("result")}, carried on with a recorded reason: {c["reason"]}'
    return False, f'the first chapter is {rec.get("result")}: {"; ".join(rec.get("why") or [])}. Listen before voicing the rest; his ear decides'


def through_chapter_1(secs):
    """-> how many of these sections, in script order, belong to the sample: everything up to the last line of chapter 1."""
    first = next((s for s in secs if s.lower().startswith('chapter')), None)
    return len(secs) if first is None else max(i for i, s in enumerate(secs) if s == first) + 1


def beyond(rows):
    """Do these rows (any order) hold anything after chapter 1? A file with no chapter sections holds nothing to hold back."""
    for r in rows:
        s = str(r.get('sec', '')).lower()
        if s in ('payoff', 'close'): return True
        if s.startswith('chapter') and not s.startswith('chapter 1'): return True
    return False


def concern(rows, video, exag='0.65', cfg='0.35'):
    """For a voice job: -> what to say when these rows are part of a NEW full narration past chapter 1 and the voice is not cleared, else None.
    Silent for: the hook / promise / chapter 1 (the sample itself), passages added to a voiced narration (new_only), lines with no chapter at all,
    and retakes of the plain flow (the video already has a full body voice)."""
    if not rows or not beyond(rows) or all(r.get('new_only') for r in rows): return None
    if not rows[0].get('takes') and (pathlib.Path(video) / 'voice/body_sentences.json').exists(): return None
    try: ok, why = cleared(video, key_of_rows(rows, video, exag, cfg))
    except Exception as e: ok, why = False, f'the first-chapter check could not be read ({type(e).__name__}: {e})'
    return None if ok else 'FIRST CHAPTER: ' + why


def hold(rows, video, exag='0.65', cfg='0.35'):
    """-> a refusal, only while the block switch is on; else None."""
    why = concern(rows, video, exag, cfg) if blocking() else None
    return f'{why}. Nothing more is voiced; to carry on: {cont_cmd(video)}' if why else None


def check(video, wav, sentences, key, config=None):
    """Measure, judge, record. -> (exit code, text). The exit code is 0 unless the block switch is on."""
    groups, block = [], False
    try:
        cfg = load_config(config); block = cfg.get('block') is True
        metrics, extra = measure(wav, sentences)
        held, lines = judge(metrics, cfg)
        result, why = (OUTSIDE if held else INSIDE), [cfg['measures'][n]['outside'] for n in held]
        groups = [g for g in cfg['groups'] if any(cfg['measures'][n]['group'] == g for n in held)]
        lines.append('How sure: ' + cfg['sure'])
    except Exception as e:      # no measurement is never reported as a pass
        metrics, extra, lines, result, why = {}, {}, [], UNMEASURED, [f'{type(e).__name__}: {e}']
    write_record(video, dict(voice=key, result=result, why=why, blocking=block, metrics=metrics, **extra,
                             when=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), continued=None))
    then = 'The rest is held until a reason is recorded.' if block else 'Advice only: nothing is held.'
    head = {INSIDE: 'FIRST CHAPTER: not clearly flatter, more distant or breathier than the voice he accepted.',
            OUTSIDE: f'FIRST CHAPTER: it sounds {" and ".join(groups)} than the voice he accepted: listen before voicing the rest. {then}',
            UNMEASURED: f'FIRST CHAPTER: COULD NOT MEASURE (not a pass): {"; ".join(why)}. Listen before voicing the rest. {then}'}[result]
    text = [head] + lines
    if extra.get('breaths_at_s'): text.append('breaths before words at (s): ' + ', '.join(map(str, extra['breaths_at_s'][:12])))
    if block and result != INSIDE: text.append('to carry on: ' + cont_cmd(video))
    return ({INSIDE: 0, OUTSIDE: 1, UNMEASURED: 2}[result] if block else 0), '\n'.join(text)


def carry_on(video, reason):
    rec = read_record(video)
    if not rec: raise SystemExit('FIRST CHAPTER: there is no check to carry on from: run `check` first (continue records why a checked chapter goes on)')
    if len(reason.strip()) < 10: raise SystemExit('FIRST CHAPTER: give a real reason (his words, or what was checked)')
    rec['continued'] = dict(reason=reason.strip(), when=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'))
    write_record(video, rec)
    return f'FIRST CHAPTER: reason recorded: {reason.strip()}'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('step', choices=['check', 'continue', 'show']); ap.add_argument('args', nargs='*'); ap.add_argument('--reason', default='')
    ap.add_argument('--name', default=''); ap.add_argument('--version', default=''); ap.add_argument('--exag', default='0.65'); ap.add_argument('--cfg', default='0.35')
    o = ap.parse_args(argv)
    if o.step == 'show' and len(o.args) == 2:
        metrics, extra = measure(*o.args); print(json.dumps(dict(metrics, **extra))); return 0
    if o.step == 'continue' and len(o.args) == 1:
        print(carry_on(o.args[0], o.reason)); return 0
    if o.step == 'check' and len(o.args) == 3:
        if not o.name and list((pathlib.Path(o.args[0]) / 'voice').glob('directed_*_job*.json')):
            ap.error('this video has a directed narration: name the voice being checked with --name and --version')
        code, text = check(o.args[0], o.args[1], o.args[2], key_of(o.args[0], o.name or None, o.version or None, o.exag, o.cfg)); print(text); return code
    ap.error('check VIDEO WAV SENTENCES | continue VIDEO --reason "..." | show WAV SENTENCES')


if __name__ == '__main__':
    sys.exit(main())

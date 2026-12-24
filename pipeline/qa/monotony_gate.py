#!/usr/bin/env python3
"""Monotony report: does the narration vary in pitch, pace, loudness and pauses, or does it sound flat? (Albert, 22 Dec 2026 22:49 ET:
"The tonality is too monotonous.") A REPORT, not a pass line: every limit in monotony.json is PROVISIONAL, OURS, 24 Dec 2026, not a rule
of Albert's. It cannot tell the narration he called monotone from two he approved (pitch, pace and loudness read the same).

usage: python3 pipeline/qa/monotony_gate.py NARRATION.wav SENTENCES.json [--out REPORT.md] [--json OUT.json] [--offset S] [--measure]
  SENTENCES.json = [{"t0":..., "dur":..., "text":..., "say":...}, ...] (body_sentences.json from the assemble step)
  --offset   seconds added to every listed time (the hook's length turns body time into video time)
  --measure  print the numbers only and exit 0 (calibration); it writes no report
Exit: 0 every provisional limit met; 1 flat (the limits missed and the flat stretches are listed, with times); 2 could not measure.

In the voice stage (check_saved, called by contract_check): a body nobody measured is a FAIL; a flat one is a WARN that lists the flat
stretches. The stage measures the audio AGAIN and refuses a saved report whose numbers, narration, timings, limits or tool differ.
To accept a narration (flat, or one that cannot be measured), Albert says so and it is recorded for that video and that voice file:
  box in status.md:  - [ ] **Albert** accepts narration voice <first 12 of the wav's sha256> as it is (monotony check)
  python3 scripts/approve.py record content/<folder> --box "narration voice <12>" --words "<his words>" --source "<where, when>"

What is measured, per sentence: the middle pitch (semitones), speaking rate (letters of the SPOKEN text a second), loudness, and the
pause after it, all read from the audio itself. What counts is sameness BETWEEN sentences: pitch moving inside a sentence was already
normal on the cut Albert called monotone (research, 22 Dec 2026).
Needs numpy, scipy, soundfile, num2words (requirements-tests.txt). About a minute of one CPU for a 16 minute narration; no model, no GPU."""
import argparse, hashlib, json, math, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = pathlib.Path(__file__).resolve().parent / 'monotony.json'
SR, HOP, WIN, NFFT = 16000, 320, 768, 2048
FMIN, FMAX = 60.0, 300.0
# the limits a narration is compared with (all PROVISIONAL, OURS, 24 Dec 2026): config key -> (metric, 'min' or 'max')
LIMITS = {'pitch_level_sd_st_min': ('pitch_level_sd_st', 'min'), 'pitch_level_sd_st_max': ('pitch_level_sd_st', 'max'),
          'pitch_level_p10_p90_st_min': ('pitch_level_p10_p90_st', 'min'), 'pitch_step_median_st_min': ('pitch_step_median_st', 'min'),
          'rate_cv_min': ('rate_cv', 'min'), 'rate_cv_max': ('rate_cv', 'max'), 'loudness_sd_db_min': ('loudness_sd_db', 'min'),
          'long_pause_share_min': ('long_pause_share', 'min'), 'pitch_windows_lively_share_min': ('pitch_windows_lively_share', 'min'),
          'flat_runs_max': ('flat_runs', 'max')}
NEEDED = list(LIMITS) + ['flat_run_sentences', 'flat_step_st', 'flat_rate_change', 'window_s', 'window_f0_sd_over_mean', 'long_pause_s', 'jump_warn_st',
                         'min_sentences', 'min_measured_share']
REPORTS = '*_monotony_body.md'
LABEL = 'provisional, ours, 24 Dec 2026'
# the box Albert's recorded word must answer, as scripts/approve.py writes its label into memory/APPROVALS.md
ACCEPT_BOX = 'Albert accepts narration voice {} as it is (monotony check)'


class CannotMeasure(Exception):
    pass


def load_config(path=None):
    path = pathlib.Path(path or CONFIG)
    try: c = json.loads(path.read_text())
    except (OSError, ValueError) as e: raise CannotMeasure(f'the threshold file {path.name} cannot be read ({type(e).__name__})')
    missing = [k for k in NEEDED if not isinstance(c.get(k), (int, float)) or isinstance(c.get(k), bool) or not math.isfinite(c[k])]
    if missing: raise CannotMeasure(f'the threshold file {path.name} lacks a number for: {", ".join(missing)}')
    return c


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''): h.update(block)
    return h.hexdigest()


def spoken_letters(sentence):
    """Letters of the sentence AS SAID: digits become words, so "$176 billion" and its spoken form count alike."""
    from num2words import num2words
    s = str(sentence.get('say') or sentence.get('text') or '')
    def words(m):
        raw = m.group(0).replace(',', '')
        n = float(raw) if '.' in raw else int(raw)
        year = isinstance(n, int) and 1900 <= n <= 2099 and ',' not in m.group(0)
        return ' ' + num2words(n, to='year' if year else 'cardinal') + ' '
    s = re.sub(r'\d[\d,]*(?:\.\d+)?', words, s.replace('%', ' percent ').replace('$', ' dollars '))
    return sum(ch.isalpha() for ch in s)


def read_audio(path):
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly
    try: a, sr = sf.read(str(path), dtype='float32', always_2d=True)
    except Exception as e: raise CannotMeasure(f'the narration {pathlib.Path(path).name} cannot be read ({type(e).__name__})')
    if not len(a): raise CannotMeasure('the narration is empty')
    y = a.mean(axis=1)
    if not np.isfinite(y).all(): raise CannotMeasure('the narration holds samples that are not numbers')
    if sr != SR:
        g = math.gcd(SR, sr); y = resample_poly(y, SR // g, sr // g).astype('float32')
    return y


def frames(y):
    """Per 20 ms: pitch in Hz (0 = no clear pitch) and level in dB. YIN (de Cheveigne and Kawahara 2002) in numpy, batched."""
    import numpy as np
    lo, hi = int(SR / FMAX), int(SR / FMIN) + 1
    size = WIN + hi
    n = len(y) // HOP
    pad = np.concatenate([np.zeros(size // 2, 'float32'), y, np.zeros(size, 'float32')])
    f0, db = np.zeros(n), np.full(n, -120.0)
    for start in range(0, n, 1000):
        idx = np.arange(start, min(start + 1000, n))
        x = pad[idx[:, None] * HOP + np.arange(size)[None, :]].astype('float64')
        head = x[:, :WIN]
        db[idx] = 10 * np.log10(np.mean(x[:, size // 2 - HOP:size // 2 + HOP] ** 2, axis=1) + 1e-12)
        r = np.fft.irfft(np.conj(np.fft.rfft(head, 2 * NFFT)) * np.fft.rfft(x, 2 * NFFT), 2 * NFFT)[:, :hi]
        e = np.concatenate([np.zeros((len(idx), 1)), np.cumsum(x ** 2, axis=1)], axis=1)
        d = np.maximum(e[:, WIN:WIN + 1] + (e[:, WIN:WIN + hi] - e[:, :hi]) - 2 * r, 0)
        d[:, 0] = 0
        cum = np.cumsum(d[:, 1:], axis=1)
        c = np.ones_like(d); c[:, 1:] = d[:, 1:] * np.arange(1, hi) / np.where(cum > 0, cum, 1)
        seg = c[:, lo:hi - 1]
        dip = (seg < 0.15) & (seg <= c[:, lo + 1:hi])          # the first dip below the threshold, at its bottom
        tau = np.where(dip.any(axis=1), dip.argmax(axis=1), seg.argmin(axis=1)) + lo
        rows = np.arange(len(idx))
        a, b, g = c[rows, tau - 1], c[rows, tau], c[rows, tau + 1]
        den = a - 2 * b + g
        shift = np.where(np.abs(den) > 1e-12, 0.5 * (a - g) / np.where(np.abs(den) > 1e-12, den, 1), 0)
        f = SR / (tau + np.clip(shift, -1, 1))
        f0[idx] = np.where((b < 0.3) & (f >= FMIN) & (f <= FMAX), f, 0)
    return f0, db


def load_sentences(path):
    try: rows = json.loads(pathlib.Path(path).read_text())
    except (OSError, ValueError) as e: raise CannotMeasure(f'the timing file {pathlib.Path(path).name} cannot be read ({type(e).__name__})')
    if not isinstance(rows, list) or not rows: raise CannotMeasure('the timing file is not a list of sentences')
    last = 0.0
    for i, r in enumerate(rows):
        try: t0, dur = float(r['t0']), float(r['dur'])
        except (KeyError, TypeError, ValueError): raise CannotMeasure(f'sentence {i + 1} has no t0 / dur')
        if not (math.isfinite(t0) and math.isfinite(dur)) or dur <= 0 or t0 < last - 0.05: raise CannotMeasure(f'sentence {i + 1}: times are wrong or out of order')
        last = t0
    return rows


def measure(wav, sentences, cfg):
    """-> {'rows': per sentence, 'metrics': ..., 'stretches': [...]}. Raises CannotMeasure rather than guessing."""
    import numpy as np
    S = load_sentences(sentences)
    y = read_audio(wav)
    seconds = len(y) / SR
    end = float(S[-1]['t0']) + float(S[-1]['dur'])
    if abs(end - seconds) > 2.0: raise CannotMeasure(f'the narration is {seconds:.1f} s long but its timing file ends at {end:.1f} s: they are not from the same take')
    f0, db = frames(y)
    top = float(np.percentile(db, 95))
    if top < -50: raise CannotMeasure(f'the narration is silent or nearly so (loudest parts {top:.0f} dB)')
    speech = db > top - 30
    rows = []
    for i, s in enumerate(S):
        a, b = int(float(s['t0']) * SR / HOP), min(int((float(s['t0']) + float(s['dur'])) * SR / HOP), len(db))
        on = np.flatnonzero(speech[a:b])
        if not len(on): continue
        first, last = a + int(on[0]), a + int(on[-1]) + 1
        hz = f0[first:last][(f0[first:last] > 0) & speech[first:last]]
        letters = spoken_letters(s)
        if len(hz) < 25 or letters < 1: continue
        rows.append({'i': i, 't0': first * HOP / SR, 't1': last * HOP / SR, 'text': str(s.get('text') or s.get('say') or ''), 'hz': float(np.median(hz)),
                     'rate': letters / ((last - first) * HOP / SR),
                     'db': float(10 * np.log10(np.mean(10 ** (db[first:last][speech[first:last]] / 10))))})
    if len(rows) < cfg['min_sentences']: raise CannotMeasure(f'only {len(rows)} sentences could be measured; at least {int(cfg["min_sentences"])} are needed')
    if len(rows) < cfg['min_measured_share'] * len(S): raise CannotMeasure(f'only {len(rows)} of {len(S)} sentences could be measured: the timing file or the audio is wrong')
    ref = float(np.median([r['hz'] for r in rows]))
    for r in rows: r['st'] = 12 * math.log2(r['hz'] / ref)
    for r, nxt in zip(rows, rows[1:]):
        r['pause'] = max(0.0, nxt['t0'] - r['t1']) if nxt['i'] == r['i'] + 1 else None
    rows[-1]['pause'] = None
    st = np.array([r['st'] for r in rows]); rate = np.array([r['rate'] for r in rows]); loud = np.array([r['db'] for r in rows])
    pauses = np.array([r['pause'] for r in rows if r['pause'] is not None])
    if not len(pauses): raise CannotMeasure('no pause between sentences could be measured')
    # flat stretches: a run of neighbouring sentences in which each sounds like the one before it, in pitch AND in pace
    stretches, run = [], [0]
    def close():
        if len(run) >= cfg['flat_run_sentences']:
            p, q = run[0], run[-1] + 1
            stretches.append({'t0': round(rows[p]['t0'], 1), 't1': round(rows[q - 1]['t1'], 1), 'sentences': [rows[p]['i'] + 1, rows[q - 1]['i'] + 1],
                              'pitch_range_st': round(float(st[p:q].max() - st[p:q].min()), 2),
                              'rate_cv': round(float(rate[p:q].std() / rate[p:q].mean()), 3), 'starts': rows[p]['text'][:90]})
    for k in range(1, len(rows)):
        if abs(st[k] - st[k - 1]) < cfg['flat_step_st'] and abs(rate[k] - rate[k - 1]) / rate[k - 1] < cfg['flat_rate_change']: run.append(k)
        else:
            close(); run = [k]
    close()
    # sliding windows: pitch spread over mean inside each window (Hincks 2005: under about 0.15 sounds monotone)
    w, lively = int(cfg['window_s'] * SR / HOP), []
    for k in range(0, max(len(f0) - w + 1, 1), w):
        hz = f0[k:k + w][(f0[k:k + w] > 0) & speech[k:k + w]]
        if len(hz) >= w // 5: lively.append(hz.std() / hz.mean() >= cfg['window_f0_sd_over_mean'])
    if not lively: raise CannotMeasure('no window holds enough voiced speech to measure')
    jumps = [round(rows[k]['t0'], 1) for k in range(1, len(rows)) if abs(st[k] - st[k - 1]) > cfg['jump_warn_st']]
    metrics = {'sentences': len(rows), 'pitch_level_sd_st': float(st.std()), 'pitch_level_p10_p90_st': float(np.percentile(st, 90) - np.percentile(st, 10)),
               'pitch_step_median_st': float(np.median(np.abs(np.diff(st)))), 'rate_cv': float(rate.std() / rate.mean()), 'loudness_sd_db': float(loud.std()),
               'long_pause_share': float((pauses >= cfg['long_pause_s']).mean()), 'pause_median_s': float(np.median(pauses)),
               'pitch_windows_lively_share': float(np.mean(lively)), 'flat_runs': len(stretches)}
    return {'rows': rows, 'metrics': {k: round(v, 3) for k, v in metrics.items()}, 'stretches': stretches, 'jumps': jumps}


def judge(metrics, cfg):
    """-> the failed limits, each as a sentence."""
    out = []
    for key, (name, kind) in LIMITS.items():
        v, lim = metrics[name], cfg[key]      # a metric that is missing raises: never a pass
        if (v < lim) if kind == 'min' else (v > lim): out.append(f'{name} is {v} (must be {"at least" if kind == "min" else "at most"} {lim})')
    return out


def accepted_by_albert(video_name, wav_sha, ledger=None):
    """-> his recorded words when memory/APPROVALS.md (written only by scripts/approve.py) holds his yes, FOR THIS VIDEO, on the box that
    names THIS voice file; else None. An unreadable ledger accepts nothing."""
    try: text = pathlib.Path(ledger or ROOT / 'memory/APPROVALS.md').read_text()
    except OSError: return None
    want = ACCEPT_BOX.format(wav_sha[:12])
    found = None
    for line in text.splitlines():
        c = [x.strip() for x in line.strip().strip('|').split(' | ')]
        if len(c) >= 6 and c[1] == video_name and c[2].startswith(want): found = c[3].strip('" ') if c[4] == 'yes' else None      # a later "no" takes it back
    return found


def clock(t): return f'{int(t // 60)}:{t % 60:04.1f}'


def table_of(res):
    return {k: float(v) for k, v in res['metrics'].items()}


def stretch_lines(res, offset):
    return [f'{clock(s["t0"] + offset)}-{clock(s["t1"] + offset)}' for s in res['stretches']]


def report(res, fails, cfg, stamp, offset=0.0):
    out = [f'Stamp: wav={stamp["wav"]} sentences={stamp["sentences"]} config={stamp["config"]} tool={stamp["tool"]}', f'Result: {"FLAT" if fails else "VARIED"}', '',
           f'# Monotony report (a report, not a pass line: every limit is {LABEL})', '',
           f'| measure | this narration | limit ({LABEL}) |', '|---|---|---|']
    lim = {}
    for key, (name, kind) in LIMITS.items(): lim.setdefault(name, []).append(f'{">=" if kind == "min" else "<="} {cfg[key]}')
    out += [f'| {k} | {v} | {" and ".join(lim.get(k, ["-"]))} |' for k, v in res['metrics'].items()]
    if fails: out += ['', '## Limits missed'] + [f'- {f}' for f in fails]
    out += ['', f'## Flat stretches ({len(res["stretches"])}; times {f"with {offset} s added" if offset else "from the start of the file"})']
    out += [f'- {clock(s["t0"] + offset)} to {clock(s["t1"] + offset)}, sentences {s["sentences"][0]}-{s["sentences"][1]}: pitch within {s["pitch_range_st"]} st, '
            f'pace CV {s["rate_cv"]}. Starts: "{s["starts"]}"' for s in res['stretches']] or ['- none']
    if res['jumps']: out += ['', f'WARN: pitch jumps over {cfg["jump_warn_st"]} st between neighbours (may sound pasted) at ' + ', '.join(clock(t + offset) for t in res['jumps'][:20])]
    return '\n'.join(out) + '\n'


def stamp_of(wav, sentences, config):
    return {'wav': sha256(wav), 'sentences': sha256(sentences)[:16], 'config': sha256(config or CONFIG)[:16], 'tool': sha256(__file__)[:16]}


def hook_length(video):
    """Seconds of the hook, so listed times are video times; 0 when there is no readable hook timing."""
    try:
        last = json.loads((video / 'voice/hook_sentences.json').read_text())[-1]
        return round(float(last['t0']) + float(last['dur']), 1)
    except (OSError, ValueError, KeyError, IndexError, TypeError): return 0.0


def body_audio(video):
    """The narration the render would use (pipeline/qa/voice_check.py pick_narration: the video folder, else Hugging Face by media.json)."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import voice_check
    try: p = voice_check.pick_narration(video, ROOT / 'WORK' / 'monotony' / video.name, 'body')
    except SystemExit as e: raise CannotMeasure(str(e))
    if not p: raise CannotMeasure('there is no body narration on disk and media.json does not name one')
    return p


def check_saved(video, config=None, ledger=None):
    """The voice stage (contract_check): -> (level, message). The audio is measured again here; no saved number is trusted.
    Not measured (no audio, cannot measure, no current report, a report that does not match the audio) = FAIL. Flat = WARN, never FAIL:
    no limit is a rule until Albert confirms it by ear."""
    video, config = pathlib.Path(video), pathlib.Path(config or CONFIG)
    bs = video / 'voice/body_sentences.json'
    if not bs.exists(): return 'WARN', 'MONOTONY: no voice/body_sentences.json yet'
    cmd = f'python3 pipeline/qa/monotony_gate.py content/{video.name}/voice/body.wav content/{video.name}/voice/body_sentences.json --out content/{video.name}/audits/<date>_monotony_body.md'
    wav = None
    try:
        cfg = load_config(config)
        if sha256(bs)[:16] in cfg.get('before_rule', []): return 'PASS', 'MONOTONY: this narration was voiced before 22 Dec 2026; a new voicing is measured'
        wav = body_audio(video)
        want = stamp_of(wav, bs, config)
        words = accepted_by_albert(video.name, want['wav'], ledger)
        if words: return 'PASS', f'MONOTONY: Albert accepts this voice file as it is ("{words}", memory/APPROVALS.md)'
        res = measure(wav, bs, cfg)
        offset = hook_length(video)
        head = 'Stamp: ' + ' '.join(f'{k}={want[k]}' for k in ('wav', 'sentences', 'config', 'tool')) + '\n'
        saved = sorted((video / 'audits').glob(REPORTS))
        cur = [f for f in saved if f.read_text().startswith(head)]
        if not cur:
            why = 'none is saved in audits/' if not saved else f'{saved[-1].name} is of another narration, timings, limits or tool version'
            return 'FAIL', f'MONOTONY: the body has no current report ({why}): {cmd}'
        table = {k: float(v) for k, v in re.findall(r'^\| (\w+) \| (-?[\d.]+) \|', cur[-1].read_text(), re.M)}
        now = table_of(res)
        wrong = [k for k in now if k not in table or abs(table[k] - now[k]) > 0.02]
        if wrong: return 'FAIL', f'MONOTONY: {cur[-1].name} does not match its audio ({", ".join(wrong[:4])} differ when measured again): run it again: {cmd}'
        fails = judge(res['metrics'], cfg)
        if not fails: return 'PASS', f'MONOTONY: {cur[-1].name}: the narration meets every limit ({LABEL})'
        where = ', '.join(stretch_lines(res, offset)) or 'none'
        return 'WARN', f'MONOTONY: flat stretches at {where} (video time); {len(fails)} limit(s) missed, {LABEL}, not a rule: {cur[-1].name}'
    except (CannotMeasure, OSError, ValueError, KeyError, ImportError) as e:
        return 'FAIL', f'MONOTONY: not measured ({type(e).__name__}: {e}); not a pass. {cmd}'


def write_atomic(path, text):
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f'.tmp{os.getpid()}')
    tmp.write_text(text); os.replace(tmp, path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('wav'); ap.add_argument('sentences'); ap.add_argument('--out'); ap.add_argument('--json'); ap.add_argument('--offset', type=float, default=0.0)
    ap.add_argument('--measure', action='store_true'); ap.add_argument('--config')
    a = ap.parse_args(argv)
    try:
        if a.out and not a.out.endswith('.md'): raise CannotMeasure('--out must be a .md report path')
        if a.out and not a.measure: pathlib.Path(a.out).unlink(missing_ok=True)      # an older report never stands for a run that fails
        cfg = load_config(a.config)
        res = measure(a.wav, a.sentences, cfg)
        if a.measure:
            print(json.dumps({'metrics': res['metrics'], 'stretches': res['stretches'], 'jumps': res['jumps']}, indent=1))
            if a.json: write_atomic(a.json, json.dumps(res, indent=1))
            return 0
        fails = judge(res['metrics'], cfg)
        stamp = stamp_of(a.wav, a.sentences, a.config)
        text = report(res, fails, cfg, stamp, a.offset)
        if a.out: write_atomic(a.out, text)
        if a.json: write_atomic(a.json, json.dumps(dict(res, stamp=stamp, fails=fails), indent=1))
        print(text, end='')
        return 1 if fails else 0
    except CannotMeasure as e:
        print(f'MONOTONY: COULD NOT MEASURE (not a pass): {e}')
        return 2
    except Exception as e:      # a missing package or a bug is also "no measurement", never "flat" (exit 1) and never a pass
        print(f'MONOTONY: COULD NOT MEASURE (not a pass): {type(e).__name__}: {e}')
        return 2


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Monotony gate: does the narration vary in pitch, pace, loudness and pauses, or does it sound flat? (Albert, 22 Dec 2026 22:49 ET:
"The tonality is too monotonous.")

usage: python3 pipeline/qa/monotony_gate.py NARRATION.wav SENTENCES.json [--out REPORT.md] [--json OUT.json] [--offset S]
                                             [--exceptions FILE.json] [--measure]
  SENTENCES.json = [{"t0":..., "dur":..., "text":..., "say":...}, ...] (body_sentences.json from the assemble step)
  --offset   seconds added to every listed time (the hook's length turns body time into video time)
  --measure  print the numbers only and exit 0 (calibration); it writes no report, so it can never stand for a pass
  --exceptions  accept ONE narration (by its sha256) on Albert's own recorded words (channel file format below)
Exit: 0 pass; 1 flat (the failed measures and the flat stretches are listed, with times); 2 could not measure (never a pass).

What is measured, per sentence: the middle pitch (semitones), speaking rate (letters of the SPOKEN text a second), loudness, and the
pause after it, all read from the audio itself (no job file is trusted). What fails is sameness BETWEEN sentences: pitch moving inside a
sentence was already normal on the cut Albert called monotone (research, 22 Dec 2026).
Thresholds: pipeline/qa/monotony.json, provisional until Albert confirms them by ear.
Exceptions file: [{"wav_sha256": "<64 hex>", "albert_words": "<his words, 15+ characters, as in memory/CORRECTIONS.md>", "reason": "..."}]
Needs numpy, scipy, soundfile, num2words (requirements-tests.txt). About a minute of one CPU for a 16 minute narration; no model, no GPU."""
import argparse, hashlib, json, math, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = pathlib.Path(__file__).resolve().parent / 'monotony.json'
SR, HOP, WIN, NFFT = 16000, 320, 768, 2048
FMIN, FMAX = 60.0, 300.0
# the limits that can fail a narration: config key -> (metric, 'min' or 'max')
LIMITS = {'pitch_level_sd_st_min': ('pitch_level_sd_st', 'min'), 'pitch_level_sd_st_max': ('pitch_level_sd_st', 'max'),
          'pitch_level_p10_p90_st_min': ('pitch_level_p10_p90_st', 'min'), 'pitch_step_median_st_min': ('pitch_step_median_st', 'min'),
          'rate_cv_min': ('rate_cv', 'min'), 'rate_cv_max': ('rate_cv', 'max'), 'loudness_sd_db_min': ('loudness_sd_db', 'min'),
          'long_pause_share_min': ('long_pause_share', 'min'), 'pitch_windows_lively_share_min': ('pitch_windows_lively_share', 'min'),
          'flat_runs_max': ('flat_runs', 'max')}
NEEDED = list(LIMITS) + ['flat_run_sentences', 'flat_step_st', 'flat_rate_change', 'window_s', 'window_f0_sd_over_mean', 'long_pause_s', 'jump_warn_st',
                         'min_sentences', 'min_measured_share']
REPORTS = '*_monotony_body.md'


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


def norm(s): return ' '.join(str(s).split()).lower()


def quoted_from_albert(words, corrections=None):
    """True when the words (15+ characters) stand among Albert's exact words in memory/CORRECTIONS.md."""
    try: text = pathlib.Path(corrections or ROOT / 'memory/CORRECTIONS.md').read_text()
    except OSError: return False
    if "## Albert's exact words" not in text: return False
    exact = norm(text.split("## Albert's exact words", 1)[1].split('\n## ', 1)[0])
    return len(norm(words)) >= 15 and norm(words) in exact


def exception_for(path, wav_sha, corrections=None):
    """-> (entry or None, why). Only Albert's own recorded words accept a narration that measures flat, and only that one file."""
    try: rows = json.loads(pathlib.Path(path).read_text())
    except (OSError, ValueError) as e: return None, f'the exceptions file cannot be read ({type(e).__name__})'
    if not isinstance(rows, list): return None, 'the exceptions file is not a list'
    for r in rows:
        if not isinstance(r, dict) or r.get('wav_sha256') != wav_sha: continue
        if not quoted_from_albert(r.get('albert_words', ''), corrections): return None, "the quoted words are not among Albert's exact words in memory/CORRECTIONS.md (or it cannot be read)"
        if len(str(r.get('reason', '')).strip()) < 15: return None, 'the entry has no reason'
        return r, ''
    return None, 'no entry names this narration file (wav_sha256)'


def clock(t): return f'{int(t // 60)}:{t % 60:04.1f}'


def report(res, fails, cfg, stamp, offset=0.0, accepted=None):
    verdict = 'PASS' if not fails else ('ACCEPTED' if accepted else 'FLAT')
    out = [f'Stamp: wav={stamp["wav"]} sentences={stamp["sentences"]} config={stamp["config"]}', f'Verdict: {verdict}', '',
           '# Monotony check' + ('' if cfg.get('confirmed_by_owner') else ' (thresholds provisional: Albert has not confirmed them by ear)'), '',
           '| measure | this narration | limit |', '|---|---|---|']
    lim = {}
    for key, (name, kind) in LIMITS.items(): lim.setdefault(name, []).append(f'{">=" if kind == "min" else "<="} {cfg[key]}')
    out += [f'| {k} | {v} | {" and ".join(lim.get(k, ["-"]))} |' for k, v in res['metrics'].items()]
    if fails: out += ['', '## Failed'] + [f'- {f}' for f in fails]
    if accepted: out += ['', f'Accepted-words: {" ".join(accepted["albert_words"].split())}', f'Reason: {accepted["reason"]}']
    out += ['', f'## Flat stretches ({len(res["stretches"])}; times {f"with {offset} s added" if offset else "from the start of the file"})']
    out += [f'- {clock(s["t0"] + offset)} to {clock(s["t1"] + offset)}, sentences {s["sentences"][0]}-{s["sentences"][1]}: pitch within {s["pitch_range_st"]} st, '
            f'pace CV {s["rate_cv"]}. Starts: "{s["starts"]}"' for s in res['stretches']] or ['- none']
    if res['jumps']: out += ['', f'WARN: pitch jumps over {cfg["jump_warn_st"]} st between neighbours (may sound pasted) at ' + ', '.join(clock(t + offset) for t in res['jumps'][:20])]
    return '\n'.join(out) + '\n'


def check_saved(video, config=None, corrections=None):
    """For the voice stage (contract_check): is this video's body measured, on these timings and these thresholds? -> (level, message).
    Missing, stale or unreadable = FAIL. A measured-flat narration is WARN until Albert confirms the thresholds, FAIL after."""
    video, config = pathlib.Path(video), pathlib.Path(config or CONFIG)
    bs = video / 'voice/body_sentences.json'
    if not bs.exists(): return 'WARN', 'MONOTONY: no voice/body_sentences.json yet'
    cmd = f'python3 pipeline/qa/monotony_gate.py content/{video.name}/voice/body.wav content/{video.name}/voice/body_sentences.json --out content/{video.name}/audits/<date>_monotony_body.md'
    try:
        cfg = load_config(config)
        want, conf = sha256(bs)[:16], sha256(config)[:16]
        if want in cfg.get('before_rule', []): return 'PASS', 'MONOTONY: this narration was voiced before the rule of 22 Dec 2026; a new voicing is measured'
        saved = sorted((video / 'audits').glob(REPORTS))
        for f in reversed(saved):
            text = f.read_text()
            m = re.match(r'Stamp: wav=([0-9a-f]{64}) sentences=([0-9a-f]{16}) config=([0-9a-f]{16})\n', text)
            if not m or m.group(2) != want or m.group(3) != conf: continue
            wav = video / 'voice/body.wav'
            if wav.exists() and sha256(wav) != m.group(1): continue
            table = {k: float(v) for k, v in re.findall(r'^\| (\w+) \| (-?[\d.]+) \|', text, re.M)}
            fails = judge(table, cfg)
            if not fails: return 'PASS', f'MONOTONY: {f.name}: the narration varies (every limit met)'
            said = re.search(r'^Accepted-words: (.+)$', text, re.M)
            if said and quoted_from_albert(said.group(1), corrections): return 'PASS', f'MONOTONY: {f.name}: measured flat, accepted on Albert\'s recorded words'
            level = 'FAIL' if cfg.get('confirmed_by_owner') else 'WARN'
            return level, f'MONOTONY: {f.name}: flat on {len(fails)} limit(s): ' + '; '.join(fails[:3]) + ('' if level == 'FAIL' else ' (thresholds provisional)')
        why = 'none is saved in audits/' if not saved else f'{saved[-1].name} was measured on another narration or other thresholds'
        return 'FAIL', f'MONOTONY: the body has not been measured ({why}): {cmd}'
    except (CannotMeasure, OSError, ValueError, KeyError) as e:
        return 'FAIL', f'MONOTONY: could not check ({type(e).__name__}: {e}); not a pass. {cmd}'


def write_atomic(path, text):
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f'.tmp{os.getpid()}')
    tmp.write_text(text); os.replace(tmp, path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('wav'); ap.add_argument('sentences'); ap.add_argument('--out'); ap.add_argument('--json'); ap.add_argument('--offset', type=float, default=0.0)
    ap.add_argument('--exceptions'); ap.add_argument('--measure', action='store_true'); ap.add_argument('--config')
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
        stamp = {'wav': sha256(a.wav), 'sentences': sha256(a.sentences)[:16], 'config': sha256(a.config or CONFIG)[:16]}
        accepted = None
        if fails and a.exceptions:
            accepted, why = exception_for(a.exceptions, stamp['wav'])
            if not accepted: print(f'MONOTONY: exception not used: {why}')
        text = report(res, fails, cfg, stamp, a.offset, accepted)
        if a.out: write_atomic(a.out, text)
        if a.json: write_atomic(a.json, json.dumps(dict(res, stamp=stamp, fails=fails), indent=1))
        print(text, end='')
        return 0 if not fails or accepted else 1
    except CannotMeasure as e:
        print(f'MONOTONY: COULD NOT MEASURE (not a pass): {e}')
        return 2
    except Exception as e:      # a missing package or a bug is also "no measurement", never "flat" (exit 1) and never a pass
        print(f'MONOTONY: COULD NOT MEASURE (not a pass): {type(e).__name__}: {e}')
        return 2


if __name__ == '__main__':
    sys.exit(main())

"""Listen-back check: transcribe the voice-over with Whisper and flag sentences that don't come back as written.
Catches mispronounced names, wrong years, swallowed words, and (13 Dec 2026) unclear words, rushed last words and
statements that don't fall at the end. Free (faster-whisper, CPU). Every flag is a 'listen to this', not an automatic fail.
usage: python listen_check.py audio.wav sentences.json [out.md]   (also writes out.json for qa_report.py)
sentences.json = [{"text":..., "t0":..., "dur":...}, ...] (from pipeline/voice/assemble.py: hook_sentences.json or body_sentences.json).

Added 17 Dec 2026 (flaw V14, channel/PILOT_LESSONS.md rows 77-78):
  --close   the close listen: only the sentences with a date or a known name (pipeline/voice/spoken_forms.py), each cut out (1.0 s either side, or the
            passage's edges) and heard by
            Whisper medium.en with no prompt; FORM? when the heard text does not show "the 22nd of January" or the name. Whisper small
            (the default pass) wrote a spoken "the twenty-second of January" as "22 January" and "CUDA" as "cootie", so its text proves
            neither. Save it as audits/<date>_listen_close.md.
  Every report starts with a Stamp line (the sentences file's sha256, the model, the mode). The body's full report saved as
  audits/<date>_listen_body.md and the close one as audits/<date>_listen_close.md, both stamped with the current body_sentences.json,
  are what contract_check --stage render (LISTEN-BODY) asks for: a report left in /tmp counts for nothing (16 Dec 2026, PILOT_LESSONS 79)."""
import json, re, sys, difflib, hashlib
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.claude', 'skills', 'capital-unwrapped-brand', 'scripts'))
from say import normalize

def words(s):
    """Canonical words: years spoken, other numbers -> '#', no dollar words, so formatting differences don't count."""
    s = normalize(s.replace('$', ' ')).lower().replace('-', ' ')
    s = re.sub(r"\d[\d,]*(?:\s*\.\s*\d+)?", " # ", s)
    w = [x for x in re.findall(r"[a-z#']+", s) if x not in ('dollar', 'dollars', 'percent', '%')]
    out = []
    for x in w:
        if x == '#' and out and out[-1] == '#': continue
        out.append(x)
    return out

def nums_seq(s):
    """Every number as digits (13 Dec 2026: a take said "$76 billion" for "$176 billion" and the word check, which
    treats all numbers as '#', missed it). Spoken-out numbers in Whisper's text are rare; it writes digits."""
    s = re.sub(r'(\d)\s*,\s*(?=\d{3}\b)', r'\1', s)   # Whisper writes "$10 ,000"
    s = re.sub(r'(\d)\s+\.(\d)', r'\1.\2', s)                 # Whisper writes "$11 .50"
    s = re.sub(r'\b(?:a|one)\s+hundred\b', '100', s, flags=re.I)   # "a hundred dollars" for the script's "100 dollars"
    s = re.sub(r'(?<![\d.])\.(\d)', r'0.\1', s)               # ".79" for "0.79"
    s = re.sub(r'(\d+) dollars? and (\d{1,2}) cents?', lambda m: f'{m.group(1)}.{int(m.group(2)):02d}', s)   # "$11.50"
    s = s.replace(',', '')
    s = re.sub(r'(\d)\s*\.\s*(\d)', r'\1.\2', s)
    s = re.sub(r'(\d+(?:\.\d+)?)\s*(thousand|million|billion|trillion)\b', lambda m: format((Decimal(m.group(1)) * SCALE[m.group(2).lower()]).normalize(), 'f'), s, flags=re.I)
    return re.findall(r'\d+(?:\.\d+)?', s)


def nums(s):
    """The numbers of a text as digits, sorted (the same numbers in any order)."""
    return sorted(nums_seq(s))

ONES = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}
ORD = {w: i + 1 for i, w in enumerate('first second third fourth fifth sixth seventh eighth ninth'.split())}
ORD.update({w: 10 + i for i, w in enumerate('tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth'.split())})
ORD.update({'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90})
DEC = {w: 10 * (i + 2) for i, w in enumerate('twenties thirties forties fifties sixties seventies eighties nineties'.split())}   # "the nineties", "nineteen sixties"
from decimal import Decimal
SCALE = {'thousand': Decimal(10) ** 3, 'million': Decimal(10) ** 6, 'billion': Decimal(10) ** 9, 'trillion': Decimal(10) ** 12}
NUMWORDS = set(ONES) | set(TENS) | set(ORD) | set(DEC) | {'hundred', 'thousand', 'million', 'billion', 'trillion', 'and', 'point', 'oh', 'a', 'half'}

def _group(tk, i):
    """A group below 100 starting at tk[i]: (value, next index) or None. Tens + ones merge ('thirty one'); a teen or a lone ones/tens stands alone."""
    if i >= len(tk): return None
    if tk[i] in TENS:
        if i + 1 < len(tk) and tk[i + 1] in ONES and 1 <= ONES[tk[i + 1]] <= 9: return TENS[tk[i]] + ONES[tk[i + 1]], i + 2
        if i + 1 < len(tk) and tk[i + 1] in ORD and 1 <= ORD[tk[i + 1]] <= 9: return TENS[tk[i]] + ORD[tk[i + 1]], i + 2      # "twenty second", "thirty first"
        return TENS[tk[i]], i + 1
    if tk[i] in ONES: return ONES[tk[i]], i + 1
    if tk[i] in ORD: return ORD[tk[i]], i + 1
    if tk[i] in DEC: return DEC[tk[i]], i + 1
    return None

def _cardinal(tk, i):
    """One number from tk[i:]: (text, next index) or None. Handles 'two hundred and fifteen point nine', 'a hundred', and years
    spoken as two pairs ('nineteen ninety five', 'twenty twenty six', 'twenty sixteen', 'nineteen oh five')."""
    n = len(tk)
    if tk[i] == 'a':
        if i + 1 < n and tk[i + 1] in ('hundred', 'thousand'): tk = tk[:i] + ['one'] + tk[i + 1:]
        elif i + 1 < n and tk[i + 1] in ('million', 'billion', 'trillion'): return '1', i + 1       # "a million": the scale word stays in the text
        else: return None
    g = _group(tk, i)
    if g is None: return None
    val, j = g
    if val >= 10 and val < 100 and j < n and tk[j] in DEC: return str(val * 100 + DEC[tk[j]]), j + 1      # "nineteen sixties" -> 1960
    if 1 <= val <= 9 and tk[i] in ONES and j < n and tk[j] in TENS:
        g3 = _group(tk, j)                                    # "one twenty-eight" for 128, "two fifty-six" for 256
        if g3 and g3[0] >= 10 and g3[0] < 100: return str(val * 100 + g3[0]), g3[1]
    if j < n and tk[j] not in ('hundred', 'thousand'):     # a year: two pairs
        if val >= 10:
            if tk[j] == 'oh' and j + 1 < n and tk[j + 1] in ONES and 1 <= ONES[tk[j + 1]] <= 9: return str(val * 100 + ONES[tk[j + 1]]), j + 2
            g2 = _group(tk, j)
            if g2 and g2[0] >= 10: return str(val * 100 + g2[0]), g2[1]
    total, cur = 0, val
    while j < n:
        if tk[j] == 'hundred': cur *= 100; j += 1
        elif tk[j] == 'thousand': total += cur * 1000; cur = 0; j += 1
        else: break
        k = j + 1 if (j < n and tk[j] == 'and' and j + 1 < n and _group(tk, j + 1)) else j      # "two hundred AND fifteen"
        g2 = _group(tk, k)
        if g2 and (tk[j - 1] in ('hundred', 'thousand')) and g2[0] < 100: cur += g2[0]; j = g2[1]
    out = str(total + cur)
    if j + 2 < n + 0 and tk[j:j + 3] == ['and', 'a', 'half']: return out + '.5', j + 3          # "three and a half"
    if j < n and tk[j] == 'point' and j + 1 < n and tk[j + 1] in ONES and ONES[tk[j + 1]] < 10:
        d = ''; j += 1
        while j < n and tk[j] in ONES and ONES[tk[j]] < 10: d += str(ONES[tk[j]]); j += 1
        out += '.' + d
    return out, j

def words_to_digits(s):
    """Spoken numbers in a transcript -> digits ('thirteen times' -> '13 times'; 'two hundred and fifteen point nine billion' -> '215.9 billion').
    A bare 'one' is left alone (it is mostly the pronoun); 'a hundred' counts. Digits already there stay."""
    s = re.sub(r'(?<=[A-Za-z])-(?=[A-Za-z])', ' ', s)
    toks = re.findall(r"[A-Za-z']+|\d[\d,]*(?:\.\d+)?|[^\sA-Za-z\d]|\s+", s)
    out, i = [], 0
    while i < len(toks):
        if toks[i].lower() in NUMWORDS and toks[i].lower() != 'and':
            words, idx = [], []
            j = i
            while j < len(toks):       # a run of number words, spaces between; any punctuation ends it
                if toks[j].isspace(): j += 1; continue
                if toks[j].lower() in NUMWORDS: words.append(toks[j].lower()); idx.append(j); j += 1
                else: break
            res, k, last = [], 0, i
            while k < len(words):
                if words[k] == 'point' and k + 1 < len(words) and words[k + 1] in ONES and ONES[words[k + 1]] < 10:     # "point seven nine" for 0.79
                    d, m_ = '', k + 1
                    while m_ < len(words) and words[m_] in ONES and ONES[words[m_]] < 10: d += str(ONES[words[m_]]); m_ += 1
                    res.append((idx[k], idx[m_ - 1], '0.' + d)); k = m_; continue
                c = _cardinal(words, k) if words[k] not in ('and', 'point', 'oh', 'half') else None
                if c is None: k += 1; continue
                txt, nk = c
                if words[k:nk] in (['one'],) and not (nk < len(words) and words[nk] in SCALE and words[nk] != 'thousand'): k = nk; continue          # the pronoun (but "one million" is a number)
                res.append((idx[k], idx[nk - 1], txt)); k = nk
            pos = i
            for a, b, txt in res:
                out.append(''.join(toks[pos:a])); out.append(txt); pos = b + 1
            out.append(''.join(toks[pos:j])); i = j
        else:
            out.append(toks[i]); i += 1
    return ''.join(out)

CODE = re.compile(r"\b[A-Za-z]+-?\d+[A-Za-z]*\b")    # NV1, H100, DGX-1, GB200: product codes the voice spells out by the video's pronounce.json, not numbers said as numbers
def _same(w, h):
    """A script number and a heard one are the same number; a four-figure decade ('1990') is also heard as 'the nineties' ('90')."""
    return w == h or (len(w) == 4 and w.endswith('0') and h == w[2:] and '.' not in w)

def number_check(script_text, heard):
    """NUMBER? gate (review 05 #2, round 2): every number the script says must be heard, IN ORDER, whether the transcript wrote digits or words.
    Words heard as numbers count (ordinals 'the eighth', decades 'the nineties', 'three and a half', 'a million', 'one twenty-eight' for 128).
    Product codes that start with letters (NV1, H100, DGX-1) are not numbers said. Returns (bad, missing): the script's numbers that are not heard in the script's order
    (swapped numbers fail: '31 percent in 13 days' for '13 percent in 31 days'), and a number of 10 or more that is heard more often than the script has it
    (a doubled '31 31 times', listed as 'N (heard twice)'). A number heard but not in the script is otherwise not a fault; nothing heard when the script has one is."""
    want = nums_seq(words_to_digits(CODE.sub(' ', script_text)))
    hn = []
    for x in nums_seq(words_to_digits(heard)):
        if '.' in x: hn.append(x.split('.')[0])      # "11 dollars and three eighths" heard as "$11.38"
        hn.append(x)
    missing, pos = [], 0
    for w in want:
        k = next((i for i in range(pos, len(hn)) if _same(w, hn[i])), None)
        if k is None: missing.append(w)
        else: pos = k + 1
    raw = nums_seq(words_to_digits(heard))
    for x in sorted(set(want)):
        if len(x.split('.')[0]) >= 2 and sum(1 for h in raw if _same(x, h)) > want.count(x) + 0 and x not in missing: missing.append(f'{x} (heard twice)')
    return bool(missing), missing

UNSURE = 0.60   # Whisper word probability below this = listen to it (content words only: short function words are often unsure)
SMALL = set('a an and the of to in on at it its is was were be by for or as so if but that this with from than then who which what how you he she they we his her their our'.split())

def end_fall(audio, t_end, sr=16000):
    """Pitch change over a statement's last ~0.25 s against the 0.4 s before it (negative = falls, as a statement should)."""
    try: import numpy as np, librosa
    except ImportError: return None      # no pitch tool: the rising / flat statement flags are skipped
    a = audio[max(0, int((t_end - 0.9) * sr)):int(t_end * sr)]
    if len(a) < sr * 0.5: return None
    f0, _, _ = librosa.pyin(a, fmin=60, fmax=300, sr=sr)
    f0 = f0[~np.isnan(f0)]
    if len(f0) < 12: return None
    k = max(4, len(f0) // 3)
    return float(np.median(f0[-k:]) / np.median(f0[:-k]) - 1)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voice'))
import spoken_forms
CLOSE_MODEL = 'medium.en'


def stamp(sj, model, mode, wav=None):
    """The report's first line under the title: which timings it was run on (by content, never by file time), the model, the mode."""
    heard = f"; sound {os.path.basename(wav)} sha256 {hashlib.sha256(open(wav, 'rb').read()).hexdigest()}" if wav else ''      # 29 Dec 2026: the sound judged, by content
    return f"Stamp: sentences {os.path.basename(sj)} sha256 {hashlib.sha256(open(sj, 'rb').read()).hexdigest()[:16]}; model {model}; mode {mode}{heard}"


def read_stamp(text):
    """-> dict(sha=..., model=..., mode=...) from a saved report's text, or None when it carries no stamp (a report from before 17 Dec 2026)."""
    m = re.search(r'^Stamp: sentences \S+ sha256 ([0-9a-f]{16}); model (\S+); mode (\w+)', text, re.M)
    return dict(sha=m.group(1), model=m.group(2), mode=m.group(3)) if m else None


def sha16(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]


def close_targets(rows, names=None):
    """The rows the close listen hears: every sentence with a date or a known name."""
    return [r for r in rows if spoken_forms.expected(r['text'], names)]


CLOSE_PAD = 1.0      # seconds of the passage kept either side of a close clip (17 Dec 2026: 0.3 s cut "the ... of" off "the 22nd of February", a false FORM?)


def close_window(r, rows, total_s, pad=CLOSE_PAD):
    """-> (start, end) in seconds of the clip the close listen hears for sentence `r`: the sentence plus `pad` either side, but never past the audio or past the
    edges of its own passage (the rows that share its `p`), so the neighbour's words are not heard as this sentence's."""
    a, b = r['t0'] - pad, r['t0'] + r['dur'] + pad
    same = [x for x in rows if x.get('p') is not None and x.get('p') == r.get('p')]
    if same: a, b = max(a, min(x['t0'] for x in same)), min(b, max(x['t0'] + x['dur'] for x in same))
    a, b = max(0.0, min(a, r['t0'])), min(total_s, max(b, r['t0'] + r['dur']))
    return a, b


def close_main(wav, sj, out=None):
    """--close: each date / known-name sentence cut out (1.0 s of its passage either side) and heard by medium.en, no prompt; FORM? when a form is missing."""
    try: from faster_whisper import WhisperModel
    except ImportError: raise SystemExit('LISTEN CHECK: needs faster-whisper (pip install faster-whisper)')
    import subprocess, numpy as np
    rows = json.load(open(sj)); tg = close_targets(rows)
    m = WhisperModel(CLOSE_MODEL, device='cpu', compute_type='int8')
    pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.float32); rep = []
    for r in tg:
        w0, w1 = close_window(r, rows, len(audio) / 16000)
        a = audio[int(w0 * 16000):int(w1 * 16000)]
        segs, _ = m.transcribe(a, beam_size=5, language='en')
        heard = ' '.join(x.text for x in segs).strip()
        miss = spoken_forms.missing(r['text'], heard)
        rep.append(dict(t0=round(r['t0'], 2), sim=round(difflib.SequenceMatcher(None, words(r['text']), words(heard)).ratio(), 3),
                        flags=('FORM? ' + '; '.join(miss)) if miss else '', text=r['text'], heard=heard))
    bad = [x for x in rep if x['flags']]
    lines = [f"# Close listen ({CLOSE_MODEL}): {len(bad)} of {len(tg)} date / name sentences not heard in their spoken form\n", stamp(sj, CLOSE_MODEL, 'close', wav), '']
    for x in sorted(rep, key=lambda x: (not x['flags'], x['t0'])):
        lines.append(f"- {int(x['t0'] // 60)}:{x['t0'] % 60:04.1f} {x['flags'] or 'OK'}\n  - script: {x['text']}\n  - heard:  {x['heard']}")
    txt = '\n'.join(lines); print(txt)
    if out:
        open(out, 'w').write(txt + '\n')
        json.dump(rep, open(re.sub(r'\.md$', '', out) + '.json', 'w'), indent=1)
    return len(bad)


def main(wav, sj, out=None):
    try: from faster_whisper import WhisperModel   # imported here so the number logic can be tested without the model
    except ImportError: raise SystemExit('LISTEN CHECK: needs faster-whisper (pip install faster-whisper)')
    rows = json.load(open(sj))
    m = WhisperModel('small.en', device='cpu', compute_type='int8')
    import subprocess, numpy as np
    pcm = subprocess.run(['ffmpeg','-loglevel','error','-i',wav,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5, language='en')
    W = [(w.start, w.end, w.word, w.probability) for s in segs for w in s.words]
    rep = []
    for r in rows:
        a, b = r['t0'] - 0.15, r['t0'] + r['dur'] + 0.15
        heard = ' '.join(w for s, e, w, p in W if r['t0'] - 0.25 <= (s + e) / 2 < r['t0'] + r['dur'] - 0.05)
        exp, got = words(r['text']), words(heard)
        sim = difflib.SequenceMatcher(None, exp, got).ratio()
        # every number in the script must be heard (13 Dec 2026: spelled-out words the script keeps as words, "a hundred",
        # come back as digits, so extra heard numbers are not a fault; a missing or changed one is)
        bad_num, _missing = number_check(r['text'], heard)
        flags = []
        if bad_num: flags.append('NUMBER?')
        # 13 Dec 2026 (Albert's v5 watch-through): a slurred "Risks" came back as the right word, so the text check passed.
        # Whisper's confidence in it was 0.64 against 0.92-0.94 in the other takes. Flag unsure words that aren't names.
        ws = [(s, e, w, p) for s, e, w, p in W if r['t0'] - 0.25 <= (s + e) / 2 < r['t0'] + r['dur'] - 0.05]
        names = {x.lower().strip(".,'") for x in re.findall(r"(?<!^)(?<![.?!] )\b[A-Z][a-zA-Z']+", r['text'])}
        unsure = [w.strip() for s, e, w, p in ws[1:] if p < UNSURE and len(w.strip(".,!?'\" ")) > 3
                  and w.strip(".,!?'\" ").lower() not in names | SMALL]
        if unsure: flags.append('UNCLEAR? ' + ', '.join(unsure))
        # the railway line: last word squeezed into ~0.14 s a syllable and the pitch did not fall at the full stop
        if ws and r['text'].rstrip().endswith('.'):
            s, e, w, p = ws[-1]
            ww = re.sub(r'e$', '', w.lower().strip(".,!?-'\" "))            # silent final e
            syl = max(1, len(re.findall(r'[aeiouy]+', ww)))
            if (e - s) / syl < 0.135: flags.append(f'RUSHED END? "{w.strip()}" {e - s:.2f}s')
            fall = end_fall(audio, r['t0'] + r['dur'])
            last_in_para = r is rows[-1] or rows[rows.index(r) + 1].get('p') != r.get('p')
            if fall is not None and fall > 0.03: flags.append(f'ENDS RISING? pitch {fall:+.0%}')
            elif fall is not None and fall > -0.01 and last_in_para: flags.append(f'ENDS FLAT? pitch {fall:+.0%}')
        if sim < 0.85 or flags:
            rep.append((0.0 if bad_num else sim, ' '.join(f'{f}' for f in flags) + (' | ' if flags else '') + r['text'], heard.strip(), r['t0']))
    nf = len(close_targets(rows))
    lines = [f"# Listen-back check: {len(rep)} of {len(rows)} sentences to listen to (worst first)\n", stamp(sj, 'small.en', 'full', wav),
             f"{nf} sentences carry a date or a known name: this pass (Whisper small) cannot prove how they were said; run the close listen (--close).", '']
    def rank(x):   # wrong words and numbers first, then rising statements and unclear words, then the rest
        sim, t, h, t0 = x
        return (sim, 0 if 'RISING' in t else 1, 0 if 'UNCLEAR' in t else 1, t0)
    for sim, t, h, t0 in sorted(rep, key=rank):
        lines.append(f"- {int(t0//60)}:{t0%60:04.1f} ({sim:.2f})\n  - script: {t}\n  - heard:  {h}")
    txt = '\n'.join(lines); print(txt)
    if out:
        open(out, 'w').write(txt + '\n')
        json.dump([dict(t0=round(t0, 2), sim=round(sim, 3), flags=t.split(' | ')[0] if ' | ' in t else '', text=t.split(' | ')[-1], heard=h)
                   for sim, t, h, t0 in sorted(rep, key=rank)], open(re.sub(r'\.md$', '', out) + '.json', 'w'), indent=1)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--close']
    if len(args) not in (2, 3): raise SystemExit(__doc__)
    (close_main if '--close' in sys.argv[1:] else main)(*args)

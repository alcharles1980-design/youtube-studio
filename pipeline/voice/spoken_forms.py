"""Spoken forms a take must be HEARD to say (added 17 Dec 2026; flaw V14, channel/PILOT_LESSONS.md rows 76-78).

Whisper "small" with no prompt writes a spoken "the twenty-second of January" as "22 January" and "CUDA" as "cootie" (NVIDIA v2 fix,
17 Dec 2026), so its text cannot prove how a date or a name was said. This module says, for one sentence, which forms the heard text
must show, and whether a heard text shows them:
  - a date in the script ("22 January 1999", "January 22") must be heard as an ordinal with the month: "the 22nd of January",
    "twenty-second of January", "January the 22nd". A bare "22 January" does not prove it (that is how the v1 mistake looked).
  - a known name (pipeline/voice/known_names.txt) in the sentence must be heard as that word (case and a possessive 's ignored), or as a spelling variant listed in
    VARIANTS below (CUDA: Kuda); a real mistake such as "cootie" is not a variant.
Used by pipeline/voice/pick_takes.py (a take whose heard text shows every form is preferred) and pipeline/qa/listen_check.py --close
(medium.en on the date and name sentences only; FORM? when a form is missing). Test: tests/test_pipeline_close_listen.py.
usage: python3 pipeline/voice/spoken_forms.py "sentence" "heard text"      (prints the forms and what is missing)"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
MONTHS = 'January February March April May June July August September October November December'.split()
_M = '|'.join(MONTHS)
_ONES = 'first second third fourth fifth sixth seventh eighth ninth'.split()
_TEENS = 'tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth'.split()


def ordinal_words(n):
    """1..31 -> 'first' .. 'thirty-first'."""
    if 1 <= n <= 9: return _ONES[n - 1]
    if 10 <= n <= 19: return _TEENS[n - 10]
    tens = {20: 'twenty', 30: 'thirty'}
    if n in (20, 30): return {20: 'twentieth', 30: 'thirtieth'}[n]
    return f'{tens[n - n % 10]}-{_ONES[n % 10 - 1]}'


def _suffix(n):
    return 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')


def dates_in(text):
    """The dates of a script sentence -> [(day, month)]: '22 January', '22nd January', 'the 13th of September', 'January 22'."""
    out = []
    for m in re.finditer(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(' + _M + r')\b', text):
        out.append((int(m.group(1)), m.group(2)))
    for m in re.finditer(r'\b(' + _M + r')\s+(?:the\s+)?(\d{1,2})(?:st|nd|rd|th)?\b(?!\d)', text):
        if int(m.group(2)) <= 31: out.append((int(m.group(2)), m.group(1)))
    return [d for d in out if 1 <= d[0] <= 31]


def date_heard(day, month, heard):
    """True when HEARD says DAY MONTH as an ordinal with the month ('the 22nd of January', 'twenty second of January', 'January the 22nd')."""
    ow = ordinal_words(day).replace('-', '[- ]')
    od = rf'(?:{day}{_suffix(day)}|{ow})'
    h = heard.replace('\u2011', '-')
    return bool(re.search(rf'\b{od}\s+of\s+{month}\b', h, re.I) or re.search(rf'\b{month},?\s+the\s+{od}\b', h, re.I))


# Spelling variants a good medium.en listen writes for a name that WAS said right (17 Dec 2026: the close listen of video 2 wrote CUDA as "Kuda", Malachowsky as
# "Malachowski", Krizhevsky as "Krzyzewski"; a human re-listen heard the right words). Only listed variants count; "cootie" (the real mistake, PILOT_LESSONS 77) is not one.
VARIANTS = {'CUDA': {'kuda'}, 'Malachowsky': {'malachowski'}, 'Krizhevsky': {'krzyzewski'}}


def known_names(path=None):
    f = pathlib.Path(path) if path else HERE / 'known_names.txt'
    if not f.exists(): return set()
    return {x.strip() for x in f.read_text().splitlines() if x.strip() and not x.startswith('#')}


def _words(s):
    s = s.replace('\u2019', "'")
    out = {re.sub(r"(?:'s|s')$", '', w).lower() for w in re.findall(r"[A-Za-z][A-Za-z']*", s)}
    # a token written with dots or a hyphen inside is the same word: "U.S." for US, "DG-X1" for DGX (close listen on video 2, 17 Dec 2026)
    out |= {re.sub(r'[^a-z]', '', re.sub(r"(?:'s|s')$", '', t.lower())) for t in s.split()}
    return out - {''}


def expected(text, names=None):
    """What the heard text of TEXT must show -> list of labels: 'date: the 22nd of January', 'name: CUDA'."""
    names = known_names() if names is None else names
    out = [f'date: the {d}{_suffix(d)} of {m}' for d, m in dates_in(text)]
    seen = set()
    for w in re.findall(r"[A-Za-z][A-Za-z]*", text):
        if w in names and w.lower() not in seen:
            seen.add(w.lower()); out.append(f'name: {w}')
    return out


def missing(text, heard, names=None):
    """The labels of expected(TEXT) that HEARD does not show (empty = every date and name heard in its spoken form)."""
    hw = _words(heard); out = []
    for lab in expected(text, names):
        kind, _, what = lab.partition(': ')
        if kind == 'date':
            m = re.match(r'the (\d+)\w\w of (\w+)', what)
            if not date_heard(int(m.group(1)), m.group(2), heard): out.append(lab)
        elif what.lower() not in hw and not (VARIANTS.get(what, set()) & hw): out.append(lab)
    return out


def prefer(cands, text, names=None, key='heard'):
    """pick_takes' rule (17 Dec 2026, PILOT_LESSONS 78): the takes whose heard text shows every expected form; when none does, all of
    them, and the second value says so (the line must be close-listened: listen_check.py --close). -> (takes, missing_or_None)."""
    if not expected(text, names): return cands, None
    ok = [c for c in cands if not missing(text, c.get(key, ''), names)]
    if ok: return ok, None
    return cands, sorted({lab for c in cands for lab in missing(text, c.get(key, ''), names)})


if __name__ == '__main__':
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    print('expected:', expected(sys.argv[1])); print('missing: ', missing(sys.argv[1], sys.argv[2]))

#!/usr/bin/env python3
"""STORY: a company or person story is told through its lead person's own words (RULES R27; standard: channel/STORY_STANDARD.md).

Albert, 29 Dec 2026, on SpaceX v6: "the story telling approach made all the difference and so did the quotes / We need to set
this as our new standard and approach". Run by contract_check.py at every stage, for videos whose folder is dated 2026-12-29 or
later with metadata.json structure.type A (company) or B (founder or investor). Every limit below is ours, set from the v6 film.

The lead is metadata.json "lead" (e.g. "Elon Musk"). A spoken quote is the lead's when a claims.yaml row whose "quote" holds it
has "speaker" naming the lead. A "quote moment" is a script paragraph with one or more of them.
  FAIL  fewer than 6 moments; none within the first 320 spoken words (about two minutes at 160 a minute); a stretch of more
        than 900 words with none (between two moments, or from the last to the end); a spoken quote with no row dated in "as_of".
  WARN  instead of the first three, when outline.md says no usable words exist and who speaks instead, on two lines:
        "No usable words: <why>" and "Speaks instead: <who>". The dated-row FAIL stays.

  python3 pipeline/qa/story_check.py content/<folder>      prints the measurement (any date), then the findings
"""
import datetime, pathlib, re, sys

FROM = '2026-12-29'
TYPES = ('A', 'B')
MIN_MOMENTS = 6         # v6: 10; NVIDIA: 10
FIRST_WITHIN = 320      # words; v6: 238; NVIDIA: 41
MAX_STRETCH = 900       # words; v6: 698; NVIDIA: 735
WPM = 160
QUOTED = re.compile(r'["“]([^"”]+)["”]|‘([^‘’]{12,})’')


def plain(s):
    return ' '.join(re.sub(r"[^a-z0-9' ]+", ' ', str(s).lower().replace('’', "'")).split())


def dated(row):
    try: datetime.date.fromisoformat(str(row.get('as_of'))); return True
    except ValueError: return False


def measure(spoken, rows, lead):
    """spoken: [(section, note, text)] -> (positions of the lead's quote moments in words, total words, quotes with no dated row)."""
    surname = plain(lead).split()[-1] if plain(lead) else ''
    held = [(plain(r.get('quote')), r) for r in rows if r.get('quote')]
    at, total, undated = [], 0, []
    for _, _, text in spoken:
        first = None
        for m in QUOTED.finditer(text):
            q = m.group(1) or m.group(2)
            if len(q.split()) < 3: continue
            mine = [r for h, r in held if f' {plain(q)} ' in f' {h} ']
            if not any(dated(r) for r in mine): undated.append(q)
            if first is None and surname and any(surname in plain(r.get('speaker') or '').split() for r in mine):
                first = total + len(text[:m.start()].split())
        if first is not None: at.append(first)
        total += len(text.split())
    return at, total, undated


def stretch(at, total):
    """the longest run of words with no quote, between two moments or after the last (the opening has its own limit)."""
    return max((b - a for a, b in zip(at, at[1:] + [total])), default=total)


def no_words_statement(v):
    """-> who speaks instead, when outline.md states that the lead left no usable words; else None."""
    f = v / 'outline.md'
    text = f.read_text() if f.exists() else ''
    why = re.search(r'(?m)^[\s>*-]*No usable words:[ \t]*([^<\n]{10,})$', text)
    who = re.search(r'(?m)^[\s>*-]*Speaks instead:[ \t]*([^<\n]{3,})$', text)
    return who.group(1).strip() if why and who else None


def check(v, spoken, rows, add):
    import json
    v = pathlib.Path(v)
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', v.name)
    if not m or m.group(1) < FROM: return
    try: meta = json.loads((v / 'metadata.json').read_text()); kind = str((meta.get('structure') or {}).get('type') or '').strip().upper()
    except (OSError, ValueError, AttributeError): meta, kind = {}, ''
    if kind[:1] not in ('A', 'B', 'C', 'D', 'E'):
        add('FAIL', 'STORY: metadata.json structure.type is missing, so nobody can tell whether this is a company or person story (A or B; R27)'); return
    if kind[:1] not in TYPES: return
    lead = str(meta.get('lead') or '').strip()
    if not lead:
        add('FAIL', 'STORY: metadata.json "lead" is empty: name the person the story is told through (channel/STORY_STANDARD.md)'); return
    at, total, undated = measure(spoken, rows, lead)
    for q in undated:
        add('FAIL', f'STORY: the spoken quote "{q[:80]}" has no ledger row with a date (as_of: YYYY-MM-DD)')
    instead = no_words_statement(v)
    bad = []
    if len(at) < MIN_MOMENTS: bad.append(f'{len(at)} spoken quote(s) of {lead}, the standard is at least {MIN_MOMENTS} (rows with speaker: {lead})')
    if not at or at[0] > FIRST_WITHIN: bad.append(f"none of {lead}'s quotes is in the first two minutes ({FIRST_WITHIN} words)")
    if at and stretch(at, total) > MAX_STRETCH:
        bad.append(f'{stretch(at, total)} words (about {stretch(at, total) / WPM:.1f} min) with no quote of {lead}; the limit is {MAX_STRETCH}')
    for b in bad:
        add('WARN' if instead else 'FAIL', f'STORY: {b}' + (f' (outline.md: no usable words; {instead} speaks instead)' if instead else ''))
    if not bad and not undated:
        add('PASS', f'STORY: {len(at)} quote moments of {lead}, first at word {at[0]}, longest stretch {stretch(at, total)} words of {total}')


def main(folder):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import json, yaml
    from safety_check import read_script
    v = pathlib.Path(folder).resolve()
    spoken = read_script(v / 'script.md')[0]
    rows = [r for r in (yaml.safe_load((v / 'claims.yaml').read_text()) or {}).get('claims') or []]
    meta = json.loads((v / 'metadata.json').read_text())
    lead = meta.get('lead') or meta.get('name_in_thumbnails') or ''
    at, total, undated = measure(spoken, rows, lead)
    print(f'lead {lead or "(none)"}: {len(at)} quote moments at words {at} of {total}; longest stretch {stretch(at, total)}; undated quotes {len(undated)}')
    out = []; check(v, spoken, rows, lambda lvl, msg: out.append((lvl, msg)))
    for lvl, msg in out: print(f'{lvl:4}  {msg}')
    return sum(l == 'FAIL' for l, _ in out)


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1]) else 0)

#!/usr/bin/env python3
"""Put the scriptwriter's proposed `says` into claims.yaml when that is safe (30 Dec 2026, Albert: "Get the upgrades done first").
Before this, every script draft waited for a source-researcher session only to copy the new wording into the ledger (Marvell: four times).

usage: python3 scripts/ledger_apply.py content/<folder> <says file> [--dry-run] [--by scriptwriter]
       python3 scripts/ledger_apply.py content/<folder> --verify-staged          (run by .githooks/commit-msg)
The says file is `says: {c01: [words], ...}` (the file contract_check --says reads). Each list REPLACES that row's says.

A row is applied only when nothing but `says` changes and every NEW wording (a wording the row already has is not judged again):
  - outside its quotation marks, is the row's own words: one unbroken run of one sentence of its fact, quote or present says ("a", "an",
    "the" aside), keeping that sentence's hedges; around a quotation only the row's own speaker and "said";
  - stands in a spoken paragraph of script.md;
  - holds no number, date or name that the row's own fact, value, unit, as_of, source, quote, speaker or counterparty does not hold
    (never its note: a note can hold what was refused), and its figures agree with the row's value as contract_check reads them;
  - has quotation marks only around the row's own quote, word for word, inside one unbroken part of it, with its recording confirmed
    where the row has a recording_check (also when script.md puts the marks and the says does not); the status is never touched;
  - brings no negation, superlative, "only/first/every" or "because" that the row's own words do not have;
  - is not on a row marked `sensitive: true`.
Everything else goes to drafts/needs_researcher.md with the reason. What was applied is added to drafts/ledger_apply_log.md (who proposed
it, old words, new words). Running it twice changes nothing. So it applies restatements, trims and removals; script wording of its own
goes to the researcher (30 Dec 2026: a looser rule applied a clause no source held, Marvell c149). Exit 0 = ran (read the counts); 2 = could not run."""
import datetime, hashlib, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import yaml
import contract_check as cc
from safety_check import read_script

SUPPORT = ('fact', 'unit', 'source', 'quote', 'speaker', 'counterparty')      # plus value and as_of; never note, url or says
MONTHS = 'january february march april may june july august september october november december'.split()
MON = r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)'
DATE = re.compile(rf'\b(?:(?P<d1>\d{{1,2}})(?:st|nd|rd|th)? (?P<m1>{MON})\b\.?(?:,? (?P<y1>(?:19|20)\d\d))?'
                  rf'|(?P<m2>{MON})\b\.? (?P<d2>\d{{1,2}})(?!\d|,\d|\.\d)(?:st|nd|rd|th)?(?:,? (?P<y2>(?:19|20)\d\d))?'
                  rf'|(?P<m3>{MON})\b\.?,? (?P<y3>(?:19|20)\d\d)'
                  rf'|(?P<iy>(?:19|20)\d\d)-(?P<im>\d\d)-(?P<id>\d\d))')
BARE_MONTH = re.compile(r'\b(January|February|April|June|July|August|September|October|November|December|(?<=in )May|(?<=In )May|(?<=In )March|(?<=in )March)\b')
YEAR = re.compile(r'(?<![\d$.,])\b(19|20)(\d\d)\b(?![,.]\d|\s?(?:million|billion|percent|%|dollars))')
CLAIM_WORDS = {'a negation': r"\b(?:no|not|never|nobody|none|nothing|nowhere|without|cannot|neither|nor)\b|n't\b",
               'a superlative or "only/first"': r'\b(?:only|first|largest|biggest|smallest|highest|lowest|most|record|sole|best|worst)\b',
               '"every" or "always"': r'\b(?:every|everyone|everything|always|entire)\b',
               'a cause': r'\b(?:because|caused?|thanks to|led to|so that)\b'}
# words that open a sentence without naming anyone (beside contract_check's COMMON)
OPENERS = set("""Asked All Also Another Any Around As Both Can Could Did Do Does Had Has Have How Is Are Was Were May Might Must Now Once One
Said Says Should Some Such Than Then They Things Today Together Was Will Would Which Its Let Look Put Take Nothing Nobody None Never Instead
Back Next Last First Later Earlier Again Yet Too Very Much More Less Few Several Other Others Same Each Either Whether Where While Whose""".split())


# words whose loss changes a claim: a matched sentence that holds one is only restated by a wording that keeps it
HEDGES = set("""may might can could would should will expect expects expected plan plans planned forecast aim aims about around roughly nearly almost
up most least if unless until not no never none only some part partly less more than agreed proposed announced alleged charged according
reported reportedly says said claims claimed estimated estimate unaudited""".split())


class CannotRun(Exception): pass


def low(t): return str(t).replace('’', "'").lower()


def support_text(row):
    return ' \n '.join(str(row.get(k) or '') for k in SUPPORT)


def dates_in(text):
    """-> ([(day|None, month|None, year|None)], the text with those dates blanked)."""
    out = []; month = lambda m: next(i for i, n in enumerate(MONTHS, 1) if n.startswith(m.lower()[:3]))
    def take(m):
        g = m.groupdict()
        if g['iy']: out.append((int(g['id']), int(g['im']), int(g['iy'])))
        else:
            d, y = g['d1'] or g['d2'], g['y1'] or g['y2'] or g['y3']
            out.append((int(d) if d else None, month(g['m1'] or g['m2'] or g['m3']), int(y) if y else None))
        return ' , '
    rest = DATE.sub(take, str(text))
    rest = BARE_MONTH.sub(lambda m: (out.append((None, month(m.group(1)), None)), ' , ')[1], rest)
    rest = YEAR.sub(lambda m: (out.append((None, None, int(m.group(1) + m.group(2)))), ' , ')[1], rest)
    return out, rest


def numbers(text):
    """-> [(matched words, values it may mean, is a percentage, the rounding its last digit allows)] as contract_check reads them."""
    out = []; t = cc.norm(text)
    for m in cc.NUM.finditer(t):
        g = m.group(0); vals = cc.spoken_values(g)
        if not vals: continue
        core = re.sub(r'[^\d.]', '', g).strip('.'); mult = next((x for w, x in cc.MULT.items() if re.search(rf'\b{w}\b', g)), 1)
        dec = len(core.split('.')[1]) if '.' in core else 0; pct = bool(re.search(r'%|percent|per cent', g))
        out.append((g.strip(), vals, pct, 0.5 * 10 ** -dec * mult if (mult > 1 or dec or pct) else 0))
    return out


def word_value(w):
    units = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
    tens = dict(twenty=20, thirty=30, forty=40, fifty=50, sixty=60, seventy=70, eighty=80, ninety=90)
    total = 0
    for p in re.split(r'[ -]', w):
        if p in units: total += units.index(p)
        elif p in tens: total += tens[p]
        else: return None
    return total


def names_in(phrase, ordinary):
    """the capitalised words that name someone or something. A sentence's first word is a name unless it is an ordinary word."""
    out = []
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9'’&.\-]*", phrase):
        w = re.sub(r"(?:['’](?:s|ll|re|ve|d|m)|n['’]t)$", '', m.group(0).strip(".'’-"))
        if len(w) < 2 or not any(c.isupper() for c in w) or w in cc.COMMON or w.lower() in MONTHS: continue
        before = phrase[:m.start()].rstrip(' "“‘(')
        if (not before or before[-1] in '.?!:') and w[1:].islower() and (w in OPENERS or w.lower() in ordinary): continue
        out.append(w)
    return out


def quoted(text):
    return [m.group(1) or m.group(2) for m in cc.QUOTED.finditer(text)]


def in_quote(words, quote):
    """word for word, inside one part of the row's quote ("..." joins two places: never one spoken sentence)."""
    q = f' {cc.qnorm(words)} '
    return bool(cc.qnorm(words)) and any(q in f' {cc.qnorm(part)} ' for part in re.split(r'\.\.\.|…|\[[^\]]*\]', str(quote or '')))


def unconfirmed(row):
    """not yet heard, or listened for and not confirmed: somebody has to hear it, which this tool cannot (c276: the captions printed a wrong word)."""
    r = str(row.get('recording_check') or '').strip()
    return bool(r) and not r.upper().startswith('CONFIRMED')


def tokens(text):
    """the words of a sentence as compared: contract_check's normal form, without dates, "a", "an", "the" or end punctuation."""
    return [w for w in (x.strip(".'") for x in cc.norm(dates_in(text)[1]).split()) if w and w not in ('a', 'an', 'the')]


def row_sentences(row):
    """the sentences a new wording may restate: the fact, the quote and wordings already in the ledger."""
    return [s for text in [row.get('fact'), row.get('quote'), *(row.get('says') or [])] for s in re.split(r'(?<=[.!?])["”]?\s+|\.\.\.|…|;', str(text or '')) if s.strip()]


def restates(row, phrase):
    """None when the wording, outside its quotation marks, is one unbroken run of words of ONE sentence of the row, keeping that sentence's
    hedges; else why not. A clause, cause, comparison, qualifier or attribution of the writer's own cannot pass: its words are not in the run."""
    outside = cc.QUOTED.sub(' | ', phrase)
    dates = dates_in(outside)[0]; as_of = dates_in(str(row.get('as_of') or ''))[0]
    want = [tokens(part) for part in outside.split('|')]
    want = [w for w in want if w]
    if quoted(phrase):      # words around a quotation: only who said it, and only the row's own speaker
        who = set(cc.norm(str(row.get('speaker') or '')).split())
        if not who and want: return 'words around a quotation on a row with no speaker'
        extra = [t for w in want for t in w if t not in who | {'he', 'she', 'said', 'says'}]
        return f'words around the quotation that are more than who said it ("{" ".join(extra)[:60]}")' if extra else None
    words = want[0] if want else []
    why = 'the wording is not the row\'s own words (one unbroken run of one sentence of its fact, quote or present says)'
    for sent in row_sentences(row):
        have = tokens(sent)
        if not words or not any(have[i:i + len(words)] == words for i in range(len(have) - len(words) + 1)): continue
        if any(not any(all(a is None or a == b for a, b in zip(d, h)) for h in dates_in(sent)[0] + as_of) for d in dates): why = 'a date that does not stand in the same sentence of the row (or its as_of)'; continue
        lost = sorted((HEDGES & set(have)) - set(words))
        if lost: why = f'the row\'s sentence also says "{" ".join(lost)}", which the wording leaves out'; continue
        return None
    return why


def judge(row, phrase, spoken, ordinary):
    """-> the reasons this new wording needs the researcher ([] = safe)."""
    why = []; p = cc.norm(phrase)
    if not p: return ['an empty wording']
    paras = [t for t in spoken if p in cc.norm(t)]
    if not paras: return ['no spoken paragraph of script.md holds these words']
    if row.get('sensitive'): why.append('the row is marked sensitive (an accusation, lawsuit or dismissal): every new wording is read by the researcher')
    text = support_text(row); sup = low(text)
    have_dates = dates_in(text + ' \n ' + str(row.get('as_of') or ''))[0]
    want_dates, rest = dates_in(phrase)
    for d in want_dates:
        if not any(all(a is None or a == b for a, b in zip(d, h)) for h in have_dates):
            why.append(f'the date {" ".join(str(x) for x in (d[0], MONTHS[d[1] - 1].title() if d[1] else None, d[2]) if x)} is not one the row holds')
    held = numbers(text); value = row.get('value') if isinstance(row.get('value'), (int, float)) and not isinstance(row.get('value'), bool) else None
    pct_row = bool(re.search(r'percent|per cent|%|ratio|share of', low(row.get('unit') or '')))
    for words, vals, pct, step in numbers(rest):
        pool = [x for _, hv, hp, _ in held if hp or not pct for x in hv]
        if value is not None and (not pct or pct_row): pool += [abs(value)] + ([abs(value) * 100] if pct else [])
        if not any(abs(x - y) <= max(step, 1e-9 * max(abs(x), 1)) for x in (vals[:1] if pct else vals) for y in pool):
            why.append(f'the figure "{words}" is not in the row')
    held_values = {x for _, hv, _, _ in held for x in hv} | ({abs(value)} if value is not None else set())
    counted = re.sub(r'\bthe two\b', 'both', cc.norm(rest))      # "the two agreed" counts nothing
    if re.search(r'\bquarter\b|\b3 months\b', cc.norm(text)): counted = counted.replace('three months', 'quarter')
    for m in cc.WORDNUM.finditer(counted):
        w = m.group(0).strip().removesuffix(' and'); n = word_value(w)
        if not re.search(rf'\b{re.escape(w)}\b', cc.norm(text)) and (n is None or n not in held_values): why.append(f'the amount "{w}" is not in the row')
    for n in names_in(phrase, ordinary):
        if not re.search(rf'(?<![a-z0-9]){re.escape(low(n))}(?![a-z0-9])', sup): why.append(f'the name "{n}" is not in the row')
    for day in re.findall(r'\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b', phrase):
        if low(day) not in sup: why.append(f'"{day}" is not in the row')
    # quotation marks: in the wording itself, or around it in the script
    if len(re.findall(r'["“”]', phrase)) % 2: why.append('a quotation mark that is not closed')
    marks = quoted(phrase)
    for t in paras:
        marks += [q for q in quoted(t) if p in cc.norm(q) and len(q.split()) >= 3]
    for q in dict.fromkeys(marks):
        if not in_quote(q, row.get('quote')): why.append(f'"{q[:60]}" is in quotation marks and is not the row\'s quote word for word')
        elif unconfirmed(row): why.append(f'"{q[:60]}" is quoted and the recording is not confirmed: say it as reported')
    for q in quoted(str(row.get('note') or '').partition('REFUSED')[2]):
        if len(q.split()) >= 3 and f' {cc.qnorm(q)} ' in f' {cc.qnorm(phrase)} ': why.append(f'the row\'s note refuses the words "{q[:60]}"')
    ours = low(cc.QUOTED.sub(' ', phrase))      # a quotation's own words were judged above
    for kind, pat in CLAIM_WORDS.items():
        if re.search(pat, ours) and not re.search(pat, sup): why.append(f'{kind} ("{re.search(pat, ours).group(0)}") that the row\'s own words do not have')
    if not why and (not_said := restates(row, phrase)): why.append(not_said)      # the specific reasons above come first; this one stands behind them
    return list(dict.fromkeys(why))


def judge_row(row, new, spoken, ordinary):
    old = [str(x) for x in row.get('says') or []]
    if not all(isinstance(x, str) for x in new): return ['a wording that is not text']
    why = [f'"{s[:70]}": {w}' for s in new if s not in old for w in judge(row, s, spoken, ordinary)]
    if not new and not row.get('used_in'): why.append('an empty says on a row with no used_in')
    value = row.get('value')
    heard = [x for s in new for x in cc.spoken_values(s)]
    if new and isinstance(value, (int, float)) and heard and not any(abs(x - value) <= row.get('rounding', 0.06) * max(abs(value), 1e-12) for x in heard):
        why.append(f'no number in the new wording is near the row\'s value {value:,} (contract_check would fail it)')
    return why


def load(text, what):
    try: doc = yaml.safe_load(text)
    except yaml.YAMLError as e: raise CannotRun(f'{what} does not parse: {str(e)[:100]}')
    if not isinstance(doc, dict) or not isinstance(doc.get('claims'), list): raise CannotRun(f'{what} has no "claims:" list')
    return doc


def rows_by_id(doc):
    return {str(r.get('id')): r for r in doc['claims'] if isinstance(r, dict)}


def spoken_and_ordinary(script, ledger_text):
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False) as f: f.write(script)
    try: spoken = [cc.said(t) for _, _, t in read_script(pathlib.Path(f.name))[0]]
    finally: os.unlink(f.name)
    return spoken, set(re.findall(r'(?<![A-Za-z])[a-z]{2,}', ' '.join(spoken) + ' ' + ledger_text))


def says_spans(text):
    """-> {row id: (start, end)} of the text after the key `says` up to the end of its value, from the YAML parser's own marks."""
    root = yaml.compose(text); out = {}
    claims = next(v for k, v in root.value if k.value == 'claims')
    for row in claims.value:
        pairs = {k.value: (k, v) for k, v in row.value}
        if 'id' not in pairs or 'says' not in pairs: continue
        k, v = pairs['says']
        if isinstance(v, yaml.SequenceNode) and not v.flow_style and v.value: end = v.value[-1].end_mark.index      # a block list's own end mark runs on into comments
        else: end = v.end_mark.index
        while end > k.end_mark.index and text[end - 1].isspace(): end -= 1
        out[pairs['id'][1].value] = (k.end_mark.index, end, k.start_mark.column)
    return out


def render(says, column):
    if not says: return ': []'
    pad = ' ' * column
    items = [yaml.safe_dump([s], default_flow_style=False, allow_unicode=True, width=10 ** 6).rstrip('\n') for s in says]
    return ':\n' + '\n'.join(pad + i.replace('\n', '\n' + pad) for i in items)


def rewrite(text, changes):
    """claims.yaml with only those rows' says replaced; every other byte stays."""
    spans = says_spans(text)
    missing = [c for c in changes if c not in spans]
    if missing: raise CannotRun(f'no "says:" line in row(s) {", ".join(missing)}')
    for cid in sorted(changes, key=lambda c: spans[c][0], reverse=True):
        a, b, col = spans[cid]
        text = text[:a] + render(changes[cid], col) + text[b:]
    return text


def without_says(text):
    for a, b, _ in sorted(says_spans(text).values(), reverse=True): text = text[:a] + text[b:]
    return text


def atomic(path, text):
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}'); tmp.write_text(text); os.replace(tmp, path)


def apply(v, says_file, dry=False, by='scriptwriter'):
    v = pathlib.Path(v).resolve(); ledger, script, says_file = v / 'claims.yaml', v / 'script.md', pathlib.Path(says_file)
    for f in (ledger, script, says_file):
        if not f.is_file(): raise CannotRun(f'{f} is not there')
    try: prop = yaml.safe_load(says_file.read_text())
    except yaml.YAMLError as e: raise CannotRun(f'{says_file.name} does not parse: {str(e)[:100]}')
    says = prop.get('says') if isinstance(prop, dict) and 'says' in prop else prop
    if not isinstance(says, dict) or not all(isinstance(x, list) for x in says.values()): raise CannotRun(f'{says_file.name} is not a list of "cNN: [words]"')
    text = ledger.read_text(); doc = load(text, 'claims.yaml'); rows = rows_by_id(doc)
    spoken, ordinary = spoken_and_ordinary(script.read_text(), text)
    changes, ask, same = {}, {}, []
    for cid, new in says.items():
        cid = str(cid); row = rows.get(cid)
        if row is None: ask[cid] = ['the ledger has no such row: a new row is the researcher\'s']; continue
        if [str(x) for x in row.get('says') or []] == new: same.append(cid); continue
        why = judge_row(row, new, spoken, ordinary)
        if why: ask[cid] = why
        else: changes[cid] = new
    for r in (prop.get('new_rows') or []) if isinstance(prop, dict) else []: ask[str(r.get('id', '?'))] = ['a new row is the researcher\'s']
    for k in (prop if isinstance(prop, dict) and 'says' in prop else {}):
        if k not in ('says', 'new_rows'): ask[str(k)] = ['the tool changes `says` only']
    if not dry:
        if changes:
            new_text = rewrite(text, changes)
            after = rows_by_id(load(new_text, 'the rewritten ledger'))
            if without_says(new_text) != without_says(text) or any((after[c].get('says') or []) != n for c, n in changes.items()):
                raise CannotRun('the rewritten ledger is not the old one with only says changed; nothing was written')
            import clock
            (v / 'drafts').mkdir(exist_ok=True); log = v / 'drafts/ledger_apply_log.md'
            head = log.read_text() if log.exists() else '# Ledger changes made by scripts/ledger_apply.py (append only)\n'
            q = lambda s: yaml.safe_dump(s, default_flow_style=True, allow_unicode=True, width=10 ** 6).strip()
            head += ''.join(f'- {clock.stamp()} | {c} | proposed by {by} in {says_file.name} | was {q(rows[c].get("says") or [])} | now {q(n)}\n' for c, n in changes.items())
            atomic(log, head); atomic(ledger, new_text)
        note = v / 'drafts/needs_researcher.md'
        if ask:
            note.parent.mkdir(exist_ok=True)
            def entry(c, w):
                r = rows.get(c, {})
                lines = [f'## {c}', *(f'- why: {x}' for x in w), f'- proposed: {says.get(c, "")}']
                if r: lines += [f'- fact: {r.get("fact", "")}', f'- source: {r.get("url") or r.get("source") or "none"}' + (f' (saved: {r["saved"]})' if r.get('saved') else '')]
                return '\n'.join(lines) + '\n'
            atomic(note, f'# Says the tool did not apply ({len(ask)}), from {says_file.name}: for the source-researcher\n' + ''.join(entry(c, w) for c, w in ask.items()))
        elif note.exists(): note.unlink()
    return changes, ask, same


def verify_staged(v):
    """the commit-msg hook's question about a scriptwriter's commit: is the staged claims.yaml the committed one with only safe says changed? -> [why not]"""
    v = pathlib.Path(v)
    def git(spec):
        r = subprocess.run(['git', 'show', spec], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None
    old, new = git(f'HEAD:{v.as_posix()}/claims.yaml'), git(f':{v.as_posix()}/claims.yaml')
    if old is None or new is None: return ['claims.yaml is added or removed: that is the source-researcher\'s']
    a, b = load(old, 'the committed claims.yaml'), load(new, 'the staged claims.yaml')
    try:
        if without_says(old) != without_says(new): return ['something other than `says` changed']
    except (StopIteration, AttributeError): return ['the ledger cannot be read row by row']
    before, after = rows_by_id(a), rows_by_id(b)
    spoken, ordinary = spoken_and_ordinary(git(f':{v.as_posix()}/script.md') or '', old)
    out = []
    for cid, row in after.items():
        if row.get('says') != before.get(cid, {}).get('says'):
            out += [f'{cid}: {w}' for w in judge_row(before[cid], row.get('says') or [], spoken, ordinary)]
    return out


def main(a):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder'); ap.add_argument('says', nargs='?'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--by', default='scriptwriter'); ap.add_argument('--verify-staged', action='store_true')
    o = ap.parse_args(a)
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        if o.verify_staged:
            bad = verify_staged(o.folder)
            for b in bad: print(f'ledger_apply: {o.folder}/claims.yaml: {b}', file=sys.stderr)
            return 1 if bad else 0
        if not o.says: ap.error('name the says file')
        changes, ask, same = apply(o.folder, o.says, o.dry_run, o.by)
    except CannotRun as e:
        print(f'ledger_apply: {e}', file=sys.stderr); return 2
    for c, n in changes.items(): print(f'{"would apply" if o.dry_run else "applied"}  {c}: {n}')
    for c, w in ask.items(): print(f'researcher  {c}: ' + ' | '.join(w))
    print(f'\n{len(changes)} row(s) {"would be " if o.dry_run else ""}applied, {len(ask)} for the researcher{" (drafts/needs_researcher.md)" if ask and not o.dry_run else ""}, {len(same)} already as proposed')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

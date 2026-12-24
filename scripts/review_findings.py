#!/usr/bin/env python3
"""The ledger of review findings, the folder ops/review_findings/ (Albert, 23 Dec 2026: "we implement a self-learning to ensure that we stop making the same mistakes").

  python3 scripts/review_findings.py add REPORT.md --change ID [--source "early attack"] [--round N] [--lines N] [--date YYYY-MM-DD] [--dry-run]
      ID = the change that was reviewed, as STATED ([A-Za-z0-9._-]+, the same id review.py save code is given); nothing is guessed.
      --source: "gated review" (default) or "early attack". An early attack is not a review round: it needs no verdict line, no
      "REAL findings: N" line and has no round; its REAL rows still need a kind. --round: default the change's next round; reports named ...review1a, ...review1b are parts of one round; other parallel parts
      need the SAME --round.
      --lines: code and test lines changed (default: counted with git from the report's "Reviewed commit:" line; left empty, and said, when git cannot).
  python3 scripts/review_findings.py kinds           the list of kinds (ops/finding_kinds.yaml)

The report: exactly one line "Verdict: PASS" or "Verdict: FAIL"; a line "REAL findings: N"; a table with the columns id, label (REAL / cosmetic /
safe-but-noted) and kind, then where and what (an optional column "caught by" names the existing check that should have). Every REAL row has a kind.
A finding row's "prevention" is about that finding: "test:..." (exists), "planned: ..." (not built) or "reviewer only: ...". A KIND counts as
prevented only through a row of record "prevention".
Exit: 0 added (or this exact report is already there), 1 the report is refused, 2 the ledger or the list of kinds cannot be read. The numbers:
scripts/review_stats.py. ONE FILE PER REVIEW REPORT (<report name>.csv; 0_seed.csv is the history), so parallel branches never edit the same
file; a file is written once and never changed. read_rows() and append_rows() are the only two functions that touch the folder."""
import csv, datetime, fcntl, hashlib, io, os, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER, KINDS = 'ops/review_findings', 'ops/finding_kinds.yaml'
COLS = ['record', 'date', 'change', 'round', 'report', 'id', 'label', 'kind', 'verdict', 'lines', 'files', 'description', 'caught_by', 'prevention', 'sha', 'source']
SOURCES = ('gated review', 'early attack')
LABELS = {'real': 'REAL', 'cosmetic': 'cosmetic', 'safe-but-noted': 'safe-but-noted'}
CODE = ('.py', '.sh', '.yml', '.yaml', '.js', '.jq', '.toml')
RECORDS = ('memory/', 'learning/', 'sessions/', 'evals/', 'docs/reviews/', 'records/')


class Refused(Exception): pass      # the report is at fault
class Unreadable(Exception): pass      # the check cannot run: never read as "fine"


def norm(s):
    s = re.sub(r'\([^()]*\)', ' ', s)
    s = ' '.join(re.sub(r'[^a-z0-9]+', ' ', s.lower()).split())
    return re.sub(r'^(a|an) ', '', s)


def kinds(root=ROOT):
    """-> (ids, {normalised name: id})."""
    try:
        d = yaml.safe_load((root / KINDS).read_text())
        names = {norm(n): k for k, v in d.items() for n in [k, v['title'], *v.get('aliases', [])]}
    except (OSError, yaml.YAMLError, AttributeError, KeyError, TypeError) as e: raise Unreadable(f'{KINDS} cannot be read: {e}')
    if not d: raise Unreadable(f'{KINDS} names no kind')
    return list(d), names


def read_file(f, ids):
    """The rows of one ledger file, checked."""
    name = f'{LEDGER}/{f.name}'
    try: text = f.read_text()
    except (OSError, UnicodeError) as e: raise Unreadable(f'{name} cannot be read: {e}')
    if not text.endswith('\n'): raise Unreadable(f'{name} does not end with a newline: a write was cut off')
    lines = text.splitlines(keepends=True)
    while lines and lines[0].startswith('#'): lines.pop(0)
    rd = csv.DictReader(io.StringIO(''.join(lines)), strict=True)
    try:
        if rd.fieldnames != COLS: raise Unreadable(f'{name} has the wrong header; it must be {",".join(COLS)}')
        rows = list(rd)
    except csv.Error as e: raise Unreadable(f'{name} cannot be parsed: {e}')
    if not rows: raise Unreadable(f'{name} holds no row')
    for r in rows:
        try:
            if None in r or None in r.values(): raise ValueError('wrong number of columns')
            datetime.date.fromisoformat(r['date'])
            if r['record'] != 'prevention' and r['source'] not in SOURCES: raise ValueError('unknown source')
            gated = r['source'] == 'gated review'
            if r['record'] != 'prevention' and (not r['change'] or not r['report'] or (int(r['round']) < 1 if gated else r['round'])): raise ValueError('needs change, report and, for a gated review only, a round')
            if r['record'] == 'review':
                if r['verdict'] not in (('PASS', 'FAIL') if gated else ('',)): raise ValueError('a gated review is PASS or FAIL, an early attack has no verdict')
                if r['lines']: int(r['lines'])
            elif r['record'] == 'finding':
                if r['label'] not in LABELS.values() or (r['kind'] not in ids and (r['kind'] or r['label'] == 'REAL')): raise ValueError('a finding row needs a label and, when REAL, a kind of the list')
            elif r['record'] == 'prevention':
                if r['kind'] not in ids or not r['prevention']: raise ValueError('a prevention row needs a kind and what prevents it')
            else: raise ValueError('unknown record')
        except ValueError as e: raise Unreadable(f'{name} has a row that cannot be read ({e}): {dict(r)}')
    return rows


def read_rows(root=ROOT):
    """Every row of every file of the ledger. A missing, empty or damaged ledger raises: an empty answer would read as "no mistakes"."""
    ids = kinds(root)[0]
    files = sorted((root / LEDGER).glob('[!.]*.csv'))      # a missing folder gives no file
    if not files: raise Unreadable(f'{LEDGER}/ cannot be read: it holds no file')
    return [r for f in files for r in read_file(f, ids)]


def append_rows(new, root=ROOT, name=None):
    """Writes ONE new file. It is written beside its place and linked in: a kill leaves no file or the whole file, and an existing one is never replaced."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLS, lineterminator='\n')
    w.writeheader()
    for r in new: w.writerow({c: ' '.join(str(r.get(c, '')).split()) for c in COLS})
    data = buf.getvalue().encode()
    name = name or new[0].get('report') or f'prevention-{new[0]["kind"]}-{hashlib.sha256(data).hexdigest()[:8]}'
    f = root / LEDGER / f'{name}.csv'
    tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp')
    try:
        tmp.write_bytes(data); os.link(tmp, f)
    except FileExistsError: raise Refused(f'{LEDGER}/{f.name} is already there: a ledger file is written once')
    finally: tmp.unlink(missing_ok=True)


def split_row(line):
    """The cells of a markdown table row. A bar inside backticks, or written \\|, is text."""
    s = line.strip().removeprefix('|')
    if s.endswith('|') and not s.endswith('\\|'): s = s[:-1]
    return [c.replace('\\|', '|').strip() for c in re.findall(r'(?:\A|\|)((?:`[^`]*`|\\\||[^|`]|`)*)', s)]


def tables(text):
    """-> [(header cells, [row cells])]: a table is a row followed by |---|."""
    L = [l.strip() for l in text.splitlines()]
    sep = lambda l: l.startswith('|') and set(l) <= set('|-: ') and '-' in l
    out, i = [], 0
    while i < len(L):
        if L[i].startswith('|') and i + 1 < len(L) and sep(L[i + 1]):
            head, rows, i = split_row(L[i]), [], i + 2
            while i < len(L) and L[i].startswith('|'): rows.append(split_row(L[i])); i += 1
            out.append((head, rows))
        else: i += 1
    return out


def column(head, *words):
    return next((n for n, h in enumerate(head) if any(w in norm(h).split() for w in words)), None)


def label_of(cell):
    m = re.fullmatch(r'\**\s*(REAL|cosmetic|safe-but-noted)\s*\**(\s*\([^)]*\)|\s*,[\w ,]+)?\s*\**', cell, re.I)
    return LABELS[m.group(1).lower()] if m else None


def parse_report(path, root=ROOT, source='gated review'):
    """-> (verdict, [findings]). Refuses anything that cannot be counted."""
    ids, names = kinds(root)
    try: text = pathlib.Path(path).read_text(errors='replace')
    except OSError as e: raise Refused(f'{path} cannot be read: {e}')
    listing = 'The kinds: ' + ', '.join(ids) + f' (aliases in {KINDS}).'
    said = [m.group(0).rstrip() for m in re.finditer(r'(?im)^[ \t#>*_-]*verdict[ \t*_]*:.*$', text)]      # the same reading as agents.py reviewed
    gated = source == 'gated review'
    if gated and (len(said) != 1 or said[0] not in ('Verdict: PASS', 'Verdict: FAIL')): raise Refused(f'needs exactly one verdict line, "Verdict: PASS" or "Verdict: FAIL"; found {said or "none"}')
    verdict = said[0].split()[1] if gated else ''
    counts = {int(n) for n in re.findall(r'(?im)^\W*REAL findings[ \t*_]*:[ \t*_]*(\d+)', text)}
    if len(counts) > 1 or (gated and not counts): raise Refused('needs a line "REAL findings: N" (one number)')
    found, seen = [], set()
    for head, rows in tables(text):
        kc, ic = column(head, 'kind'), column(head, 'id')
        lc = column(head, 'label')
        wc, cc = column(head, 'where', 'file', 'files'), column(head, 'caught')
        for n, c in enumerate(rows, 1):
            at = lc if lc is not None and lc < len(c) else next((k for k, x in enumerate(c) if k and label_of(x)), None)
            if at is None: continue
            if c[at].strip('*` ') == 'CLOSED': continue      # a confirmation review's row for an earlier finding: not a new one
            label = label_of(c[at])
            if label is None:      # a row of a label column that cannot be read is never dropped in silence
                if c[at]: raise Refused(f'row {n}: the label "{c[at]}" is not REAL, cosmetic or safe-but-noted')
                continue
            get = lambda k: c[k] if k is not None and k < len(c) else ''
            fid = get(ic if ic is not None else 0).strip('*` ')
            if not fid or fid in seen: raise Refused(f'a finding row has no id of its own ("{fid}")')
            seen.add(fid)
            raw = get(kc).strip('*` ')
            kind = names.get(norm(raw), '') if raw else ''
            if label == 'REAL' and not kind: raise Refused(f'finding {fid}: a REAL row needs a kind' + (f', and "{raw}" is not one' if raw else '') + f'. {listing}')
            rest = [x for k, x in enumerate(c) if k not in (at, kc, ic if ic is not None else 0, wc, cc) and x]
            where = get(wc)
            files = re.findall(r'(?<![\w/.-])((?:[\w.-]+/)*[\w-]+\.(?:py|sh|yml|yaml|md|json|csv|jsonl|txt)|\.githooks/[\w-]+)', where)
            found.append(dict(id=fid, label=label, kind=kind, files=';'.join(dict.fromkeys(files)), description=max(rest, key=len, default=where)[:240], caught_by=get(cc) or 'not said'))
    real = sum(f['label'] == 'REAL' for f in found)
    if counts and real not in counts: raise Refused(f'"REAL findings: {counts.pop()}" but the tables hold {real} REAL row(s): every REAL finding is a table row')
    if not gated and not found: raise Refused('no finding row in any table: nothing to record')
    if verdict == 'PASS' and real: raise Refused('"Verdict: PASS" with REAL findings')
    return verdict, found


def count_lines(path, root=ROOT):
    """Code and test lines the reviewed commit changes against main; '' when git cannot say."""
    m = re.search(r'(?im)^\W*(?:Reviewed commit|Commit reviewed)[*_]*:[ \t*_`]*([0-9a-f]{7,40})', pathlib.Path(path).read_text(errors='replace'))
    if not m: return ''
    try: r = subprocess.run(['git', 'diff', '--numstat', f'origin/main...{m.group(1)}'], cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired): return ''
    if r.returncode: return ''
    total = 0
    for line in r.stdout.splitlines():
        a, d, name = line.split('\t', 2)
        if a != '-' and not name.startswith(RECORDS) and (name.endswith(CODE) or name.startswith('.githooks/')): total += int(a) + int(d)
    return str(total)


def change_name(change):
    """The stated id, unchanged: nothing is guessed from a branch, a path or a report name."""
    if not re.fullmatch(r'[A-Za-z0-9._-]+', change) or change in ('main', 'master', 'HEAD'): raise Refused(f'--change must state the id of the change ([A-Za-z0-9._-]+), not "{change}"')
    return change


def add(report, change, rnd=None, lines=None, date=None, dry=False, root=ROOT, source='gated review'):
    """-> a line saying what happened."""
    path = pathlib.Path(report)
    change = change_name(change)
    if source not in SOURCES: raise Refused(f'--source is one of: {", ".join(SOURCES)}')
    if source != 'gated review' and rnd is not None: raise Refused('an early attack is not a review round: no --round')
    verdict, found = parse_report(path, root, source)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    try: lock = open(root / KINDS)      # any tracked file will do as the lock; it is not written
    except OSError as e: raise Unreadable(f'{KINDS} cannot be read: {e}')
    with lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        rows = read_rows(root)
        mine = [r for r in rows if r['record'] == 'review' and r['report'] == path.stem]
        if mine:
            if mine[0]['sha'] in (sha, ''): return f'{path.stem} is already in the ledger: nothing added'
            raise Refused(f'the ledger already holds another report called {path.stem}: give this one its own name')
        date = date or clock.today().isoformat()
        try: datetime.date.fromisoformat(date)
        except ValueError: raise Refused(f'--date {date} is not YYYY-MM-DD')
        gated = [r for r in rows if r['record'] == 'review' and r['change'] == change and r['source'] == 'gated review']
        part = re.fullmatch(r'(.*review\d+)[a-z]', path.stem)      # review1a, review1b: parts of ONE round, run in parallel
        if part and rnd is None: rnd = next((int(r['round']) for r in gated if re.fullmatch(re.escape(part[1]) + '[a-z]', r['report'])), None)
        rnd = rnd if rnd is not None else 1 + max([int(r['round']) for r in gated], default=0)
        if rnd < 1: raise Refused('--round starts at 1')
        if source != 'gated review': rnd = ''
        lines = count_lines(path, root) if lines is None else str(lines)
        base = dict(date=date, change=change, round=rnd, report=path.stem, source=source)
        new = [dict(base, record='review', verdict=verdict, lines=lines, sha=sha)] + [dict(base, record='finding', **f) for f in found]
        if path.stem.startswith(('.', '0_', 'prevention-')): raise Refused(f'"{path.stem}" is not a name a report may have')
        if not dry: append_rows(new, root)
    real = sum(f['label'] == 'REAL' for f in found)
    what = f'round {rnd}, {verdict}' if verdict else source
    return f'{"would add" if dry else "added"}: {change} {what}, {real} REAL, {len(found)} finding row(s), ' + (f'{lines} changed line(s)' if lines else 'changed lines NOT counted (give --lines)')


def main(a):
    try:
        if a == ['kinds']:
            d = yaml.safe_load((ROOT / KINDS).read_text()); kinds()
            for k, v in d.items(): print(f'{k}: {v["title"]}')
            return 0
        if len(a) >= 2 and a[0] == 'add':
            opt, rest, i = {}, [], 1
            while i < len(a):
                if a[i] == '--dry-run': opt['dry'] = True
                elif a[i] in ('--change', '--round', '--lines', '--date', '--source') and i + 1 < len(a): opt[a[i][2:]] = a[i + 1]; i += 1
                elif a[i].startswith('--'): raise Refused(f'unknown or incomplete option {a[i]}')
                else: rest.append(a[i])
                i += 1
            if len(rest) != 1 or 'change' not in opt: raise Refused('usage: review_findings.py add REPORT.md --change ID [--source "early attack"] [--round N] [--lines N] [--date D] [--dry-run]')
            for k in ('round', 'lines'):
                if k in opt:
                    if not opt[k].isdigit(): raise Refused(f'--{k} is a whole number')
                    opt[k] = int(opt[k])
            print(add(rest[0], opt['change'], opt.get('round'), opt.get('lines'), opt.get('date'), opt.get('dry', False), source=opt.get('source', 'gated review')))
            return 0
        print(__doc__); return 0 if a[:1] in (['-h'], ['--help']) else 1
    except Refused as e: print(f'review_findings: REFUSED: {e}', file=sys.stderr); return 1
    except (Unreadable, OSError, yaml.YAMLError) as e: print(f'review_findings: CANNOT RUN: {e}', file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

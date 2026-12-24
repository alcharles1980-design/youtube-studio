#!/usr/bin/env python3
"""The ledger of review findings, the folder ops/review_findings/ (Albert, 23 Dec 2026: "we implement a self-learning to ensure that we stop making the same mistakes").

  python3 scripts/review_findings.py add REPORT.md --change ID [--source "early attack"] [--round N] [--lines N] [--date YYYY-MM-DD] [--dry-run]
      ID = the change that was reviewed, as STATED ([A-Za-z0-9._-]+, the same id review.py save code is given); nothing is guessed.
      --source: "gated review" (default) or "early attack". An early attack is not a review round: it needs no verdict line, no
      "REAL findings: N" line and has no round; its REAL rows still need a kind.
      WHICH ROUND (main chat, 24 Dec 2026): a round is the reviewed COMMIT, read from the first line that begins "Reviewed commit:", "Reviewed:" or
      "Commit reviewed:" (of a range a..b, the end b). Reports that name the same commit are parts of one round, whatever they are called; the round
      FAILs if any part FAILs; a later commit is a later round, rounds are ordered by when their first report was written (the file's time).
      --round decides only for a report that names no commit (default: the number in its name, ...review2; ...review = 1). With or without a commit,
      a report whose number (--round, or its name) is past the next round is refused until the earlier ones are added; --round 3 states a gap,
      and such a change is left out of the first-pass figure.
      --lines: code and test lines changed (default: counted with git from the reviewed commit; left empty, and said, when git cannot).
  python3 scripts/review_findings.py kinds           the list of kinds (ops/finding_kinds.yaml)
  python3 scripts/review_findings.py check [FOLDER]  the ledger reads and agrees with the overrides; with the folder of reports: no stored report was
      changed, and every .md there that looks like a report (a line beginning Area:, REAL findings:, REAL open: or Verdict:, or review, attack or
      confirm in its name) is in the ledger or in ops/review_not_counted.yaml.
A reviewer's file is never edited. Where a REAL row names no kind, or not one of the list, ops/review_overrides.yaml states it (report, row,
kind, reason); it never replaces a kind of the list that the reviewer wrote. Every run says how many kinds come from there.

The report: exactly one line "Verdict: PASS" or "Verdict: FAIL"; a line "REAL findings: N"; a table with the columns id, label (REAL / cosmetic /
safe-but-noted; CLOSED or NOT CLOSED for an earlier finding; the column may carry the reviewer brief's long heading) and kind, then where and what (an optional column "caught by" names the existing check that should have). Every REAL row has a kind.
A finding row's "prevention" is about that finding: "test:..." (exists), "planned: ..." (not built) or "reviewer only: ...". A KIND counts as
prevented only through a row of record "prevention".
Exit: 0 added (or this exact report is already there), 1 the report is refused, 2 the ledger or the list of kinds cannot be read. The numbers:
scripts/review_stats.py. ONE FILE PER REVIEW REPORT (<report name>.csv; 0_seed.csv is the history), so parallel branches never edit the same
file; a file is written once and never changed. read_rows() and append_rows() are the only two functions that touch the folder."""
import collections, csv, datetime, fcntl, hashlib, io, os, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER, KINDS, NOT_COUNTED = 'ops/review_findings', 'ops/finding_kinds.yaml', 'ops/review_not_counted.yaml'
OVERRIDES = 'ops/review_overrides.yaml'
NOTES = []      # what the last parse_report did not record, each named (add prints them)
COLS = ['record', 'date', 'change', 'round', 'report', 'id', 'label', 'kind', 'verdict', 'lines', 'files', 'description', 'caught_by', 'prevention', 'sha', 'source', 'commit', 'written']
SOURCES = ('gated review', 'early attack')
OPEN = r'(?i)\bnot (closed|fixed)\b|^(still open|partly|partially|open|changed|reopened|unfixed)\b'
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
    files = sorted((root / LEDGER).glob('[!.]*'))      # a missing folder gives no file
    odd = [f.name for f in files if f.suffix != '.csv']
    if odd: raise Unreadable(f'{LEDGER}/ holds files that are not .csv, so they would not be read: {", ".join(odd)}')
    if not files: raise Unreadable(f'{LEDGER}/ cannot be read: it holds no file')
    return [r for f in files for r in read_file(f, ids)]


def append_rows(new, root=ROOT, name=None, note=''):
    """Writes ONE new file. It is written beside its place and linked in: a kill leaves no file or the whole file, and an existing one is never replaced."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLS, lineterminator='\n')
    w.writeheader()
    for r in new: w.writerow({c: ' '.join(str(r.get(c, '')).split()) for c in COLS})
    data = ((f'# {note}\n' if note else '') + buf.getvalue()).encode()
    name = name or new[0].get('report') or f'prevention-{new[0]["kind"]}-{hashlib.sha256(data).hexdigest()[:8]}'
    f = root / LEDGER / f'{name}.csv'
    tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp')
    try:
        tmp.write_bytes(data); os.link(tmp, f)
    except FileExistsError: raise Refused(f'{LEDGER}/{f.name} is already there: a ledger file is written once')
    finally: tmp.unlink(missing_ok=True)


def split_row(line):
    """The cells of a markdown table row. A bar inside backticks, quoted alone ("|"), or written \\|, is text."""
    s = line.strip().removeprefix('|')
    if s.endswith('|') and not s.endswith('\\|'): s = s[:-1]
    return [c.replace('\\|', '|').strip() for c in re.findall(r'(?:\A|\|)((?:`[^`]*`|"\|"|\\\||[^|`]|`)*)', s)]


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
        else:
            if L[i].startswith('|') or (L[i].endswith('|') and L[i].count('|') > 1) or ('|' in L[i] and any(label_of(c) for c in split_row(L[i]))): raise Refused(f'line {i + 1} looks like a table row but is in no table (a blank line above it, no leading bar, or no |---| line under the header?): {L[i][:80]}')
            i += 1
    return out


def column(head, *words):
    return next((n for n, h in enumerate(head) if any(w in norm(h).split() for w in words)), None)


def label_of(cell):
    m = re.fullmatch(r'\**\s*(REAL|cosmetic|safe-but-noted)\s*\**(\s*\([^)]*\)|\s*,[\w ]+)*\s*\**', cell, re.I)
    return LABELS[m.group(1).lower()] if m else None


def state_of(cell):
    """What a row's own label or state cell says: 'REAL', 'cosmetic', 'safe-but-noted', 'CLOSED', 'OPEN' (an earlier finding still open) or None."""
    c = cell.strip('*` ')
    if re.search(r'\bnow CLOSED\b', c) and not re.search(r'(?i)\bnot now\b', c): return 'CLOSED'      # "REAL (money), now CLOSED": the report does not count it
    if label_of(cell): return label_of(cell)
    still = re.search(OPEN, c)
    if re.search(r'\bNEW LABEL: \**REAL\b', c) or (still and re.search(r'\bREAL\b', c)): return 'REAL'      # "NOT CLOSED (REAL)": the reviewer counts it
    if still: return 'OPEN'
    return 'CLOSED' if re.match(r'(CLOSED|LISTED)\b(?!\s*\?)', c) else None      # LISTED: a known limit on a page, not a new finding


def overrides(root=ROOT):
    """-> {(report, row id): (kind id, reason)}. No file = none stated."""
    if not (root / OVERRIDES).exists(): return {}
    names, out = kinds(root)[1], {}
    try:
        for e in yaml.safe_load((root / OVERRIDES).read_text()) or []:
            report, row, kind, reason = (str(e[k]).strip() for k in ('report', 'row', 'kind', 'reason'))
            if not reason or norm(kind) not in names or (report, row) in out: raise ValueError(f'{report} {row}: needs a kind of the list and a reason, once')
            out[report, row] = (names[norm(kind)], reason)
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError) as e: raise Unreadable(f'{OVERRIDES} cannot be read: {e}')
    return out


def reviewed_commit(text):
    """The commit the report says it reviewed (the end of a range), or ''."""
    for line in re.findall(r'(?im)^\W*(?:Reviewed commits?|Commit reviewed|Reviewed)[*_]*[ \t]*:(.*)$', text):
        m = re.search(r'(?<![\w-])(?=[a-f]*\d)([0-9a-f]{7,40})(?:\.\.\.?([0-9a-f]{7,40}))?(?![\w-])', line)
        if m: return m.group(2) or m.group(1)
    return ''


def same_commit(a, b): return bool(a and b) and (a.startswith(b) or b.startswith(a))


def numbered(rows):
    """A copy of the rows with 'round' = the round's place in its change. A round = the reports of one reviewed commit; a report with no commit
    joins by its stated number. Rounds are ordered by their first report."""
    groups = collections.defaultdict(list)      # change -> [{commit, stated, first, reports}]
    heads = sorted((r for r in rows if r['record'] == 'review' and r['source'] == 'gated review'), key=lambda r: not r['commit'])
    for r in heads:
        n, when = int(r['round']), r['written'] or r['date']
        g = next((g for g in groups[r['change']] if (same_commit(g['commit'], r['commit']) if r['commit'] else g['stated'] == n)), None)
        if g is None: groups[r['change']].append(g := dict(commit=r['commit'], stated=n, first=when, reports=set()))
        g['first'], g['stated'] = min(g['first'], when), min(g['stated'], n); g['reports'].add(r['report'])
    place = {(c, rep): k for c, gs in groups.items() for k, g in enumerate(sorted(gs, key=lambda g: (g['first'], g['stated'])), 1) for rep in g['reports']}
    return [dict(r, round=place.get((r['change'], r['report']), r['round'])) if r.get('source') == 'gated review' and r['record'] != 'prevention' else dict(r) for r in rows]


def headless(rows):
    """Changes whose first review is not held: their lowest STATED round is above 1."""
    low = {}
    for r in rows:
        if r['record'] == 'review' and r['source'] == 'gated review': low[r['change']] = min(int(r['round']), low.get(r['change'], 99))
    return sorted(c for c, n in low.items() if n != 1)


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
    found, seen, still, closed, unknown, used = [], set(), [], [], [], set()
    stated = {row: v[0] for (rep, row), v in overrides(root).items() if rep == pathlib.Path(path).stem}
    NOTES.clear()
    for head, rows in tables(text):
        kc, ic = column(head, 'kind'), column(head, 'id')
        lc = column(head, 'label')
        if lc is None: lc = next((n for n, h in enumerate(head) if {'closed', 'real'} <= set(norm(h).split())), None)      # the brief's long heading
        # a table of earlier findings has a state column instead: what is not CLOSED or a label there is still open
        state = lc is None and ic is not None and column(head, 'state', 'status', 'result', 'now') is not None
        if state: lc = column(head, 'state', 'status', 'result', 'now')
        wc, cc = column(head, 'where', 'file', 'files'), column(head, 'caught')
        labelled = []
        if lc is None and ic is None and kc is None and not any(label_of(x) == 'REAL' for c in rows for x in c[1:]): rows_read = []
        else: rows_read = rows
        for n, c in enumerate(rows_read, 1):
            if lc is not None and len(c) != len(head): raise Refused(f'row {n} ({c[0]}) has {len(c)} cells, the header {len(head)}: write a bar inside a cell as \\|')
            at = lc if lc is not None else next((k for k, x in enumerate(c) if k and label_of(x)), None)
            labelled.append(at is not None)
            if len(set(labelled)) > 1: raise Refused(f'row {n} ({c[0]}): some rows of this table carry a label and this one or an earlier one does not')
            if at is None: continue      # a table with no label anywhere is not a table of findings
            label = state_of(c[at]) or ('OPEN' if state and not re.search(r'\bREAL\b', c[at]) else None)      # an unknown state is open; an unknown spelling of REAL is refused
            if label == 'CLOSED': closed.append(c[0].strip('*` ')); continue      # an earlier finding, not a new one: named in NOTES
            if label == 'OPEN': still.append(c[0].strip('*` ')); continue
            if label is None: raise Refused(f'row {n}: the label "{c[at]}" is not REAL, cosmetic or safe-but-noted')
            get = lambda k: c[k] if k is not None and k < len(c) else ''
            fid = get(ic if ic is not None else 0).strip('*` ')
            if not fid or fid in seen: raise Refused(f'a finding row has no id of its own ("{fid}")')
            seen.add(fid)
            raw = get(kc).strip('*` ')
            kind = names.get(norm(raw), '') if raw else ''
            if fid in stated:
                if kind and kind != stated[fid]: raise Refused(f'finding {fid}: the report names the kind "{raw}"; {OVERRIDES} does not replace a kind of the list')
                if not kind: kind, raw = stated[fid], stated[fid]
                used.add(fid)
            if raw and not kind and label != 'REAL': unknown.append(f'{fid} "{raw}"')
            if label == 'REAL' and not kind: raise Refused(f'finding {fid}: a REAL row needs a kind' + (f', and "{raw}" is not one' if raw else '') + f'. {listing}')
            rest = [x for k, x in enumerate(c) if k not in (at, kc, ic if ic is not None else 0, wc, cc) and x]
            where = get(wc)
            files = re.findall(r'(?<![\w/.-])((?:[\w.-]+/)*[\w-]+\.(?:py|sh|yml|yaml|md|json|csv|jsonl|txt)|\.githooks/[\w-]+)', where)
            found.append(dict(id=fid, label=label, kind=kind, files=';'.join(dict.fromkeys(files)), description=max(rest, key=len, default=where)[:240], caught_by=get(cc) or 'not said'))
        if rows and not any(labelled): NOTES.append(f'a table with no label in any row was not read as findings ({len(rows)} rows, columns: {", ".join(head)[:80]})')
    real = sum(f['label'] == 'REAL' for f in found)
    if counts and real not in counts: raise Refused(f'"REAL findings: {counts.pop()}" but the tables hold {real} REAL row(s): every REAL finding is a table row')
    if not gated and not found: raise Refused('no finding row in any table: nothing to record')
    if set(stated) - used: raise Refused(f'{OVERRIDES} names rows this report does not have: {", ".join(sorted(set(stated) - used))}')
    if verdict == 'PASS' and still: raise Refused(f'"Verdict: PASS" with earlier findings not closed: {", ".join(still)}')
    if closed: NOTES.append('CLOSED rows (earlier findings) not recorded: ' + ', '.join(closed))
    if still: NOTES.append('rows still open from an earlier report, not recorded again: ' + ', '.join(still))
    if used: NOTES.append(f'kinds from {OVERRIDES}: {", ".join(sorted(used))}')
    if unknown: NOTES.append('kind not in the list, stored with no kind: ' + ', '.join(unknown))
    if verdict == 'PASS' and real: raise Refused('"Verdict: PASS" with REAL findings')
    return verdict, found


def count_lines(path, root=ROOT):
    """Code and test lines the reviewed commit changes against main; '' when git cannot say."""
    commit = reviewed_commit(pathlib.Path(path).read_text(errors='replace'))
    if not commit: return ''
    try: r = subprocess.run(['git', 'diff', '--numstat', f'origin/main...{commit}'], cwd=root, capture_output=True, text=True, timeout=60)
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
    if path.stem.startswith(('.', '0_', 'prevention-')): raise Refused(f'"{path.stem}" is not a name a report may have')
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    try: lock = open(root / KINDS)      # any tracked file will do as the lock; it is not written
    except OSError as e: raise Unreadable(f'{KINDS} cannot be read: {e}')
    with lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        rows = read_rows(root)
        twin = [r for r in rows if r['record'] == 'review' and r['sha'] == sha and r['report'] != path.stem]
        if twin: raise Refused(f'these are the bytes of {twin[0]["report"]}, already in the ledger: the same report under another name would count twice')
        mine = [r for r in rows if r['record'] == 'review' and r['report'] == path.stem]
        if mine:
            if mine[0]['change'] != change: raise Refused(f'{path.stem} is in the ledger under the change {mine[0]["change"]}, not {change}')
            if mine[0]['sha'] in (sha, ''): return f'{path.stem} is already in the ledger: nothing added'
            raise Refused(f'the ledger already holds another report called {path.stem}: give this one its own name')
        date = date or clock.today().isoformat()
        try: datetime.date.fromisoformat(date)
        except ValueError: raise Refused(f'--date {date} is not YYYY-MM-DD')
        gated = [r for r in rows if r['record'] == 'review' and r['change'] == change and r['source'] == 'gated review']
        commit = reviewed_commit(path.read_text(errors='replace'))
        written = datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')
        if source == 'gated review':
            held = numbered(gated)
            part = next((r for r in gated if same_commit(r['commit'], commit)), None)
            count = len({r['round'] for r in held})
            named = re.search(r'review(\d*)([a-z]?)(_\w+)?$', path.stem)
            number = int(named[1] or 1) if named and (named[1] or not named[2]) else None
            missing = f'but the ledger holds {count} earlier round(s) of {change}: add the missing report first, or state --round'
            if part:
                if commit and rnd is not None: raise Refused(f'{path.stem} reviews the commit of {part["report"]}, so it is part of that round: no --round')
                rnd = int(part['round'])
            elif commit:
                if rnd is None:
                    if number is None and not gated: raise Refused(f'{path.stem} does not say which round it is: give --round N')
                    if number is not None and number > count + 1: raise Refused(f'{path.stem} names review {number}, {missing}')
                    rnd = max([int(r['round']) for r in gated], default=0) + 1
            elif rnd is None:
                if number is None: raise Refused(f'{path.stem} does not say which round it is: give --round N')
                rnd = number
                sibling = (named[2] or named[3]) and any(int(r['round']) == rnd and part_of(r['report']) == part_of(path.stem) for r in gated)
                if not sibling and rnd != max([int(r['round']) for r in gated], default=0) + 1: raise Refused(f'{path.stem} names review {rnd}, {missing}')
        if source != 'gated review': rnd = ''
        elif rnd < 1: raise Refused('--round starts at 1')
        lines = count_lines(path, root) if lines is None else str(lines)
        base = dict(date=date, change=change, round=rnd, report=path.stem, source=source, commit=commit, written=written)
        new = [dict(base, record='review', verdict=verdict, lines=lines, sha=sha)] + [dict(base, record='finding', **f) for f in found]
        mine = [x for x in overrides(root) if x[0] == path.stem]
        if rnd != '': rnd = next(r['round'] for r in numbered(gated + new[:1]) if r['report'] == path.stem)      # said as it will be counted
        if not dry: append_rows(new, root, note=f'kinds of {", ".join(sorted(x[1] for x in mine))} are stated in {OVERRIDES}, not by the report' if mine else '')
    real = sum(f['label'] == 'REAL' for f in found)
    what = f'round {rnd}, {verdict}' if verdict else source
    return f'{"would add" if dry else "added"}: {change} {what}, {real} REAL, {len(found)} finding row(s), ' + (f'{lines} changed line(s)' if lines else 'changed lines NOT counted (give --lines)') + ''.join(f'\n  {n}' for n in NOTES)


def not_counted(root=ROOT):
    """-> {report name: why} of reports seen and left out; None when there is no list."""
    if not (root / NOT_COUNTED).exists(): return None
    try:
        groups = yaml.safe_load((root / NOT_COUNTED).read_text())
        if not all(isinstance(v, list) for v in groups.values()): raise TypeError('every reason holds a list of names')
        return {str(r): str(why) for why, names in groups.items() for r in names}
    except (OSError, yaml.YAMLError, AttributeError, TypeError) as e: raise Unreadable(f'{NOT_COUNTED} cannot be read: {e}')


def override_line(rows, root=ROOT):
    """-> (what to say, faults): the stored kinds that come from the overrides, each agreeing with them."""
    held = {r['report'] for r in rows if r['record'] == 'review'}
    kind = {(r['report'], r['id']): r['kind'] for r in rows if r['record'] == 'finding'}
    mine = {k: v for k, v in overrides(root).items() if k[0] in held}
    return f'{len(mine)} kind(s) come from {OVERRIDES}, not from the reviewer', [f'{OVERRIDES} says {r} {i} is {v[0]}, the ledger holds {kind.get((r, i), "no such row")}' for (r, i), v in mine.items() if kind.get((r, i)) != v[0]]


def check(folder=None, root=ROOT):
    """-> (faults, what was looked at)."""
    rows = read_rows(root)
    heads = [r for r in rows if r['record'] == 'review']
    said, faults = override_line(rows, root)
    if folder is None: return faults, f'{len(rows)} rows read; {said}; reports not compared (give the folder they are in)'
    folder = pathlib.Path(folder)
    if not folder.is_dir(): raise Unreadable(f'{folder} is not a folder')
    gone = 0
    for r in heads:
        f = folder / f'{r["report"]}.md'
        if not f.is_file(): gone += 1
        elif r['sha'] and hashlib.sha256(f.read_bytes()).hexdigest() != r['sha']: faults.append(f'{f.name} was changed after it was read into the ledger')
    known = {r['report'] for r in heads} | set(not_counted(root) or {})
    every = sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() == '.md')
    # by what a file holds, and by its name as well: an early attack may hold none of these lines
    looks = lambda f: re.search(r'(?i)(review|attack|confirm)', f.stem) or re.search(r'(?im)^\W*(Area|Verdict|REAL findings|REAL open)\b[ \t*_]*:', f.read_text(errors='replace'))
    seen = [f for f in every if looks(f)]
    faults += [f'{f.name} is neither in the ledger nor listed in {NOT_COUNTED}' for f in seen if f.stem not in known]
    return faults, f'{len(rows)} rows read; {said}; {len(heads) - gone} report(s) compared, {gone} not in {folder} (not compared); {len(every) - len(seen)} other .md file(s) there not taken for reports'


def part_of(name):
    """Only for reports that name no commit: review2a, review2b and review2_confirm_X are parts of review2."""
    return re.sub(r'(review\d*)[a-z]?(_\w+)?$', r'\1', name)


def main(a):
    try:
        if a[:1] == ['check'] and len(a) <= 2:
            faults, said = check(a[1] if len(a) == 2 else None)
            for f in faults: print(f'  FAULT: {f}')
            print(f'review_findings check: {said}: {len(faults)} fault(s)')
            return 1 if faults else 0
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

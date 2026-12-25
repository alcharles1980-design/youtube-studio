#!/usr/bin/env python3
"""The ledger of review findings, the folder ops/review_findings/ (Albert, 23 Dec 2026: "we implement a self-learning to ensure that we stop making the same mistakes").

  python3 scripts/review_findings.py add REPORT.md --change ID [--source "early attack"] [--commit SHA] [--commit-date WHEN] [--round N]
          [--lines N] [--date YYYY-MM-DD] [--dry-run]
      ID = the change that was reviewed, as STATED ([A-Za-z0-9._-]+, the same id review.py save code is given); nothing is guessed.
      --source: "gated review" (default) or "early attack". A report that says it is an attack (in its name, or in its first 12 lines: "attack pass",
      "early attack", "not a counted round", "(not counted)") is refused until the source is stated. An early attack is not a review round: it needs no verdict line, no
      "REAL findings: N" line and has no round; its REAL rows still need a kind.
      WHICH ROUND (main chat, 24 Dec 2026): a round is the reviewed COMMIT. Reports of one commit are parts of one round, whatever they are
      called; the round FAILs if any part FAILs or holds a REAL finding. Rounds are ordered by ANCESTRY (read from git at `add` and stored): the
      ancestor is the earlier round. Only where neither commit is an ancestor of the other: by the committer date, then sha, and the change is
      then left out of the first-pass figure and named. No file time and no number in a file name orders anything.
      The commit is read from the first line that begins "Reviewed commit:", "Reviewed:" or "Commit reviewed:". Ids joined there as a range or
      a list ("a..b", "a, b and c") are meant oldest first: where git knows every one, the id that all the others are ancestors of is taken,
      wherever it stands; otherwise the last. `add` says one line when that is not the last written, and when git could not check the order.
      --commit states it for a report that names none; --round N instead joins that report to round N, already in the ledger.
      --commit-date states the date (YYYY-MM-DD[THH:MM], Albert's clock) of a commit git does not know; without it such a report is refused.
      --date: the review's day (default: the commit's day; an early attack that names no commit needs it).
      --lines: code and test lines changed (default: counted with git from the reviewed commit against main; left empty, and said, when git
      cannot, and when that commit is already on main: the count against main is then 0, and the size is not known).
  python3 scripts/review_findings.py kinds           the list of kinds (ops/finding_kinds.yaml)
  python3 scripts/review_findings.py check [FOLDER]  the ledger reads and agrees with the overrides; with the folder of reports: no stored report was
      changed, every ledger file that `add` wrote holds the rows of its report as read again, and every .md there that looks like a report (a line beginning Area:, REAL findings:, REAL open: or Verdict:, or review, attack or
      confirm in its name) is in the ledger or in ops/review_not_counted.yaml.
A reviewer's file is never edited. Where a REAL row names no kind, or not one of the list, ops/review_overrides.yaml states it (report, row,
kind, reason); it never replaces a kind of the list that the reviewer wrote. Every run says how many kinds come from there.

The report: exactly one line "Verdict: PASS" or "Verdict: FAIL"; a line "REAL findings: N"; a table with the columns id, label (REAL / cosmetic /
safe-but-noted; CLOSED or NOT CLOSED for an earlier finding; the column may carry the reviewer brief's long heading) and kind, then where and what (an optional column "caught by" names the existing check that should have). Every REAL row has a kind.
A finding is counted ONCE, where it was first reported REAL: "NOT CLOSED (REAL)" is the earlier finding still open, "REAL, now CLOSED"
one found and fixed; either is a new finding only when no other REAL row of the change has its id. A state cell is closed only when it says CLOSED,
alone or with a note in brackets. A finding row's "prevention" is about that finding: "test:..." (exists), "planned: ..." (not built) or "reviewer only: ...". A KIND counts as
prevented only through a row of record "prevention".
Exit: 0 added (or this exact report is already there), 1 the report is refused, 2 the ledger or the list of kinds cannot be read. The numbers:
scripts/review_stats.py. ONE FILE PER REVIEW REPORT (<report name>.csv; 0_seed.csv is the history), so parallel branches never edit the same
file; a file is written once and never changed. read_rows() and append_rows() are the only two functions that touch the folder."""
import collections, collections.abc, csv, datetime, fcntl, functools, hashlib, io, itertools, os, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER, KINDS, NOT_COUNTED = 'ops/review_findings', 'ops/finding_kinds.yaml', 'ops/review_not_counted.yaml'
OVERRIDES = 'ops/review_overrides.yaml'
NOTES = []      # what the last parse_report did not record, each named (add prints them)
COLS = ['record', 'date', 'change', 'round', 'report', 'id', 'label', 'kind', 'verdict', 'lines', 'files', 'description', 'caught_by', 'prevention', 'sha', 'source', 'commit', 'commit_date', 'date_from', 'ancestors', 'descendants']
SOURCES = ('gated review', 'early attack')
OPEN = r'(?i)\bnot (closed|fixed)\b|^(still open|partly|partially|open|changed|reopened|unfixed)\b'
LABELS = {'real': 'REAL', 'cosmetic': 'cosmetic', 'safe-but-noted': 'safe-but-noted'}
AGAIN = ('still-open', 'fixed-REAL')      # REAL, and possibly a finding already counted
REALS = ('REAL', *AGAIN)
CODE = ('.py', '.sh', '.yml', '.yaml', '.js', '.jq', '.toml')
RECORDS = ('memory/', 'learning/', 'sessions/', 'evals/', 'docs/reviews/', 'records/')


SHA = r'(?<![\w-])(?=[a-f]*\d)[0-9a-f]{7,40}(?![\w-])'      # a commit id standing alone
SEED_FILE = '0_seed.csv'      # the history: the one file whose reports may carry no sha256


class Refused(Exception): pass      # the report is at fault


# ---- ONE validator for every value that a person types (the options of `add`) or a ledger file holds: used when a row is WRITTEN and when
# it is READ, so a value stored as typed is refused at `add` and named by `check`. fault(field, value) -> why it is not one, or ''.
BEGAN = '2026-01-01'      # the year this repo began: no review is older
NUMBER = r'[0-9]{1,7}'      # ASCII digits only: str.isdigit() also takes a superscript two and the digits of other scripts


def day_fault(v, last=None, first=BEGAN):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', v): return 'is not YYYY-MM-DD'
    try: datetime.date.fromisoformat(v)
    except ValueError: return 'is not a day of the calendar'
    last = last or clock.today().isoformat()
    return '' if first <= v <= last else f'is not a day from {first} to today ({last}): a review is not older than the repo and not from the future'


def moment_fault(v):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', v): return 'is not YYYY-MM-DDTHH:MM:SSZ'
    try: datetime.datetime.fromisoformat(v[:-1])
    except ValueError: return 'is not a moment of the calendar'
    return day_fault(v[:10], (clock.today() + datetime.timedelta(days=1)).isoformat())      # the same moment is a day later in UTC


FIELD = {
    'record': lambda v, ids: '' if v in ('review', 'finding', 'prevention') else 'is not review, finding or prevention',
    'date': lambda v, ids: day_fault(v),
    'change': lambda v, ids: '' if v == '' or (re.fullmatch(r'[A-Za-z0-9._-]+', v) and v not in ('main', 'master', 'HEAD')) else 'is not the id of a change ([A-Za-z0-9._-]+, not main, master or HEAD)',
    'round': lambda v, ids: '' if v == '' or (re.fullmatch(NUMBER, v) and int(v) >= 1) else 'is not a whole number from 1 (at most 7 digits)',
    'report': lambda v, ids: '' if v == '' or (re.fullmatch(r'[^\s/\\]+', v) and not v.startswith(('.', '0_', 'prevention-'))) else 'is not a name a report may have',
    'id': lambda v, ids: '' if v == v.strip() else 'has a space at its edge',
    'label': lambda v, ids: '' if v in ('', *LABELS.values(), *AGAIN) else f'is not one of {", ".join((*LABELS.values(), *AGAIN))}',
    'kind': lambda v, ids: '' if v == '' or v in ids else 'is not a kind of the list',
    'verdict': lambda v, ids: '' if v in ('', 'PASS', 'FAIL') else 'is not PASS or FAIL',
    'lines': lambda v, ids: '' if v == '' or re.fullmatch(NUMBER, v) else 'is not a whole number (at most 7 digits)',
    'sha': lambda v, ids: '' if v == '' or re.fullmatch(r'[0-9a-f]{64}', v) else 'is not a sha256 (64 characters, 0-9 a-f)',
    'source': lambda v, ids: '' if v in ('', *SOURCES) else f'is not one of: {", ".join(SOURCES)}',
    'commit': lambda v, ids: '' if v == '' or re.fullmatch(r'[0-9a-f]{40}', v) else 'is not the full id of a commit (40 characters, 0-9 a-f)',
    'commit_date': lambda v, ids: '' if v == '' else moment_fault(v),
    'date_from': lambda v, ids: '' if v in ('', 'git', 'stated') else 'is not git or stated',
    'ancestors': lambda v, ids: '' if all(re.fullmatch(r'[0-9a-f]{40}', c) for c in v.split(' ') if v) else 'is not a list of full commit ids',
    'descendants': lambda v, ids: '' if all(re.fullmatch(r'[0-9a-f]{40}', c) for c in v.split(' ') if v) else 'is not a list of full commit ids',
}


def fault(field, v, ids=()):
    """Why this value is not one this field may hold, or ''. A field with no rule here holds free words."""
    if type(v) is not str: return 'is not text'
    if '\0' in v or '\n' in v or '\r' in v: return 'holds a line end or a NUL byte'
    why = FIELD[field](v, ids) if field in FIELD else ''
    return f'{field} "{v[:30]}" {why}' if why else ''


def meant(field, v, option, ids=()):
    """The value of an option of `add`, or Refused by the option's name."""
    why = fault(field, v, ids)
    if why: raise Refused(f'{option}: {why}')
    return v
class Unreadable(Exception): pass      # the check cannot run: never read as "fine"


class Once(yaml.SafeLoader):
    """YAML keeps the LAST of two equal keys and drops the first in silence (a second "rules:" block appended at the end, a union merge): refused."""
    def construct_mapping(self, node, deep=False):
        seen = set()
        for k, _ in node.value:
            if k.tag == 'tag:yaml.org,2002:merge': continue
            key = self.construct_object(k, deep=True)
            if not isinstance(key, collections.abc.Hashable): continue      # refused by the loader itself
            if key in seen: raise yaml.constructor.ConstructorError(None, None, f'the key "{key}" stands twice', k.start_mark)
            seen.add(key)
        return super().construct_mapping(node, deep)


def read_yaml(text): return yaml.load(text, Loader=Once)


def norm(s):
    s = re.sub(r'\([^()]*\)', ' ', s)
    s = ' '.join(re.sub(r'[^a-z0-9]+', ' ', s.lower()).split())
    return re.sub(r'^(a|an) ', '', s)


def kinds(root=ROOT):
    """-> (ids, {normalised name: id})."""
    try:
        d = read_yaml((root / KINDS).read_text())
        for k, v in d.items():      # a word where the list belongs would be read letter by letter, a mapping by its keys
            more = [str(x) for x in v if x not in ('title', 'aliases')]
            if more: raise TypeError(f'the kind "{k}" has a key the reader does not know: "{more[0][:30]}" (it reads title and aliases)')
            if not isinstance(v.get('aliases', []), list) or not all(isinstance(n, str) for n in [k, v['title'], *v.get('aliases', [])]): raise TypeError(f'the kind "{k}" needs a title in words and aliases as a list of words')
        names = {norm(n): k for k, v in d.items() for n in [k, v['title'], *v.get('aliases', [])]}
    except (OSError, UnicodeError, yaml.YAMLError, AttributeError, KeyError, TypeError) as e: raise Unreadable(f'{KINDS} cannot be read: {e}')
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
            for c in COLS:
                why = fault(c, r[c], ids)
                if why: raise ValueError(why)
            if r['record'] != 'prevention' and r['source'] not in SOURCES: raise ValueError('unknown source')
            gated = r['source'] == 'gated review'
            if r['record'] == 'review' and gated and not (r['commit'] and r['commit_date'] and r['date_from'] in ('git', 'stated')): raise ValueError('a gated review needs the reviewed commit, its date and where the date is from')
            if r['record'] != 'prevention' and (not r['change'] or not r['report'] or (int(r['round']) < 1 if gated else r['round'])): raise ValueError('needs change, report and, for a gated review only, a round')
            if r['record'] == 'review':
                if not r['sha'] and f.name != SEED_FILE: raise ValueError(f'no sha256: only the history in {SEED_FILE} may lack it, and rows are written by `add`, never typed')
                if r['verdict'] not in (('PASS', 'FAIL') if gated else ('',)): raise ValueError('a gated review is PASS or FAIL, an early attack has no verdict')
                if r['lines']: int(r['lines'])
            elif r['record'] == 'finding':
                if not r['id']: raise ValueError('a finding row needs an id')
                if r['label'] not in (*LABELS.values(), *AGAIN) or (r['kind'] not in ids and (r['kind'] or r['label'] in REALS)): raise ValueError('a finding row needs a label and, when REAL, a kind of the list')
            elif r['record'] == 'prevention':
                if r['kind'] not in ids or not r['prevention']: raise ValueError('a prevention row needs a kind and what prevents it')
            else: raise ValueError('unknown record')
        except ValueError as e: raise Unreadable(f'{name} has a row that cannot be read ({e}): {dict(r)}')
    return rows


def read_rows(root=ROOT):
    """Every row of every file of the ledger. A missing, empty or damaged ledger raises: an empty answer would read as "no mistakes". So does a
    report held twice (by its sha256 or its name) and a finding row held twice: `add` refuses both, but only inside one branch."""
    ids = kinds(root)[0]
    files = sorted((root / LEDGER).glob('[!.]*'))      # a missing folder gives no file
    odd = [f.name for f in files if f.suffix != '.csv']
    if odd: raise Unreadable(f'{LEDGER}/ holds files that are not .csv, so they would not be read: {", ".join(odd)}')
    if not files: raise Unreadable(f'{LEDGER}/ cannot be read: it holds no file')
    rows, seen = [], {}      # a report or a row held twice (two branches filing one report under two names, a file copied, a row doubled) would be counted twice
    for f in files:
        for r in read_file(f, ids):
            keys = [('the sha256', r['sha']), ('the report', r['report'])] if r['record'] == 'review' else [('the finding', (r['report'], r['id']))] if r['record'] == 'finding' else []
            for what, k in keys:
                if k and (what, k) in seen: raise Unreadable(f'{LEDGER}/{f.name} holds {what} of {r["report"]}{" " + r["id"] if r["record"] == "finding" else ""} that {LEDGER}/{seen[what, k]} holds already: one report twice would be counted twice (remove the copy; a ledger file is written once, by `add`)')
                seen[what, k] = f.name
            rows.append(r)
    review = {r['report']: r for r in rows if r['record'] == 'review'}
    for r in rows:      # a finding row is of its report: where the review row is held, the two agree on what places them in a change, a round and a day
        head = review.get(r['report']) if r['record'] == 'finding' else None
        odd = [c for c in ('date', 'change', 'round', 'source', 'commit', 'commit_date', 'date_from') if head and r[c] != head[c]]
        if odd: raise Unreadable(f'{LEDGER}/ holds the finding {r["id"]} of {r["report"]} with another {odd[0]} ("{r[odd[0]][:30]}") than its review row ("{head[odd[0]][:30]}"): it would be counted in another change, round or period')
    twin = twins(rows)
    if twin: raise Unreadable(f'{LEDGER}/ holds the same finding row twice under two report names: {twin}: one report saved again (other spaces, line ends or name) or split in two files would be counted twice (remove the copy)')
    return rows


def same_words(r): return (r['change'], r['id'].lower(), r['label'], ' '.join(r['description'].lower().split()))


def twins(rows, new=()):
    """The identity of a finding is its CONTENT, not the bytes or the name of its report: the change, the reviewed commit, and the row's id,
    label and words. -> a sentence naming the first row that two reports of one change and one commit both hold ('' when none). With
    `new`: only a row of `new` against the rows held."""
    seen = {}
    for r in [*rows, *new]:
        if r['record'] != 'finding' or not r['description'].strip(): continue      # a row with no words has no content to be the same
        k = (same_words(r), r['commit'])
        if k in seen and seen[k] != r['report'] and (not new or r in new): return f'{r["id"]} of {r["change"]} ("{r["description"][:40]}") in {seen[k]} and in {r["report"]}'
        seen.setdefault(k, r['report'])
    return ''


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
    """-> [(header cells, [row cells])]: a table is a row followed by |---|. Lines inside a fenced code block (``` or ~~~) are code, not rows: a
    diff or a shell line that starts with a bar is passed over. A row there that carries a label is refused, and so is a fence never closed."""
    L = [l.strip() for l in text.splitlines()]
    sep = lambda l: l.startswith('|') and set(l) <= set('|-: ') and '-' in l
    out, i, fence = [], 0, None
    while i < len(L):
        m = re.match(r'(`{3,}|~{3,})', L[i])
        if fence or m:
            if not fence: fence = (m[1], i + 1)
            elif m and L[i] == m[1] and m[1].startswith(fence[0]): fence = None
            elif '|' in L[i] and any(label_of(c) for c in split_row(L[i])): raise Refused(f'line {i + 1} is a finding row inside a fenced code block (opened at line {fence[1]}): rows are read from tables only, so move it out of the block')
            i += 1; continue
        if L[i].startswith('|') and i + 1 < len(L) and sep(L[i + 1]):
            head, rows, i = split_row(L[i]), [], i + 2
            while i < len(L) and L[i].startswith('|'): rows.append(split_row(L[i])); i += 1
            out.append((head, rows))
        else:
            if L[i].startswith('|') or (L[i].endswith('|') and L[i].count('|') > 1) or ('|' in L[i] and any(label_of(c) for c in split_row(L[i]))): raise Refused(f'line {i + 1} looks like a table row but is in no table (a blank line above it, no leading bar, or no |---| line under the header?): {L[i][:80]}')
            i += 1
    if fence: raise Refused(f'the fenced code block opened at line {fence[1]} is never closed: the rest of the report would not be read')
    return out


def column(head, *words):
    return next((n for n, h in enumerate(head) if any(w in norm(h).split() for w in words)), None)


def label_of(cell):
    m = re.fullmatch(r'\**\s*(REAL|cosmetic|safe-but-noted)\s*\**(\s*\([^)]*\)|\s*,[\w ]+)*\s*\**', cell, re.I)
    return LABELS[m.group(1).lower()] if m else None


def state_of(cell):
    """What a row's own label or state cell says: 'REAL', 'cosmetic', 'safe-but-noted', 'CLOSED', 'OPEN' (an earlier finding still open),
    'still-open' / 'fixed-REAL' (REAL, and possibly counted before) or None."""
    c = cell.strip('*` ')
    still = re.search(OPEN, c)
    if re.search(r'\bNEW LABEL: \**REAL\b', c): return 'REAL'
    if still and re.search(r'\bREAL\b', c): return 'still-open'
    label = label_of(cell)
    if label: return 'fixed-REAL' if label == 'REAL' and re.search(r'\bnow CLOSED\b', c) else label
    if still: return 'OPEN'
    if re.fullmatch(r'CLOSED\**(\s*\((?![^)]*(?i:not|open|but|real))[^)]*\))*\.?', c): return 'CLOSED'
    return 'OPEN' if re.match(r'(CLOSED|LISTED)\b', c) else None      # "CLOSED, but ..." is not closed


def overrides(root=ROOT):
    """-> {(report, row id): (kind id, reason)}. No file = none stated."""
    if not (root / OVERRIDES).exists(): return {}
    names, out = kinds(root)[1], {}
    try:
        for e in read_yaml((root / OVERRIDES).read_text()) or []:
            more = [str(k) for k in e if k not in ('report', 'row', 'kind', 'reason')] if isinstance(e, dict) else []
            if more: raise ValueError(f'{e.get("report")} {e.get("row")}: a key the reader does not know: "{more[0][:30]}"')
            if not all(isinstance(e[k], str) or (k == 'row' and type(e[k]) is int) for k in ('report', 'row', 'kind', 'reason')): raise ValueError(f'{e.get("report")} {e.get("row")}: report, row, kind and reason are each written in words (not empty, true, a list; a row may be a whole number)')
            report, row, kind, reason = (str(e[k]).strip() for k in ('report', 'row', 'kind', 'reason'))
            if not reason or norm(kind) not in names or (report, row) in out: raise ValueError(f'{report} {row}: needs a kind of the list and a reason, once')
            out[report, row] = (names[norm(kind)], reason)
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError) as e: raise Unreadable(f'{OVERRIDES} cannot be read: {e}')
    return out


def report_number(name):
    """The number in a report's own name: the digits after the LAST "review" that has any (review-learning_review3 is 3), 1 when none has;
    None when the name holds no "review"."""
    n = re.findall(r'review(\d*)', name)
    return int(next((x for x in reversed(n) if x), 1)) if n else None


def latest(ids, root=None, said=None):
    """Of the ids joined on one Reviewed line: where `root` is given and its git knows every one, the id that all the others are ancestors
    of, wherever it stands; otherwise the last (such a line is meant oldest first). `said` (a list) gets one line when that is not the last
    written, and when git could not check the order."""
    if len(ids) < 2 or root is None: return ids[-1]
    full = [(git_commit(i, root) or ('',))[0] for i in ids]
    top = [i for i, c in zip(ids, full) if all(full) and all(is_ancestor(o, c, root) for o in full)]
    pick, gone = (top or ids)[-1], [i for i, c in zip(ids, full) if not c]
    why = (f'git does not know {", ".join(gone)}, so their order was not checked: the last written, {pick}, is taken' if gone else
           f'git finds none that all the others are ancestors of (two branches, or a history cut short): the last written, {pick}, is taken' if not top else
           f'they are not written oldest first: every other is an ancestor of {pick}, which is taken, not the last written ({ids[-1]})' if pick != ids[-1] else '')
    if why and said is not None: said.append(f'the Reviewed line joins {len(ids)} commits; {why}')
    return pick


def reviewed_commit(text, root=None, said=None):
    """The commit the report says it reviewed, or ''. Ids joined as a range or a list ("a..b", "a to b", "a -> b", "a, b and c"), with or
    without a bracketed note after each, are meant oldest first: latest() takes the one git says is the newest, else the last (with no
    `root`, git is not asked: the last). An id after other words ("against b") is not."""
    for line in re.findall(r'(?im)^\W*(?:Reviewed commits?|Commit reviewed|Reviewed)[*_]*[ \t]*:(.*)$', text):
        line = re.sub(r'(?<=[0-9a-f]{7})([`*]*)\s*\([^()]*\)', r'\1', line)
        m = re.search(rf'{SHA}(?:[`*]*(?:\s*(?:\.\.\.?|->|,\s*and\b|,|\band\b|\bto\b)\s*)[`*]*{SHA})*', line)
        if m: return latest(re.findall(SHA, m.group(0)), root, said)
    return ''


def reviewed_lines(text, root=None):
    """The commit of EVERY Reviewed line of the report that names one."""
    out = []
    for line in re.findall(r'(?im)^\W*(?:Reviewed commits?|Commit reviewed|Reviewed)[*_]*[ \t]*:(.*)$', text):
        c = reviewed_commit('Reviewed:' + line, root)
        if c: out.append(c)
    return out


def same_commit(a, b): return bool(a and b) and (a.startswith(b) or b.startswith(a))


def utc(when): return when.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def git_commit(commit, root=ROOT):
    """-> (full sha, committer date in UTC) as git knows it, or None."""
    try: r = subprocess.run(['git', 'log', '-1', '--format=%H %cI', f'{commit}^{{commit}}', '--'], cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired): return None
    if r.returncode or not r.stdout.strip(): return None
    sha, when = r.stdout.split()
    return sha, utc(datetime.datetime.fromisoformat(when))


def stated_date(text):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}(T[0-9]{2}:[0-9]{2})?', text): raise Refused(f'--commit-date "{text[:30]}" is not YYYY-MM-DD[THH:MM]')
    try: when = utc(datetime.datetime.fromisoformat(text).replace(tzinfo=clock.TZ))
    except (ValueError, OverflowError): raise Refused(f'--commit-date {text} is not a moment of the calendar')
    return meant('commit_date', when, '--commit-date')


@functools.lru_cache(maxsize=None)
def is_ancestor(a, b, root=ROOT):
    """True only when git knows both commits and a is an ancestor of b."""
    try: return subprocess.run(['git', 'merge-base', '--is-ancestor', a, b], cwd=root, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired): return False


def earlier(g, h, root=ROOT):
    """Is g's commit an ancestor of h's? What a row recorded at `add` answers first; git is asked for a pair no row recorded (two branches)."""
    if g['commit'] in h['ancestors'] or h['commit'] in g['descendants']: return True
    if h['commit'] in g['ancestors'] or g['commit'] in h['descendants']: return False
    return is_ancestor(g['commit'], h['commit'], root)


def rounds_of(rows, root=ROOT):
    """-> ({change: its rounds in order, each a set of report names}, the changes where ancestry does not give the order)."""
    groups = collections.defaultdict(list)
    for r in sorted((r for r in rows if r['record'] == 'review' and r['source'] == 'gated review'), key=lambda r: (r['commit_date'], r['commit'])):
        g = next((g for g in groups[r['change']] if same_commit(g['commit'], r['commit'])), None)
        if g is None: groups[r['change']].append(g := dict(commit=r['commit'], when=r['commit_date'], reports=set(), ancestors=set(), descendants=set()))
        g['reports'].add(r['report']); g['ancestors'] |= set(r.get('ancestors', '').split()); g['descendants'] |= set(r.get('descendants', '').split())
    out, unrelated = {}, []
    for change, left in groups.items():
        before = {(a['commit'], b['commit']) for a in left for b in left if a is not b and earlier(a, b, root)}
        if any((a['commit'], b['commit']) not in before and (b['commit'], a['commit']) not in before for a in left for b in left if a is not b): unrelated.append(change)
        order = []
        while left:
            free = [g for g in left if not any((h['commit'], g['commit']) in before for h in left if h is not g)] or left
            order.append(g := min(free, key=lambda g: (g['when'], g['commit']))); left.remove(g)
        out[change] = [g['reports'] for g in order]
    return out, sorted(unrelated)


def numbered(rows, root=ROOT):
    """A copy of the rows with 'round' = the round's place in its change (rounds_of). Nothing else decides."""
    place = {(c, rep): k for c, gs in rounds_of(rows, root)[0].items() for k, reports in enumerate(gs, 1) for rep in reports}
    return [dict(r, round=place.get((r['change'], r['report']), r['round'])) if r.get('source') == 'gated review' and r['record'] != 'prevention' else dict(r) for r in rows]


def stated_line(rows):
    heads = [r for r in rows if r['record'] == 'review' and r['source'] == 'gated review']
    n = [r for r in heads if r['date_from'] == 'stated']
    return f'{len(n)} of {len(heads)} counted reviews carry a STATED commit date, not read from git' + (': ' + ', '.join(r['report'] for r in n) if n else '')


def against_numbers(rows, root=ROOT):
    """A cross-check only: changes where the commit order runs against the numbers in the report names, or whose first round is numbered above 1."""
    by = collections.defaultdict(list)
    for r in numbered(rows, root):
        if r['record'] != 'review' or r['source'] != 'gated review': continue
        m = report_number(r['report'])
        if m: by[r['change']].append((int(r['round']), m, r['report']))
    out = []
    for change, seq in sorted(by.items()):
        seq.sort()
        bad = next((f'{a[2]} is round {a[0]}, {b[2]} round {b[0]}' for a in seq for b in seq if a[0] < b[0] and a[1] > b[1]), None)
        if not bad and seq[0][0] == 1 and min(n for k, n, _ in seq if k == 1) > 1: bad = f'{seq[0][2]} is the first round held: an earlier report may be missing'
        if bad: out.append(f'{change} ({bad})')
    return 'Commit order against the numbers in report names (a cross-check, nothing is changed by it): ' + ('; '.join(out) or 'none')


def distinct(rows):
    """-> (the REAL findings, each once; the number of rows that report one). A finding still open or fixed counts where no REAL row of its
    change has its id."""
    real = [r for r in rows if r['record'] == 'finding' and r['label'] == 'REAL']
    again = [r for r in rows if r['record'] == 'finding' and r['label'] in AGAIN]
    seen, out = {(r['change'], r['id']) for r in real}, []
    for r in sorted(again, key=lambda r: (int(r['round'] or 0), r['date'])):
        if (r['change'], r['id']) not in seen: out.append(r); seen.add((r['change'], r['id']))
    return real + out, len(real) + len(again)


def attack_like(path):
    """Does the report say by its name, or in its first lines, that it is an attack pass and not a counted review round?"""
    path = pathlib.Path(path)
    try: head = '\n'.join(path.read_text(errors='replace').splitlines()[:12])
    except OSError: head = ''
    return bool(re.search(r'(?i)attack', path.stem) or re.search(r'(?i)\battack pass\b|\bearly attack\b|\bunlogged attack\b|not a counted (round|review)|\(not counted\)', head))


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
    counts = {int(n) for n in re.findall(r'(?im)^\W*REAL findings[ \t*_]*:[ \t*_]*(\d{1,6})(?!\d)', text)}
    if len(counts) > 1 or (gated and not counts): raise Refused('needs a line "REAL findings: N" (one number)')
    found, seen, still, closed, unknown, used, clash = [], set(), [], [], [], set(), []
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
                if kind: raise Refused(f'finding {fid}: the report names the kind "{raw}"; {OVERRIDES} does not replace or restate a kind of the list')
                kind = raw = stated[fid]
                used.add(fid)
            if raw and not kind and label not in REALS: unknown.append(f'{fid} "{raw}"')
            if label in REALS and not kind: raise Refused(f'finding {fid}: a REAL row needs a kind' + (f', and "{raw}" is not one' if raw else '') + f'. {listing}')
            rest = [x for k, x in enumerate(c) if k not in (at, kc, ic if ic is not None else 0, wc, cc) and x]
            where = get(wc)
            files = re.findall(r'(?<![\w/.-])((?:[\w.-]+/)*[\w-]+\.(?:py|sh|yml|yaml|md|json|csv|jsonl|txt)|\.githooks/[\w-]+)', where)
            found.append(dict(id=fid, label=label, kind=kind, files=';'.join(dict.fromkeys(files)), description=max(rest, key=len, default=where)[:240], caught_by=get(cc) or 'not said'))
        if rows and not any(labelled): NOTES.append(f'a table with no label in any row was not read as findings ({len(rows)} rows, columns: {", ".join(head)[:80]})')
    n = collections.Counter(f['label'] for f in found)
    open_now, every = n['REAL'] + n['still-open'], sum(n[k] for k in REALS)      # a report's own line may or may not count what it saw fixed
    if counts and not counts & {open_now, every}: raise Refused(f'"REAL findings: {counts.pop()}" but the tables hold {open_now} open REAL row(s): every REAL finding is a table row')
    if not gated and not found: raise Refused('no finding row in any table: nothing to record')
    if set(stated) - used: raise Refused(f'{OVERRIDES} names rows this report does not have: {", ".join(sorted(set(stated) - used))}')
    if verdict == 'PASS' and still: raise Refused(f'"Verdict: PASS" with earlier findings not closed: {", ".join(still)}')
    if closed: NOTES.append('CLOSED rows (earlier findings) not recorded: ' + ', '.join(closed))
    if still: NOTES.append('rows still open from an earlier report, not recorded again: ' + ', '.join(still))
    if used: NOTES.append(f'kinds from {OVERRIDES}: {", ".join(sorted(used))}')
    if unknown: NOTES.append('kind not in the list, stored with no kind: ' + ', '.join(unknown))
    if verdict == 'PASS' and open_now: raise Refused('"Verdict: PASS" with REAL findings')
    return verdict, found


def count_lines(path, root=ROOT):
    """Code and test lines the reviewed commit changes against main; '' when git cannot say, and when that commit is already on main: the
    count against main is then 0 whatever the change was, so the size is not known. The ref of main is read once, as a commit."""
    commit, main = reviewed_commit(pathlib.Path(path).read_text(errors='replace'), root), git_commit('refs/remotes/origin/main', root)
    if not commit or not main or is_ancestor(commit, main[0], root): return ''
    try: r = subprocess.run(['git', 'diff', '--numstat', f'{main[0]}...{commit}'], cwd=root, capture_output=True, text=True, timeout=60)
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


def add(report, change, rnd=None, lines=None, date=None, dry=False, root=ROOT, source=None, commit=None, commit_date=None):
    """-> a line saying what happened. source None = not stated: a gated review, unless the report says it is an attack."""
    path = pathlib.Path(report)
    if source is not None and source not in SOURCES: raise Refused(f'--source is one of: {", ".join(SOURCES)}, not "{str(source)[:30]}"')
    if source is None and attack_like(path): raise Refused(f'{path.name} says it is an attack (its name, or its first lines), and an attack is not a review round: add it with --source "early attack" (or state --source "gated review" if it really was a counted review)')
    source = source or 'gated review'
    change = change_name(change)
    if source not in SOURCES: raise Refused(f'--source is one of: {", ".join(SOURCES)}')
    if date is not None: meant('date', date, '--date')
    if rnd is not None and not (type(rnd) is int and 1 <= rnd <= 9999999): raise Refused('--round is a whole number from 1 (at most 7 digits)')
    if lines is not None and not (type(lines) is int and 0 <= lines <= 9999999): raise Refused('--lines is a whole number (at most 7 digits)')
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
            if mine[0]['sha'] == sha: return f'{path.stem} is already in the ledger: nothing added'
            if not mine[0]['sha']: raise Refused(f'the ledger holds {path.stem} from the seeded history with no sha256, so whether these are the same bytes cannot be told: nothing added')
            raise Refused(f'the ledger already holds another report called {path.stem}: give this one its own name')
        gated = [r for r in rows if r['record'] == 'review' and r['change'] == change and r['source'] == 'gated review']
        order = []      # one line when the ids of the Reviewed line had to be ordered with git, or could not be
        named = reviewed_commit(path.read_text(errors='replace'), root, order)
        other = next((c for c in reviewed_lines(path.read_text(errors='replace'), root) if not same_commit(c, named)), '')
        if other: raise Refused(f'{path.stem} has two Reviewed lines that name different commits ({named[:12]} and {other[:12]}): a report is of one commit; which round it belongs to cannot be told')
        if named and commit and not same_commit(named, commit.lower()): raise Refused(f'{path.stem} names the commit {named}; --commit is for a report that names none')
        commit, date_from = max(named, (commit or '').lower(), key=len), ''      # the report's short id written in full by --commit is the same commit
        if commit and not re.fullmatch(r'[0-9a-f]{7,40}', commit): raise Refused(f'--commit {commit} is not a sha of 7 to 40 characters')
        held, when = numbered(gated, root), ''
        part = None
        if rnd is not None:
            if commit: raise Refused(f'{path.stem} has a reviewed commit ({commit}): that decides its round, no --round')
            part = next((r for r in held if int(r['round']) == rnd), None)
            if not part: raise Refused(f'--round {rnd} joins a round the ledger holds, and {change} has {len({r["round"] for r in held})}: give --commit SHA')
        elif commit: part = next((r for r in rows if r['record'] == 'review' and r['commit_date'] and same_commit(r['commit'], commit)), None)
        if part:
            if commit_date: raise Refused(f'the date of that commit is held already ({part["commit_date"]}): no --commit-date')
            commit, when, date_from = part['commit'], part['commit_date'], part['date_from']
        elif commit:
            known = git_commit(commit, root)
            if known:
                if commit_date: raise Refused(f'git knows {commit}: its date is read from git, no --commit-date')
                (commit, when), date_from = known, 'git'
            elif commit_date: when, date_from = stated_date(commit_date), 'stated'; meant('commit', commit, f'the commit {commit} that git does not know must be written in full: the reviewed commit')
            else: raise Refused(f'git does not know the commit {commit}: fetch it, or state --commit-date YYYY-MM-DD[THH:MM]')
        elif commit_date: raise Refused(f'{path.stem} names no commit: --commit-date goes with --commit')
        elif source == 'gated review': raise Refused(f'{path.stem} names no reviewed commit: give --commit SHA (or --round N for a part of a round the ledger holds)')
        if not date:
            if not when: raise Refused(f'{path.stem} names no commit: state the day of the review with --date')
            date = datetime.datetime.fromisoformat(when.replace('Z', '+00:00')).astimezone(clock.TZ).date().isoformat()
        meant('date', date, 'the day of the review (--date, or the day of the reviewed commit)')
        rnd, up, down = '', '', ''
        if source == 'gated review':
            others = sorted({r['commit'] for r in gated if not same_commit(r['commit'], commit)})
            up = ' '.join(c for c in others if is_ancestor(c, commit, root)); down = ' '.join(c for c in others if is_ancestor(commit, c, root))
            me = dict(record='review', change=change, report=path.stem, source=source, commit=commit, commit_date=when, round=0, ancestors=up, descendants=down)
            rnd = next(r['round'] for r in numbered(gated + [me], root) if r['report'] == path.stem)      # said as it will be counted
        lines = count_lines(path, root) if lines is None else str(lines)
        base = dict(date=date, change=change, round=rnd, report=path.stem, source=source, commit=commit, commit_date=when, date_from=date_from, ancestors=up, descendants=down)
        new = [dict(base, record='review', verdict=verdict, lines=lines, sha=sha)] + [dict(base, record='finding', **f) for f in found]
        for r in new:      # what is written is what the reader will take: the same rules, before the file exists
            r = {c: ' '.join(str(r.get(c, '')).split()) for c in COLS}
            why = next((w for w in (fault(c, r[c], kinds(root)[0]) for c in COLS) if w), '')
            if why: raise Refused(f'{path.stem}: {why}')
        twin = twins(rows, [{c: ' '.join(str(r.get(c, '')).split()) for c in COLS} for r in new])
        if twin: raise Refused(f'this report holds a finding row the ledger holds already under another name: {twin}: the same report saved again (other spaces, line ends or name) would count twice')
        mine = [x for x in overrides(root) if x[0] == path.stem]
        if not dry: append_rows(new, root, note=f'kinds of {", ".join(sorted(x[1] for x in mine))} are stated in {OVERRIDES}, not by the report' if mine else '')
    real = sum(f['label'] in REALS for f in found)
    what = f'round {rnd}, {verdict}' if verdict else source
    check_line = against_numbers([r for r in rows + new if r['record'] == 'review' and r['change'] == change], root)
    said = f'{"would add" if dry else "added"}: {change} {what}, {real} REAL row(s), {len(found)} finding row(s), ' + (f'{lines} changed line(s)' if lines else 'changed lines NOT counted (give --lines)')
    if date_from == 'stated': said += f'\n  the date of commit {commit} is STATED ({when}), not read from git'
    said += ''.join(f'\n  {n}' for n in order)
    if not check_line.endswith(': none'): said += f'\n  {check_line}'
    return said + ''.join(f'\n  {n}' for n in NOTES)


def not_counted(root=ROOT):
    """-> {report name: why} of reports seen and left out; None when there is no list."""
    if not (root / NOT_COUNTED).exists(): return None
    try:
        groups = read_yaml((root / NOT_COUNTED).read_text())
        if not all(isinstance(why, str) and isinstance(v, list) and all(isinstance(r, str) for r in v) for why, v in groups.items()): raise TypeError('every reason is written in words and holds a list of names, each one word')
        twice = [r for r, n in collections.Counter(r for names in groups.values() for r in names).items() if n > 1]
        if twice: raise TypeError(f'{twice[0]} is listed twice: a report has one reason (the last one would win in silence)')
        return {str(r): str(why) for why, names in groups.items() for r in names}
    except (OSError, UnicodeError, yaml.YAMLError, AttributeError, TypeError) as e: raise Unreadable(f'{NOT_COUNTED} cannot be read: {e}')


def noted(root=ROOT):
    """-> {(report, row id)}: the rows whose kind, by the first line `add` wrote on their ledger file, was stated in the overrides."""
    out = set()
    for f in sorted((root / LEDGER).glob('[!.]*.csv')):
        m = re.match(rf'# kinds of (.*) are stated in {re.escape(OVERRIDES)}, not by the report\n', f.read_text())
        if m: out |= {(f.stem, i) for i in m[1].split(', ')}
    return out


def override_line(rows, root=ROOT):
    """-> (what to say, faults): the stored kinds that come from the overrides, each agreeing with them, and none lost from the file since."""
    held = {r['report'] for r in rows if r['record'] == 'review'}
    kind = {(r['report'], r['id']): r['kind'] for r in rows if r['record'] == 'finding'}
    mine = {k: v for k, v in overrides(root).items() if k[0] in held}
    why = 'is not there' if not (root / OVERRIDES).exists() else 'holds nothing (cut off?)' if yaml.safe_load((root / OVERRIDES).read_text()) is None else ''      # overrides() above has read it
    said = f'how many kinds were stated by the builder is UNKNOWN: {OVERRIDES} {why}' if why else f'{len(mine)} kind(s) come from {OVERRIDES}, not from the reviewer'
    lost = [f'{OVERRIDES} no longer states the kind of {r} {i}, and the ledger file says it was stated there (a line lost in a merge or a cut write?)' for r, i in sorted(noted(root) - set(mine))]
    return said, lost + [f'{OVERRIDES} says {r} {i} is {v[0]}, the ledger holds {kind.get((r, i), "no such row")}' for (r, i), v in mine.items() if kind.get((r, i)) != v[0]]


REMEDY = ('. Either the ledger file was edited (restore it from git), or the reader now reads this saved report differently (then the reader change '
          'must keep saved reports reading as they did)')


def reread(folder, root=ROOT):
    """Every ledger file `add` wrote (never the hand-made seed) against its report, read again where the folder holds those very bytes:
    ids, labels and kinds, row by row. -> (files compared, faults)"""
    ids, n, faults = kinds(root)[0], 0, []
    for led in sorted((root / LEDGER).glob('[!.]*.csv')):
        if led.name == SEED_FILE: continue
        rows = read_file(led, ids)
        for head in (r for r in rows if r['record'] == 'review'):
            f = folder / f'{head["report"]}.md'
            if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != head['sha']: continue      # gone or changed: said elsewhere
            n += 1
            have = [(r['id'], r['label'], r['kind']) for r in rows if r['record'] == 'finding']
            try: got = [tuple(' '.join(g[k].split()) for k in ('id', 'label', 'kind')) for g in parse_report(f, root, head['source'])[1]]
            except Refused as e: faults.append(f'{LEDGER}/{led.name} cannot be compared: {f.name} is refused when read again ({e}){REMEDY}'); continue
            differ = next((p for p in itertools.zip_longest(have, got) if p[0] != p[1]), None)
            if differ: faults.append(f'{LEDGER}/{led.name} does not hold what {f.name} says, first at: the file has {differ[0] or "no row"}, the report {differ[1] or "no row"}{REMEDY}')
    return n, faults


def check(folder=None, root=ROOT):
    """-> (faults, what was looked at)."""
    rows = read_rows(root)
    heads = [r for r in rows if r['record'] == 'review']
    said, faults = override_line(rows, root)
    found, m = distinct(rows)
    said, order = f'{len(found)} distinct real findings ({m} rows); {said}', f'\n  {against_numbers(rows, root)}\n  {stated_line(rows)}'
    if folder is None: return faults, f'{len(rows)} rows read; {said}; reports not compared (give the folder they are in){order}'
    folder = pathlib.Path(folder)
    if not folder.is_dir(): raise Unreadable(f'{folder} is not a folder')
    gone = blind = 0; moved = []
    for r in heads:
        f = folder / f'{r["report"]}.md'
        named = reviewed_commit(f.read_text(errors='replace'), root) if f.is_file() and r['commit'] else ''
        if named and not same_commit(named, r['commit']): moved.append(f'{r["report"]} (held under {r["commit"][:8]}, its line gives {named[:8]})')
        if not f.is_file(): gone += 1
        elif not r['sha']: blind += 1
        elif hashlib.sha256(f.read_bytes()).hexdigest() != r['sha']: faults.append(f'{f.name} was changed after it was read into the ledger')
    again, differs = reread(folder, root); faults += differs
    known = {r['report'] for r in heads} | set(not_counted(root) or {})
    every = sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() == '.md')
    # by what a file holds, and by its name as well: an early attack may hold none of these lines
    holds = lambda t: re.search(r'(?im)^\W*(Area|Verdict|REAL findings|REAL open)\b[ \t*_]*:', t) or re.search(r'(?m)^\|.*\|[ \t*`]*REAL\b[^|]{0,40}\|', t)      # or a table row labelled REAL
    looks = lambda f: re.search(r'(?i)(review|attack|confirm)', f.stem) or holds(f.read_text(errors='replace'))
    seen = [f for f in every if looks(f)]
    more = lambda f: ' --source "early attack"' if attack_like(f) else ''      # an attack with a verdict line would otherwise be filed as a failed round
    faults += [f'{f.name} is neither in the ledger nor listed in {NOT_COUNTED}: add it with `python3 scripts/review_findings.py add {f} --change <change id>{more(f)}` '
               f'(or list it in {NOT_COUNTED} under the reason it is not a review round). Until the fast-merge change is on main, either file then counts as code to the '
               f'fresh-review gate: ship with --no-review-check naming that file and the saved report (docs/REVIEW_LEDGER.md, "At ship time")' for f in seen if f.stem not in known]
    order += '\n  Held under another commit than the report\'s Reviewed line gives today (a file is written once; a cross-check, nothing is changed by it): ' + ('; '.join(moved) or 'none')
    return faults, f'{len(rows)} rows read; {said}; {len(heads) - gone - blind} report(s) compared, {gone} not in {folder} (not compared), {blind} with no sha256 (not compared); {again} ledger file(s) compared row by row with their report ({SEED_FILE} is not); {len(every) - len(seen)} other .md file(s) there not taken for reports{order}'


def main(a):
    try:
        if a[:1] == ['check'] and len(a) <= 2:
            faults, said = check(a[1] if len(a) == 2 else None)
            for f in faults: print(f'  FAULT: {f}')
            head, _, rest = said.partition('\n')
            print(f'review_findings check: {head}: {len(faults)} fault(s)' + (f'\n{rest}' if rest else ''))
            return 1 if faults else 0
        if a == ['kinds']:
            kinds(); d = yaml.safe_load((ROOT / KINDS).read_text())      # kinds() first: a page that cannot be read is refused by name
            for k, v in d.items(): print(f'{k}: {v["title"]}')
            return 0
        if len(a) >= 2 and a[0] == 'add':
            opt, rest, i = {}, [], 1
            while i < len(a):
                if a[i] == '--dry-run': opt['dry'] = True
                elif a[i] in ('--change', '--round', '--lines', '--date', '--source', '--commit', '--commit-date') and i + 1 < len(a):
                    if a[i][2:] in opt: raise Refused(f'{a[i]} is given twice')
                    opt[a[i][2:]] = a[i + 1]; i += 1
                elif a[i].startswith('--'): raise Refused(f'unknown or incomplete option {a[i]}')
                else: rest.append(a[i])
                i += 1
            if len(rest) != 1 or 'change' not in opt: raise Refused('usage: review_findings.py add REPORT.md --change ID [--source "early attack"] [--round N] [--lines N] [--date D] [--dry-run]')
            for k in ('round', 'lines'):
                if k in opt:
                    if not re.fullmatch(NUMBER, opt[k]): raise Refused(f'--{k} is a whole number of at most 7 digits (0-9), not "{opt[k][:20]}"')
                    opt[k] = int(opt[k])
            print(add(rest[0], opt['change'], opt.get('round'), opt.get('lines'), opt.get('date'), opt.get('dry', False), source=opt.get('source'), commit=opt.get('commit'), commit_date=opt.get('commit-date')))
            return 0
        print(__doc__); return 0 if a[:1] in (['-h'], ['--help']) else 1
    except BrokenPipeError: raise          # the reader of our output closed the pipe: not "cannot run"
    except Refused as e: print(f'review_findings: REFUSED: {e}', file=sys.stderr); return 1
    except (Unreadable, OSError, UnicodeError, yaml.YAMLError) as e: print(f'review_findings: CANNOT RUN: {e}', file=sys.stderr); return 2      # UnicodeError: bytes that are not text, from whatever read (a file swapped between two reads of one run)
    except Exception as e: print(f'review_findings: CANNOT RUN: an error nobody foresaw ({type(e).__name__}: {str(e)[:120]}); nothing is taken as read or written', file=sys.stderr); return 2      # one named line, never a traceback


def finish(main, name):
    """Run a command's main and leave: a closed pipe ends it in silence, an answer that cannot be written (no output, a full disk) in one named line."""
    try:
        rc = main(sys.argv[1:])
        if sys.stdout is not None: sys.stdout.flush()
    except BrokenPipeError: os._exit(0)          # `... | head`: the reader closed the pipe; no traceback
    except Exception as e:
        if not isinstance(e, OSError):
            try: print(f'{name}: CANNOT RUN: an error nobody foresaw ({type(e).__name__}: {str(e)[:120]})', file=sys.stderr); sys.stderr.flush()
            except Exception: pass
            os._exit(2)
        try: print(f'{name}: CANNOT WRITE its answer ({type(e).__name__}: {e.strerror}); what it printed is not whole', file=sys.stderr); sys.stderr.flush()
        except Exception: pass
        os._exit(2)
    sys.exit(rc)


if __name__ == '__main__': finish(main, 'review_findings')

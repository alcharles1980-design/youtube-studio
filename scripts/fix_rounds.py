#!/usr/bin/env python3
"""Failed fix rounds on one change, then redesign (docs/QUALITY_SYSTEM.md Q4; PILOT_LESSONS 220, 21 Dec 2026; per change since 23 Dec 2026). The limit is LIMIT below.

  python3 scripts/review.py save code REPORT [--area A] [--change C]   THE ONLY way a review reaches the log (area from its "Area:" line, REAL rows counted, ids from its table); there is no hand logging
  python3 scripts/fix_rounds.py status                                failed rounds and freezes per change, and what check would refuse here
  python3 scripts/fix_rounds.py spec-sha A | redesign A [--change C]  hash of docs/redesign/A.md | thaw with the reviewed spec (the review saved with review.py save code)
  python3 scripts/fix_rounds.py thaw A [--change C]                   thaw on Albert's recorded word (python3 scripts/approve.py record --thaw A ...)
  python3 scripts/fix_rounds.py check --base REF                      (ship.sh) exit 1 when this branch patches a frozen change, continues one, narrows a frozen area's paths, fixes an unlogged
                                                                      finding, or the log was edited

A CHANGE is one piece of work and it is STATED, never guessed: --change at save time (default: the branch name, "/" read as "-"), written in the row. Its reports are named
<change>_review<N>.md, N the next number. One report is one round however many areas it is saved for. A failed fix round = a report that still finds REAL after an earlier REAL one of the
same change. A clean report starts the count again only when it reviewed a LATER commit and covers every area the open rounds named. After LIMIT failed rounds the change takes no more
commits but records and redesign documents, until each of those areas has a reviewed redesign (or Albert's recorded word). Content is compared for one thing only: work that holds
mostly the reviewed lines of a frozen change is refused under any other name. It never adds counts together."""
import csv, functools, hashlib, io, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG, AREAS, REDESIGN, REVIEWS = 'ops/fix_rounds.csv', 'ops/fix_areas.yaml', 'docs/redesign', 'docs/reviews'
COLS = ['date', 'area', 'event', 'real', 'findings', 'source', 'sha']
NEW = ['change', 'commit']      # two more fields on rows written since 23 Dec 2026 (commit: <where the branch left main>..<the commit reviewed>). The header line stays COLS: the log is append-only, so a row is 7 or 9 wide
# Albert, 23 Dec 2026 22:09 ET: "Okay, failed review rounds should be per change instead, and take that up to 4 or 5, but I want you to obviously fix everything and keep fixing them
# until they're done." The main chat chose 5 and told him so; if he says 4, this is the one line.
LIMIT = 5      # failed fix rounds of one change
CHANGE_NAME = re.compile(r'(.+?)[._-]review[-_]?\d*')      # how a row written before 23 Dec 2026 is read: from its report's file stem
MOSTLY, ENOUGH = 0.5, 4      # work "continues" a frozen change when it holds at least half of that change's reviewed lines, and at least this many of them
# record keeping, not the work
RECORDS = ('ops/fix_rounds.csv', 'docs/reviews/', 'docs/redesign/', 'memory/', 'sessions/', 'learning/', 'evals/', 'projects/', 'channel/CURRENT_RULES.md', 'content/BOARD.md')


class Bad(Exception): pass      # anything that cannot be decided refuses


def git(*a):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, errors='replace')
    if r.returncode: raise Bad(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout


def areas():
    try: a = yaml.safe_load((ROOT / AREAS).read_text())
    except (OSError, yaml.YAMLError) as e: raise Bad(f'{AREAS} cannot be read: {e}')
    if not isinstance(a, dict) or not a: raise Bad(f'{AREAS} names no area')
    return a


def parse(text):
    rd = csv.reader(io.StringIO(text))
    head = next(rd, None)
    if head != COLS: raise Bad(f'{LOG} has the wrong header ({head}); it must be {",".join(COLS)}')
    rows = []
    for v in rd:
        if not v: continue
        r = dict(zip(COLS + NEW, v + [''] * len(NEW)))
        if len(v) not in (len(COLS), len(COLS + NEW)) or r['event'] not in ('review', 'redesign', 'thaw') or (r['event'] == 'review' and not (r['real'] or '').isdigit()): raise Bad(f'{LOG} has a row that cannot be read: {v}')
        rows.append(r)
    return rows


def rows():
    try: return parse((ROOT / LOG).read_text())
    except OSError as e: raise Bad(f'{LOG} cannot be read: {e}')


# --- counting: rows in, verdict out. Nothing below up to "reading" touches a file or git. ---
def key_of(source):
    """The change a report's file name stands for: aptcache_review2.md -> aptcache. This is how the rows written before 23 Dec 2026 (no change column) are read."""
    stem = pathlib.PurePosixPath(source).stem
    m = CHANGE_NAME.fullmatch(stem)
    return m.group(1) if m else stem


def change_of(r): return r.get('change') or key_of(r['source'])


def tally(rs, later=lambda failed, clean: True):
    """rows in log order -> {change: {'rounds', 'areas' (all reviewed), 'open' (named by the open failed rounds), 'frozen'}}. later(a, b): did the clean review look at a commit after a?"""
    out = {}
    def fresh(t): t.update(rounds=0, seen=False, open=set(), failed=[])
    for r in rs:
        if r['event'] == 'review':
            c = change_of(r)
            if c.startswith('redesign:'): continue      # the approval of a redesign is no round of anything
            t = out.get(c)
            if t is None: t = out[c] = dict(areas=set(), reports={}); fresh(t)
            first = r['sha'] not in t['reports']; covered = t['reports'].setdefault(r['sha'], set()); covered.add(r['area']); t['areas'].add(r['area'])
            head = (r.get('commit') or '').split('..')[-1]
            if int(r['real']) > 0:
                t['open'].add(r['area'])
                if first:
                    t['rounds'] += t['seen']; t['seen'] = True
                    if head: t['failed'].append(head)
            elif t['rounds'] < LIMIT and t['open'] <= covered and (not head or all(later(f, head) for f in t['failed'])): fresh(t)      # never thaws a frozen change
        else:
            named = set(filter(None, (r.get('change') or '').split(';')))
            for c, t in out.items():
                if (not named or c in named) and r['area'] in t['open']:      # a row with no name was written before 23 Dec 2026
                    t['open'].discard(r['area'])
                    if not t['open']: fresh(t)
    for t in out.values(): t['frozen'] = t['rounds'] >= LIMIT
    return out


def ident(r): return (r['area'], r['event'], r['sha'])


def names_of(r): return [change_of(r)] if r['event'] == 'review' else list(filter(None, (r.get('change') or '').split(';')))


# --- reading: the log, git and the other refs ---
def my_base():
    for ref in ('origin/main', 'main'):
        r = subprocess.run(['git', 'merge-base', 'HEAD', ref], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0: return r.stdout.strip()
    raise Bad('cannot find where this branch left main (no origin/main and no main): git fetch origin main')


def is_ancestor(a, b): return subprocess.run(['git', 'merge-base', '--is-ancestor', a, b], cwd=ROOT, capture_output=True).returncode == 0


@functools.lru_cache(maxsize=None)
def later(failed, clean): return failed != clean and is_ancestor(failed, clean)


PLAIN = ('-c', 'core.quotepath=off', '-c', 'diff.noprefix=false', '-c', 'diff.mnemonicprefix=false')


def changed_lines(diff):
    """-> {(file, line)} of the added and removed lines of a diff, blank lines, indentation and record keeping left out."""
    out = set(); path = old = None; hunk = False
    for l in diff.split('\n'):
        if l.startswith('diff --git '): path = old = None; hunk = False
        elif l.startswith('@@'): hunk = True
        elif hunk:
            if l[:1] in ('+', '-') and l[1:].strip() and path and not path.startswith(RECORDS): out.add((path, l[0] + l[1:].strip()))
        elif l.startswith('--- a/'): old = l[6:].rstrip('\t')
        elif l.startswith('+++ '): path = l[6:].rstrip('\t') if l.startswith('+++ b/') else old
    return out


def lines_of(commit):
    """The reviewed lines behind a row's "base..head"; nothing (said aloud) when this clone no longer holds those commits."""
    base, _, head = commit.partition('..')
    try: return changed_lines(git(*PLAIN, 'diff', '--no-renames', '--no-ext-diff', '--no-textconv', base, head))
    except Bad: print(f'fix_rounds: note: the reviewed commit {head[:8]} is not in this clone, so its lines cannot be compared', file=sys.stderr); return set()


def at(ref, path):
    """The text of `path` at `ref`, or None when that commit has no such file. A ref or a file that cannot be read refuses: "not there" and "could not look" are different answers."""
    return git('show', f'{ref}:{path}') if git('ls-tree', '--name-only', ref, '--', path).strip() else None


def log_at(ref):
    text = at(ref, LOG)
    return None if text is None else parse(text)


def records(own, keys=()):
    """-> {change: verdict} from the log that knows MOST about each change: this checkout's, or the log on any other ref (a branch renamed, copied or gone ahead). Logs are never added
    together. A verdict is tally()'s plus 'here' (it is this checkout's log) and 'commits' (what was reviewed). An unreadable log elsewhere refuses when it mentions `keys`."""
    logs = [(True, own)]
    for obj in sorted(set(git('for-each-ref', '--format=%(objectname)', 'refs/heads', 'refs/remotes').split())):
        text = at(obj, LOG)
        if text is None: continue
        try: logs.append((False, parse(text)))
        except (Bad, csv.Error) as e:
            if any(k in text for k in keys): raise Bad(f'the log at {obj[:8]} (another branch) holds this work and cannot be read: {e}')
            print(f'fix_rounds: note: the log at {obj[:8]} (another branch) cannot be read; it names none of this work', file=sys.stderr)
    out = {}; size = {}
    for here, rs in logs:
        known = {}
        for r in rs:
            for c in names_of(r): known.setdefault(c, set()).add(ident(r))
        for c, t in tally(rs, later).items():
            k = (len(known[c]), here)
            if c not in size or k > size[c] or (k == size[c] and t['frozen']):
                size[c] = k; out[c] = dict(t, here=here, commits={r['commit'] for r in rs if r['event'] == 'review' and change_of(r) == c and r.get('commit')})
    return out


def added(rs, was):
    before = {ident(r) for r in was}
    return [r for r in rs if ident(r) not in before]


def branch_name():
    r = subprocess.run(['git', 'symbolic-ref', '--short', '-q', 'HEAD'], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip().replace('/', '-') if r.returncode == 0 else ''


def continues(base, known, mine_name=()):
    """-> the frozen changes (not in mine_name) most of whose reviewed lines this branch holds."""
    mine = changed_lines(git(*PLAIN, 'diff', '--no-renames', '--no-ext-diff', '--no-textconv', base, 'HEAD')); out = []
    for c, t in sorted(known.items()):
        if not t['frozen'] or c in mine_name: continue
        seen = set().union(*map(lines_of, t['commits'])) if t['commits'] else set()
        both = len(seen & mine)
        if both >= ENOUGH and both >= MOSTLY * len(seen): out.append(c)
    return out


def how_to_go_on(change, areas_):
    return f'Keep going the redesign way, for each of: {", ".join(sorted(areas_))}. Write {REDESIGN}/<area>.md, have a fresh reviewer write {REDESIGN}/<area>.review.md ({REDESIGN}/README.md), then: ' + ' && '.join(
        f'python3 scripts/review.py save code {REDESIGN}/{a}.review.md --area {a} && python3 scripts/fix_rounds.py redesign {a} --change {change}' for a in sorted(areas_))


def append(**row):
    f = ROOT / LOG
    if f.exists() and not f.read_text().endswith('\n'): f.write_text(f.read_text() + '\n')
    cols = COLS + NEW if row.get('change') else COLS
    with open(f, 'a', newline='') as fh: csv.DictWriter(fh, cols, lineterminator='\n').writerow({c: row.get(c, '') for c in cols})


LABEL = re.compile(r'\**REAL\**(\s*\([^)]*\))?\**')      # a label cell that IS "REAL" (bold or with a note in brackets), never one that only starts with it


FINDING = re.compile(r'\**(REAL|cosmetic|safe-but-noted)\**(\s*\([^)]*\))?\**')      # the three labels of a "check"; a row carrying one is a finding


def table_rows(text):
    """-> the cells of every table row that is not a header (the line above |---|) or a separator."""
    L = [l.strip() for l in text.splitlines()]
    sep = lambda l: l.startswith('|') and set(l) <= set('|-: ') and '-' in l
    return [[c.strip() for c in l.strip('|').split('|')] for n, l in enumerate(L) if l.startswith('|') and not sep(l) and not (n + 1 < len(L) and sep(L[n + 1]))]


def from_report(path, area=''):
    """-> (area, real, ids) read from a review report. Refuses a report with no area or no readable count."""
    path = pathlib.Path(path)
    t = path.read_text(errors='replace')
    if not area:
        m = re.findall(r'^\W*Area:\s*([A-Za-z0-9_-]+)', t, re.M)
        if len(set(m)) != 1: raise Bad(f'{path}: needs exactly one "Area: <name>" line (or give --area)')
        area = m[0]
    real_rows = [c for c in table_rows(t) if any(LABEL.fullmatch(x) for x in c)]
    said = re.findall(r'^\W*REAL findings:\s*(\d+)', t, re.M | re.I)
    if not real_rows and not said: raise Bad(f'{path}: no REAL table row and no "REAL findings: N" line: a report that cannot be counted is not logged as clean')
    real = max([len(real_rows)] + [int(x) for x in said])
    return area, real, [row_id(c[0], path) for c in real_rows if c[0].strip('* ')]


def row_id(cell, path):
    i = cell.strip('* ')
    return f'{path.stem}#{i}' if i.isdigit() else i      # a bare row number is made unique by the report's name


def findings_of(path):
    """-> {id: label} of every finding row of a report, whatever its label. A "Fixes:" trailer may name any of them, as "<report name>:<id>" or "<report name>#<n>"; only REAL ones count towards a freeze."""
    path = pathlib.Path(path); out = {}
    for c in table_rows(path.read_text(errors='replace')):
        label = next((m.group(1) for m in map(FINDING.fullmatch, c[1:]) if m), None)
        if label and c[0].strip('* '): out[row_id(c[0], path)] = label
    return out


def qualified(i, path):
    """Every finding is named with its report: '<report name>#<n>' for a numbered row, '<report name>:<id>' for any other (reviews 6 and 7, R6-1, R7-1, R7-2): short ids such as N1 or F1 repeat across reports, so a bare one could point at an old row while an unsaved review's REAL row of the same id went uncounted."""
    stem = pathlib.Path(path).stem
    return i if i.startswith(stem + '#') else f'{stem}:{i}'


# The commits that named a finding by its bare id before R7-1 (full sha, id). Closed list: tests/test_fix_rounds.py pins it, so no entry can be added.
LEGACY_BARE = frozenset({
    ('45c3702c9e969ba75a385dbe64b3748d559aff59', 'N1'), ('4c6607e779dca4798b1fa6897ae0545f8ce128c7', 'N2'),
    ('4c4c96559a971242eefab51a55e0df165efeaa43', 'N3'), ('5ba2ddb73f6aa5d917dc0b9da6134d7f0c120f59', 'N4'),
    ('0ca65a0b97e2a746599fb8aa9452753ffa6b71d5', 'R3-1'), ('c2d068c36d37be2cec730a3b34e8eb4c961108ee', 'R3-2'),
    ('84417ed0399ac9a137480ba99a347a158c9f4816', 'S3'), ('0cd35843859e6c88ea27b675be681c82e762ea6c', 'C1'),
    ('22fe946bea50fc792c54ef158559305a0829b9a1', 'R6-1'),
})


def file_sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()


def record_review(report, area='', change=''):
    """Called by review.py save code: keeps the report in the repo and logs it. -> the path kept."""
    src = pathlib.Path(report)
    if not src.is_file(): raise Bad(f'{report} is not a file')
    dest = ROOT / REVIEWS / src.name
    if dest.exists() and dest.read_bytes() != src.read_bytes(): raise Bad(f'{REVIEWS}/{src.name} already holds another report: give this one its own name')
    area, real, ids = from_report(src, area)
    if area not in areas(): raise Bad(f'unknown area "{area}": add it to {AREAS} first ({", ".join(areas())})')
    sha = file_sha(src)
    rs = rows()
    if any(r['event'] == 'review' and r['area'] == area and r['sha'] == sha for r in rs): raise Bad('this report is already logged for this area')
    base = my_base(); commit = f'{base}..{git("rev-parse", "HEAD").strip()}'
    if real == 0 and src.resolve() == (ROOT / REDESIGN / f'{area}.review.md').resolve(): change = f'redesign:{area}'      # the approval of a redesign is no round of any change
    else:
        stated = change; change = change or branch_name()
        if not re.fullmatch(r'[A-Za-z0-9_-]+', change): raise Bad('no branch to name the change after: give --change <name>')
        have = {change_of(r) for r in added(rs, log_at(base) or []) if r['event'] == 'review' and not change_of(r).startswith('redesign:')}
        if not stated and have and change not in have: raise Bad(f'this branch already has reviews under {", ".join(sorted(have))}: give --change <that name> (or --change {change} if it really is other work)')
        m = re.fullmatch(re.escape(change) + r'_review(\d+)\.md', src.name)
        if not m: raise Bad(f'the report of change "{change}" is named {change}_review<N>.md, not {src.name} (another change: --change <name>)')
        mine = [r for r in rs if r['event'] == 'review' and change_of(r) == change]
        same = [r for r in mine if r['sha'] == sha]
        if any(r['sha'] == sha and r not in same for r in rs if r['event'] == 'review') or (same and pathlib.PurePosixPath(same[0]['source']).name != src.name):
            raise Bad('this report is already logged under another name: one report is one round')
        used = [int(x.group(1)) for x in (re.search(r'_review(\d+)$', pathlib.PurePosixPath(r['source']).stem) for r in mine) if x]
        if not same and int(m.group(1)) != max(used, default=0) + 1: raise Bad(f'the next report of change "{change}" is {change}_review{max(used, default=0) + 1}.md')
        if same: commit = same[0]['commit'] or commit      # a second area of one report: it looked at what it looked at the first time
        dirty = [l[3:] for l in git('status', '--porcelain', '--untracked-files=all').split('\n') if l and not l[3:].startswith(RECORDS) and (ROOT / l[3:]).resolve() != src.resolve()]
        if dirty: raise Bad(f'commit the work before saving its review (the row names the reviewed commit): {", ".join(dirty[:4])}')
        known = records(rs, (sha, f'/{change}_review'))
        other = [] if known.get(change, {}).get('frozen') else continues(base, known, (change,))
        if other: raise Bad(f'this continues frozen change {other[0]}: save it as {other[0]} (--change {other[0]}) or do the redesign')
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(src.read_bytes())
    row = dict(date=clock.today().isoformat(), area=area, event='review', real=str(real), findings=';'.join(ids), source=f'{REVIEWS}/{src.name}', sha=sha, change=change, commit=commit)
    append(**row)
    other = [f'{qualified(i, src)} ({l})' for i, l in findings_of(src).items() if i not in ids]
    if ids: print(f'name the REAL rows in a "Fixes:" trailer as: {", ".join(qualified(i, src) for i in ids)}')
    if other: print(f'also in this report, a "Fixes:" trailer may name them (not counted towards a freeze): {", ".join(other)}')
    if change.startswith('redesign:'): print(f'logged: the approval of the redesign of {area}'); return dest
    t = tally(rows(), later)[change]; frozen = records(rows(), (sha,))[change]
    print(f'logged: {area}, {real} REAL, ids {", ".join(ids) or "-"}; change {change}: failed fix rounds {t["rounds"]} of {LIMIT}' +
          (f'. FROZEN{"" if frozen["here"] else " by the record on another branch"}: no more patches to this change. {how_to_go_on(change, frozen["open"])}' if frozen['frozen'] else ''))
    return dest


def spec_sha(area):
    f = ROOT / REDESIGN / f'{area}.md'
    if not f.is_file(): raise Bad(f'{REDESIGN}/{area}.md does not exist')
    return hashlib.sha256(f.read_bytes()).hexdigest()


def approved(area, sha):
    f = ROOT / REDESIGN / f'{area}.review.md'
    t = f.read_text(errors='replace') if f.is_file() else ''
    return all(re.search(p, t, re.M) for p in (r'^\W*Reviewer:\s*\S', rf'^\W*Spec sha256:\s*{sha}\b', r'^\W*Redesign verdict:\s*APPROVE\b'))


def redesign_problem(area, sha, rs):
    """None when the redesign of `area` with this spec hash holds: an approval naming that spec, saved as a review through review.py."""
    if not approved(area, sha): return f'{REDESIGN}/{area}.review.md must hold "Reviewer: <who>", "Spec sha256: {sha}" and "Redesign verdict: APPROVE"'
    have = file_sha(ROOT / REDESIGN / f'{area}.review.md')
    if not any(r['event'] == 'review' and r['area'] == area and r['sha'] == have for r in rs): return f'the approval was not saved through the tool: python3 scripts/review.py save code {REDESIGN}/{area}.review.md --area {area}'


def freed(area, change, rs):
    """The changes a redesign or thaw of `area` is for: the one named, else the frozen ones this branch's reviews name, else the frozen ones in this log. Written on the row."""
    t = tally(rs, later); frozen = [c for c, v in t.items() if v['frozen'] and area in v['open']]
    mine = {change_of(r) for r in added(rs, log_at(my_base()) or []) if r['event'] == 'review'}
    out = ([change] if change in t and area in t[change]['open'] else []) if change else sorted(set(frozen) & mine) or sorted(frozen)
    if not out: raise Bad(f'no frozen change to thaw in {area}' + (f' under the name {change}' if change else '') + ': run it on the frozen change\'s own branch, or give --change')
    return ';'.join(out)


def redesign(area, change=''):
    sha = spec_sha(area); rs = rows(); why = redesign_problem(area, sha, rs)
    if why: raise Bad(why)
    if any(r['event'] == 'redesign' and r['area'] == area and r['sha'] == sha for r in rs): raise Bad('this spec already thawed the area once: a new freeze needs a new spec')
    change = freed(area, change, rs)
    append(date=clock.today().isoformat(), area=area, event='redesign', source=f'{REDESIGN}/{area}.md', sha=sha, change=change)
    print(f'redesign logged: {area} thawed for {change.replace(";", ", ")}')


def albert_words(area):
    """-> {hash: ledger row} of Albert's recorded yes-words to thaw this area that still hold up under approve.py's own check."""
    import approve
    good = {}; seen = set()
    for r in approve.ledger_rows():      # in ledger order: the same words cannot count twice
        w = approve.said(r['words']); new = w not in seen; seen.add(w)
        if new and r['box'] == f'Thaw fix area {area}' and r['yn'] == 'yes' and r['source'].startswith('memory/DECISIONS.md, record --thaw, ') and not approve.thaw_words_problem(r['words'], area) and approve.row_problem(r) is None:
            good[hashlib.sha256('|'.join(r[k] for k in ('date', 'video', 'box', 'words', 'yn', 'source')).encode()).hexdigest()] = r
    return good


def thaw(area, change=''):
    used = {r['sha'] for r in rows() if r['event'] == 'thaw'}
    fresh = [h for h in albert_words(area) if h not in used]
    if not fresh: raise Bad(f'no unused recorded word of Albert\'s thaws {area}: python3 scripts/approve.py record --thaw {area} --words "<his new words, naming the area>" --source "<where and when>"')
    change = freed(area, change, rows())
    append(date=clock.today().isoformat(), area=area, event='thaw', source='memory/APPROVALS.md', sha=fresh[0], change=change)
    print(f'thaw logged: {area} thawed for {change.replace(";", ", ")} on Albert\'s word')


def trailers(sha, key):
    # ids are split on commas AND spaces: no id or area name holds a space, and "Fixes: r:T1 r:T2" (space-separated, commit b00dfef5) means two findings
    return [v for line in git('log', '-1', f'--format=%(trailers:key={key},valueonly,unfold)', sha).splitlines() for v in re.split(r'[,\s]+', line) if v]


def check(base):
    """-> list of failures. status prints the same list."""
    ar = areas(); rs = rows(); bad = []; noted = {}      # "report:id" of every finding row in the saved reports whose hash still matches the log -> the changes of that report
    was = log_at(base) or []
    if rs[:len(was)] != was: bad.append(f'{LOG}: a row that was there at {base[:10]} is removed or changed (the log is append-only; a freeze is lifted only by a redesign)')
    now = {tuple(r.values()) for r in rs}
    for sha in git('rev-list', '--full-history', f'{base}..HEAD', '--', LOG).split():
        try: held = log_at(sha) or []
        except (Bad, csv.Error): continue
        if any(tuple(r.values()) not in now for r in held): bad.append(f'{LOG}: a row committed on this branch ({sha[:8]}) is gone or changed (the log is append-only)'); break
    new = added(rs, was)
    for k, r in enumerate(rs):
        if r['event'] == 'review':
            f = ROOT / r['source']
            if not r['source'].startswith(REVIEWS + '/') or not f.is_file() or file_sha(f) != r['sha']:
                bad.append(f'a review row for {r["area"]} does not match a saved report ({r["source"]}): rows are written by review.py save code only'); continue
            _, real, ids = from_report(f, r['area'])
            for i in findings_of(f): noted.setdefault(qualified(i, f), set()).add(change_of(r))
            if (str(real), ';'.join(ids)) != (r['real'], r['findings']): bad.append(f'the review row for {r["source"]} says {r["real"]} REAL but the report holds {real}: rows are written by review.py save code only')
            if not r['change'] or r not in new: continue
            name = pathlib.PurePosixPath(r['source']).name
            if r['change'] == f'redesign:{r["area"]}':
                if r['real'] != '0' or name != f'{r["area"]}.review.md': bad.append(f'the row for {r["source"]} is not the approval of a redesign: rows are written by review.py save code only')
            elif not re.fullmatch(re.escape(r['change']) + r'_review\d+\.md', name): bad.append(f'the review row for {r["source"]} names the change "{r["change"]}", which its report does not: rows are written by review.py save code only')
            head = r['commit'].split('..')[-1]
            if not re.fullmatch(r'[0-9a-f]{40}\.\.[0-9a-f]{40}', r['commit']) or not is_ancestor(head, 'HEAD'): bad.append(f'the reviewed commit of {r["source"]} ({head[:8] or "none"}) is not on this branch')
        elif r['event'] == 'redesign' and redesign_problem(r['area'], r['sha'], rs[:k]):
            bad.append(f'the redesign row for {r["area"]} has no matching approval: {redesign_problem(r["area"], r["sha"], rs[:k])}')
        elif r['event'] == 'thaw' and r['sha'] not in albert_words(r['area']): bad.append(f'the thaw row for {r["area"]} has no recorded word of Albert\'s behind it')
    # which changes this branch is: stated only (the names on the rows it added, and its own name)
    carried = {change_of(r) for r in new if r['event'] == 'review' and not change_of(r).startswith('redesign:')} | {branch_name()}
    known = records(rs, {r['sha'] for r in new if r['event'] == 'review'} | {f'/{c}_review' for c in carried if c})
    cold = sorted(c for c in carried if known.get(c, {}).get('frozen'))
    for c in continues(base, known, carried & set(known)):
        bad.append(f'this continues frozen change {c} (most of its reviewed lines are on this branch): change {c} is FROZEN. Save it as {c}, or do the redesign. {how_to_go_on(c, known[c]["open"])}')
    held = {a for c, v in known.items() if v['frozen'] and (v['here'] or c in cold) for a in v['open']}
    was_areas = at(base, AREAS)
    if was_areas is not None:
        for a, globs in (yaml.safe_load(was_areas) or {}).items():
            gone = set(globs or []) - set(ar.get(a) or [])
            if a in held and gone: bad.append(f'area {a} is frozen: its paths in {AREAS} may not be narrowed (removed: {", ".join(sorted(gone))})')
    for sha in git('rev-list', f'{base}..HEAD').split():
        short = sha[:8]
        fixes = trailers(sha, 'Fixes')
        for i in fixes:
            if i not in noted and (sha, i) not in LEGACY_BARE: bad.append(f'commit {short} says "Fixes: {i}" but no review logged that finding: python3 scripts/review.py save code <the report> --area <area>')
        said = trailers(sha, 'Area')
        for a in said:
            if a not in ar: bad.append(f'commit {short} says "Area: {a}", which is not in {AREAS}')
        merge = len(git('rev-list', '--parents', '-n', '1', sha).split()) > 2
        files = [] if merge else git('diff-tree', '--root', '--no-commit-id', '--name-only', '--no-renames', '-r', sha).split('\n')
        named = {c for i in fixes for c in noted.get(i, ())}      # a fix of a frozen change's finding is a patch of that change, on whatever branch
        for ch in sorted(set(cold) | {c for c in named if known.get(c, {}).get('frozen')}):
            areas_ = known[ch]['open']
            for a in areas_ - set(ar): bad.append(f'area {a} is frozen but gone from {AREAS}')
            # a frozen change takes no more patches anywhere; record keeping and the redesign documents go on
            why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3]) if ch in cold else ''
            if not why and set(said) & areas_: why = 'Area: ' + sorted(set(said) & areas_)[0]
            if not why and ch in named: why = 'its "Fixes:" trailer names a review of this change'
            if why:
                bad.append(f'change {ch} is FROZEN after {LIMIT} failed fix rounds, and commit {short} patches it ({why}). {how_to_go_on(ch, areas_)}')
    return list(dict.fromkeys(bad))


def status():
    """The same records and the same refusals as check, printed."""
    for c, t in records(rows()).items():
        if t['here'] or t['frozen']:
            print(f'{c} ({", ".join(sorted(t["areas"]))}): {t["rounds"]} of {LIMIT} failed fix rounds' + ('  FROZEN' if t['frozen'] else '') + ('' if t['here'] else '  (the record is on another branch)'))
    bad = check(my_base())
    if bad: print('this checkout is refused by check:'); print('\n'.join(bad))


def main(argv):
    opt = lambda n, d='': argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    cmd = argv[0] if argv else ''
    try:
        if cmd == 'log': raise Bad('there is no hand logging: a review reaches the log only through python3 scripts/review.py save code <report> [--area A]')
        elif cmd == 'status': status()
        elif cmd == 'spec-sha' and len(argv) == 2: print(spec_sha(argv[1]))
        elif cmd in ('redesign', 'thaw') and (len(argv) == 2 or (len(argv) == 4 and argv[2] == '--change')): (redesign if cmd == 'redesign' else thaw)(argv[1], opt('--change'))
        elif cmd == 'check' and opt('--base'):
            bad = check(opt('--base'))
            print('\n'.join(bad) if bad else 'fix rounds: ok'); return 1 if bad else 0
        else: print(__doc__); return 2
    except (Bad, OSError, UnicodeError, csv.Error) as e: print(f'fix_rounds: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

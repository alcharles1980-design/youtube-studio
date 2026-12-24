#!/usr/bin/env python3
"""Failed fix rounds on one change, then redesign (docs/QUALITY_SYSTEM.md Q4; PILOT_LESSONS 220, 21 Dec 2026; per change since 23 Dec 2026). The limit is LIMIT below.

  python3 scripts/review.py save code REPORT [--area A] --change C [--continues OLD]     THE ONLY way a review reaches the log (area from its "Area:" line, REAL rows counted, ids from its table); there is no hand logging
  python3 scripts/fix_rounds.py status                               failed rounds and freezes per change, and what check would refuse here
  python3 scripts/fix_rounds.py spec-sha A | redesign A --change C   hash of docs/redesign/A.md | thaw change C with the reviewed spec (approval saved with review.py save code)
  python3 scripts/fix_rounds.py thaw A --change C                    thaw on Albert's recorded word (python3 scripts/approve.py record --thaw A ...)
  python3 scripts/fix_rounds.py check --base REF                     (ship.sh) exit 1 when this branch patches a frozen change, narrows a frozen area's paths, fixes an unlogged finding, or the log was edited

A CHANGE is one piece of work and its id is STATED, never guessed: --change at save time (required; letters, digits, . _ -; case does not matter; the branch name with "/" as "-" will do until
the id scheme lands). One branch has ONE change: a second id on a branch is refused unless --continues OLD says it is the same work, and then the count goes with it. Reports are named
<change>_review<N>.md, N the next number; one report is one round however many areas it is saved for. A failed fix round = a report that still finds REAL after an earlier REAL one of the
same change. A clean report covering every area the open rounds named starts the count again. After LIMIT failed rounds the change takes no more commits but records and redesign documents,
until each of those areas has a reviewed redesign (approval: docs/redesign/<change>-<n>.review.md, a new file each time) or Albert's recorded word. The count is read from the log as it is
on this branch: nothing is read from other branches and no code is compared."""
import csv, hashlib, io, pathlib, re, subprocess, sys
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
        if len(v) not in (len(COLS), len(COLS + NEW)) or r['event'] not in ('review', 'redesign', 'thaw', 'continue') or (r['event'] == 'review' and not (r['real'] or '').isdigit()): raise Bad(f'{LOG} has a row that cannot be read: {v}')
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


def change_of(r): return (r.get('change') or key_of(r['source'])).lower()


def names_of(r): return [change_of(r)] if r['event'] == 'review' else list(filter(None, (r.get('change') or '').lower().split(';')))


def approval(r):
    """The saved approval of a redesign is no round of anything. The second form is how the tool before 23 Dec 2026 logged one (no change column)."""
    return r['event'] == 'review' and (change_of(r).startswith('redesign:') or (not r.get('change') and r['real'] == '0' and pathlib.PurePosixPath(r['source']).name == f'{r["area"]}.review.md'))


def tally(rs):
    """rows in log order -> {change id: {'names', 'rounds', 'areas' (all reviewed), 'open' (named by the open failed rounds), 'frozen'}}. Ids joined by a "continue" row share one entry."""
    out = {}
    def fresh(t): t.update(rounds=0, seen=False, open=set())
    for r in rs:
        if r['event'] == 'continue':
            new, old = r['change'].lower(), r['source'].lower()
            if old in out and new not in out: out[new] = out[old]; out[old]['names'].append(new)      # an id that already has rounds keeps them: a row cannot swap a count away
        elif approval(r): continue
        elif r['event'] == 'review':
            c = change_of(r); t = out.get(c)
            if t is None: t = out[c] = dict(names=[c], areas=set(), reports={}); fresh(t)
            first = r['sha'] not in t['reports']; covered = t['reports'].setdefault(r['sha'], set()); covered.add(r['area']); t['areas'].add(r['area'])
            if int(r['real']) > 0:
                t['open'].add(r['area'])
                if first: t['rounds'] += t['seen']; t['seen'] = True
            elif t['rounds'] < LIMIT and t['open'] <= covered: fresh(t)      # never thaws a frozen change
        else:
            named = set(names_of(r))
            for t in {id(v): v for v in out.values()}.values():
                if (not named or named & set(t['names'])) and r['area'] in t['open']:      # the one row with no name was written before 23 Dec 2026
                    t['open'].discard(r['area'])
                    if not t['open']: fresh(t)
    for t in out.values(): t['frozen'] = t['rounds'] >= LIMIT
    return out


# --- reading: the log and git, on this branch only ---
def my_base():
    for ref in ('origin/main', 'main'):
        r = subprocess.run(['git', 'merge-base', 'HEAD', ref], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0: return r.stdout.strip()
    raise Bad('cannot find where this branch left main (no origin/main and no main): git fetch origin main')


def is_ancestor(a, b): return subprocess.run(['git', 'merge-base', '--is-ancestor', a, b], cwd=ROOT, capture_output=True).returncode == 0


def at(ref, path):
    """The text of `path` at `ref`, or None when that commit has no such file. A ref or a file that cannot be read refuses: "not there" and "could not look" are different answers."""
    return git('show', f'{ref}:{path}') if git('ls-tree', '--name-only', ref, '--', path).strip() else None


def log_at(ref):
    text = at(ref, LOG)
    return None if text is None else parse(text)


def added(rs, was):
    before = {tuple(r.values()) for r in was}
    return [r for r in rs if tuple(r.values()) not in before]


def held(ref):
    try: return log_at(ref) or []
    except (Bad, csv.Error): return []      # a log that was damaged in one commit and repaired later must not stop the branch for good


def merged(base):
    """-> (merge commit, its first parent, the rows it brought) for each merge on this branch's own line, rows dropped while resolving it included."""
    for sha in git('rev-list', '--first-parent', '--merges', f'{base}..HEAD').split():
        first, *sides = git('rev-parse', f'{sha}^@').split(); mine = held(first)
        yield sha, first, [r for side in [sha, *sides] for r in added(held(side), mine)]


def taken_out(sha, first):
    """True when the work a merge brought is gone again: every file it changed (record keeping aside) is what it was before the merge. A merge that brought only records is never taken out."""
    files = [f for f in git('diff', '--name-only', '--no-renames', first, sha).split('\n') if f and not f.startswith(RECORDS)]
    return bool(files) and not git('diff', '--name-only', '--no-renames', first, 'HEAD', '--', *files).strip()


def wrote(base):
    """-> (commit, rows) for the rows this branch's OWN commits added: its first-parent line without merges, so rows that arrived by merging another branch (or left by reverting that merge) are not its own."""
    for sha in git('rev-list', '--first-parent', '--no-merges', f'{base}..HEAD', '--', LOG).split():
        yield sha, added(held(sha), held(f'{sha}^'))


def branch_changes(base, rs):
    """-> the change ids this branch has reviews of. THE one-change-per-branch rule reads only this: when the change-id card lands (scripts/change.py, branch ops/change-id), replace this function."""
    own = added(rs, log_at('HEAD') or [])      # saved, not yet committed
    for _, rows_ in wrote(base): own += rows_
    return sorted({c for r in own if r['event'] in ('review', 'continue') and not approval(r) for c in names_of(r)})


def approval_name(change):
    used = [int(m.group(1)) for f in (ROOT / REVIEWS).glob('*.review.md') for m in [re.fullmatch(re.escape(change) + r'-(\d+)\.review\.md', f.name)] if m]
    return f'{REDESIGN}/{change}-{max(used, default=0) + 1}.review.md'


def how_to_go_on(change, areas_):
    return (f'Keep going the redesign way, for each of: {", ".join(sorted(areas_))}. Write {REDESIGN}/<area>.md, have a fresh reviewer write the approval ({REDESIGN}/{change}-<n>.review.md, a new number each time; '
            f'{REDESIGN}/README.md), then: ' + ' && '.join(f'python3 scripts/review.py save code {approval_name(change)} --area {a} && python3 scripts/fix_rounds.py redesign {a} --change {change}' for a in sorted(areas_)[:1]) +
            ('' if len(areas_) == 1 else ' (the next area takes the next number)'))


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


def record_review(report, area='', change='', continues=''):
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
    head = git('rev-parse', 'HEAD').strip(); link = ''
    yes = re.fullmatch(r'(.+)-\d+\.review\.md', src.name)
    if real == 0 and yes and src.resolve().parent == (ROOT / REDESIGN).resolve(): change = f'redesign:{yes.group(1).lower()}'
    else:
        have = branch_changes(my_base(), rs)
        said = f'. Reviews on this branch so far are of: {", ".join(have)}' if have else ''
        if not re.fullmatch(r'[A-Za-z0-9._-]+', change): raise Bad('say which change this review is of: --change <id> (letters, digits, . _ -; until the id scheme lands, the branch name with "/" as "-")' + said)
        c, old = change.lower(), continues.lower()
        m = re.fullmatch(re.escape(c) + r'_review(\d+)\.md', src.name, re.I)
        if not m: raise Bad(f'the report of change "{change}" is named {change}_review<N>.md, not {src.name}' + said)
        if any(r['event'] == 'review' and r['sha'] == sha and (change_of(r) != c or pathlib.PurePosixPath(r['source']).name != src.name) for r in rs):
            raise Bad('this report is already logged under another change or name: one report is one round')
        t = tally(rs)
        if old:
            if old not in t: raise Bad(f'--continues {continues}: this log has no review of that change')
            if c in t and t[c] is not t[old]: raise Bad(f'--continues {continues}: change "{change}" already has reviews of its own')
            if have and not any(t.get(h) is t[old] for h in have): raise Bad(f'--continues names a change of this branch{said}')
            if c not in t: link = old
        elif have and c not in have:
            raise Bad(f'one branch has one change: this branch\'s reviews are of {", ".join(have)} ({max((t[h]["rounds"] for h in have if h in t), default=0)} of {LIMIT} failed fix rounds). Save it under that id, '
                      f'or, if it is the same work under a new id: --change {change} --continues {have[0]} (the count goes with it)')
        used = [int(x.group(1)) for r in rs if r['event'] == 'review' and change_of(r) == c for x in [re.search(r'_review(\d+)$', pathlib.PurePosixPath(r['source']).stem)] if x]
        if not any(r['event'] == 'review' and r['sha'] == sha for r in rs) and int(m.group(1)) != max(used, default=0) + 1: raise Bad(f'the next report of change "{change}" is {change}_review{max(used, default=0) + 1}.md')
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(src.read_bytes())
    if link: append(date=clock.today().isoformat(), area=area, event='continue', source=link, sha=sha, change=change)
    append(date=clock.today().isoformat(), area=area, event='review', real=str(real), findings=';'.join(ids), source=f'{REVIEWS}/{src.name}', sha=sha, change=change, commit=head)
    other = [f'{qualified(i, src)} ({l})' for i, l in findings_of(src).items() if i not in ids]
    if ids: print(f'name the REAL rows in a "Fixes:" trailer as: {", ".join(qualified(i, src) for i in ids)}')
    if other: print(f'also in this report, a "Fixes:" trailer may name them (not counted towards a freeze): {", ".join(other)}')
    if change.startswith('redesign:'): print(f'logged: the approval of the redesign of {area}'); return dest
    t = tally(rows())[change.lower()]
    print(f'logged: {area}, {real} REAL, ids {", ".join(ids) or "-"}; change {change}: failed fix rounds {t["rounds"]} of {LIMIT}' +
          (f'. FROZEN: no more patches to this change. {how_to_go_on(change.lower(), t["open"])}' if t['frozen'] else ''))
    return dest


def spec_sha(area):
    f = ROOT / REDESIGN / f'{area}.md'
    if not f.is_file(): raise Bad(f'{REDESIGN}/{area}.md does not exist')
    return hashlib.sha256(f.read_bytes()).hexdigest()


def approved(f, sha):
    t = f.read_text(errors='replace')
    return all(re.search(p, t, re.M) for p in (r'^\W*Reviewer:\s*\S', rf'^\W*Spec sha256:\s*{sha}\b', r'^\W*Redesign verdict:\s*APPROVE\b'))


def redesign_problem(area, change, sha, rs):
    """None when the redesign of `area` for `change` with this spec hash holds: an approval of that change naming that spec, saved as a review through review.py."""
    t = tally(rs).get(change.lower()); names = {f'redesign:{n}' for n in (t['names'] if t else [change.lower()])}
    for r in rs:      # a redesign row the old tool wrote names no change: any saved approval of the area with that spec holds it
        if r['event'] == 'review' and r['area'] == area and (change_of(r) in names if change else approval(r)):
            f = ROOT / r['source']
            if f.is_file() and file_sha(f) == r['sha'] and approved(f, sha): return None
    return (f'{REDESIGN}/{change or "<change>"}-<n>.review.md must hold "Reviewer: <who>", "Spec sha256: {sha}" and "Redesign verdict: APPROVE" and be saved through the tool: '
            f'python3 scripts/review.py save code <that file> --area {area}')


def freed(area, change, rs):
    """The change a redesign or thaw of `area` is for, which must have an open failed round there."""
    t = tally(rs).get(change.lower())
    if not t or area not in t['open']: raise Bad(f'no open failed round of change {change} in {area}: nothing to thaw')
    return change.lower()


def redesign(area, change):
    sha = spec_sha(area); rs = rows(); why = redesign_problem(area, change, sha, rs)
    if why: raise Bad(why)
    change = freed(area, change, rs)
    if any(r['event'] == 'redesign' and r['area'] == area and r['sha'] == sha and change in names_of(r) for r in rs): raise Bad('this spec already thawed this change once: a new freeze needs a new spec')
    append(date=clock.today().isoformat(), area=area, event='redesign', source=f'{REDESIGN}/{area}.md', sha=sha, change=change)
    print(f'redesign logged: {area} thawed for {change}')


def albert_words(area):
    """-> {hash: ledger row} of Albert's recorded yes-words to thaw this area that still hold up under approve.py's own check."""
    import approve
    good = {}; seen = set()
    for r in approve.ledger_rows():      # in ledger order: the same words cannot count twice
        w = approve.said(r['words']); new = w not in seen; seen.add(w)
        if new and r['box'] == f'Thaw fix area {area}' and r['yn'] == 'yes' and r['source'].startswith('memory/DECISIONS.md, record --thaw, ') and not approve.thaw_words_problem(r['words'], area) and approve.row_problem(r) is None:
            good[hashlib.sha256('|'.join(r[k] for k in ('date', 'video', 'box', 'words', 'yn', 'source')).encode()).hexdigest()] = r
    return good


def thaw(area, change):
    used = {r['sha'] for r in rows() if r['event'] == 'thaw'}
    fresh = [h for h in albert_words(area) if h not in used]
    if not fresh: raise Bad(f'no unused recorded word of Albert\'s thaws {area}: python3 scripts/approve.py record --thaw {area} --words "<his new words, naming the area>" --source "<where and when>"')
    change = freed(area, change, rows())
    append(date=clock.today().isoformat(), area=area, event='thaw', source='memory/APPROVALS.md', sha=fresh[0], change=change)
    print(f'thaw logged: {area} thawed for {change} on Albert\'s word')


def trailers(sha, key):
    # ids are split on commas AND spaces: no id or area name holds a space, and "Fixes: r:T1 r:T2" (space-separated, commit b00dfef5) means two findings
    return [v for line in git('log', '-1', f'--format=%(trailers:key={key},valueonly,unfold)', sha).splitlines() for v in re.split(r'[,\s]+', line) if v]


def check(base):
    """-> list of failures. status prints the same list."""
    ar = areas(); rs = rows(); bad = []; noted = {}      # "report:id" of every finding row in the saved reports whose hash still matches the log -> the changes of that report
    was = log_at(base) or []
    if rs[:len(was)] != was: bad.append(f'{LOG}: a row that was there at {base[:10]} is removed or changed (the log is append-only; a freeze is lifted only by a redesign)')
    now = {tuple(r.values()) for r in rs}
    for sha, held_rows in wrote(base):
        if any(tuple(r.values()) not in now for r in held_rows): bad.append(f'{LOG}: a row committed on this branch ({sha[:8]}) is gone or changed (the log is append-only)'); break
    for sha, first, brought in merged(base):
        lost = [r for r in brought if tuple(r.values()) not in now]
        if lost and not taken_out(sha, first):
            bad.append(f'{LOG}: {len(lost)} row(s) that the merge {sha[:8]} brought are gone or changed, but its work is still here (the log is append-only; a row goes only when the whole merge is reverted)'); break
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
            name = pathlib.PurePosixPath(r['source']).name.lower(); c = change_of(r)
            if approval(r):
                if r['real'] != '0' or not re.fullmatch(re.escape(c[len('redesign:'):]) + r'-\d+\.review\.md', name): bad.append(f'the row for {r["source"]} is not the approval of a redesign: rows are written by review.py save code only')
            elif not re.fullmatch(re.escape(c) + r'_review\d+\.md', name): bad.append(f'the review row for {r["source"]} names the change "{r["change"]}", which its report does not: rows are written by review.py save code only')
        elif r['event'] == 'redesign':
            why = redesign_problem(r['area'], r['change'], r['sha'], rs[:k])
            if why: bad.append(f'the redesign row for {r["area"]} has no matching approval: {why}')
        elif r['event'] == 'thaw' and r['sha'] not in albert_words(r['area']): bad.append(f'the thaw row for {r["area"]} has no recorded word of Albert\'s behind it')
    gone = [r for r in new if r['event'] == 'review' and r['commit'] and not is_ancestor(r['commit'].split('..')[-1], 'HEAD')]
    if gone: print(f'fix_rounds: note: the reviewed commit of {len(gone)} review row(s) is no longer on this branch (rebased or amended); the counts do not depend on it', file=sys.stderr)
    carried = {change_of(r) for r in new if r['event'] == 'review' and not approval(r)}      # every change whose new rows this branch brings, merged branches too
    t = tally(rs); frozen = {c: v for c, v in t.items() if v['frozen']}
    cold = sorted(carried & set(frozen))
    held = {a for v in frozen.values() for a in v['open']}
    was_areas = at(base, AREAS)
    if was_areas is not None:
        for a, globs in (yaml.safe_load(was_areas) or {}).items():
            gone = set(globs or []) - set(ar.get(a) or [])
            if a in held and gone: bad.append(f'area {a} is frozen: its paths in {AREAS} may not be narrowed (removed: {", ".join(sorted(gone))})')
    for sha in git('rev-list', f'{base}..HEAD').split():
        short = sha[:8]
        fixes = trailers(sha, 'Fixes')
        for i in fixes:
            if i not in noted and (sha, i) not in LEGACY_BARE: bad.append(f'commit {short} says "Fixes: {i}" but no review logged that finding: python3 scripts/review.py save code <the report> --area <area> --change <id>')
        said = trailers(sha, 'Area')
        for a in said:
            if a not in ar: bad.append(f'commit {short} says "Area: {a}", which is not in {AREAS}')
        merge = len(git('rev-list', '--parents', '-n', '1', sha).split()) > 2
        files = [] if merge else git('diff-tree', '--root', '--no-commit-id', '--name-only', '--no-renames', '-r', sha).split('\n')
        named = {c for i in fixes for c in noted.get(i, ())}      # a fix of a frozen change's finding is a patch of that change, on whatever branch
        for ch in sorted(set(cold) | {c for c in named if c in frozen}):
            areas_ = frozen[ch]['open']
            for a in areas_ - set(ar): bad.append(f'area {a} is frozen but gone from {AREAS}')
            # a frozen change takes no more patches anywhere; record keeping and the redesign documents go on
            why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3]) if ch in cold else ''
            if not why and set(said) & areas_: why = 'Area: ' + sorted(set(said) & areas_)[0]
            if not why and ch in named: why = 'its "Fixes:" trailer names a review of this change'
            if why:
                bad.append(f'change {ch} is FROZEN after {LIMIT} failed fix rounds, and commit {short} patches it ({why}). {how_to_go_on(ch, areas_)}')
    return list(dict.fromkeys(bad))


def status():
    """The log as this branch holds it, and the same refusals as check."""
    for t in {id(v): v for v in tally(rows()).values()}.values():
        print(f'{" = ".join(t["names"])} ({", ".join(sorted(t["areas"]))}): {t["rounds"]} of {LIMIT} failed fix rounds' + ('  FROZEN' if t['frozen'] else ''))
    bad = check(my_base())
    if bad: print('this checkout is refused by check:'); print('\n'.join(bad))


def main(argv):
    cmd = argv[0] if argv else ''
    try:
        if cmd == 'log': raise Bad('there is no hand logging: a review reaches the log only through python3 scripts/review.py save code <report> [--area A] --change C')
        elif cmd == 'status': status()
        elif cmd == 'spec-sha' and len(argv) == 2: print(spec_sha(argv[1]))
        elif cmd in ('redesign', 'thaw') and len(argv) == 4 and argv[2] == '--change': (redesign if cmd == 'redesign' else thaw)(argv[1], argv[3])
        elif cmd == 'check' and len(argv) == 3 and argv[1] == '--base':
            bad = check(argv[2])
            print('\n'.join(bad) if bad else 'fix rounds: ok'); return 1 if bad else 0
        else: print(__doc__); return 2
    except (Bad, OSError, UnicodeError, csv.Error) as e: print(f'fix_rounds: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

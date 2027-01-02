#!/usr/bin/env python3
"""Five failed fix rounds on one change, then redesign (docs/QUALITY_SYSTEM.md Q4; PILOT_LESSONS 220, 21 Dec 2026; per change since 29 Dec 2026).

  python3 scripts/review.py save code REPORT [--area A]     THE ONLY way a review reaches the log (area from its "Area:" line, REAL rows counted, ids from its table); there is no hand logging
  python3 scripts/fix_rounds.py status                      rounds and freezes of this change, per area
  python3 scripts/fix_rounds.py spec-sha A | redesign A     hash of docs/redesign/A.md | thaw A with the reviewed spec (the review saved with review.py save code)
  python3 scripts/fix_rounds.py thaw A                      thaw A on Albert's recorded word (python3 scripts/approve.py record --thaw A ...)
  python3 scripts/fix_rounds.py msg FILE                    (.githooks/commit-msg) refuse a "Fixes:" trailer that names no saved finding
  python3 scripts/fix_rounds.py check --base REF            (ship.sh) exit 1 when this branch patches a frozen area, narrows its paths, fixes an unlogged finding, or the log was edited

A failed fix round = a review that still finds REAL after an earlier REAL one of the SAME CHANGE in the same area since its last redesign. After LIMIT of them the area is
frozen for that change; other areas and other changes go on (Albert, 23 Dec 2026 22:09 ET: "failed review rounds should be per change instead, and take that up to 4 or 5").
A change = the rows this branch added to the log since it left main."""
import csv, fnmatch, hashlib, io, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG, AREAS, REDESIGN, REVIEWS = 'ops/fix_rounds.csv', 'ops/fix_areas.yaml', 'docs/redesign', 'docs/reviews'
COLS = ['date', 'area', 'event', 'real', 'findings', 'source', 'sha']
LIMIT = 5      # failed fix rounds of one change (Albert, 23 Dec 2026: "4 or 5")


class Bad(Exception): pass      # anything that cannot be decided refuses


def git(*a):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: raise Bad(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout


def areas():
    try: a = yaml.safe_load((ROOT / AREAS).read_text())
    except (OSError, yaml.YAMLError) as e: raise Bad(f'{AREAS} cannot be read: {e}')
    if not isinstance(a, dict) or not a: raise Bad(f'{AREAS} names no area')
    return a


def parse(text):
    rd = csv.DictReader(io.StringIO(text))
    if rd.fieldnames != COLS: raise Bad(f'{LOG} has the wrong header ({rd.fieldnames}); it must be {",".join(COLS)}')
    rows = list(rd)
    for r in rows:
        if None in r or r['event'] not in ('review', 'redesign', 'thaw') or (r['event'] == 'review' and not (r['real'] or '').isdigit()): raise Bad(f'{LOG} has a row that cannot be read: {r}')
    return rows


def rows():
    try: return parse((ROOT / LOG).read_text())
    except OSError as e: raise Bad(f'{LOG} cannot be read: {e}')


def own_rows(rs):
    """-> the rows of this change: those the branch added since it left main. No main to ask = every row counts (the strict side)."""
    for ref in ('origin/main', 'main'):
        base = subprocess.run(['git', 'merge-base', 'HEAD', ref], cwd=ROOT, capture_output=True, text=True)
        if base.returncode: continue
        old = subprocess.run(['git', 'show', f'{base.stdout.strip()}:{LOG}'], cwd=ROOT, capture_output=True, text=True)
        if old.returncode: return rs
        left = [tuple(r.values()) for r in parse(old.stdout)]; out = []
        for r in rs:
            if tuple(r.values()) in left: left.remove(tuple(r.values()))
            else: out.append(r)
        return out
    return rs


def failed_rounds(rs, area):
    n = 0; seen = False
    for r in rs:
        if r['area'] != area: continue
        if r['event'] in ('redesign', 'thaw'): n, seen = 0, False
        elif int(r['real']) > 0:
            n += 1 if seen else 0; seen = True
        elif n < LIMIT: n, seen = 0, False      # a clean review ends the loop, but never thaws a frozen area
    return n


def frozen(rs, area): return failed_rounds(rs, area) >= LIMIT


def append(**row):
    f = ROOT / LOG
    if f.exists() and not f.read_text().endswith('\n'): f.write_text(f.read_text() + '\n')
    with open(f, 'a', newline='') as fh: csv.DictWriter(fh, COLS, lineterminator='\n').writerow({c: row.get(c, '') for c in COLS})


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


def record_review(report, area=''):
    """Called by review.py save code: keeps the report in the repo and logs it. -> the path kept."""
    src = pathlib.Path(report)
    if not src.is_file(): raise Bad(f'{report} is not a file')
    dest = ROOT / REVIEWS / src.name
    if dest.exists() and dest.read_bytes() != src.read_bytes(): raise Bad(f'{REVIEWS}/{src.name} already holds another report: give this one its own name')
    area, real, ids = from_report(src, area)
    if area not in areas(): raise Bad(f'unknown area "{area}": add it to {AREAS} first ({", ".join(areas())})')
    sha = file_sha(src)
    if any(r['event'] == 'review' and r['area'] == area and r['sha'] == sha for r in rows()): raise Bad('this report is already logged for this area')
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(src.read_bytes())
    append(date=clock.today().isoformat(), area=area, event='review', real=str(real), findings=';'.join(ids), source=f'{REVIEWS}/{src.name}', sha=sha)
    n = failed_rounds(own_rows(rows()), area)
    other = [f'{qualified(i, src)} ({l})' for i, l in findings_of(src).items() if i not in ids]
    if ids: print(f'name the REAL rows in a "Fixes:" trailer as: {", ".join(qualified(i, src) for i in ids)}')
    if other: print(f'also in this report, a "Fixes:" trailer may name them (not counted towards a freeze): {", ".join(other)}')
    print(f'logged: {area}, {real} REAL, ids {", ".join(ids) or "-"}; failed fix rounds of this change {n} of {LIMIT}' + (f'. FROZEN: no more patches to {area}; write {REDESIGN}/{area}.md (see {REDESIGN}/README.md)' if n >= LIMIT else ''))
    return dest


def spec_sha(area):
    f = ROOT / REDESIGN / f'{area}.md'
    if not f.is_file(): raise Bad(f'{REDESIGN}/{area}.md does not exist')
    return hashlib.sha256(f.read_bytes()).hexdigest()


def redesign_reports(area):
    """-> ([(N, path)] of <area>.review.md (N is 1) and <area>.review<N>.md (N from 2), the other <area>.review*.md files, whose names are not read)."""
    good, odd = [], []
    for f in sorted((ROOT / REDESIGN).glob('*.md')):
        m = re.fullmatch(re.escape(area) + r'\.review(.*)\.md', f.name)
        if not m: continue
        if re.fullmatch(r'|[2-9]|[1-9][0-9]+', m.group(1)): good.append((int(m.group(1) or 1), f))
        else: odd.append(f)
    return sorted(good), odd


def names_spec(text, sha): return bool(re.search(rf'^\W*Spec sha256:.*\b{sha}\b', text, re.M))


def approves(text, sha):
    """One report holds all of it; a report that also says another verdict does not approve."""
    said = re.findall(r'^\W*Redesign verdict:\W*(\w*)', text, re.M)
    return bool(re.search(r'^\W*Reviewer:\s*\S', text, re.M) and re.search(rf'^\W*Spec sha256:\s*{sha}\b', text, re.M) and said and set(said) == {'APPROVE'})


def redesign_problem(area, sha, rs, past=False):
    """None when the redesign of `area` with this spec hash holds: of the reports naming that spec, the newest (highest N) approves it and was saved as a review through review.py.
    past (the log check of a row already written): only reports saved before that row count, so one written after a thaw cannot undo it."""
    saved = {r['sha'] for r in rs if r['event'] == 'review' and r['area'] == area}
    good, odd = redesign_reports(area)
    read = [(n, f, f.read_text(errors='replace')) for n, f in good if not past or file_sha(f) in saved]
    named = [(n, f, t) for n, f, t in read if names_spec(t, sha)]
    name = lambda f: f'{REDESIGN}/{f.name}'
    after = f'then: python3 scripts/review.py save code <that file> --area {area}; python3 scripts/fix_rounds.py redesign {area}'
    nums = [n for n, _ in good] + [int(m) for r in rs for m in re.findall(rf'/{re.escape(area)}\.review([0-9]+)\.md$', r['source'])]
    free = f'{REDESIGN}/{area}.review{max(nums, default=1) + 1}.md'
    if not past:
        for f in odd:
            if names_spec(f.read_text(errors='replace'), sha): return f'{name(f)} names this spec but its name is not read: rename it to {free} (N from 2, no leading zero), {after}'
        for n, f, t in read:
            if n > (named[-1][0] if named else 0) and re.search(r'^\W*Redesign verdict:', t, re.M) and not re.search(r'^\W*Spec sha256:.*\b[0-9a-f]{64}\b', t, re.M):
                return f'{name(f)} gives a verdict but names no spec: add its "Spec sha256: <sha of the text it read>" line, {after}'
    need = f'"Reviewer: <who>", "Spec sha256: {sha}" and "Redesign verdict: APPROVE"'
    if not named: return f'no report approves this spec: {free if good else f"{REDESIGN}/{area}.review.md"} must be a fresh review holding {need}, {after}'
    _, f, t = named[-1]
    if not approves(t, sha): return f'{name(f)} is the newest report on this spec and does not approve it (it must hold {need}): a new review goes in {free}, {after}'
    if file_sha(f) not in saved: return f'{name(f)} was not saved through the tool: python3 scripts/review.py save code {name(f)} --area {area}; python3 scripts/fix_rounds.py redesign {area}'
    if from_report(f, area)[1]: return f'{name(f)} approves but counts REAL findings: only 0 REAL thaws; a new review goes in {free}, {after}'
    mine = [r for r in rs if r['event'] == 'review' and r['area'] == area]      # a saved REJECT of this spec logged after the approval stands, also when its file in docs/redesign is gone
    for r in mine[max(i for i, x in enumerate(mine) if x['sha'] == file_sha(f)) + 1:]:
        c = ROOT / r['source']; said = c.read_text(errors='replace') if c.is_file() else ''
        if names_spec(said, sha) and re.search(r'^\W*Redesign verdict:', said, re.M) and not approves(said, sha): return f'{r["source"]} was saved after that approval and does not approve this spec: a new review goes in {free}, {after}'


def redesign(area):
    sha = spec_sha(area); rs = rows(); why = redesign_problem(area, sha, rs)
    if why: raise Bad(why)
    if any(r['event'] == 'redesign' and r['area'] == area and r['sha'] == sha for r in rs): raise Bad('this spec already thawed the area once: a new freeze needs a new spec')
    append(date=clock.today().isoformat(), area=area, event='redesign', source=f'{REDESIGN}/{area}.md', sha=sha)
    print(f'redesign logged: {area} thawed')


def albert_words(area):
    """-> {hash: ledger row} of Albert's recorded yes-words to thaw this area that still hold up under approve.py's own check."""
    import approve
    good = {}; seen = set()
    for r in approve.ledger_rows():      # in ledger order: the same words cannot count twice
        w = approve.said(r['words']); new = w not in seen; seen.add(w)
        if new and r['box'] == f'Thaw fix area {area}' and r['yn'] == 'yes' and r['source'].startswith('memory/DECISIONS.md, record --thaw, ') and not approve.thaw_words_problem(r['words'], area) and approve.row_problem(r) is None:
            good[hashlib.sha256('|'.join(r[k] for k in ('date', 'video', 'box', 'words', 'yn', 'source')).encode()).hexdigest()] = r
    return good


def thaw(area):
    used = {r['sha'] for r in rows() if r['event'] == 'thaw'}
    fresh = [h for h in albert_words(area) if h not in used]
    if not fresh: raise Bad(f'no unused recorded word of Albert\'s thaws {area}: python3 scripts/approve.py record --thaw {area} --words "<his new words, naming the area>" --source "<where and when>"')
    append(date=clock.today().isoformat(), area=area, event='thaw', source='memory/APPROVALS.md', sha=fresh[0])
    print(f'thaw logged: {area} thawed on Albert\'s word')


def trailers(sha, key):
    # ids are split on commas AND spaces: no id or area name holds a space, and "Fixes: r:T1 r:T2" (space-separated, commit b00dfef5) means two findings
    return [v for line in git('log', '-1', f'--format=%(trailers:key={key},valueonly,unfold)', sha).splitlines() for v in re.split(r'[,\s]+', line) if v]


def message_problems(message):
    """-> what is wrong with the "Fixes:" trailers of a commit message that is not made yet (.githooks/commit-msg): the same ids `check` would
    refuse at ship time, when the pushed commit can no longer be corrected."""
    r = subprocess.run(['git', 'interpret-trailers', '--parse', '--unfold', '--no-divider'], input=message, cwd=ROOT, capture_output=True, text=True)
    if r.returncode: raise Bad(f'git interpret-trailers failed: {r.stderr.strip()[:200]}')
    ids = [v for l in r.stdout.splitlines() if l.lower().startswith('fixes:') for v in re.split(r'[,\s]+', l.split(':', 1)[1]) if v]
    if not ids: return []
    saved = set()
    for row_ in rows():
        f = ROOT / row_['source']
        if row_['event'] == 'review' and row_['source'].startswith(REVIEWS + '/') and f.is_file() and file_sha(f) == row_['sha']:
            saved |= {qualified(i, f) for i in findings_of(f)}
    bad = []
    for i in ids:
        if i in saved: continue
        near = sorted(s for s in saved if s.endswith((':' + i, '#' + i.lstrip('#'))))[-4:]
        bad.append(f'"Fixes: {i}" names no finding of a saved review report' + (f' (did you mean  Fixes: {", ".join(near)} ?)' if near else ''))
    if bad: bad.append('Write it as  Fixes: <report name>:<id>  (a numbered row: <report name>#<n>). Save the report first: python3 scripts/review.py save code <report> --area <area> prints the ids to paste.')
    return bad


def new_areas_only(was, since, head='HEAD'):
    """-> the names of the areas HEAD's areas file ADDS to WAS's copy, when that is all it does and every path pattern of a new area matches only
    files that are new since SINCE. Anything else (an area changed, narrowed or removed, a pattern that reaches an older file or no file) -> []."""
    try:
        before, after = git('show', f'{was}:{AREAS}'), git('show', f'{head}:{AREAS}')
        if not after.startswith(before.rstrip('\n') + '\n'): return []      # lines added at the end only: comments and old lines stay as they were
        old, now = yaml.safe_load(before), yaml.safe_load(after)
        if not isinstance(old, dict) or not isinstance(now, dict) or any(now.get(a) != g for a, g in old.items()): return []
        added = [a for a in now if a not in old]
        files = git('ls-tree', '-r', '--name-only', head).splitlines()
        fresh = set(git('diff', '--name-only', '--no-renames', '--diff-filter=A', since, head).splitlines())
    except (Bad, yaml.YAMLError): return []
    if not added or any(new_globs_problem(now[a], files, fresh) for a in added): return []
    held = [g for gs in old.values() for g in gs or []]      # a file already in an area needs no new one
    if any(fnmatch.fnmatch(f, g) and any(fnmatch.fnmatch(f, h) for h in held) for f in files for a in added for g in now[a]): return []
    return added


def new_globs_problem(globs, files, fresh):
    """-> '' when GLOBS is a list of path patterns that each match at least one of FILES and nothing outside FRESH (the files new on the branch)."""
    if not isinstance(globs, list) or not globs or not all(isinstance(g, str) and g for g in globs): return 'a new area needs a list of path patterns'
    for g in globs:
        hit = [f for f in files if fnmatch.fnmatch(f, g)]
        if not hit: return f'"{g}" matches no file of this branch'
        older = [f for f in hit if f not in fresh]
        if older: return f'"{g}" also matches files that are not new on this branch ({", ".join(older[:3])})'
    return ''


def check(base):
    """-> list of failures."""
    ar = areas(); rs = rows(); bad = []; noted = set()      # ids of every finding row in the saved reports whose hash still matches the log
    old = subprocess.run(['git', 'show', f'{base}:{LOG}'], cwd=ROOT, capture_output=True, text=True)
    if old.returncode == 0:
        was = parse(old.stdout)
        if rs[:len(was)] != was: bad.append(f'{LOG}: a row that was there at {base[:10]} is removed or changed (the log is append-only; a freeze is lifted only by a redesign)')
    for k, r in enumerate(rs):
        if r['event'] == 'review':
            f = ROOT / r['source']
            if not r['source'].startswith(REVIEWS + '/') or not f.is_file() or file_sha(f) != r['sha']:
                bad.append(f'a review row for {r["area"]} does not match a saved report ({r["source"]}): rows are written by review.py save code only'); continue
            _, real, ids = from_report(f, r['area']); noted |= {qualified(i, f) for i in findings_of(f)}
            if (str(real), ';'.join(ids)) != (r['real'], r['findings']): bad.append(f'the review row for {r["source"]} says {r["real"]} REAL but the report holds {real}: rows are written by review.py save code only')
        elif r['event'] == 'redesign' and redesign_problem(r['area'], r['sha'], rs[:k], past=True):
            bad.append(f'the redesign row for {r["area"]} has no matching approval: {redesign_problem(r["area"], r["sha"], rs[:k], past=True)}')
        elif r['event'] == 'thaw' and r['sha'] not in albert_words(r['area']): bad.append(f'the thaw row for {r["area"]} has no recorded word of Albert\'s behind it')
    logged = noted      # every row of every saved report, named with its report
    mine = own_rows(rs); cold = [a for a in ar if frozen(mine, a)] + [a for a in {r['area'] for r in mine} - set(ar) if frozen(mine, a)]
    was_areas = subprocess.run(['git', 'show', f'{base}:{AREAS}'], cwd=ROOT, capture_output=True, text=True)
    if was_areas.returncode == 0:
        for a, globs in (yaml.safe_load(was_areas.stdout) or {}).items():
            gone = set(globs or []) - set(ar.get(a) or [])
            if a in cold and gone: bad.append(f'area {a} is frozen: its paths in {AREAS} may not be narrowed (removed: {", ".join(sorted(gone))})')
    for sha in git('rev-list', f'{base}..HEAD').split():
        short = sha[:8]
        for i in trailers(sha, 'Fixes'):
            if i not in logged and (sha, i) not in LEGACY_BARE: bad.append(f'commit {short} says "Fixes: {i}" but no review logged that finding: python3 scripts/review.py save code <the report> --area <area>')
        said = trailers(sha, 'Area')
        for a in said:
            if a not in ar: bad.append(f'commit {short} says "Area: {a}", which is not in {AREAS}')
        merge = len(git('rev-list', '--parents', '-n', '1', sha).split()) > 2
        files = [] if merge else git('diff-tree', '--root', '--no-commit-id', '--name-only', '--no-renames', '-r', sha).split('\n')
        for a in cold:
            globs = ar.get(a) or []
            if a not in ar: bad.append(f'area {a} is frozen but gone from {AREAS}'); continue
            hit = [f for f in files if f and not f.startswith(REDESIGN + '/') and any(fnmatch.fnmatch(f, g) for g in globs)]
            if hit or a in said:
                bad.append(f'area {a} is FROZEN after {LIMIT} failed fix rounds, and commit {short} patches it ({", ".join(hit[:3]) or "Area: " + a}). Write {REDESIGN}/{a}.md, have it reviewed, then: python3 scripts/fix_rounds.py redesign {a}')
    return list(dict.fromkeys(bad))


def main(argv):
    opt = lambda n, d='': argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    cmd = argv[0] if argv else ''
    try:
        if cmd == 'log': raise Bad('there is no hand logging: a review reaches the log only through python3 scripts/review.py save code <report> [--area A]')
        elif cmd == 'status':
            rs = own_rows(rows())
            for a in areas(): print(f'{a}: {failed_rounds(rs, a)} of {LIMIT} failed fix rounds' + ('  FROZEN' if frozen(rs, a) else ''))
        elif cmd == 'spec-sha' and len(argv) == 2: print(spec_sha(argv[1]))
        elif cmd == 'redesign' and len(argv) == 2: redesign(argv[1])
        elif cmd == 'thaw' and len(argv) == 2: thaw(argv[1])
        elif cmd == 'msg' and len(argv) == 2:
            bad = message_problems(pathlib.Path(argv[1]).resolve().read_text(errors='replace'))
            if bad: print('\n'.join(bad), file=sys.stderr)
            return 1 if bad else 0
        elif cmd == 'new-areas' and len(argv) == 2:      # (ship.sh) exit 0 and the names only for a pure addition of new areas over new files
            added = new_areas_only(argv[1], argv[1]); print(', '.join(added), end='\n' if added else ''); return 0 if added else 1
        elif cmd == 'check' and opt('--base'):
            bad = check(opt('--base'))
            print('\n'.join(bad) if bad else 'fix rounds: ok'); return 1 if bad else 0
        else: print(__doc__); return 2
    except Bad as e: print(f'fix_rounds: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

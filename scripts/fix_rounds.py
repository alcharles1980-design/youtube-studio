#!/usr/bin/env python3
"""Five failed fix rounds on one change, then redesign (docs/QUALITY_SYSTEM.md Q4; PILOT_LESSONS 220, 21 Dec 2026; per change since 23 Dec 2026).

  python3 scripts/review.py save code REPORT [--area A]     THE ONLY way a review reaches the log (area from its "Area:" line, REAL rows counted, ids from its table); there is no hand logging.
                                                            Name the report <change>_review<N>.md (aptcache_review2.md is the second review of the change "aptcache")
  python3 scripts/fix_rounds.py status                      failed rounds and freezes per change
  python3 scripts/fix_rounds.py spec-sha A | redesign A     hash of docs/redesign/A.md | thaw A with the reviewed spec (the review saved with review.py save code)
  python3 scripts/fix_rounds.py thaw A                      thaw A on Albert's recorded word (python3 scripts/approve.py record --thaw A ...)
  python3 scripts/fix_rounds.py check --base REF            (ship.sh) exit 1 when this branch patches a frozen change, narrows a frozen area's paths, fixes an unlogged finding, or the log was edited

A CHANGE is one piece of work: a branch and its change request, every review saved for it, and every commit naming those reports' findings in a "Fixes:" trailer. The branch name is never
read. A review belongs to the change the branch already carries (rows it added, "Fixes:" trailers, the same patch reviewed before, on any ref); only a branch that carries none takes the
name from the report's file. A failed fix round = a review that still finds REAL after an earlier REAL one of the SAME change since its last redesign. After LIMIT of them that change may
not be patched again until a reviewed redesign (or Albert's recorded word) for an area it was reviewed in. Other changes, in the same area or not, go on and never add to its count."""
import csv, fnmatch, hashlib, io, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG, AREAS, REDESIGN, REVIEWS = 'ops/fix_rounds.csv', 'ops/fix_areas.yaml', 'docs/redesign', 'docs/reviews'
COLS = ['date', 'area', 'event', 'real', 'findings', 'source', 'sha']
NEW = ['change', 'patches']      # two more fields on rows written since 23 Dec 2026. The header line stays COLS: the log is append-only, so a row is 7 or 9 wide
# Albert, 23 Dec 2026 22:09 ET: "Okay, failed review rounds should be per change instead, and take that up to 4 or 5, but I want you to obviously fix everything and keep fixing them
# until they're done." The main chat chose 5 and told him so; if he says 4, this is the one line.
LIMIT = 5      # failed fix rounds of one change
CHANGE_NAME = re.compile(r'(.+?)[._-]review[-_]?\d*')      # a report's file stem: <change>_review<N>
# record keeping, not the work: two changes that both touch these are not thereby one change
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


def patches_of(r): return set(filter(None, (r.get('patches') or '').split(';')))


def groups(rs):
    """-> {change name: the one name it is counted under}. Two names whose reviews saw the same patch are one change."""
    up = {}
    def top(n):
        while up.setdefault(n, n) != n: n = up[n]
        return n
    seen = {}
    for r in rs:
        if r['event'] != 'review': continue
        n = top(change_of(r))
        for p in patches_of(r):
            if p in seen: up[top(n)] = top(seen[p])
            seen[p] = n = top(n)
    return {n: top(n) for n in list(up)}


def tally(rs):
    """rows in log order -> {change: {'rounds': int, 'areas': set, 'frozen': bool}}. A redesign or thaw row starts the count again for the changes it names, so where a merge puts another
    change's redesign in the file does not matter. A row with no name (written before 23 Dec 2026) does so for every change reviewed in its area before it."""
    names = groups(rs); out = {}; seen = {}
    for r in rs:
        if r['event'] == 'review':
            g = names[change_of(r)]; t = out.setdefault(g, {'rounds': 0, 'areas': set()}); t['areas'].add(r['area'])
            if int(r['real']) > 0:
                t['rounds'] += 1 if seen.get(g) else 0; seen[g] = True
            elif t['rounds'] < LIMIT: t['rounds'], seen[g] = 0, False      # a clean review ends the loop, but never thaws a frozen change
        else:
            named = {names.get(c, c) for c in r.get('change', '').split(';') if c}
            for g, t in out.items():
                if g in named if named else r['area'] in t['areas']: t['rounds'], seen[g] = 0, False
    for t in out.values(): t['frozen'] = t['rounds'] >= LIMIT
    return out


def ident(r): return (r['area'], r['event'], r['sha'])


# --- reading: the log, git and the other refs -> the rows that count for this branch and the changes it carries ---
def my_base():
    for ref in ('origin/main', 'main'):
        r = subprocess.run(['git', 'merge-base', 'HEAD', ref], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0: return r.stdout.strip()
    raise Bad('cannot find where this branch left main (no origin/main and no main): git fetch origin main')


def file_patches(diff):
    """-> {id} of each file's added and removed lines. Line numbers, context and indentation are left out, so a cherry-pick or a rebase keeps the id."""
    out = set(); path = old = None; lines = []; hunk = False
    def done():
        body = '\n'.join(lines)
        if path and len(body) >= 20 and not path.startswith(RECORDS): out.add(hashlib.sha256(f'{path}\n{body}'.encode()).hexdigest()[:12])
    for l in diff.split('\n'):
        if l.startswith('diff --git '): done(); path = old = None; lines = []; hunk = False
        elif l.startswith('@@'): hunk = True
        elif hunk and l[:1] in ('+', '-'): lines.append(l[0] + l[1:].strip())
        elif l.startswith('--- a/'): old = l[6:].rstrip('\t')
        elif l.startswith('+++ '): path = l[6:].rstrip('\t') if l.startswith('+++ b/') else old
    done()
    return out


PLAIN = ('-c', 'core.quotepath=off', '-c', 'diff.noprefix=false', '-c', 'diff.mnemonicprefix=false')


def patches(sha): return file_patches(git(*PLAIN, 'diff-tree', '--root', '--no-commit-id', '--no-renames', '--no-ext-diff', '-p', '-r', sha))


def branch_patches(base):
    """Every commit's patches and the branch's whole diff (so a squash into one commit is still known)."""
    out = file_patches(git(*PLAIN, 'diff', '--no-renames', '--no-ext-diff', '--no-textconv', base, 'HEAD'))
    for sha in git('rev-list', '--no-merges', f'{base}..HEAD').split(): out |= patches(sha)
    return out


def at(ref, path):
    """The text of `path` at `ref`, or None when that commit has no such file. A ref or a file that cannot be read refuses: "not there" and "could not look" are different answers."""
    return git('show', f'{ref}:{path}') if git('ls-tree', '--name-only', ref, '--', path).strip() else None


def log_at(ref):
    text = at(ref, LOG)
    return None if text is None else parse(text)


def elsewhere(have, mine, shas):
    """Review rows on other refs (a branch renamed, abandoned or copied from) of a change that reviewed one of these patches or one of these reports."""
    found = []; have = set(have)
    for obj in sorted(set(git('for-each-ref', '--format=%(objectname)', 'refs/heads', 'refs/remotes').split())):
        text = at(obj, LOG)
        if text is None: continue
        try: extra = [x for x in parse(text) if x['event'] == 'review']      # matched on every row there, also one this branch copied; only the missing ones are added
        except (Bad, csv.Error) as e:
            if any(k in text for k in mine | shas): raise Bad(f'the log at {obj[:8]} (another branch) holds this work and cannot be read: {e}')
            print(f'fix_rounds: note: the log at {obj[:8]} (another branch) cannot be read; it names none of this work', file=sys.stderr); continue
        names = groups(extra)
        hit = {names[change_of(x)] for x in extra if patches_of(x) & mine or x['sha'] in shas}
        for x in extra:
            if names[change_of(x)] in hit and ident(x) not in have: found.append(x); have.add(ident(x))
    return found


def branch(base, rs, was, new_sha=''):
    """-> (the rows that count, {changes this branch carries}, its patches). `was` is the log at `base`; new_sha a report being saved now."""
    before = {ident(r) for r in was}
    own = [r for r in rs if ident(r) not in before]
    mine = branch_patches(base)
    stems = {re.split('[:#]', i)[0] for sha in git('rev-list', f'{base}..HEAD').split() for i in trailers(sha, 'Fixes')}
    shas = {r['sha'] for r in own if r['event'] == 'review'} | ({new_sha} if new_sha else set())
    other = elsewhere([ident(r) for r in rs], mine, shas)
    n = len(was) if rs[:len(was)] == was else len(rs)
    all_rows = rs[:n] + other + rs[n:]; names = groups(all_rows); ours = {ident(r) for r in own}
    carried = {names[change_of(r)] for r in all_rows if r['event'] == 'review' and not change_of(r).startswith('redesign:')
               and (ident(r) in ours or r['sha'] == new_sha or patches_of(r) & mine or pathlib.PurePosixPath(r['source']).stem in stems)}
    return all_rows, carried, mine


def how_to_go_on(areas_):
    return ' '.join(f'Keep going the redesign way: write {REDESIGN}/{a}.md, have a fresh reviewer write {REDESIGN}/{a}.review.md ({REDESIGN}/README.md), then: python3 scripts/review.py save code {REDESIGN}/{a}.review.md --area {a} '
                    f'&& python3 scripts/fix_rounds.py redesign {a}' for a in sorted(areas_)[:1]) + (f' (or the same for: {", ".join(sorted(areas_)[1:])})' if len(areas_) > 1 else '')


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
    rs = rows(); base = my_base()
    if real == 0 and src.resolve() == (ROOT / REDESIGN / f'{area}.review.md').resolve():      # the approval of a redesign is not a patch round of any change
        change, mine, counted = f'redesign:{area}', set(), rs
    else:
        m = CHANGE_NAME.fullmatch(src.stem)
        if not m: raise Bad(f'{src.name} names no change: call the report <change>_review<N>.md (e.g. aptcache_review2.md), one <change> for every review of one piece of work')
        counted, carried, mine = branch(base, rs, log_at(base) or [], sha)
        names = groups(counted); key = names.get(m.group(1), m.group(1))
        if len(carried) > 1 and key not in carried: raise Bad(f'this branch carries several changes ({", ".join(sorted(carried))}): name the report after the one it reviews (<change>_review<N>.md)')
        change = key if key in carried or not carried else next(iter(carried))
        if change != key: print(f'note: this branch belongs to the change "{change}" (its reviews, "Fixes:" trailers or patches), so this review is counted there, not under "{m.group(1)}"')
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(src.read_bytes())
    row = dict(date=clock.today().isoformat(), area=area, event='review', real=str(real), findings=';'.join(ids), source=f'{REVIEWS}/{src.name}', sha=sha, change=change, patches=';'.join(sorted(mine)))
    append(**row)
    counted = counted + [row]
    t = tally(counted)[groups(counted)[change]]; n = t['rounds']
    other = [f'{qualified(i, src)} ({l})' for i, l in findings_of(src).items() if i not in ids]
    if ids: print(f'name the REAL rows in a "Fixes:" trailer as: {", ".join(qualified(i, src) for i in ids)}')
    if other: print(f'also in this report, a "Fixes:" trailer may name them (not counted towards a freeze): {", ".join(other)}')
    print(f'logged: {area}, {real} REAL, ids {", ".join(ids) or "-"}; change {change}: failed fix rounds {n} of {LIMIT}' + (f'. FROZEN: no more patches to this change. {how_to_go_on(t["areas"])}' if t['frozen'] else ''))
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


def freed(area, rs):
    """The changes a redesign or thaw of `area` made here is for: those this branch carries with a review in the area, else the frozen ones reviewed there. Written on the row."""
    base = my_base(); counted, carried, _ = branch(base, rs, log_at(base) or []); t = tally(counted)
    out = sorted(c for c in carried if area in t[c]['areas']) or sorted(c for c, v in t.items() if v['frozen'] and area in v['areas'])
    if not out: raise Bad(f'no change on this branch was reviewed in {area} and none there is frozen: run it on the frozen change\'s own branch')
    return ';'.join(out)


def redesign(area):
    sha = spec_sha(area); rs = rows(); why = redesign_problem(area, sha, rs)
    if why: raise Bad(why)
    if any(r['event'] == 'redesign' and r['area'] == area and r['sha'] == sha for r in rs): raise Bad('this spec already thawed the area once: a new freeze needs a new spec')
    change = freed(area, rs)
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


def thaw(area):
    used = {r['sha'] for r in rows() if r['event'] == 'thaw'}
    fresh = [h for h in albert_words(area) if h not in used]
    if not fresh: raise Bad(f'no unused recorded word of Albert\'s thaws {area}: python3 scripts/approve.py record --thaw {area} --words "<his new words, naming the area>" --source "<where and when>"')
    change = freed(area, rows())
    append(date=clock.today().isoformat(), area=area, event='thaw', source='memory/APPROVALS.md', sha=fresh[0], change=change)
    print(f'thaw logged: {area} thawed for {change.replace(";", ", ")} on Albert\'s word')


def trailers(sha, key):
    # ids are split on commas AND spaces: no id or area name holds a space, and "Fixes: r:T1 r:T2" (space-separated, commit b00dfef5) means two findings
    return [v for line in git('log', '-1', f'--format=%(trailers:key={key},valueonly,unfold)', sha).splitlines() for v in re.split(r'[,\s]+', line) if v]


def check(base):
    """-> list of failures."""
    ar = areas(); rs = rows(); bad = []; noted = set()      # ids of every finding row in the saved reports whose hash still matches the log
    was = log_at(base)
    if was is not None:
        if rs[:len(was)] != was: bad.append(f'{LOG}: a row that was there at {base[:10]} is removed or changed (the log is append-only; a freeze is lifted only by a redesign)')
    for k, r in enumerate(rs):
        if r['event'] == 'review':
            f = ROOT / r['source']
            if not r['source'].startswith(REVIEWS + '/') or not f.is_file() or file_sha(f) != r['sha']:
                bad.append(f'a review row for {r["area"]} does not match a saved report ({r["source"]}): rows are written by review.py save code only'); continue
            _, real, ids = from_report(f, r['area']); noted |= {qualified(i, f) for i in findings_of(f)}
            if (str(real), ';'.join(ids)) != (r['real'], r['findings']): bad.append(f'the review row for {r["source"]} says {r["real"]} REAL but the report holds {real}: rows are written by review.py save code only')
        elif r['event'] == 'redesign' and redesign_problem(r['area'], r['sha'], rs[:k]):
            bad.append(f'the redesign row for {r["area"]} has no matching approval: {redesign_problem(r["area"], r["sha"], rs[:k])}')
        elif r['event'] == 'thaw' and r['sha'] not in albert_words(r['area']): bad.append(f'the thaw row for {r["area"]} has no recorded word of Albert\'s behind it')
    logged = noted      # every row of every saved report, named with its report
    counted, carried, _ = branch(base, rs, was or [])
    t = tally(counted); names = groups(counted)
    for r in rs[len(was or []):]:      # the change column of a new row: its report's own name, a name an earlier row (here or on the ref it came from) holds, or a redesign approval
        if r['event'] != 'review' or not r['change'] or r['change'] == key_of(r['source']): continue
        if r['change'] == f'redesign:{r["area"]}' and r['real'] == '0' and pathlib.PurePosixPath(r['source']).name == f'{r["area"]}.review.md': continue
        k = next((i for i, x in enumerate(counted) if x is r), 0)
        if r['change'] not in {change_of(x) for x in counted[:k] if x['event'] == 'review'}: bad.append(f'the review row for {r["source"]} names the change "{r["change"]}", which neither its report nor an earlier row names: rows are written by review.py save code only')
    held = {a for v in t.values() if v['frozen'] for a in v['areas']}
    was_areas = at(base, AREAS)
    if was_areas is not None:
        for a, globs in (yaml.safe_load(was_areas) or {}).items():
            gone = set(globs or []) - set(ar.get(a) or [])
            if a in held and gone: bad.append(f'area {a} is frozen: its paths in {AREAS} may not be narrowed (removed: {", ".join(sorted(gone))})')
    cold = sorted(c for c in carried if t[c]['frozen'])
    for sha in git('rev-list', f'{base}..HEAD').split():
        short = sha[:8]
        fixes = trailers(sha, 'Fixes')
        for i in fixes:
            if i not in logged and (sha, i) not in LEGACY_BARE: bad.append(f'commit {short} says "Fixes: {i}" but no review logged that finding: python3 scripts/review.py save code <the report> --area <area>')
        said = trailers(sha, 'Area')
        for a in said:
            if a not in ar: bad.append(f'commit {short} says "Area: {a}", which is not in {AREAS}')
        merge = len(git('rev-list', '--parents', '-n', '1', sha).split()) > 2
        files = [] if merge else git('diff-tree', '--root', '--no-commit-id', '--name-only', '--no-renames', '-r', sha).split('\n')
        for ch in cold:
            mine = {pathlib.PurePosixPath(r['source']).stem for r in counted if r['event'] == 'review' and names[change_of(r)] == ch}
            areas_ = t[ch]['areas']
            for a in areas_ - set(ar): bad.append(f'area {a} is frozen but gone from {AREAS}')
            # a frozen change takes no more patches anywhere, not only inside its reviewed areas; record keeping and the redesign documents go on
            why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3])
            if not why and set(said) & areas_: why = 'Area: ' + sorted(set(said) & areas_)[0]
            if not why and {re.split('[:#]', i)[0] for i in fixes} & mine: why = 'its "Fixes:" trailer names a review of this change'
            if why:
                bad.append(f'change {ch} is FROZEN after {LIMIT} failed fix rounds, and commit {short} patches it ({why}). {how_to_go_on(areas_)}')
    return list(dict.fromkeys(bad))


def main(argv):
    opt = lambda n, d='': argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    cmd = argv[0] if argv else ''
    try:
        if cmd == 'log': raise Bad('there is no hand logging: a review reaches the log only through python3 scripts/review.py save code <report> [--area A]')
        elif cmd == 'status':
            for c, t in tally(rows()).items():
                if not c.startswith('redesign:'): print(f'{c} ({", ".join(sorted(t["areas"]))}): {t["rounds"]} of {LIMIT} failed fix rounds' + ('  FROZEN' if t['frozen'] else ''))
        elif cmd == 'spec-sha' and len(argv) == 2: print(spec_sha(argv[1]))
        elif cmd == 'redesign' and len(argv) == 2: redesign(argv[1])
        elif cmd == 'thaw' and len(argv) == 2: thaw(argv[1])
        elif cmd == 'check' and opt('--base'):
            bad = check(opt('--base'))
            print('\n'.join(bad) if bad else 'fix rounds: ok'); return 1 if bad else 0
        else: print(__doc__); return 2
    except Bad as e: print(f'fix_rounds: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

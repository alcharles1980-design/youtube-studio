#!/usr/bin/env python3
"""Two failed fix rounds, then redesign (docs/QUALITY_SYSTEM.md Q4; PILOT_LESSONS 215, 21 Dec 2026).

  python3 scripts/fix_rounds.py log --report PATH [--area A]          log a review: area from its "Area:" line, REAL rows counted, finding ids from its table
  python3 scripts/fix_rounds.py log --area A --real N --findings a,b --source "who/where"      log findings by hand (N=0 is a clean review)
  python3 scripts/fix_rounds.py status                                rounds and freezes per area
  python3 scripts/fix_rounds.py spec-sha A | redesign A              hash of docs/redesign/A.md | thaw A (needs the reviewed spec)
  python3 scripts/fix_rounds.py check --base REF                      (ship.sh) exit 1 when this branch patches a frozen area, fixes an unlogged finding, or removes a log row

A failed fix round = a review that still finds REAL after an earlier REAL one in the same area since its last redesign. After 2 of them the area is frozen; other areas go on."""
import csv, fnmatch, hashlib, io, pathlib, re, subprocess, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock      # Albert's day

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG, AREAS, REDESIGN = 'ops/fix_rounds.csv', 'ops/fix_areas.yaml', 'docs/redesign'
COLS = ['date', 'area', 'event', 'real', 'findings', 'source', 'spec_sha']
LIMIT = 2      # failed fix rounds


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
        if None in r or r['event'] not in ('review', 'redesign') or (r['event'] == 'review' and not (r['real'] or '').isdigit()): raise Bad(f'{LOG} has a row that cannot be read: {r}')
    return rows


def rows():
    try: return parse((ROOT / LOG).read_text())
    except OSError as e: raise Bad(f'{LOG} cannot be read: {e}')


def failed_rounds(rs, area):
    n = 0; seen = False
    for r in rs:
        if r['area'] != area: continue
        if r['event'] == 'redesign': n, seen = 0, False
        elif int(r['real']) > 0:
            n += 1 if seen else 0; seen = True
        elif n < LIMIT: n, seen = 0, False      # a clean review ends the loop, but never thaws a frozen area
    return n


def frozen(rs, area): return failed_rounds(rs, area) >= LIMIT


def append(**row):
    f = ROOT / LOG
    if f.exists() and not f.read_text().endswith('\n'): f.write_text(f.read_text() + '\n')
    with open(f, 'a', newline='') as fh: csv.DictWriter(fh, COLS, lineterminator='\n').writerow({c: row.get(c, '') for c in COLS})


def from_report(path, area=''):
    """-> (area, real, ids) read from a review report. Refuses a report with no area or no readable count."""
    t = pathlib.Path(path).read_text(errors='replace')
    if not area:
        m = re.findall(r'^\W*Area:\s*([A-Za-z0-9_-]+)', t, re.M)
        if len(set(m)) != 1: raise Bad(f'{path}: needs exactly one "Area: <name>" line (or give --area)')
        area = m[0]
    table = [[c.strip() for c in l.strip().strip('|').split('|')] for l in t.splitlines() if l.strip().startswith('|')]
    real_rows = [c for c in table if any(re.fullmatch(r'\**REAL\b.*', x) for x in c)]
    said = re.findall(r'^\W*REAL findings:\s*(\d+)', t, re.M | re.I)
    if not real_rows and not said: raise Bad(f'{path}: no REAL table row and no "REAL findings: N" line: a report that cannot be counted is not logged as clean')
    real = max([len(real_rows)] + [int(x) for x in said])
    return area, real, [c[0].strip('* ') for c in real_rows if c[0].strip('* ')]


def log(area, real, ids, source):
    if area not in areas(): raise Bad(f'unknown area "{area}": add it to {AREAS} first ({", ".join(areas())})')
    stem = pathlib.Path(source).stem
    ids = [i if not i.isdigit() else f'{stem}#{i}' for i in ids]      # a bare row number is made unique by the report's name
    append(date=clock.today().isoformat(), area=area, event='review', real=str(real), findings=';'.join(ids), source=source)
    n = failed_rounds(rows(), area)
    print(f'logged: {area}, {real} REAL, ids {", ".join(ids) or "-"}; failed fix rounds {n} of {LIMIT}' + (f'. FROZEN: no more patches to {area}; write {REDESIGN}/{area}.md (see {REDESIGN}/README.md)' if n >= LIMIT else ''))


def spec_sha(area):
    f = ROOT / REDESIGN / f'{area}.md'
    if not f.is_file(): raise Bad(f'{REDESIGN}/{area}.md does not exist')
    return hashlib.sha256(f.read_bytes()).hexdigest()


def approved(area, sha):
    f = ROOT / REDESIGN / f'{area}.review.md'
    t = f.read_text(errors='replace') if f.is_file() else ''
    return all(re.search(p, t, re.M) for p in (r'^\W*Reviewer:\s*\S', rf'^\W*Spec sha256:\s*{sha}\b', r'^\W*Redesign verdict:\s*APPROVE\b'))


def redesign(area):
    sha = spec_sha(area)
    if not approved(area, sha): raise Bad(f'{REDESIGN}/{area}.review.md must hold "Reviewer: <who>", "Spec sha256: {sha}" and "Redesign verdict: APPROVE"')
    if any(r['event'] == 'redesign' and r['area'] == area and r['spec_sha'] == sha for r in rows()): raise Bad('this spec already thawed the area once: a new freeze needs a new spec')
    append(date=clock.today().isoformat(), area=area, event='redesign', source=f'{REDESIGN}/{area}.md', spec_sha=sha)
    print(f'redesign logged: {area} thawed')


def trailers(sha, key):
    return [v.strip() for line in git('log', '-1', f'--format=%(trailers:key={key},valueonly,unfold)', sha).splitlines() for v in line.split(',') if v.strip()]


def check(base):
    """-> list of failures."""
    ar = areas(); rs = rows(); bad = []
    old = subprocess.run(['git', 'show', f'{base}:{LOG}'], cwd=ROOT, capture_output=True, text=True)
    if old.returncode == 0:
        was = parse(old.stdout)
        if rs[:len(was)] != was: bad.append(f'{LOG}: a row that was there at {base[:10]} is removed or changed (the log is append-only; a freeze is lifted only by a redesign)')
    for r in rs:
        if r['event'] == 'redesign' and not approved(r['area'], r['spec_sha']): bad.append(f'the redesign row for {r["area"]} has no matching approval in {REDESIGN}/{r["area"]}.review.md')
    logged = {i for r in rs for i in (r['findings'] or '').split(';') if i}
    cold = [a for a in ar if frozen(rs, a)] + [a for a in {r['area'] for r in rs} - set(ar) if frozen(rs, a)]
    for sha in git('rev-list', f'{base}..HEAD').split():
        short = sha[:8]
        for i in trailers(sha, 'Fixes'):
            if i not in logged: bad.append(f'commit {short} says "Fixes: {i}" but no review logged that finding: python3 scripts/fix_rounds.py log --area <area> --real <n> --findings {i} --source "<report>"')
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
        if cmd == 'log' and '--report' in argv:
            a, real, ids = from_report(opt('--report'), opt('--area')); log(a, real, ids, opt('--report'))
        elif cmd == 'log' and opt('--area') and opt('--real').isdigit() and opt('--source'):
            log(opt('--area'), int(opt('--real')), [i for i in opt('--findings').split(',') if i], opt('--source'))
        elif cmd == 'status':
            rs = rows()
            for a in areas(): print(f'{a}: {failed_rounds(rs, a)} of {LIMIT} failed fix rounds' + ('  FROZEN' if frozen(rs, a) else ''))
        elif cmd == 'spec-sha' and len(argv) == 2: print(spec_sha(argv[1]))
        elif cmd == 'redesign' and len(argv) == 2: redesign(argv[1])
        elif cmd == 'check' and opt('--base'):
            bad = check(opt('--base'))
            print('\n'.join(bad) if bad else 'fix rounds: ok'); return 1 if bad else 0
        else: print(__doc__); return 2
    except Bad as e: print(f'fix_rounds: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

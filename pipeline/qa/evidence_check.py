#!/usr/bin/env python3
"""EVIDENCE-CHECK (PILOT_LESSONS 219; 21 Dec 2026): every claim row has its evidence file on disk, unchanged since it was saved (sha256).

  python3 pipeline/qa/evidence_check.py content/<folder> [--quiet]
  python3 pipeline/qa/evidence_check.py content/<folder> --stamp [--restamp research/sources/x.txt]

Rows that need a file: kind primary or secondary, and our own research results (kind own with `study`). A sum (own with calc) and an example need none.
The file is the row's `saved`, under research/sources/ or research/data/ of the video. Its sha256 must equal the recorded one:
  research/data/<name>.manifest.json (written by pipeline/facts/facts.py), else a line in research/evidence.sha256, else the row's `saved_sha256`.
--stamp records the sha of saved files that have none (run it when the source is saved). It never changes a recorded line: a changed file is read again first,
then --restamp names it. A stamp proves the file has not changed SINCE the stamp, not that it matches the web page.
Strict (FAIL, exit 1) for videos dated 2026-12-21 or later; older videos WARN."""
import hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import quote_ground as qg

RECORD = 'research/evidence.sha256'


def sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()


def recorded(video):
    f = pathlib.Path(video) / RECORD
    lines = [l.split(None, 1) for l in f.read_text().splitlines() if l.strip() and not l.startswith('#')] if f.exists() else []
    return {p.strip(): h for h, p in (x for x in lines if len(x) == 2)}


def manifest_sha(f):
    m = f.parent / (f.stem + '.manifest.json')
    try: man = json.loads(m.read_text())
    except (OSError, ValueError): return None
    return man.get('sha256') if isinstance(man, dict) and man.get('file') == f.name else None


def needs_file(c): return c.get('kind') in ('primary', 'secondary') or (c.get('kind') == 'own' and bool(c.get('study')))


def evidence(video, c):
    """-> (file or None, why not)."""
    v = pathlib.Path(video).resolve(); sv = c.get('saved')
    if not sv: return None, 'names no saved file'
    f = qg.saved_file(v, c)
    if f is None: return None, f'names {sv}, which is not a file in this video folder'
    if not any(v / 'research' / d in f.parents for d in ('sources', 'data')): return None, f'names {sv}, which is not under research/sources/ or research/data/'
    return f, ''


def check(video):
    """-> [(FAIL|WARN|PASS, message)]."""
    v = pathlib.Path(video).resolve(); bad = 'FAIL' if qg.strict(v) else 'WARN'; out = []
    rec = recorded(v); n = 0; unstamped = {}; seen = {}
    for c in qg.rows_of(v):
        if not needs_file(c): continue
        cid = str(c.get('id', '?')); f, why = evidence(v, c)
        if f is None: out.append((bad, f'EVIDENCE: {cid} {why}')); continue
        rel = str(f.relative_to(v)); now = seen.setdefault(rel, sha(f))
        want = manifest_sha(f) or rec.get(rel) or c.get('saved_sha256')
        if not want: unstamped.setdefault(rel, []).append(cid)
        elif want != now: out.append((bad, f'EVIDENCE: {cid} {rel} has changed since it was saved (sha {now[:12]}, recorded {str(want)[:12]})'))
        else: n += 1
    for rel, ids in sorted(unstamped.items()):
        out.append((bad, f'EVIDENCE: {rel} has no recorded sha256 ({len(ids)} row(s), first {ids[0]}): --stamp it when the source is saved'))
    if not any(s == bad for s, _ in out): out.append(('PASS', f'EVIDENCE: {n} claim row(s) have their evidence file on disk with the recorded sha256'))
    return out


def stamp(video, restamp=()):
    """record the sha of saved files that have none. A row's saved_sha256 is a recorded line too. -> (added, changed and left alone)."""
    v = pathlib.Path(video).resolve(); rec = recorded(v); added, changed = [], []; files, claimed = {}, {}
    for c in qg.rows_of(v):
        f, _ = evidence(v, c) if needs_file(c) else (None, '')
        if f is None or manifest_sha(f): continue
        rel = str(f.relative_to(v)); files[rel] = f
        if c.get('saved_sha256'): claimed.setdefault(rel, set()).add(str(c['saved_sha256']))      # of every row that shares the file
    for rel, f in files.items():
        now = sha(f); was = {rec[rel]} if rel in rec else claimed.get(rel, set())
        stale = any(h != now for h in was)
        if stale and rel not in restamp: changed.append(rel)
        elif stale or rel not in rec: rec[rel] = now; added.append(rel)
    if added: (v / RECORD).write_text('# sha256 of the saved evidence files (pipeline/qa/evidence_check.py --stamp)\n' + ''.join(f'{h}  {p}\n' for p, h in sorted(rec.items())))
    return added, changed


if __name__ == '__main__':
    a = sys.argv[1:]; restamp = [a[i + 1] for i, x in enumerate(a[:-1]) if x == '--restamp']
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] != '--restamp')]
    if len(pos) != 1 or not pathlib.Path(pos[0]).is_dir(): print(__doc__); sys.exit(2)
    if '--stamp' in a or restamp:
        added, changed = stamp(pos[0], restamp); print(f'stamped {len(added)} file(s)')
        for p in changed: print(f'CHANGED, left as recorded: {p} (read it again, then --restamp {p})')
        sys.exit(1 if changed else 0)
    sys.exit(qg.report(check(pos[0]), 'EVIDENCE-CHECK', '--quiet' in a))

# Holds PILOT_LESSONS PL219 (channel/PILOT_LESSONS.md row 219; rule R20y, 21 Dec 2026): this file is that lesson's check.

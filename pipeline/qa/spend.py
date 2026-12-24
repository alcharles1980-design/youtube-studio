#!/usr/bin/env python3
"""spend.py: the ONE function that adds up money (PILOT_LESSONS 203; R20p, 21 Dec 2026). Every status line, spend_check.py, engine.video_spend / month_spend
and scripts/tooling_spend.py call spend(); no other file may sum costs.csv (tests/test_spend_one_source.py fails on a second sum).

  spend(video=None, branch=None, kind=None, month=None, costs=None, rows=None, root=None) -> dollars (float, 2 places)
  detail(...)                                                                    -> the rows that were counted
  python3 pipeline/qa/spend.py [--video FOLDER] [--branch B] [--kind tooling] [--month YYYY-MM]

Counting rules (each from a mistake made once):
  - a job is counted ONCE: its ESTIMATE row stands only until the ACTUAL row of the same job (20 Dec 2026: SpaceX read $11.29 for $5.47 spent);
    two ACTUAL rows (or two ESTIMATE rows) of one job count once, and a whole row that appears twice (sessions/costs.csv is merge=union, so two branches that
    both add a row keep both) counts once (21 Dec 2026);
  - a job is its Hugging Face id (`job <16+ hex>`) whenever the row has one: two jobs logged under one tag are two jobs (21 Dec 2026: SpaceX read $3.69 for
    $4.14, two minute tags reused); a row without an id is named by the first word of `what` before ESTIMATE / ACTUAL, and an estimate is matched to its actual by
    that word;
  - `kind`: 'tooling' = rows whose `what` starts with "tooling:" (the Hugging Face build, Albert 21 Dec 2026: up to $10, not charged to a video); a video's figure never
    includes tooling rows; kind=None counts everything of the video / branch / month asked for, tooling included only when no video is asked for;
  - video = the folder name or its slug as a whole word in `branch` or `what` (a test video "vid" must not match every "video/..." branch);
  - the figure is actual_usd when given, else est_usd."""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import records      # the ledger (docs/RECORDS.md): where the rows are. How they are added up stays here
_JOB = re.compile(r'^\s*(?:tooling:\s*)?(\S+)\s+(ESTIMATE|ACTUAL)\b')
_JOBHEX = re.compile(r'job ([0-9a-f]{16,})')


def _csv(f):
    return [r for r in csv.DictReader(open(f)) if r.get('project') == 'youtube-studio'] if f.exists() else []


def read(costs=None, root=None, tracked=False):
    """the rows. costs = that one file (tests; --costs). Else the union: the frozen sessions/costs.csv, the same file as main holds it, and the ledger's events
    (scripts/records.py: main's month files, this machine's spool, GitHub's `records`), one per event id, so a row counts in every work copy at once.
    tracked=True: only what the files of this checkout hold (for tracked, generated pages: never another work copy's spend)."""
    if costs is not None: return _csv(pathlib.Path(costs))
    root = pathlib.Path(root or ROOT)
    rows = _csv(root / records.COSTS_CSV)
    have = {records.row_key('costs', r) for r in rows}
    if not tracked:
        for r in records.main_csv_rows('costs', root):
            if r.get('project') == 'youtube-studio' and records.row_key('costs', r) not in have: have.add(records.row_key('costs', r)); rows.append(r)
    for e in records.read('costs', root=root, tracked=tracked):
        r = e['data']
        if r['project'] == 'youtube-studio' and records.row_key('costs', r) not in have: rows.append(dict(r))
    return records.supersede(rows)      # an old branch's `settle` filled in a row another copy still holds unfilled


def dollars(r):
    try: return float(r.get('actual_usd') or r.get('est_usd') or 0)
    except ValueError: return 0.0


def job_of(r):
    """-> (job name or None, 'ESTIMATE'|'ACTUAL'|None, hf job id or None)"""
    w = r.get('what', '') or ''; m = _JOB.match(w); h = _JOBHEX.search(w); hexid = h.group(1) if h else None
    if m: return m.group(1), m.group(2), hexid
    return (hexid, 'ACTUAL' if 'ACTUAL' in w or r.get('actual_usd') else 'ESTIMATE', hexid) if h else (None, None, None)


def is_tooling(r): return (r.get('what', '') or '').lstrip().lower().startswith('tooling:')


def counted(rows):
    """de-duplicated rows: one per whole-row duplicate, one per job and kind, an estimate dropped once its actual exists."""
    seen, out = set(), []
    for r in rows:
        k = tuple((r.get(c) or '').strip() for c in ('utc', 'branch', 'what', 'est_usd', 'actual_usd'))
        if k in seen: continue
        seen.add(k); out.append(r)
    jobs = [job_of(r) for r in out]
    keyed = {}
    for r, (j, kd, h) in zip(out, jobs):
        if j: keyed[(h or j, kd)] = r             # the job's id when the row has one, else its name; the last row of a job and kind wins
    done = {x for j, kd, h in jobs if kd == 'ACTUAL' for x in (j, h) if x}
    with_id = {j for j, kd, h in jobs if kd == 'ACTUAL' and h}
    res = []
    for r, (j, kd, h) in zip(out, jobs):
        if j and keyed[(h or j, kd)] is not r: continue
        if j and kd == 'ESTIMATE' and (j in done or h in done): continue
        if j and kd == 'ACTUAL' and not h and j in with_id: continue      # the same job logged again without its id
        res.append(r)
    return res


def _video_pat(video):
    folder = pathlib.Path(str(video)).name; slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', folder)
    return re.compile(r'(?<![\w-])(' + re.escape(folder) + '|' + re.escape(slug) + r')(?![\w-])')


def detail(video=None, branch=None, kind=None, month=None, costs=None, rows=None, root=None):
    rs = counted(read(costs, root) if rows is None else [r for r in rows if r.get('project', 'youtube-studio') == 'youtube-studio'])
    if video:
        pat = _video_pat(video); rs = [r for r in rs if pat.search((r.get('branch', '') or '') + ' ' + (r.get('what', '') or '')) and not is_tooling(r)]
    if branch: rs = [r for r in rs if (r.get('branch') or '') == branch]
    if kind == 'tooling': rs = [r for r in rs if is_tooling(r)]
    elif kind: rs = [r for r in rs if not is_tooling(r) and kind in (r.get('what') or '')]
    if month: rs = [r for r in rs if (r.get('utc') or '').startswith(month)]
    return rs


def spend(video=None, branch=None, kind=None, month=None, costs=None, rows=None, root=None):
    return round(sum(dollars(r) for r in detail(video, branch, kind, month, costs, rows, root)), 2)


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k: a[a.index(k) + 1] if k in a else None
    if '-h' in a or '--help' in a: print(__doc__); sys.exit(0)
    d = detail(flag('--video'), flag('--branch'), flag('--kind'), flag('--month'))
    print(f'${spend(flag("--video"), flag("--branch"), flag("--kind"), flag("--month")):.2f} from {len(d)} counted row(s)')

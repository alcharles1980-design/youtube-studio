#!/usr/bin/env python3
"""spend.py: the ONE function that adds up money (PILOT_LESSONS 203; R20p, 21 Dec 2026). Every status line, spend_check.py, engine.video_spend / month_spend
and scripts/tooling_spend.py call spend(); no other file may sum costs.csv (tests/test_spend_one_source.py fails on a second sum).

  spend(video=None, branch=None, kind=None, month=None, costs=None, rows=None) -> dollars (float, 2 places)
  detail(...)                                                                    -> the rows that were counted
  python3 pipeline/qa/spend.py [--video FOLDER] [--branch B] [--kind tooling] [--month YYYY-MM]

Counting rules (each from a mistake made once):
  - a job is counted ONCE: its ESTIMATE row stands only until the ACTUAL row of the same job (20 Dec 2026: SpaceX read $11.29 for $5.47 spent);
    two ACTUAL rows (or two ESTIMATE rows) of one job count once, and a whole row that appears twice (sessions/costs.csv is merge=union, so two branches that
    both add a row keep both) counts once (21 Dec 2026);
  - the job is named by the first word of `what` before ESTIMATE / ACTUAL, or by `job <16+ hex>`;
  - `kind`: 'tooling' = rows whose `what` starts with "tooling:" (the Hugging Face build, Albert 21 Dec 2026: up to $10, not charged to a video); a video's figure never
    includes tooling rows; kind=None counts everything of the video / branch / month asked for, tooling included only when no video is asked for;
  - video = the folder name or its slug as a whole word in `branch` or `what` (a test video "vid" must not match every "video/..." branch);
  - the figure is actual_usd when given, else est_usd."""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
COSTS = ROOT / 'sessions/costs.csv'
_JOB = re.compile(r'^\s*(?:tooling:\s*)?(\S+)\s+(ESTIMATE|ACTUAL)\b')
_JOBHEX = re.compile(r'job ([0-9a-f]{16,})')


def read(costs=None):
    f = pathlib.Path(costs or COSTS)
    return [r for r in csv.DictReader(open(f)) if r.get('project') == 'youtube-studio'] if f.exists() else []


def dollars(r):
    try: return float(r.get('actual_usd') or r.get('est_usd') or 0)
    except ValueError: return 0.0


def job_of(r):
    """-> (job name or None, 'ESTIMATE'|'ACTUAL'|None)"""
    w = r.get('what', '') or ''; m = _JOB.match(w)
    if m: return m.group(1), m.group(2)
    h = _JOBHEX.search(w)
    return (h.group(1), 'ACTUAL' if 'ACTUAL' in w or r.get('actual_usd') else 'ESTIMATE') if h else (None, None)


def is_tooling(r): return (r.get('what', '') or '').lstrip().lower().startswith('tooling:')


def counted(rows):
    """de-duplicated rows: one per whole-row duplicate, one per job and kind, an estimate dropped once its actual exists."""
    seen, out = set(), []
    for r in rows:
        k = tuple((r.get(c) or '').strip() for c in ('utc', 'branch', 'what', 'est_usd', 'actual_usd'))
        if k in seen: continue
        seen.add(k); out.append(r)
    keyed = {}
    for r in out:
        j, kd = job_of(r)
        if j: keyed[(j, kd)] = r                  # the last row of a job and kind wins
    done = {j for j, kd in keyed if kd == 'ACTUAL'}
    res = []
    for r in out:
        j, kd = job_of(r)
        if j and keyed[(j, kd)] is not r: continue
        if j and kd == 'ESTIMATE' and j in done: continue
        res.append(r)
    return res


def _video_pat(video):
    folder = pathlib.Path(str(video)).name; slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', folder)
    return re.compile(r'(?<![\w-])(' + re.escape(folder) + '|' + re.escape(slug) + r')(?![\w-])')


def detail(video=None, branch=None, kind=None, month=None, costs=None, rows=None):
    rs = counted(read(costs) if rows is None else [r for r in rows if r.get('project', 'youtube-studio') == 'youtube-studio'])
    if video:
        pat = _video_pat(video); rs = [r for r in rs if pat.search((r.get('branch', '') or '') + ' ' + (r.get('what', '') or '')) and not is_tooling(r)]
    if branch: rs = [r for r in rs if (r.get('branch') or '') == branch]
    if kind == 'tooling': rs = [r for r in rs if is_tooling(r)]
    elif kind: rs = [r for r in rs if not is_tooling(r) and kind in (r.get('what') or '')]
    if month: rs = [r for r in rs if (r.get('utc') or '').startswith(month)]
    return rs


def spend(video=None, branch=None, kind=None, month=None, costs=None, rows=None):
    return round(sum(dollars(r) for r in detail(video, branch, kind, month, costs, rows)), 2)


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k: a[a.index(k) + 1] if k in a else None
    if '-h' in a or '--help' in a: print(__doc__); sys.exit(0)
    d = detail(flag('--video'), flag('--branch'), flag('--kind'), flag('--month'))
    print(f'${spend(flag("--video"), flag("--branch"), flag("--kind"), flag("--month")):.2f} from {len(d)} counted row(s)')

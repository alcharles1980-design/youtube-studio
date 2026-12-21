#!/usr/bin/env python3
"""The channel's scoreboard: what each published video did, and how far the channel is from earning (channel/GROWTH.md).

Albert reads a few numbers off YouTube Studio (or sends a screenshot); an agent logs them here at 48 hours, 7 days and
28 days. The report turns them into decisions: which package or opening failed, which topic to follow up, how far the
Partner Programme is. Nothing is fetched: until the YouTube Analytics feed exists, the numbers come from Studio.

usage:
  python3 scripts/scoreboard.py add <video folder> <48h|7d|28d|90d> views=N impressions=N ctr=4.2 avd=6:40 apv=41 hours=N subs=N [revenue=N] [source="Browse"] [note="..."] [--force]
  python3 scripts/scoreboard.py channel subs=N hours_365=N [views_28d=N] [revenue_28d=N] [date=YYYY-MM-DD] [note="..."]
  python3 scripts/scoreboard.py report [--json] [--today YYYY-MM-DD]

ctr and apv are percentages (apv = average percentage viewed); avd = average view duration (m:ss or seconds);
hours = watch time in hours; subs = subscribers gained from the video. Files: business/scoreboard.csv (videos),
business/channel_snapshots.csv (the channel). Partner Programme bar: 1,000 subscribers and 4,000 public watch hours in
365 days for applications before 1 Feb 2027, 8,000 hours from that date (YouTube, announced Aug 2026; channel/POLICY.md)."""
import csv, datetime, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import clock  # the repo's one clock (US Eastern), scripts/clock.py

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEOS, CHANNEL = ROOT / 'business/scoreboard.csv', ROOT / 'business/channel_snapshots.csv'
VCOLS = ['logged_utc', 'folder', 'checkpoint', 'views', 'impressions', 'ctr_pct', 'avd_sec', 'avg_pct_viewed', 'watch_hours', 'subs_gained', 'revenue_usd', 'top_source', 'note']
CCOLS = ['date', 'subscribers', 'watch_hours_365d', 'views_28d', 'revenue_28d_usd', 'note']
CHECKPOINTS = ['48h', '7d', '28d', '90d']
KEYS = {'views': 'views', 'impressions': 'impressions', 'ctr': 'ctr_pct', 'avd': 'avd_sec', 'apv': 'avg_pct_viewed', 'hours': 'watch_hours',
        'subs': 'subs_gained', 'revenue': 'revenue_usd', 'source': 'top_source', 'note': 'note'}
YPP_SWITCH = datetime.date(2027, 2, 1)


def read(path):
    return list(csv.DictReader(open(path, newline=''))) if path.exists() else []


def write(path, cols, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)


def num(v, name):
    try: x = float(str(v).replace(',', '').replace('%', '').replace('$', ''))
    except ValueError: sys.exit(f'scoreboard: {name}={v!r} is not a number')
    if x != x or x in (float('inf'), float('-inf')): sys.exit(f'scoreboard: {name}={v!r} is not a number')
    return x


def tidy(x):
    return int(x) if float(x).is_integer() else x


def seconds(v):
    v = str(v)
    if ':' in v:
        parts = [num(x, 'avd') for x in v.split(':')]
        return sum(x * 60 ** i for i, x in enumerate(reversed(parts)))
    return num(v, 'avd')


def pairs(args):
    out = {}
    for a in args:
        if a.startswith('--'): continue
        if '=' not in a: sys.exit(f'scoreboard: expected key=value, got {a!r}')
        k, v = a.split('=', 1); out[k.strip().lower()] = v.strip()
    return out


def add(args):
    if len(args) < 2: sys.exit(__doc__)
    folder, cp, kv = args[0].strip('/').split('/')[-1], args[1], pairs(args[2:])
    if not (ROOT / 'content' / folder).is_dir(): sys.exit(f'scoreboard: no video folder content/{folder}')
    if cp not in CHECKPOINTS: sys.exit(f'scoreboard: checkpoint must be one of {CHECKPOINTS}')
    bad = [k for k in kv if k not in KEYS]
    if bad: sys.exit(f'scoreboard: unknown key(s) {bad}; use {sorted(KEYS)}')
    for need in ('views', 'impressions', 'ctr', 'avd', 'apv', 'hours', 'subs'):
        if need not in kv: sys.exit(f'scoreboard: {need}= is missing (see the usage)')
    row = dict.fromkeys(VCOLS, '')
    row.update(logged_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), folder=folder, checkpoint=cp)
    for k, v in kv.items():
        row[KEYS[k]] = v if k in ('source', 'note') else (round(seconds(v)) if k == 'avd' else tidy(num(v, k)))
    if not 0 <= row['ctr_pct'] <= 100 or not 0 <= row['avg_pct_viewed'] <= 100: sys.exit('scoreboard: ctr and apv are percentages (0-100)')
    force = '--force' in args
    neg = [k for k in ('views', 'impressions', 'ctr_pct', 'avd_sec', 'avg_pct_viewed', 'watch_hours', 'revenue_usd') if isinstance(row[k], (int, float)) and row[k] < 0]
    if neg: sys.exit(f'scoreboard: {neg} cannot be negative')
    if row['views'] and row['impressions'] and row['views'] > row['impressions'] * 3:
        print('note: views are more than 3x impressions; check the numbers (views from outside YouTube are possible)')
    # watch time is views x average view duration, so the three numbers must agree (a typing slip is the usual cause)
    expect = row['views'] * row['avd_sec'] / 3600
    if not force and (row['watch_hours'] > expect * 2 + 1 or row['watch_hours'] < expect / 2 - 1):
        sys.exit(f"scoreboard: hours={row['watch_hours']} does not fit views x average view duration (about {expect:.0f} hours). Check the numbers, or add --force")
    rows = read(VIDEOS)
    # views, impressions and watch hours only ever grow: a later checkpoint cannot be below an earlier one
    order = CHECKPOINTS.index(cp)
    for r in rows:
        if r['folder'] != folder or r['checkpoint'] == cp: continue
        earlier = CHECKPOINTS.index(r['checkpoint']) < order
        for k in ('views', 'impressions', 'watch_hours'):
            old = num(r[k] or 0, k)
            if not force and ((earlier and row[k] < old) or (not earlier and row[k] > old)):
                sys.exit(f"scoreboard: {k}={row[k]} at {cp} does not fit {old:g} at {r['checkpoint']} (totals only grow). Check the numbers, or add --force")
    same = [r for r in rows if r['folder'] == folder and r['checkpoint'] == cp]
    if same and not force: sys.exit(f'scoreboard: {folder} {cp} is already logged; add --force to replace it')
    rows = [r for r in rows if r not in same] + [row]
    write(VIDEOS, VCOLS, rows); print(f'logged {folder} {cp}')


def channel(args):
    kv = pairs(args)
    for need in ('subs', 'hours_365'):
        if need not in kv: sys.exit(f'scoreboard: {need}= is missing')
    try: datetime.date.fromisoformat(kv.get('date', clock.today().isoformat()))
    except ValueError: sys.exit('scoreboard: date= must be YYYY-MM-DD')
    if num(kv['subs'], 'subs') < 0 or num(kv['hours_365'], 'hours_365') < 0: sys.exit('scoreboard: subs and hours_365 cannot be negative')
    row = dict(date=kv.get('date', clock.today().isoformat()), subscribers=tidy(num(kv['subs'], 'subs')), watch_hours_365d=tidy(num(kv['hours_365'], 'hours_365')),
               views_28d=tidy(num(kv['views_28d'], 'views_28d')) if 'views_28d' in kv else '', revenue_28d_usd=num(kv['revenue_28d'], 'revenue_28d') if 'revenue_28d' in kv else '', note=kv.get('note', ''))
    rows = [r for r in read(CHANNEL) if r['date'] != row['date']] + [row]
    write(CHANNEL, CCOLS, sorted(rows, key=lambda r: r['date'])); print('logged the channel snapshot for', row['date'])


def latest(rows):
    """The newest checkpoint logged for each video."""
    out = {}
    for r in rows:
        cur = out.get(r['folder'])
        if not cur or CHECKPOINTS.index(r['checkpoint']) >= CHECKPOINTS.index(cur['checkpoint']): out[r['folder']] = r
    return out


def fl(r, k):
    try: return float(r[k])
    except (ValueError, TypeError, KeyError): return 0.0


def pillar(folder):
    m = ROOT / 'content' / folder / 'metadata.json'
    return (json.load(open(m)).get('pillar') or '?') if m.exists() else '?'


def structure(folder):
    """The structure choices a video recorded (metadata.json, 'structure'; research/structure/README.md)."""
    m = ROOT / 'content' / folder / 'metadata.json'
    try: return (json.load(open(m)).get('structure') or {}) if m.exists() else {}
    except ValueError: return {}


def report(args):
    today = datetime.date.fromisoformat(args[args.index('--today') + 1]) if '--today' in args else clock.today()
    vids, snaps = latest(read(VIDEOS)), read(CHANNEL)
    bar = 4000 if today < YPP_SWITCH else 8000
    out = dict(today=str(today), videos=[], flags=[], pillars={})
    if snaps:
        s = snaps[-1]; subs, hours, basis = fl(s, 'subscribers'), fl(s, 'watch_hours_365d'), f"channel snapshot {s['date']}"
    else:
        subs, hours, basis = sum(fl(r, 'subs_gained') for r in vids.values()), sum(fl(r, 'watch_hours') for r in vids.values()), 'sum of the logged videos (an estimate: log a channel snapshot from Studio > Earn)'
    out['ypp'] = dict(subscribers=subs, subscribers_needed=1000, watch_hours=hours, watch_hours_needed=bar, basis=basis,
                      note=f'bar for an application made on {today}: 4,000 hours before 1 Feb 2027, 8,000 from then')
    allrows = read(VIDEOS)
    for f, r in sorted(vids.items()):
        v = dict(folder=f, checkpoint=r['checkpoint'], pillar=pillar(f), views=fl(r, 'views'), ctr=fl(r, 'ctr_pct'), apv=fl(r, 'avg_pct_viewed'),
                 avd=fl(r, 'avd_sec'), hours=fl(r, 'watch_hours'), subs=fl(r, 'subs_gained'), revenue=fl(r, 'revenue_usd'))
        v['subs_per_1k_views'] = round(v['subs'] / v['views'] * 1000, 1) if v['views'] else 0
        v['rpm'] = round(v['revenue'] / v['views'] * 1000, 2) if v['views'] and v['revenue'] else None
        out['videos'].append(v)
        # compare like with like: only against other videos at the same checkpoint (a 48-hour count against 48-hour counts)
        peers = [x for x in allrows if x['checkpoint'] == r['checkpoint'] and x['folder'] != f]
        if len(peers) < 2: continue
        med = {k: statistics.median([fl(x, k) for x in peers]) for k in ('views', 'ctr_pct', 'avg_pct_viewed')}
        tag = f"other videos at {r['checkpoint']}"
        if fl(r, 'impressions') >= 1000 and v['ctr'] < 0.7 * med['ctr_pct']:
            out['flags'].append(f"{f}: LOW CLICKS ({v['ctr']}% vs {med['ctr_pct']:.1f}% for {tag}): the package. Let the A/B test finish; never swap during a test (GROWTH.md rule 1)")
        if v['apv'] < 0.85 * med['avg_pct_viewed']:
            out['flags'].append(f"{f}: LOW HOLD ({v['apv']}% viewed vs {med['avg_pct_viewed']:.1f}% for {tag}): the opening or the pace. Run /yt-retention on its export (GROWTH.md rule 2)")
        if med['views'] > 0 and v['views'] >= 3 * med['views']:
            out['flags'].append(f"{f}: BREAKOUT ({v['views']:,.0f} views, {v['views'] / med['views']:.1f}x {tag}): make the follow-up next (GROWTH.md rule 3)")
    for p in sorted({v['pillar'] for v in out['videos']}):
        g = [v for v in out['videos'] if v['pillar'] == p]
        out['pillars'][p] = dict(videos=len(g), median_views=statistics.median(v['views'] for v in g), median_ctr=statistics.median(v['ctr'] for v in g), median_apv=statistics.median(v['apv'] for v in g))
    # the same medians by each recorded structure choice (hook, order, ending, title formula, blueprint version)
    out['structure'] = {}
    for key in ('hook_type', 'order', 'ending_type', 'title_formula', 'blueprint_version'):
        groups = {}
        for v in out['videos']:
            val = structure(v['folder']).get(key)
            if val not in (None, ''): groups.setdefault(str(val), []).append(v)
        if groups: out['structure'][key] = {k: dict(videos=len(g), median_views=statistics.median(x['views'] for x in g), median_apv=statistics.median(x['apv'] for x in g)) for k, g in sorted(groups.items())}
    if '--json' in args: print(json.dumps(out, indent=2)); return
    y = out['ypp']
    print(f"Partner Programme ({y['basis']}):")
    print(f"  subscribers {y['subscribers']:,.0f} of 1,000 ({min(100, y['subscribers'] / 10):.0f}%)   watch hours {y['watch_hours']:,.0f} of {bar:,} ({min(100, y['watch_hours'] / bar * 100):.0f}%)")
    print(f"  {y['note']}")
    if not out['videos']: print('No videos logged yet. After the first upload: scoreboard.py add <folder> 48h ...'); return
    print('\nVideo (latest checkpoint)                      views   CTR%  viewed%   AVD   hours  subs  subs/1k')
    for v in out['videos']:
        print(f"{(v['folder'][:38] + ' ' + v['checkpoint']):44} {v['views']:7,.0f} {v['ctr']:6.1f} {v['apv']:7.1f} {int(v['avd'] // 60)}:{int(v['avd'] % 60):02d} {v['hours']:7,.0f} {v['subs']:5,.0f} {v['subs_per_1k_views']:7.1f}")
    if len(vids) < 3: print('Fewer than 3 videos logged: no channel comparison yet, so read Studio\'s own "typical" marks (GROWTH.md).')
    for p, g in out['pillars'].items(): print(f"pillar {p}: {g['videos']} video(s), median {g['median_views']:,.0f} views, CTR {g['median_ctr']}%, {g['median_apv']}% viewed")
    for key, groups in out.get('structure', {}).items():
        for val, g in groups.items(): print(f"{key} = {val}: {g['videos']} video(s), median {g['median_views']:,.0f} views, {g['median_apv']}% viewed")
    print('\nFlags:' if out['flags'] else '\nNo flags.')
    for x in out['flags']: print(' -', x)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    {'add': add, 'channel': channel, 'report': report}.get(a[0], lambda _: sys.exit(__doc__))(a[1:])

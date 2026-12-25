#!/usr/bin/env python3
"""The numbers of the review loop, from ops/review_findings/ and ops/fix_rounds.csv only (never from memory).

  python3 scripts/review_stats.py [--days N ...] [--as-of YYYY-MM-DD] [--json]      default: the last 7 and the last 30 days

"Changes" = changes whose first review falls in the period; their rounds and size are read over their whole history. A round is the reviewed
commit (review_findings.py says how); it is failed when any of its reports is. Rounds, first pass, size and repeats are about GATED reviews only; an "early attack" (unlogged, before the review) is not a
round, but its findings count in the kinds. A kind is prevented only by a row of record "prevention"; a finding's own "planned: ..." does not. "Repeat" = a REAL finding of a kind already named on the same change in an earlier round. "No prevention linked" = a kind with
2 or more REAL findings in the period and no prevention row. Saved reviews in ops/fix_rounds.csv that the findings ledger does not hold, or
counts differently, are listed: the numbers are then incomplete. Exit 0; 2 when a source cannot be read."""
import collections, csv, datetime, json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock, review_findings as rf      # noqa: E402

FIX = 'ops/fix_rounds.csv'
MOST_DAYS = 36500


def fix_reviews(root):
    """-> {report name: (date, REAL count)} of the saved reviews. A redesign approval (<area>.review, nothing REAL) is not a review round."""
    try:
        with open(root / FIX, newline='') as fh:
            rd = csv.DictReader(fh, strict=True)
            if not {'date', 'event', 'real', 'source'} <= set(rd.fieldnames or []): raise rf.Unreadable(f'{FIX} has the wrong header')
            return {pathlib.Path(r['source']).stem: (r['date'], int(r['real'])) for r in rd if r['event'] == 'review' and not (r['source'].endswith('.review.md') and r['real'] == '0')}
    except (OSError, csv.Error, ValueError, TypeError, AttributeError, UnicodeError) as e: raise rf.Unreadable(f'{FIX} cannot be read: {e}')      # AttributeError: a row cut short has no source


def stats(rows, days, today, root=rf.ROOT):
    """The numbers of one period (the `days` days ending today)."""
    since = (today - datetime.timedelta(days=days - 1)).isoformat(); until = today.isoformat()
    inp = lambda r: since <= r['date'] <= until
    held = [r for r in rows if r['date'] <= until]
    past = rf.numbered(held, root)      # a round is the reviewed commit
    unordered = rf.rounds_of(held, root)[1]
    rounds = collections.defaultdict(dict)      # change -> round -> [failed, date]
    size = collections.defaultdict(int)      # (change, round) -> lines
    found_in = {(r['change'], r['report']) for r in past if r['record'] == 'finding' and r['label'] in rf.REALS}      # a PASS that found and fixed still failed
    for r in past:
        if r['record'] != 'review' or r['source'] != 'gated review': continue
        x = rounds[r['change']].setdefault(int(r['round']), [False, r['date']])
        x[0] |= r['verdict'] == 'FAIL' or (r['change'], r['report']) in found_in; x[1] = min(x[1], r['date'])
        size[r['change'], int(r['round'])] = max(size[r['change'], int(r['round'])], int(r['lines'] or 0))
    # A first round whose reports are all numbered above 1 in their own names (..._review2) is probably not the first review: the change is
    # left out of the first-pass figure and named. The number orders nothing; it only withholds a claim nobody can check.
    low = collections.defaultdict(list)
    for r in past:
        if r['record'] == 'review' and r['source'] == 'gated review' and int(r['round']) == 1 and (m := rf.report_number(r['report'])): low[r['change']].append(m)
    unsure = sorted(c for c, n in low.items() if min(n) > 1)
    changes = {c: v for c, v in rounds.items() if since <= v[min(v)][1] and c not in unsure and c not in unordered}
    numbers = collections.defaultdict(set)
    for r in past:
        if r['record'] == 'review' and r['source'] == 'gated review' and (m := rf.report_number(r['report'])): numbers[r['change']].add(m)
    holes = sorted(c for c in changes if set(range(1, max(numbers[c], default=0) + 1)) - numbers[c])      # a review numbered below the last is not held
    first_pass = [c for c, v in changes.items() if not v[min(v)][0]]
    to_pass = [next(n for n, k in enumerate(sorted(v), 1) if not v[k][0]) for c, v in changes.items() if c not in holes and any(not x[0] for x in v.values())]
    failed = {c: sum(x[0] for x in v.values()) for c, v in changes.items()}
    every = rf.distinct(past)[0]      # each finding once, where it was first reported
    real = [r for r in every if r['source'] == 'gated review']
    lines = {c: size[c, min(v)] for c, v in changes.items()}      # the size at the FIRST review
    sized = [c for c in changes if lines[c]]
    named = collections.defaultdict(lambda: 10 ** 9)      # (change, kind) -> first round that named it
    for r in real: named[r['change'], r['kind']] = min(named[r['change'], r['kind']], int(r['round']))
    mine = [r for r in real if inp(r)]
    both = [r for r in every if inp(r)]
    count = collections.Counter(r['kind'] for r in both)
    early = collections.Counter(r['kind'] for r in both if r['source'] != 'gated review')
    tagged = lambda tag: collections.Counter(r['kind'] for r in both if r['prevention'].startswith(tag))
    planned, human = tagged('planned:'), tagged('reviewer only:')
    again = collections.Counter(r['kind'] for r in mine if int(r['round']) > named[r['change'], r['kind']])
    linked = collections.defaultdict(list)
    for r in past:
        if r['record'] == 'prevention': linked[r['kind']].append(r['prevention'])
    ranked = [dict(kind=k, real=n, early=early[k], repeats=again[k], planned=planned[k], reviewer_only=human[k], prevention=linked.get(k, [])) for k, n in sorted(count.items(), key=lambda x: (-x[1], x[0]))]
    ratio = lambda a, b, p=2: round(a / b, p) if b else None
    return dict(days=days, since=since, until=until, changes=len(changes), first_pass=len(first_pass), first_pass_rate=ratio(100 * len(first_pass), len(changes), 0),
                passed=len(to_pass), rounds_to_pass=ratio(sum(to_pass), len(to_pass)), failed_rounds=sum(failed.values()), failed_per_change=ratio(sum(failed.values()), len(changes)),
                failed_by_change=dict(sorted(failed.items(), key=lambda x: (-x[1], x[0]))),
                real=len(mine), early_real=len(both) - len(mine), sized_changes=len(sized), sized_lines=sum(lines[c] for c in sized), real_per_100_lines=ratio(100 * sum(r['change'] in sized for r in real), sum(lines[c] for c in sized)),
                repeats=sum(again.values()), repeat_share=ratio(100 * sum(again.values()), len(mine), 0), kinds=ranked,
                gaps=[k['kind'] for k in ranked if k['real'] >= 2 and not k['prevention']],
                no_first_review=unsure, unordered=unordered, holes=holes, no_size=sorted(c for c in changes if not lines[c]),
                stated=sorted({r['change'] for r in past if r['record'] == 'review' and r['date_from'] == 'stated' and r['change'] in changes}))


def cross_check(rows, fix, days, today):
    since = (today - datetime.timedelta(days=days - 1)).isoformat()
    have = {r['report'] for r in rows if r['record'] == 'review' and r['source'] == 'gated review'}
    n = collections.Counter(r['report'] for r in rows if r['record'] == 'finding' and r['label'] in ('REAL', 'still-open'))
    inp = {k: v for k, v in fix.items() if since <= v[0] <= today.isoformat()}
    return dict(missing=sorted(k for k in inp if k not in have), differs=sorted(f'{k}: fix_rounds {v[1]}, ledger {n[k]}' for k, v in inp.items() if k in have and v[1] != n[k]))


def text(s, x):
    none = lambda v, unit='': 'no data' if v is None else f'{v:g}{unit}'
    out = [f'Last {s["days"]} days ({s["since"]} to {s["until"]})',
           f'  First-pass rate: {none(s["first_pass_rate"], "%")} ({s["first_pass"]} of the {s["changes"]} changes IN THE LEDGER; what it does not count is below)' + (f'; a STATED commit date in: {", ".join(s["stated"])}' if s.get('stated') else ''),
           f'  Rounds to the first PASS: {none(s["rounds_to_pass"])} (mean of the {s["passed"]} that passed)' + (f'; left out, a review numbered below their last is not held: {", ".join(s["holes"])}' if s.get('holes') else ''),
           f'  Failed rounds per change: {none(s["failed_per_change"])} ({s["failed_rounds"]} in all' + (', at least: see the rounds and changes left out below' if s.get('holes') or s.get('unordered') or s.get('no_first_review') else '') + ')' + ('; worst: ' + ', '.join(f'{c} {n}' for c, n in list(s['failed_by_change'].items())[:3] if n) if s['failed_rounds'] else ''),
           f'  REAL findings per 100 changed lines: {none(s["real_per_100_lines"])} ({s["sized_changes"]} of {s["changes"]} changes have a size; {s["sized_lines"]} lines)' + (f'; no size, left out: {", ".join(s["no_size"])}' if s.get('no_size') else ''),
           f'  REAL findings in early attacks (not rounds): {s["early_real"]}',
           f'  REAL findings in gated reviews: {s["real"]}; repeats of a kind already named on the same change: {s["repeats"]} ({none(s["repeat_share"], "%")})']
    out += [f'    {k["real"]:3}  {k["kind"]}' + ''.join(f', {k[key]} {word}' for key, word in (('repeats', 'repeats'), ('early', 'early attack'), ('planned', 'with a check planned'), ('reviewer_only', 'reviewer only')) if k[key])
            + ('  [prevention linked]' if k['prevention'] else '') for k in s['kinds']]
    out.append('  Kinds with 2 or more findings and no automatic prevention linked: ' + (', '.join(s['gaps']) or 'none'))
    if s.get('no_first_review'): out.append(f'  NOT COUNTED as changes (the first round held is numbered above 1 in its own name: an earlier review may be missing): {", ".join(s["no_first_review"])}')
    if s.get('unordered'): out.append(f'  NOT COUNTED as changes (neither commit is an ancestor of the other, so date then sha ordered them): {", ".join(s["unordered"])}')
    out += [f'  {x[k]}' for k in ('distinct', 'order', 'stated_line', 'overrides') if x.get(k)]
    if x.get('override_rows'): out.append(f'  [override] ' + '; '.join(x['override_rows']))
    if x.get('approvals'): out.append(f'  {x["approvals"]} saved redesign approval(s) in {FIX} (*.review.md, 0 REAL) are not rounds')
    if x.get('not_counted') is None: out.append(f'  REPORTS NOT COUNTED: unknown, {rf.NOT_COUNTED} is not there')
    elif not x['not_counted']: out.append(f'  NOT COUNTED: nothing is listed in {rf.NOT_COUNTED} that the ledger does not hold')
    elif x['not_counted']:
        pages = sum(len(v) for why, v in x['not_counted'].items() if why.startswith('not a review report'))
        out.append(f'  NOT COUNTED (every number above is without them): {sum(map(len, x["not_counted"].values())) - pages} reports, {pages} pages that are not reports: ' + '; '.join(f'{why}: {", ".join(v)}' for why, v in x['not_counted'].items()))
    if x['missing']: out.append(f'  INCOMPLETE: {len(x["missing"])} saved review(s) in {FIX} are not in the findings ledger: {", ".join(x["missing"])}')
    if x['differs']: out.append(f'  DISAGREE on REAL counts: {"; ".join(x["differs"])}')
    return '\n'.join(out)


def main(a, root=rf.ROOT):
    days, today, js, i = [], clock.today(), False, 0
    try:
        while i < len(a):
            if a[i] == '--json': js = True
            elif a[i] == '--days' and i + 1 < len(a):
                if not (re.fullmatch(r'[0-9]{1,5}', a[i + 1]) and 0 < int(a[i + 1]) <= MOST_DAYS): raise ValueError(f'--days is a whole number from 1 to {MOST_DAYS} (100 years), not "{a[i + 1][:20]}"')
                days.append(int(a[i + 1])); i += 1
            elif a[i] == '--as-of' and i + 1 < len(a):
                if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', a[i + 1]): raise ValueError(f'--as-of is a day YYYY-MM-DD, not "{a[i + 1][:20]}"')
                today = datetime.date.fromisoformat(a[i + 1]); i += 1
            else: print(__doc__); return 0 if a[i] in ('-h', '--help') else 1
            i += 1
        rows, fix = rf.read_rows(root), fix_reviews(root)
        listed, held = rf.not_counted(root), {r['report'] for r in rows}
        left = None
        if listed is not None:
            left = {}
            for name, why in listed.items():
                if name not in held: left.setdefault(why, []).append(name)
        said, wrong = rf.override_line(rows, root)
        if wrong: raise rf.Unreadable('; '.join(wrong))
        with open(root / FIX, newline='') as fh: approvals = sum(r['event'] == 'review' and r['source'].endswith('.review.md') and r['real'] == '0' for r in csv.DictReader(fh))
        found, m = rf.distinct(rf.numbered(rows, root))
        extra = dict(not_counted=left, overrides=said, approvals=approvals, distinct=f'{len(found)} distinct real findings ({m} rows) in {sum(r["record"] == "review" for r in rows)} reports, all dates',
                     order=rf.against_numbers(rows, root), stated_line=rf.stated_line(rows), override_rows=[f'{a} {b}={v[0]}' for (a, b), v in sorted(rf.overrides(root).items()) if a in held])
        got = [(stats(rows, d, today, root), dict(cross_check(rows, fix, d, today), **extra)) for d in days or [7, 30]]
    except (OSError, UnicodeError, rf.yaml.YAMLError) as e: print(f'review_stats: CANNOT RUN: a source could not be read ({type(e).__name__}: {e})', file=sys.stderr); return 2      # from whatever read (a file swapped between two reads of one run); before ValueError, which bytes that are not text also are
    except (ValueError, OverflowError) as e: print(f'review_stats: REFUSED: {e}', file=sys.stderr); return 1      # OverflowError: a period that starts before the year 1
    except rf.Unreadable as e: print(f'review_stats: CANNOT RUN: {e}', file=sys.stderr); return 2
    except Exception as e: print(f'review_stats: CANNOT RUN: an error nobody foresaw ({type(e).__name__}: {str(e)[:120]}); no number is printed', file=sys.stderr); return 2      # one named line, never a traceback
    print(json.dumps([dict(s, **x) for s, x in got], indent=1) if js else '\n\n'.join(text(s, x) for s, x in got))
    return 0


if __name__ == '__main__': rf.finish(main, 'review_stats')

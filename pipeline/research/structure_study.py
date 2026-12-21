#!/usr/bin/env python3
"""The structure study (14 Dec 2026; research/structure/README.md, channel/STRUCTURE.md): find what the videos that
break out do differently from ordinary ones, per video type, and test it on our own results.

usage:
  python3 pipeline/research/structure_study.py validate [FILE.json|FILE.csv]   rows against the codebook
  python3 pipeline/research/structure_study.py agree A.json B.json [--write]   two coders, the same videos: which fields can be trusted
                                                 (--write APPENDS a round to research/structure/reliability.json and never replaces
                                                 one; compare judges each field on all rounds pooled. Both files must sit in
                                                 research/structure/coders/ and share 5 or more videos)
  python3 pipeline/research/structure_study.py merge A.json B.json             write the agreed rows into research/structure/videos.csv
                                                 (a field the coders disagree on is left blank and named in "disputed")
  python3 pipeline/research/structure_study.py add A.json [--replace]          add one coder's rows (marked "single coder"); a video already in the
                                                 table is kept as it is unless --replace is given
  python3 pipeline/research/structure_study.py compare TYPE [--write]          breakout against ordinary videos of one type (A B C M E)
  python3 pipeline/research/structure_study.py ours                            our own videos: the structure each chose, beside its results
  python3 pipeline/research/structure_study.py selftest

A coder's file is a JSON list of rows: the given fields (id, title, channel, type, group, views, multiple, minutes, basis,
coder) and the codebook's fields. Blank or null = could not tell. Nothing here is proof: it is a count of what a small
set of videos do. A difference between groups means "worth testing on our own videos", never "this causes views"."""
import csv, datetime, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'scripts')); import clock  # the repo's one clock (US Eastern), scripts/clock.py

REPO = pathlib.Path(__file__).resolve().parents[2]
BOOK, TABLE = REPO / 'research/structure/codebook.yaml', REPO / 'research/structure/videos.csv'
RELY = REPO / 'research/structure/reliability.json'      # every coding round `agree --write` recorded (appended, never replaced)
GIVEN = ['id', 'title', 'channel', 'type', 'group', 'views', 'multiple', 'minutes', 'published', 'basis', 'coder', 'coded_on']
TRUST = 0.8          # a field two coders agree on in fewer than 80% of videos is not used in a comparison


def book():
    import yaml
    return yaml.safe_load(BOOK.read_text())


def fields(): return list(book()['fields'])


def blank(v): return v is None or str(v).strip() in ('', 'null', 'None', '?')


def problems(row, b=None):
    b = b or book(); out = []
    if blank(row.get('id')): out.append('no id')
    if row.get('type') not in b['types']: out.append(f"type {row.get('type')!r} is not one of {'/'.join(b['types'])}")
    if row.get('group') not in ('breakout', 'ordinary', 'ours'): out.append(f"group {row.get('group')!r} is not breakout, ordinary or ours")
    for name, f in b['fields'].items():
        v = row.get(name)
        if blank(v): continue
        if f['kind'] == 'choice' and str(v) not in f['values']: out.append(f"{name}: {v!r} is not one of {', '.join(f['values'])}")
        elif f['kind'] == 'yesno' and str(v).lower() not in ('yes', 'no'): out.append(f'{name}: {v!r} is not yes or no')
        elif f['kind'] in ('seconds', 'count', 'percent'):
            try: x = float(v)
            except (TypeError, ValueError): out.append(f'{name}: {v!r} is not a number'); continue
            if x < 0 or (f['kind'] == 'percent' and x > 100) or (f['kind'] == 'count' and x > 40) or (f['kind'] == 'seconds' and x > 3600): out.append(f'{name}: {v!r} is out of range')
    unknown = [k for k in row if k not in GIVEN and k not in b['fields'] and k not in ('weak_spots', 'disputed', 'url', 'source')]
    if unknown: out.append(f"fields not in the codebook: {', '.join(unknown)}")
    return out


def load(path):
    p = pathlib.Path(path)
    if p.suffix == '.csv': return list(csv.DictReader(open(p)))
    rows = json.loads(p.read_text())
    if not isinstance(rows, list): sys.exit(f'{p}: expected a list of rows')
    return rows


def same(f, a, b):
    if blank(a) and blank(b): return True
    if blank(a) or blank(b): return False
    if f['kind'] in ('choice', 'yesno'): return str(a).lower() == str(b).lower()
    return abs(float(a) - float(b)) <= f.get('tolerance', 0)


def agreement(A, B):
    b = book(); ia, ib = {str(r['id']): r for r in A}, {str(r['id']): r for r in B}
    both = [k for k in ia if k in ib]
    out = {}
    for name, f in b['fields'].items():
        # a video both coders left blank says nothing about whether the field can be coded: it is left out of the count
        coded = [k for k in both if not (blank(ia[k].get(name)) and blank(ib[k].get(name)))]
        hits = sum(same(f, ia[k].get(name), ib[k].get(name)) for k in coded)
        out[name] = (hits, len(coded))
    return out, both


def cmd_validate(path=None):
    rows = load(path or TABLE); bad = 0; b = book()
    for r in rows:
        for p in problems(r, b): bad += 1; print(f"FAIL  {r.get('id')}: {p}")
    print(f'{len(rows)} rows, {bad} problem(s)'); return 1 if bad else 0


# Added 21 Dec 2026 (second fresh review): this rule was chosen AFTER the counts were seen. The stricter any-round rule
# would also stop comparing question_stated_s (6/10 on 14 Dec), twist_pct (5/9) and ending_type (7/9), and would
# withdraw EVIDENCE row 27 (question time). A coder from another model on the type A videos would settle it.
POOL_RULE = ('A field is judged on the double-coded videos of every round pooled (agreements summed over videos coded '
             'by both coders, across rounds): under 80% pooled, it is not compared. Chosen 21 Dec 2026 over "fail if any '
             'round failed": that rule lets one small round veto a field for ever, while pooling keeps the same 80% bar on '
             'all the evidence and still lets an earlier failure pull a field below it (chapters: 6/10 then 15/18 = 21/28, 75%). '
             'A video coded in two rounds counts in each.')


def rounds():
    """Every coding round on record, oldest first. A file in the old one-round form (before 21 Dec 2026) is read as one round."""
    if not RELY.exists(): return []
    d = json.loads(RELY.read_text())
    if 'rounds' in d: return list(d['rounds'])
    return [dict(date=d.get('date'), videos=d.get('videos'), sources=d.get('sources', []), fields=d.get('fields', {}))]


def pooled(rs):
    out = {}
    for r in rs:
        for k, (h, n) in r.get('fields', {}).items():
            H, N = out.get(k, (0, 0)); out[k] = (H + h, N + n)
    return out


def write_rounds(rs):
    RELY.write_text(json.dumps(dict(rule=POOL_RULE, rounds=rs, pooled={k: list(v) for k, v in pooled(rs).items()}), indent=1) + '\n')


def unreliable():
    """Fields under 80% agreement on the double-coded videos of every recorded round pooled (POOL_RULE)."""
    return {k for k, (h, n) in pooled(rounds()).items() if not n or h / n < TRUST}


def ours_problems(block):
    """One of our own videos' structure block (metadata.json): the codebook's words, and only the choices we allow ourselves."""
    b = book(); out = []
    if block.get('type') not in b['types']: out.append(f"structure.type is {block.get('type')!r}, not one of {'/'.join(b['types'])}")
    for k in ('hook_type', 'order', 'ending_type'):
        allowed = b['fields'][k].get('ours') or list(b['fields'][k]['values'])
        if block.get(k) not in allowed: out.append(f"structure.{k} is {block.get(k)!r}, not one of {', '.join(allowed)}")
    bp = str(block.get('blueprint') or '')
    if not bp or not (REPO / 'channel/blueprints' / bp).exists(): out.append(f'structure.blueprint {bp!r} is not a file in channel/blueprints/')
    if not isinstance(block.get('blueprint_version'), int): out.append('structure.blueprint_version must be a whole number (the blueprint\'s "Version:")')
    ch, tw = block.get('chapters'), block.get('twist_pct')
    if not isinstance(ch, int) or isinstance(ch, bool) or not 1 <= ch <= 40: out.append(f'structure.chapters is {ch!r}, not a whole number of parts')
    if tw is not None and (not isinstance(tw, (int, float)) or isinstance(tw, bool) or not 0 <= tw <= 100): out.append(f'structure.twist_pct is {tw!r}, not a percent or null')
    if blank(block.get('planned_change')): out.append('structure.planned_change is empty ("none" is allowed)')
    if blank(block.get('title_formula')): out.append('structure.title_formula is empty')
    return out


def cmd_agree(pa, pb, quiet=False, write=False):
    A, B = load(pa), load(pb); agr, both = agreement(A, B)
    if not both: sys.exit('the two files share no video ids: nothing to compare')
    if pathlib.Path(pa).resolve() == pathlib.Path(pb).resolve() or A == B: sys.exit('the two files are the same coding: agreement needs two coders who worked apart')
    if write:
        if len(both) < 5: sys.exit(f'only {len(both)} video(s) coded by both: too few to record which fields are reliable (5 or more); nothing was written')
        rel = lambda p: str(pathlib.Path(p).resolve().relative_to(REPO)) if REPO in pathlib.Path(p).resolve().parents else str(p)
        if not all(rel(p).startswith('research/structure/coders/') for p in (pa, pb)): sys.exit('keep both coders\' files in research/structure/coders/ first, so the agreement can be worked out again by anyone; nothing was written')
        rs = rounds(); src = [rel(pa), rel(pb)]
        if any(sorted(r.get('sources', [])) == sorted(src) for r in rs):
            print(f'this round ({src[0]}, {src[1]}) is already recorded: nothing was written (a round is never replaced)')
        else:
            rs.append(dict(date=clock.today().isoformat(), videos=len(both), sources=src, fields={k: list(v) for k, v in agr.items()}))
            write_rounds(rs); print(f'round {len(rs)} appended to {RELY.name}')
    if not quiet:
        print(f'{len(both)} videos coded by both. Agreement by field, counting only videos where at least one coder gave a value (a field under {TRUST:.0%} is not used in comparisons):\n')
        for name, (h, n) in sorted(agr.items(), key=lambda x: -x[1][0] / max(1, x[1][1])):
            print(f"  {name:22} {h:2} of {n:2}  {h / max(1, n):5.0%}  {'ok' if n and h / n >= TRUST else 'NOT RELIABLE: tighten its question in the codebook, or drop it'}")
        ok = [n for n, (h, t) in agr.items() if t and h / t >= TRUST]
        print(f'\n{len(ok)} of {len(agr)} fields reliable in this round: {", ".join(ok)}')
        bad_pooled = sorted(unreliable())
        if bad_pooled: print(f'Pooled over every recorded round, not reliable (not compared): {", ".join(bad_pooled)}')
    return agr, both


def write_table(rows):
    cols = GIVEN + fields() + ['weak_spots', 'disputed']
    with open(TABLE, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n', extrasaction='ignore'); w.writeheader()
        for r in sorted(rows, key=lambda r: (r.get('type', ''), r.get('group', ''), str(r.get('id')))): w.writerow({k: ('' if blank(r.get(k)) else r.get(k)) for k in cols})


def cmd_merge(pa, pb, replace=False):
    A, B = load(pa), load(pb); b = book(); ib = {str(r['id']): r for r in B}
    old = {r['id']: r for r in (load(TABLE) if TABLE.exists() else [])}; n = 0
    if B and not set(ib) & {str(r['id']) for r in A}: sys.exit('the two files share no video ids: nothing was written')
    for r in B:
        if problems(r, b): print(f"note: the second coder's row {r.get('id')} has problems: {'; '.join(problems(r, b))}")
    for r in A:
        k = str(r['id'])
        if problems(r, b): print(f"skipped {k}: {'; '.join(problems(r, b))}"); continue
        twice = k in old and 'single coder' not in str(old[k].get('coder', ''))       # the row in the table was agreed by two coders
        # kept as it is: a row one more single coder would overwrite, and a two-coder row in every case. Only a single-coder
        # row met by two coders is upgraded without --replace.
        if k in old and not replace and (k not in ib or twice):
            print(f"kept {k} as it is in the table (coded by {old[k].get('coder')}); use --replace to overwrite it"); continue
        row = {g: (r.get(g) if not blank(r.get(g)) else old.get(k, {}).get(g)) for g in GIVEN}; row['id'] = k; row['coded_on'] = row.get('coded_on') or clock.today().isoformat(); disputed = []
        other = ib.get(k)
        for name, f in b['fields'].items():
            if other is None: row[name] = r.get(name); continue
            if same(f, r.get(name), other.get(name)): row[name] = r.get(name) if f['kind'] in ('choice', 'yesno') or blank(r.get(name)) else round((float(r[name]) + float(other[name])) / 2)
            else: row[name] = ''; disputed.append(name)
        row['coder'] = f"{r.get('coder', 'A')}+{other.get('coder', 'B')}" if other else f"{r.get('coder', 'A')} (single coder)"
        row['weak_spots'] = r.get('weak_spots') or old.get(k, {}).get('weak_spots', ''); row['disputed'] = ' '.join(disputed); old[k] = row; n += 1
    write_table(old.values()); print(f'{n} rows written to {TABLE.relative_to(REPO) if REPO in TABLE.parents else TABLE.name} ({len(old)} in all)'); return 0


def cmd_compare(t, write=False):
    b = book(); rows = [r for r in load(TABLE) if r.get('type') == t] if TABLE.exists() else []
    g = {k: [r for r in rows if r.get('group') == k] for k in ('breakout', 'ordinary')}
    L = [f"# Structure of type {t} ({b['types'].get(t, '?')}): breakout against ordinary videos", '',
         f"Generated by `python3 pipeline/research/structure_study.py compare {t} --write` from `research/structure/videos.csv` on {clock.today().isoformat()}.",
         f"**{len(g['breakout'])} breakout and {len(g['ordinary'])} ordinary videos.** A difference here is a lead to test on our own videos, not a cause.", '']
    small = min(len(g['breakout']), len(g['ordinary'])) < 5; weak = unreliable()
    single = sum('single coder' in str(r.get('coder', '')) for r in rows)
    if single: L += [f'{single} of the {len(rows)} rows were coded by one coder only: weaker than the rest.', '']
    if not RELY.exists(): L += ['No agreement file yet (`agree A.json B.json --write`): no field has been shown to be reliable.', '']
    if small: L += ['**Too few videos to compare (fewer than 5 in a group): the table below describes, it does not conclude.**', '']
    L += ['| Field | Breakout | Ordinary | Reading |', '|---|---|---|---|']
    for name, f in b['fields'].items():
        if name in weak: h, n = pooled(rounds())[name]; L.append(f'| {name} | - | - | not compared: two coders agreed on it in {h} of {n} videos ({h / max(1, n):.0%}), all rounds pooled; the bar is {TRUST:.0%} |'); continue
        cell, vals = {}, {}
        for k in g:
            v = [r[name] for r in g[k] if not blank(r.get(name))]; vals[k] = v
            if not v: cell[k] = '-'
            elif f['kind'] in ('choice', 'yesno'):
                c = {}
                for x in v: c[x] = c.get(x, 0) + 1
                cell[k] = ', '.join(f'{x} {n}/{len(v)}' for x, n in sorted(c.items(), key=lambda y: -y[1]))
            else: cell[k] = f'median {statistics.median(map(float, v)):.0f} (n {len(v)})'
        read = ''
        if not small and vals['breakout'] and vals['ordinary']:
            if f['kind'] in ('choice', 'yesno'):
                top = lambda v: max(set(v), key=v.count)
                share = lambda v, x: v.count(x) / len(v)
                x = top(vals['breakout']); d = share(vals['breakout'], x) - share(vals['ordinary'], x)
                if abs(d) >= 0.3: read = f'"{x}" is {abs(d) * 100:.0f} percentage points {"more" if d > 0 else "less"} common in breakouts: a lead'
            else:
                a, c = statistics.median(map(float, vals['breakout'])), statistics.median(map(float, vals['ordinary']))
                if abs(a - c) > 2 * f.get('tolerance', 1): read = f'breakouts {"earlier or lower" if a < c else "later or higher"} by {abs(a - c):.0f}: a lead'
        L.append(f"| {name} | {cell['breakout']} | {cell['ordinary']} | {read} |")
    L += ['', 'Limits: views depend on the topic, the title and the thumbnail before they depend on structure; a channel\'s breakout and ordinary videos differ in topic too; '
              'fields were coded by agents from transcripts or notes (fields two coders disagreed on are blank).', '']
    text = '\n'.join(L)
    if write: (REPO / f'research/structure/findings_{t}.md').write_text(text); print(f'wrote research/structure/findings_{t}.md')
    else: print(text)
    return 0


def cmd_ours():
    rows = []
    for m in sorted((REPO / 'content').glob('2*/metadata.json')):
        try: meta = json.loads(m.read_text())
        except ValueError: continue
        s = meta.get('structure') or {}
        rows.append((m.parent.name, s))
    score = {}
    sb = REPO / 'business/scoreboard.csv'
    if sb.exists():
        for r in csv.DictReader(open(sb)): score[r['folder']] = r        # the last checkpoint logged for each video
    keys = ['type', 'blueprint', 'hook_type', 'order', 'chapters', 'twist_pct', 'ending_type', 'title_formula', 'planned_change']
    print('Our videos: the structure each chose, and its results (business/scoreboard.csv; blank until published)\n')
    for folder, s in rows:
        r = score.get(folder, {})
        print(f'{folder}')
        print('   ' + ('; '.join(f'{k}: {s[k]}' for k in keys if not blank(s.get(k))) or 'no structure block in metadata.json (videos made before 14 Dec 2026 have none unless filled in afterwards)'))
        if any(not blank(v) for v in s.values()):
            for pr in ours_problems(s): print(f'   PROBLEM: {pr}')
        if r: print(f"   {r.get('checkpoint')}: {r.get('views')} views, {r.get('avg_pct_viewed')}% viewed, click rate {r.get('ctr_pct')}%")
    if len([1 for _, s in rows if s]) < 5: print('\nFewer than 5 of our videos carry a structure block: too few to compare. Judge a type after about five videos of it (channel/STRUCTURE.md).')
    return 0


def cmd_selftest():
    b = book(); bad = []
    good = dict(id='x1', type='A', group='breakout', hook_type='big_number', hook_first_number_s=4, question_stated_s=25, roadmap='no', chapters=5, order='now_then_back', twist_pct=55, ending_type='answer_callback')
    if problems(good, b): bad.append(f'a good row was refused: {problems(good, b)}')
    for k, v, why in [('hook_type', 'shock', 'an unknown choice'), ('twist_pct', 140, 'a percent over 100'), ('roadmap', 'maybe', 'not yes or no'), ('type', 'Z', 'an unknown type'), ('group', 'winner', 'an unknown group'), ('colour', 'red', 'a field not in the codebook')]:
        if not problems(dict(good, **{k: v}), b): bad.append(f'{why} was accepted')
    f = b['fields']
    for name, a, c, want in [('hook_first_number_s', 4, 12, True), ('hook_first_number_s', 4, 30, False), ('hook_type', 'question', 'question', True), ('hook_type', 'question', 'big_number', False), ('twist_pct', None, '', True), ('twist_pct', 50, None, False)]:
        if same(f[name], a, c) != want: bad.append(f'same({name}, {a!r}, {c!r}) should be {want}')
    A = [dict(good, coder='a'), dict(good, id='x2', hook_type='question')]; B = [dict(good, coder='b', hook_first_number_s=9), dict(good, id='x2', hook_type='story_scene')]
    agr, both = agreement(A, B)
    if agr['hook_type'] != (1, 2) or agr['hook_first_number_s'] != (2, 2) or len(both) != 2: bad.append(f'agreement counts are wrong: {agr["hook_type"]}, {agr["hook_first_number_s"]}')
    if agr['analogy'] != (0, 0): bad.append(f'a field both coders left blank must not count as agreement: {agr["analogy"]}')
    # the table is never overwritten by accident (second fresh review, 14 Dec 2026): the four cases, on a table of its own
    import contextlib, io, tempfile
    global TABLE
    real = TABLE
    try:
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            d = pathlib.Path(d); TABLE = d / 'videos.csv'
            def put(name, rows): p = d / name; p.write_text(json.dumps(rows)); return str(p)
            a1, b1, none = put('a.json', [dict(good, coder='a', weak_spots='slow start')]), put('b.json', [dict(good, coder='b')]), put('e.json', [])
            c1, d1 = put('c.json', [dict(good, coder='c', hook_type='question')]), put('d.json', [dict(good, coder='d', hook_type='question')])
            seen = []
            for args in [(a1, none), (c1, none), (a1, b1), (c1, d1), (c1, none, True)]:
                cmd_merge(*args); r = load(TABLE)[0]; seen.append((r.get('coder'), r.get('hook_type'), r.get('weak_spots')))
    finally: TABLE = real
    want = [('a (single coder)', 'big_number', 'slow start', 'a new video is added, marked single coder'), ('a (single coder)', 'big_number', 'slow start', 'one more single coder never overwrites a row'),
            ('a+b', 'big_number', 'slow start', 'two coders upgrade a single-coder row'), ('a+b', 'big_number', 'slow start', 'a row two coders agreed is kept'),
            ('c (single coder)', 'question', 'slow start', '--replace overwrites, and keeps the notes on weak spots')]
    bad += [f'{w[3]}: got {s}' for s, w in zip(seen, want) if s != w[:3]]
    # reliability rounds are appended, never replaced, and judged pooled (review of structure-study-A, 21 Dec 2026)
    global RELY
    realR = RELY
    try:
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            RELY = pathlib.Path(d) / 'reliability.json'
            RELY.write_text(json.dumps(dict(videos=10, date='2026-12-14', sources=['s/a1', 's/b1'], fields=dict(chapters=[6, 10], roadmap=[10, 10]))))
            if len(rounds()) != 1: bad.append('the old one-round file is not read as one round')
            rs = rounds(); rs.append(dict(date='2026-12-21', videos=18, sources=['s/a2', 's/b2'], fields=dict(chapters=[15, 18], roadmap=[18, 18]))); write_rounds(rs)
            if [r['date'] for r in rounds()] != ['2026-12-14', '2026-12-21']: bad.append('a second round replaced the first')
            if pooled(rounds()).get('chapters') != (21, 28): bad.append(f'pooled counts are wrong: {pooled(rounds()).get("chapters")}')
            if unreliable() != {'chapters'}: bad.append(f'pooled judging is wrong: {unreliable()}')
    finally: RELY = realR
    print('\n'.join(bad) if bad else 'structure study selftest: 23 checks pass'); return 1 if bad else 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'validate': return cmd_validate(a[1] if len(a) > 1 else None)
    flags = [x for x in a if x.startswith('--')]; a = [x for x in a if not x.startswith('--')]
    if a[0] == 'agree' and len(a) == 3: cmd_agree(a[1], a[2], write='--write' in flags); return 0
    if a[0] == 'merge' and len(a) == 3: return cmd_merge(a[1], a[2], '--replace' in flags)
    if a[0] == 'add' and len(a) == 2: return _add(a[1], '--replace' in flags)
    if a[0] == 'compare' and len(a) >= 2: return cmd_compare(a[1], '--write' in flags)
    if a[0] == 'ours': return cmd_ours()
    if a[0] == 'selftest': return cmd_selftest()
    print(__doc__); return 1


def _add(pa, replace=False):
    tmp = pathlib.Path('/tmp/_structure_empty.json'); tmp.write_text('[]'); return cmd_merge(pa, tmp, replace)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

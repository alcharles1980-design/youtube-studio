#!/usr/bin/env python3
"""kb.py: one searchable list of every finding, problem, correction, lesson and design rule, read from the pages that already hold them.
Nothing is kept twice and nothing generated is tracked: each call reads the sources (ops/kb_sources.yaml). No network, no model.

  python3 scripts/kb.py search "cost row lost" [--kind lesson] [--area money] [--since 2026-12-20] [--n 10]
  python3 scripts/kb.py for scripts/review.py [more paths, or a stage or area word]   what to know before touching it
  python3 scripts/kb.py show <id>          python3 scripts/kb.py stats          python3 scripts/kb.py check
  python3 scripts/kb.py index [--top]      every item, one line            python3 scripts/kb.py export [--out FILE]   JSON lines

search, for, show, index and export answer from what can be read and name what could not (exit 2 only when nothing could be read).
stats and check exit 2 on any source or row not read. Ids are the source's own; an id starting h: is a hash of the words and is UNSTABLE.
Not covered: what nobody wrote down, chat and session notes, review reports never saved to the ledger, synonyms; two sources telling
one mistake stay two items unless one names the other's id."""
import collections, csv, fnmatch, hashlib, json, math, os, pathlib, re, signal, subprocess, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_findings as ledger

FIELDS = ['id', 'date', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix', 'held', 'status', 'seen', 'source', 'also']
CONFIG = 'ops/kb_sources.yaml'
LOOKS = re.compile(r'(lesson|learning|flaw|problem|finding|retro|correction)', re.I)
PATHISH = re.compile(r'(?<![\w/.-])((?:\.?[\w.-]+/)+[\w.-]+\.\w+|[\w-]+\.(?:py|sh|yml|yaml|md|jsonl?|csv))')
REF = re.compile(r'\b(PL\d+|i\d{3})\b')


def rec(i, kind, what, source, **kw):
    r = dict.fromkeys(FIELDS, '')
    r.update(id=i, kind=kind, what=' '.join(what.split()), source=source, seen=1, also=[], **kw)
    if not r['files']: r['files'] = ';'.join(dict.fromkeys(PATHISH.findall(r['what'])))
    return r


def sha(text): return hashlib.sha256(' '.join(text.split()).lower().encode()).hexdigest()[:10]


def glob_re(g):
    return re.compile(''.join('(?:.*/)?' if p == '**/' else '.*' if p == '**' else '[^/]*' if p == '*' else re.escape(p)
                              for p in re.split(r'(\*\*/|\*\*|\*)', g)) + r'\Z')


def repo_files(root):
    """Tracked and new (not ignored) files. None when git cannot say."""
    try: r = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard'], cwd=root, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired): return None
    return sorted(set(f for f in r.stdout.split('\0') if f and (pathlib.Path(root) / f).is_file())) if not r.returncode else None


def cells(line):
    """A table row's cells; a pipe inside `code` or written \\| is text."""
    out, cur, code, prev = [], '', False, ''
    for ch in line.strip():
        if ch == '`': code = not code
        if ch == '|' and not code and prev != '\\': out.append(cur); cur = ''
        else: cur += ch
        prev = ch
    if code: return [c.strip() for c in re.split(r'(?<!\\)\|', line.strip())[1:-1]]
    out.append(cur)
    return [c.strip().replace('\\|', '|') for c in out[1:-1]] if cur.strip() == '' else [c.strip() for c in out[1:]]


def table_rows(text, bad, loose=None):
    """-> {header name: cell} for every data row of every table. A header is a row with a |---| line under it, so a blank line inside a table
    never turns a row into a header. A row with another number of cells is named in `bad`; with `loose` (two append-only pages whose old rows
    cannot be edited) its first two cells are still read and it is counted in `loose`; fewer cells at the end only leave fields empty."""
    lines, head = text.splitlines(), None
    sep = lambda l: l.lstrip().startswith('|') and set(l.strip()) <= set('|-: ')
    for n, line in enumerate(lines):
        if not line.lstrip().startswith('|'):
            if line.startswith('#'): head = None
            continue
        if sep(line): continue
        c = cells(line)
        if n + 1 < len(lines) and sep(lines[n + 1]): head = [h.lower() for h in c]; continue
        if head is None: bad.append(f'line {n + 1}: a table row under no header'); continue
        if len(c) == len(head): yield dict(zip(head, c))
        elif loose is None or len(c) < 2: bad.append(f'line {n + 1}: {len(c)} cells where the table has {len(head)}')
        else:
            loose.append(n + 1)
            yield dict(zip(head, c)) if len(c) < len(head) else dict(zip(head[:2], c[:2]))


def pick(row, *names):
    return next((v for n in names for k, v in row.items() if k.startswith(n)), None)


# ---- one reader per source type: (path, text, bad) -> records
def read_inbox(path, text, bad):
    for r in table_rows(text, bad):
        i = r.get('id', '')
        if not re.fullmatch(r'i\d+', i): bad.append(f'a row with no i-number: "{i[:30]}"'); continue
        st = r.get('status/decision', '')
        yield rec(f'in:{i}', 'lesson', r.get('suggestion', ''), path, date=r.get('date', ''), area=r.get('agent', ''), status=st,
                  held='check' if st.startswith('check:') else 'nothing' if st.startswith('open') else 'unknown',
                  cause=r.get('source', ''), recur=r.get('flaw id', '')) | {'seen': int(r['seen']) if r.get('seen', '').isdigit() else 1}


def read_pilot(path, text, bad):
    held = {}
    idx = ROOT_OF[0] / 'evals/LESSONS_INDEX.md'
    if idx.is_file():
        for r in table_rows(idx.read_text(errors='replace'), []): held[r.get('#', '')] = r.get('held by', '')
    loose = []
    LOOSE[path] = loose
    for r in table_rows(text, bad, loose):
        i = r.get('#', '')
        what = pick(r, 'what went', 'what happened')
        if not i.isdigit() or what is None: bad.append(f'a row with no number or no "what" column: "{i[:30]}"'); continue
        h = held.get(i, '')
        yield rec(f'pl:PL{i}', 'lesson', what, path, fix=pick(r, 'guard', 'rule') or '', cause=pick(r, 'found by', 'who') or '',
                  held='check' if h.startswith(('tool', 'test', 'check')) else 'rule' if h else 'unknown', area='video')


def read_flaws(path, text, bad):
    LOOSE[path] = loose = []
    for r in table_rows(text, bad, loose):
        i = r.get('id', '')
        if not re.fullmatch(r'[A-Z]+\d+[a-z]?', i): bad.append(f'a row with no flaw id: "{i[:30]}"'); continue
        yield rec(f'sf:{i}', 'lesson', r.get('flaw', ''), path, fix=pick(r, 'right', 'fix') or '', area='video script and pictures',
                  held='check' if '[auto]' in (pick(r, 'check') or '') else 'rule')


def bullets(text):
    """-> (heading, text) for every top-level "- " bullet, its indented lines joined."""
    head, cur = '', None
    for line in text.splitlines() + ['']:
        if cur is not None and line[:1] in (' ', '\t') and line.strip(): cur += ' ' + line.strip(); continue
        if cur is not None: yield head, cur; cur = None
        if line.startswith('#'): head = line.lstrip('# ')
        elif line.startswith('- '): cur = line[2:]


def bullet(prefix, kind, line, path, area=''):
    m = re.match(r'(\d{4}-\d\d-\d\d)\b[^·]*·?\s*', line)
    tail = re.search(r'_\(([^)]*)\)_', line)
    return rec(f'{prefix}:h:{sha(line)}', kind, line[m.end():] if m else line, path, date=m.group(1) if m else '',
               area=area or (tail.group(1).split(',')[0] if tail else ''))


def read_corrections(path, text, bad):
    for head, line in bullets(text):
        if head.startswith("Albert's exact"): yield bullet('ow', 'owner-words', line, path, 'owner')
        elif head.startswith('What Albert said'): yield bullet('oc', 'owner-correction', line, path, 'owner')
        elif head.startswith('Not from Albert'): yield bullet('mem', 'lesson', line, path)
        else: bad.append(f'a bullet outside the three parts: "{line[:40]}"')


def read_bullets(path, text, bad):
    skill = re.search(r'skills/([^/]+)/', path)
    for _, line in bullets(text): yield bullet('sl' if skill else 'mem', 'lesson', line, path, skill.group(1) if skill else '')


def read_retros(path, text, bad):
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip(): continue
        try:
            d = json.loads(line)
            rid, got = d['id'], [*d.get('gotchas', []), *[d[k] for k in ('gotcha', 'time_lost_on', 'time_lost') if d.get(k)]]
            items = [x if isinstance(x, str) else json.dumps(x) for g in got for x in (g if isinstance(g, list) else [g])]
        except (ValueError, KeyError, TypeError): bad.append(f'line {n} is not a retro (JSON with an id)'); continue
        for k, g in enumerate(items):
            yield rec(f'rt:{rid}:{k}', 'lesson', g, path, date=str(d.get('utc') or d.get('day') or '')[:10], area=d.get('branch', ''), cause=d.get('task', ''))


def read_problems(path, text, bad):
    for r in table_rows(text, bad):
        i = r.get('id', '')
        what = pick(r, 'problem')
        if what is None: continue
        if not re.fullmatch(r'P\d+', i): bad.append(f'a row with no P-number: "{i[:30]}"'); continue
        st, n = (pick(r, 'status') or ''), re.match(r'\d+', pick(r, 'times') or '')
        s = st.upper()
        yield rec(f'pb:{i}', 'process-problem', what, path, date=pick(r, 'first seen') or '', cause=pick(r, 'cause') or '', fix=pick(r, 'fix') or '',
                  status=st, held='tool' if s.startswith(('TOOL', 'VERIFIED')) else 'rule' if s.startswith('RULE') else 'nothing' if s.startswith('OPEN') else 'unknown',
                  area='process') | {'seen': int(n.group()) if n else 1 if not pick(r, 'times') else 3}


def read_ledger(path, text, bad):
    try: rows = ledger.read_file(ROOT_OF[0] / path, ledger.kinds(ROOT_OF[0])[0])
    except Exception as e: bad.append(str(e)); return
    for x in rows:
        if x['record'] != 'finding': continue
        report = x['report'].removesuffix('.md')
        yield rec(f'rf:{report}:{x["id"]}', 'review-finding', x['description'], path, date=x['date'], area=x['change'], files=x['files'],
                  cause=x['kind'], status=x['label'], fix=x['prevention'],
                  held='check' if x['prevention'].startswith('test:') else 'rule' if x['prevention'].startswith('reviewer') else 'unknown')


def read_failures(path, text, bad):
    try:
        for d in yaml.safe_load(text)['failures']:
            yield rec(f'af:{d["id"]}', 'lesson', d['failure'], path, date=str(d.get('date', '')), area=d.get('agent', ''), fix=str(d.get('prevented_by', '')),
                      held='check' if d.get('prevented_by') else 'nothing')
    except (yaml.YAMLError, KeyError, TypeError) as e: bad.append(f'not a list of failures: {type(e).__name__}')


def read_design(path, text, bad):
    try:
        for d in yaml.safe_load(text)['rules']:
            yield rec(f'dr:{d["id"]}', 'design-rule', d['text'], path, area='design', held='rule') | {'seen': len(d['findings']), 'also': list(d['findings'])}
    except (yaml.YAMLError, KeyError, TypeError) as e: bad.append(f'not a list of rules: {type(e).__name__}')


READERS = {n[5:]: f for n, f in globals().items() if n.startswith('read_')}
ROOT_OF = [ROOT]
LOOSE = {}          # path -> line numbers read loosely in the last load()


def load(root=ROOT):
    """-> (records sorted by id, report). report: read {path: items}, problems [..], uncovered [..]."""
    ROOT_OF[0] = root = pathlib.Path(root)
    rep = dict(read={}, problems=[], uncovered=[], loose={})
    LOOSE.clear()
    try: conf = yaml.safe_load((root / CONFIG).read_text())
    except (OSError, yaml.YAMLError) as e: rep['problems'].append(f'{CONFIG} cannot be read ({type(e).__name__}): no source is read'); return [], rep
    files = repo_files(root)
    if files is None:
        rep['problems'].append('git cannot list the files: searched the folders instead')
        files = sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and not {'.git', 'WORK'} & set(p.parts))
    out, taken = {}, set()
    for s in conf['sources']:
        rx = glob_re(s['glob'])
        match = [f for f in files if rx.match(f) and f not in taken]
        if not match and s.get('required'): rep['problems'].append(f'{s["glob"]}: not there, not yet ingested')
        for f in match:
            taken.add(f)
            bad, got = [], []
            try: got = list(READERS[s['type']](f, (root / f).read_text(), bad))
            except (OSError, UnicodeError) as e: bad.append(f'cannot be read ({type(e).__name__})')
            except Exception as e: bad.append(f'the reader failed ({type(e).__name__}: {str(e)[:80]})')
            if not got and not bad and s.get('required'): bad.append('no item found in it')
            if bad: rep['problems'].append(f'{f}: {len(bad)} row(s) or fault(s) not read, e.g. {bad[0][:160]}')
            if got or not bad: rep['read'][f] = len(got)
            for r in got:
                if r['id'] not in out: out[r['id']] = r
                elif out[r['id']]['what'] == r['what']: out[r['id']]['also'].append(f)          # the same words twice: one item
                else: rep['problems'].append(f'{f}: id {r["id"]} is used twice with different words')
    rep['loose'] = {f: len(v) for f, v in LOOSE.items() if v}
    skip = [glob_re(g) for g in conf.get('not_a_source', {})]
    rep['uncovered'] = [f for f in files if LOOKS.search(f) and f not in taken and not f.endswith(('.py', '.sh', '.pyc'))
                        and not f.startswith(('sessions/', 'tests/')) and not any(x.match(f) for x in skip)]
    # a lesson that names exactly one other item (PL104, i002) is another source line of that item, not a second item
    by_ref = {r['id'].split(':', 1)[1]: r for r in out.values() if r['id'].startswith(('pl:', 'in:'))}
    for r in [r for r in out.values() if r['id'].startswith(('mem:', 'sl:', 'rt:'))]:
        named = set(REF.findall(r['what']))
        if len(named) == 1 and named <= set(by_ref):
            by_ref[named.pop()]['also'].append(f'{r["source"]}: {r["what"][:200]}'); del out[r['id']]
    for r in out.values():
        if r['kind'] == 'design-rule':
            missing = [i for i in r['also'] if i not in out]
            if missing: rep['problems'].append(f'{r["source"]}: {r["id"]} names {len(missing)} finding(s) that are not in the ledger, e.g. {missing[0]}')
    return [out[i] for i in sorted(out)], rep


def words(text): return [w[:-1] if len(w) > 3 and w.endswith('s') else w for w in re.findall(r'[a-z0-9_]+', text.lower())]


def search(records, query, n=10):
    """BM25 over every text field; equal scores by id. -> [(score, record)]"""
    docs = [words(' '.join(str(r[k]) for k in ('id', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix'))) for r in records]
    if not docs: return []
    avg = sum(map(len, docs)) / len(docs)
    q = sorted(set(words(query)))
    df = {w: sum(w in set(d) for d in docs) for w in q}
    got = []
    for r, d in zip(records, docs):
        c = collections.Counter(d)
        s = sum(math.log(1 + (len(docs) - df[w] + .5) / (df[w] + .5)) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * len(d) / avg)) for w in q if c[w])
        if s: got.append((round(s, 6), r))
    return sorted(got, key=lambda x: (-x[0], x[1]['id']))[:n]


def line(r, width=150):
    same = re.search(r'  \(same words: [^)]*\)$', r['what'])
    tags = f'{r["kind"]}{", seen " + str(r["seen"]) if r["seen"] > 1 else ""}'
    return f'{r["id"]}  [{tags}]  {r["what"][:width]}' + (same.group(0) if same and len(r['what']) > width else '')


def top(records, n):
    return sorted(records, key=lambda r: (-r['seen'], r['kind'] != 'design-rule', r['id']))[:n]


def head(records, rep):
    s = f'kb: {len(records)} items ({sum(rep["read"].values())} rows read from {len(rep["read"])} files)'
    s += '; NOT READ: ' + ' | '.join(rep['problems']) if rep['problems'] else '; every declared source read'
    n = sum(rep['loose'].values())
    return s + (f'\nkb: {n} rows read loosely (another number of cells than their table: id and text only, or later fields empty): '
                + ', '.join(f'{f} {c}' for f, c in sorted(rep['loose'].items())) if n else '')


def areas(root):
    try: return {k: v for k, v in (yaml.safe_load((pathlib.Path(root) / 'ops/fix_areas.yaml').read_text()) or {}).items()}
    except (OSError, yaml.YAMLError, AttributeError): return None


def about(records, target, amap):
    """Items for a path, a folder, a stage or an area word -> (items, how they were found)."""
    t = target.strip().rstrip('/')
    mine = [a for a, gs in (amap or {}).items() if any(fnmatch.fnmatch(t, g) for g in gs)]
    def hit(r):
        fs = [f for f in r['files'].split(';') if f]
        if any(f == t or f.startswith(t + '/') or t.endswith('/' + f) for f in fs): return 0
        if r['area'].lower() == t.lower() or r['area'] in mine: return 1
        if any(fnmatch.fnmatch(f, g) for a in mine for g in amap[a] for f in fs): return 1
        return None
    rank = lambda r: (hit(r), -r['seen'], 0 if r['status'] == 'REAL' else 1 if r['kind'] == 'process-problem' else 2)
    got = sorted((r for r in records if hit(r) is not None), key=lambda r: r['id'])
    got.sort(key=lambda r: r['date'][:10], reverse=True)          # newest first inside one rank
    return sorted(got, key=rank), f'by file, then by area ({", ".join(mine) or "none holds it"})'


def once(records):
    """The same words from two sources are shown once, naming the others (they stay two items with their own ids)."""
    by = {}
    for r in records: by.setdefault(r['what'].lower(), []).append(r)
    return [dict(g[0], what=g[0]['what'] + ('  (same words: ' + ', '.join(x['id'] for x in g[1:]) + ')' if g[1:] else '')) for g in by.values()]


def stats(records, rep):
    out = ['Items by kind: ' + ', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(r['kind'] for r in records).items())),
           'Held by: ' + ', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(r['held'] or 'unknown' for r in records).items())),
           f'Process problems seen more than once: {sum(r["seen"] > 1 for r in records if r["kind"] == "process-problem")}']
    real = [r for r in records if r['kind'] == 'review-finding' and r['status'] == 'REAL']
    out.append(f'REAL review findings: {len(real)}; the five commonest kinds: ' + ', '.join(f'{k} {v}' for k, v in collections.Counter(r['cause'] for r in real).most_common(5)))
    ruled = {i for r in records if r['kind'] == 'design-rule' for i in r['also']}
    out.append(f'REAL findings under no design rule yet: {sum(r["id"] not in ruled for r in real)}')
    try:
        p = subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('review_stats.py')), '--days', '7'], capture_output=True, text=True, timeout=30)
        got = [l.strip() for l in p.stdout.splitlines() if 'First-pass' in l or 'repeats of a kind' in l]
    except (OSError, subprocess.TimeoutExpired): got = []
    out += [g + ' (last 7 days)' for g in got] or ['First-pass rate: NOT AVAILABLE (scripts/review_stats.py gave nothing)']
    return out


def opt(argv, name, default=''):
    if name not in argv: return default
    i = argv.index(name)
    if i + 1 >= len(argv): sys.exit(f'kb: {name} needs a value')
    v = argv[i + 1]; del argv[i:i + 2]
    return v


def main(argv, root=ROOT):
    argv = list(argv)
    cmd = argv.pop(0) if argv else ''
    if cmd not in ('search', 'for', 'show', 'stats', 'check', 'index', 'export'): print(__doc__); return 2
    kind, area, since, out, num = opt(argv, '--kind'), opt(argv, '--area'), opt(argv, '--since'), opt(argv, '--out'), opt(argv, '--n', '10')
    top_only = '--top' in argv
    if top_only: argv.remove('--top')
    if not num.isdigit() or (since and not re.fullmatch(r'\d{4}-\d\d-\d\d', since)) or any(a.startswith('--') for a in argv):
        print('kb: --n takes a number, --since a date YYYY-MM-DD; unknown options are refused', file=sys.stderr); return 2
    if cmd == 'for':
        def late(*_): print('kb: no answer within 10 s; carry on (advisory only)'); os._exit(0)
        signal.signal(signal.SIGALRM, late); signal.alarm(10)
    records, rep = load(root)
    if not records: print(head(records, rep), file=sys.stderr); print('kb: nothing could be read', file=sys.stderr); return 2
    print(head(records, rep), file=sys.stderr if cmd == 'export' else sys.stdout)
    if cmd == 'check':
        if load(root)[0] != records: rep['problems'].append('two builds differ')
        for f in rep['uncovered']: print(f'WARNING not covered by any source (add it to {CONFIG}, sources or not_a_source): {f}')
        print('check: FAIL' if rep['problems'] else f'check: ok, {len(records)} items, ids unique, two builds equal')
        return 2 if rep['problems'] else 0
    if cmd == 'stats':
        print('\n'.join(stats(records, rep))); return 2 if rep['problems'] else 0
    if cmd == 'export':
        text = ''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in records)
        if not out: sys.stdout.write(text); return 0
        pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(out).write_text(text)
        print(f'wrote {len(records)} items to {out}', file=sys.stderr); return 0
    if cmd == 'index':
        print('# What we have learned (generated by scripts/kb.py index; not tracked until ship B: do not commit a copy)\n\n## Top traps (the 30 seen most)')
        print('\n'.join('- ' + line(r) for r in top(records, 30)))
        if top_only: return 0
        group = None
        for r in sorted(records, key=lambda r: (r['kind'], r['area'], r['id'])):
            if (r['kind'], r['area']) != group: group = (r['kind'], r['area']); print(f'\n## {group[0]}: {group[1] or "no area"}')
            print(f'- {r["id"]} {r["what"][:110]}')
        return 0
    keep = [r for r in records if (not kind or r['kind'] == kind) and (not area or area.lower() in r['area'].lower()) and (not since or r['date'][:10] >= since)]
    if since: print(f'(--since leaves out the {sum(not r["date"] for r in records)} items that carry no date)')
    if cmd == 'search':
        got = once([r for _, r in search(keep, ' '.join(argv), 3 * int(num))])[:int(num)]
        print('\n'.join(map(line, got)) if got else f'no item holds these words (searched {len(keep)} items; synonyms are not matched)')
        return 0
    if cmd == 'show':
        r = next((r for r in records if r['id'] in argv), None)
        if not r: print(f'no item {argv} among {len(records)}'); return 0
        for k in FIELDS:
            if r[k]: print(f'{k}: ' + ('\n  '.join(map(str, r[k])) if k == 'also' else str(r[k])))
        if ':h:' in r['id']: print('(unstable id: changes if the words are edited; never store it as a reference)')
        return 0
    amap = areas(root)
    if amap is None: print('(ops/fix_areas.yaml cannot be read: no matching by area)')
    for t in argv or ['']:
        got, how = about(keep, t, amap)
        got = once(got)
        if t and got:
            print(f'\n{t}: {len(got)} item(s), {how}')
            print('\n'.join('- ' + line(r) for r in got[:int(num)]))
            if len(got) > int(num): print(f'  ... {len(got) - int(num)} more: --n {len(got)}')
        else:
            kinds = collections.Counter(r['cause'] for r in records if r['kind'] == 'review-finding' and r['status'] == 'REAL')
            print(f'\n{t or "(no target)"}: nothing names it. The three commonest review-finding kinds overall: ' + ', '.join(f'{k} {v}' for k, v in kinds.most_common(3)))
            print('The traps seen most:\n' + '\n'.join('- ' + line(r) for r in top(keep, 5)))
    return 0


if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except BrokenPipeError: os._exit(0)

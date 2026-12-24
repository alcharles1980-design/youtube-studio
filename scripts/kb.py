#!/usr/bin/env python3
"""kb.py: one searchable list of every finding, problem, correction, lesson and design rule, read from the pages that already hold them.
Nothing is kept twice and nothing generated is tracked: each call reads the sources (ops/kb_sources.yaml). No network, no model.

  python3 scripts/kb.py search "cost row lost" [--kind lesson] [--area money] [--since 2026-12-20] [--n 10]
  python3 scripts/kb.py for scripts/review.py [more paths, or a stage or area word]   what to know before touching it
  python3 scripts/kb.py show <id>          python3 scripts/kb.py stats          python3 scripts/kb.py check
  python3 scripts/kb.py index [--top]      every item, one line            python3 scripts/kb.py export [--out FILE]   JSON lines

search, for, show, index and export answer from what can be read and name what could not (exit 2 only when nothing could be read).
stats and check exit 2 on any source or row not read. Ids are the source's own; an id starting h: is a hash of the words and is UNSTABLE.
Not covered: what nobody wrote down, chat and session notes, review reports never saved to the ledger, meaning (words and the sayings of
ops/kb_synonyms.yaml are matched); two sources telling one mistake stay two items unless one names the other's id."""
import collections, csv, fnmatch, hashlib, json, math, os, pathlib, re, signal, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
try:
    import yaml
    import review_findings as ledger
    import clock
except Exception as e:          # advisory tool: one line, never a traceback in a session start
    if __name__ != '__main__': raise
    print(f'kb: NOT AVAILABLE ({type(e).__name__}: {str(e).splitlines()[0] if str(e) else ""}); carry on. Needs: pip install -r requirements-agent-team.txt'); sys.exit(2)

read_yaml = ledger.read_yaml          # refuses a key written twice

FIELDS = ['id', 'date', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix', 'held', 'status', 'seen', 'source', 'also']
CONFIG, SYNONYMS, QUERY_LOG = 'ops/kb_sources.yaml', 'ops/kb_synonyms.yaml', 'WORK/kb/queries.log'
LOOKS = re.compile(r'(lesson|learning|flaw|problem|finding|retro|correction|error|bug|mistake|gotcha)', re.I)
PATHISH = re.compile(r'(?<![\w/.-])((?:\.?[\w.-]+/)+[\w.-]+\.\w+|[\w-]+\.(?:py|sh|yml|yaml|md|jsonl?|csv))')
ENDS = re.compile(r'^(PL\d+)\b|\((?:coach inbox )?(PL\d+|i\d{3})(?:, fixed)?\)\s*(?:_\([^)]*\)_)?\s*$')


def rec(i, kind, what, source, **kw):
    r = dict.fromkeys(FIELDS, '')
    r.update(id=i, kind=kind, what=' '.join(what.split()), source=source, seen=1, also=[], **kw)
    if not r['files']: r['files'] = ';'.join(dict.fromkeys(PATHISH.findall(f"{r['what']} {r['fix']} {r['cause'] + ' ' + r['status'] if kind != 'review-finding' else ''}")))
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


def bars(line):
    """How many cell bars a line holds; a pipe inside `code` or written \\| is text."""
    n, code, prev = 0, False, ''
    for ch in line:
        if ch == '`': code = not code
        elif ch == '|' and not code and prev != '\\': n += 1
        prev = ch
    return n


def table_rows(text, bad, loose=None):
    """-> {header name: cell} for every data row of every table. A header is a row with a |---| line under it, so a blank line inside a table
    never turns a row into a header. A row with another number of cells is named in `bad`; with `loose` (two append-only pages whose old rows
    cannot be edited) its first two cells are still read and it is counted in `loose`; fewer cells at the end only leave fields empty."""
    lines, head = text.splitlines(), None
    sep = lambda l: l.lstrip().startswith('|') and set(l.strip()) <= set('|-: ')
    for n, line in enumerate(lines):
        if not line.lstrip().startswith('|'):
            if line.startswith('#'): head = None
            elif head is not None and line.strip() and ((line.rstrip().endswith('|') and n and lines[n - 1].lstrip().startswith('|')) or bars(line) >= len(head) - 1):
                bad.append(f'line {n + 1}: looks like a table row without its first bar')
            continue
        if sep(line): continue
        c = cells(line)
        if n + 1 < len(lines) and sep(lines[n + 1]): head = [h.lower() for h in c]; continue
        if head is None: bad.append(f'line {n + 1}: a table row under no header'); continue
        if len(c) == len(head): yield dict(zip(head, c))
        elif loose is None or len(c) < 2: bad.append(f'line {n + 1}: {len(c)} cells where the table has {len(head)}')
        else:
            loose.append((n + 1, c[0]))
            yield dict(zip(head, c)) if len(c) < len(head) else dict(zip(head[:2], c[:2])) | {'~loose': True}


def need(row, bad, *wanted):
    """A column the reader takes from a table that is not there (renamed, dropped) is named once, never read as empty. "a|b" = either."""
    if row.get('~loose'): return          # an over-long row gives its first two cells only, and is counted as loose
    for w in wanted:
        if pick(row, *w.split('|')) is None:
            msg = f'a table has no "{w}" column (it has: {", ".join(row)[:80]})'
            if msg not in bad: bad.append(msg)


def known(row, bad, *names):
    """A column the reader takes nothing from is named once: a renamed column is otherwise read as empty."""
    if row.get('~loose'): return
    for k in row:
        if not any(k.startswith(n) for n in names):
            msg = f'a table has a column the reader does not know: "{k[:40]}" (renamed? its cells are not read)'
            if msg not in bad: bad.append(msg)


def pick(row, *names):
    return next((v for n in names for k, v in row.items() if k.startswith(n)), None)


# ---- one reader per source type: (path, text, bad) -> records
def read_inbox(path, text, bad):
    for r in table_rows(text, bad):
        need(r, bad, 'id', 'date', 'source', 'agent', 'suggestion', 'status')
        known(r, bad, 'id', 'date', 'source', 'agent', 'suggestion', 'flaw id', 'seen', 'status', 'due')
        i = r.get('id', '')
        if not re.fullmatch(r'i\d+', i): bad.append(f'a row with no i-number: "{i[:30]}"'); continue
        st = pick(r, 'status') or ''
        yield rec(f'in:{i}', 'lesson', r.get('suggestion', ''), path, date=r.get('date', ''), area=r.get('agent', ''), status=st,
                  held='check' if st.startswith('check:') else 'nothing' if st.startswith('open') else 'unknown',
                  cause=r.get('source', ''), recur=r.get('flaw id', '')) | {'seen': int(r['seen']) if r.get('seen', '').isdigit() else 1}


def read_pilot(path, text, bad):
    held = {}
    idx = ROOT_OF[0] / 'evals/LESSONS_INDEX.md'
    if not idx.is_file(): bad.append('evals/LESSONS_INDEX.md is not there: what holds each pilot lesson is not known')
    else:
        index = idx.read_text(errors='replace')
        held = {r['#']: r['held by'] for r in table_rows(index, []) if '#' in r and 'held by' in r}
        if not held or '\n<<<<<<< ' in '\n' + index: bad.append('evals/LESSONS_INDEX.md holds no table of "#" and "held by" rows, or a merge conflict: what holds each pilot lesson is not known')
    loose = []
    LOOSE[path] = loose
    for r in table_rows(text, bad, loose):
        need(r, bad, '#', 'what went|what happened', 'guard|rule', 'found by|who')
        known(r, bad, '#', 'what went', 'what happened', 'guard', 'rule', 'found by', 'who', 'kind', 'how')
        i = r.get('#', '')
        what = pick(r, 'what went', 'what happened')
        if not i.isdigit() or what is None: bad.append(f'a row with no number or no "what" column: "{i[:30]}"'); continue
        h = held.get(i, '')
        yield rec(f'pl:PL{i}', 'lesson', what, path, fix=pick(r, 'guard', 'rule') or '', cause=pick(r, 'found by', 'who') or '',
                  held='check' if h.startswith(('tool', 'test', 'check')) else 'rule' if h else 'unknown', area='video')
    for _, line in bullets(text): yield bullet('pl', 'lesson', line, path, 'video')          # the lessons and the row notes written under the tables


def read_flaws(path, text, bad):
    LOOSE[path] = loose = []
    for r in table_rows(text, bad, loose):
        need(r, bad, 'id', 'flaw')
        known(r, bad, 'id', 'flaw', 'wrong', 'example', 'right', 'fix', 'check')
        i = r.get('id', '')
        if not re.fullmatch(r'[A-Z]+\d+[a-z]?', i): bad.append(f'a row with no flaw id: "{i[:30]}"'); continue
        yield rec(f'sf:{i}', 'lesson', r.get('flaw', ''), path, recur=pick(r, 'wrong', 'example') or '', fix=pick(r, 'right', 'fix') or '', area='video script and pictures',
                  held='check' if '[auto]' in (pick(r, 'check') or '') else 'rule' if pick(r, 'check') is not None else 'unknown')
    for _, line in bullets(text): yield bullet('sf', 'lesson', line, path, 'video script and pictures')


def bullets(text, stray=None):
    """-> (heading, text) for every top-level "- " bullet, its indented lines joined."""
    head, cur, begun = '', None, False
    for line in text.splitlines() + ['']:
        if cur is not None and line[:1] in (' ', '\t') and line.strip(): cur += ' ' + line.strip(); continue
        if cur is not None: yield head, cur; cur = None
        other = re.match(r'\s{0,1}(\*|\+|\d+[.)]) ', line)
        if stray is not None and (begun or other) and line.strip() and not line.startswith(('#', '- ', '<!--', '---')): stray.append(f'a line outside any "- " bullet: "{line.strip()[:60]}"')
        if line.startswith('#'): head = line.lstrip('# ')
        elif line.startswith('- '): cur, begun = line[2:], True


def bullet(prefix, kind, line, path, area=''):
    m = re.match(r'(?:\[[ xX]\] )?(\d{4}-\d\d-\d\d)\b\s*[·:]?\s*', line)
    tail = re.search(r'_\(([^)]*)\)_', line)
    return rec(f'{prefix}:h:{sha(line)}', kind, line[m.end():] if m else line, path, date=m.group(1) if m else '',
               area=area or (tail.group(1).split(',')[0] if tail else ''))


def read_corrections(path, text, bad):
    for head, line in bullets(text, bad):
        if head.startswith("Albert's exact"): yield bullet('ow', 'owner-words', line, path, 'owner')
        elif head.startswith('What Albert said'): yield bullet('oc', 'owner-correction', line, path, 'owner')
        elif head.startswith('Not from Albert'): yield bullet('mem', 'lesson', line, path)
        else: bad.append(f'a bullet outside the three parts: "{line[:40]}"')


def read_bullets(path, text, bad):
    skill = re.search(r'skills/([^/]+)/', path)
    for _, line in bullets(text, bad): yield bullet('sl' if skill else 'mem', 'lesson', line, path, skill.group(1) if skill else '')


def read_retros(path, text, bad):
    if not text.strip(): bad.append('holds no retro line (an empty file)')
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip(): continue
        try:
            d = json.loads(line)
            gs = d.get('gotchas') or []
            if isinstance(gs, dict): gs = list(gs.values())          # a mapping's words are its values
            rid, got = d['id'], [*([gs] if isinstance(gs, str) else gs), *[d[k] for k in ('gotcha', 'time_lost_on', 'time_lost') if d.get(k)]]
            items = [x if isinstance(x, str) else json.dumps(x) for g in got for x in (g if isinstance(g, list) else [g])]
        except (ValueError, KeyError, TypeError): bad.append(f'line {n} is not a retro (JSON with an id)'); continue
        for k, g in enumerate(items):
            yield rec(f'rt:{rid}:{k}', 'lesson', g, path, date=str(d.get('utc') or d.get('day') or '')[:10], area=d.get('branch', ''), cause=d.get('task', ''))


def register_date(said):
    """"24 Dec 03:17" -> 2026-12-24. The register began in December 2026 and writes no year; any other spelling has no date (--since counts it)."""
    m = re.search(r'\b([0-3]?\d) Dec\b', said)
    return f'2026-12-{int(m[1]):02d}' if m else ''


def read_problems(path, text, bad):
    for r in table_rows(text, bad):
        i = r.get('id', '')
        what = pick(r, 'problem')
        if what is None:
            if 'id' in r: need(r, bad, 'problem')          # a table with an id column is meant to be the register
            continue
        need(r, bad, 'id', 'cause', 'fix', 'status', 'times')
        known(r, bad, 'id', 'first seen', 'problem', 'cause', 'fix', 'status', 'times')
        if not re.fullmatch(r'P\d+', i): bad.append(f'a row with no P-number: "{i[:30]}"'); continue
        st, times = pick(r, 'status') or '', pick(r, 'times') or ''
        n = re.match(r'\d+', times)
        s = st.upper()
        yield rec(f'pb:{i}', 'process-problem', what, path, date=register_date(pick(r, 'first seen') or ''), cause=pick(r, 'cause') or '', fix=pick(r, 'fix') or '',
                  status=st, held='tool' if s.startswith(('TOOL', 'VERIFIED')) else 'rule' if s.startswith('RULE') else 'nothing' if s.startswith('OPEN') else 'unknown',
                  area='process', recur=f'times: {times}' if times and not n else '') | {'seen': int(n.group()) if n else 2 if times else 1}          # "many", "several": more than once, no number is made up


def read_ledger(path, text, bad):
    try: rows = ledger.read_file(ROOT_OF[0] / path, ledger.kinds(ROOT_OF[0])[0])
    except Exception as e: bad.append(str(e)); return
    for x in rows:
        if x['record'] != 'finding': continue
        report = x['report'].removesuffix('.md')
        yield rec(f'rf:{report}:{x["id"]}', 'review-finding', x['description'], path, date=x['date'], area=x['change'], files=x['files'],
                  cause=x['kind'], status=x['label'], fix=x['prevention'],
                  held='check' if x['prevention'].startswith('test:') else 'rule' if x['prevention'].startswith('reviewer') else 'unknown')


def only_key(doc, key, bad):
    more = [str(k) for k in doc if k != key] if isinstance(doc, dict) else []
    if more: bad.append(f'a top key the reader does not know: "{more[0][:40]}" (what stands under it is not read)')


def read_failures(path, text, bad):
    try:
        doc = read_yaml(text)
        only_key(doc, 'failures', bad)
        for d in doc['failures']:
            if not all(isinstance(d[k], str) for k in ('id', 'failure')): raise TypeError('id and failure are words')      # true or nothing would be read as the words True, None
            yield rec(f'af:{d["id"]}', 'lesson', d['failure'], path, date=str(d.get('date', '')), area=d.get('agent', ''), fix=str(d.get('prevented_by', '')),
                      held='check' if d.get('prevented_by') else 'nothing')
    except (yaml.YAMLError, KeyError, TypeError) as e: bad.append(f'not a list of failures: {type(e).__name__}')


def read_design(path, text, bad):
    try:
        doc = read_yaml(text)
        only_key(doc, 'rules', bad)
        for d in doc['rules']:
            if not isinstance(d['findings'], list) or not all(isinstance(x, str) for x in [d['id'], d['text'], *d['findings']]): raise TypeError('id and text are words, findings a list of ids')      # one word would be read letter by letter; a list inside it stopped every command
            yield rec(f'dr:{d["id"]}', 'design-rule', d['text'], path, area='design', held='rule') | {'seen': len(d['findings']), 'also': list(d['findings'])}
    except (yaml.YAMLError, KeyError, TypeError) as e: bad.append(f'not a list of rules: {type(e).__name__}')


READERS = {n[5:]: f for n, f in globals().items() if n.startswith('read_')}
ROOT_OF = [ROOT]
MORE = 'full text and fix: kb.py show <id>'
LIMIT = 10          # seconds `for` may take before it gives up
LOOSE = {}          # path -> (line number, id) of the rows read loosely in the last load()


def conf_fault(conf):
    """Why ops/kb_sources.yaml cannot be used, or '' when every part of it can."""
    if not isinstance(conf, dict) or not isinstance(conf.get('sources'), list) or not conf['sources']: return 'holds no list of sources'
    if set(conf) - {'sources', 'not_a_source'}: return f'has a top key the reader does not know: "{sorted(map(str, set(conf) - {"sources", "not_a_source"}))[0]}"'
    for s in conf['sources']:
        if not isinstance(s, dict) or not isinstance(s.get('glob'), str) or s.get('type') not in READERS or not isinstance(s.get('loose', []), list): return f'has a source that is not {{type: one of {", ".join(READERS)}; glob: text}}: {str(s)[:60]}'
    skip = conf.get('not_a_source') or {}
    return '' if isinstance(skip, dict) and all(isinstance(g, str) for g in skip) else 'has a not_a_source that is not a list of "pattern": why'


def same_item(a, b):
    """Every field but where it was read. A bullet (h: id) takes its area from the skill it sits in, so two skills may hold one line."""
    skip = {'source', 'also'} | ({'area', 'files'} if ':h:' in b['id'] else set())
    return all(a[k] == b[k] for k in FIELDS if k not in skip) and (b['kind'] != 'design-rule' or a['also'] == b['also'])


def load(root=ROOT):
    """-> (records sorted by id, report). report: read {path: items}, problems [..], uncovered [..]."""
    ROOT_OF[0] = root = pathlib.Path(root)
    rep = dict(read={}, problems=[], uncovered=[], loose={})
    LOOSE.clear()
    try: conf = read_yaml((root / CONFIG).read_text())
    except (OSError, UnicodeError, yaml.YAMLError) as e: rep['problems'].append(f'{CONFIG} cannot be read ({type(e).__name__}): no source is read'); return [], rep
    if conf_fault(conf): rep['problems'].append(f'{CONFIG} {conf_fault(conf)}: no source is read'); return [], rep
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
            try:
                text = (root / f).read_text()
                bad += [f'line {n}: a merge conflict marker' for n, l in enumerate(text.splitlines(), 1) if l.startswith(('<<<<<<< ', '>>>>>>> '))]
                got = list(READERS[s['type']](f, text, bad))
            except (OSError, UnicodeError) as e: bad.append(f'cannot be read ({type(e).__name__})')
            except Exception as e: bad.append(f'the reader failed ({type(e).__name__}: {str(e)[:80]})')
            new = [n for n, i in LOOSE.get(f, []) if i not in map(str, s.get('loose', []))]
            if new: bad.append(f'{len(new)} row(s) read loosely that are not in the known list (line {", ".join(map(str, new[:5]))}): another number of cells than the table; write a pipe inside a cell as \\|')
            empty = [r for r in got if not r['what']]
            if empty: bad.append(f'{len(empty)} item(s) with no text, e.g. {empty[0]["id"]}')
            if not got and not bad and s['type'] != 'retros': bad.append('no item found in it')
            if bad: rep['problems'].append(f'{f}: {len(bad)} row(s) or fault(s) not read, e.g. {bad[0][:160]}')
            if got or not bad: rep['read'][f] = len(got)
            for r in got:
                if r['id'] not in out: out[r['id']] = r
                elif same_item(out[r['id']], r): out[r['id']]['also'].append(f)          # the same item twice: one item
                else: rep['problems'].append(f'{f}: id {r["id"]} is used twice with different words or fields')
    rep['loose'] = {f: len(v) for f, v in LOOSE.items() if v}
    skip = [glob_re(g) for g in conf.get('not_a_source') or {}]
    rep['uncovered'] = [f for f in files if LOOKS.search(f) and f not in taken and not f.endswith(('.py', '.sh', '.pyc'))
                        and not f.startswith(('sessions/', 'tests/')) and not any(x.match(f) for x in skip)]
    # a lesson that names exactly one other item (a pilot lesson or inbox id) is another source line of that item, not a second item
    by_ref = {r['id'].split(':', 1)[1]: r for r in out.values() if r['id'].startswith(('pl:', 'in:'))}
    for r in [r for r in out.values() if r['id'].startswith(('mem:', 'sl:', 'rt:'))]:
        tag = ENDS.search(r['what'])          # only a bullet that is ABOUT the item: its id in brackets at the end, or first
        named = {next(g for g in tag.groups() if g)} if tag else set()
        if named and named <= set(by_ref):
            by_ref[named.pop()]['also'].append(f'{r["source"]}: {r["what"]}'); del out[r['id']]
    for r in out.values():
        if r['kind'] == 'design-rule':
            missing = [i for i in r['also'] if i not in out]
            if missing: rep['problems'].append(f'{r["source"]}: {r["id"]} names {len(missing)} finding(s) that are not in the ledger, e.g. {missing[0]}')
    return [out[i] for i in sorted(out)], rep


def stem(w):
    """One form for clone / cloned / cloning, bill / billing, merge / merging."""
    if len(w) > 3 and w.endswith('s') and not w.endswith('ss'): w = w[:-1]
    for end in ('ing', 'ed'):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[:-len(end)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in 'lsz': w = w[:-1]
            break
    return w[:-1] if len(w) > 3 and w.endswith('e') else w


STOP = frozenset('a an and are as at by for in is it its of on or the to was'.split())          # words every page holds: they rank nothing


def words(text): return [stem(w) for w in re.findall(r'[a-z0-9_]+', text.lower()) if w not in STOP]


def synonyms(root):
    """-> [[phrase as stems]] per group of ops/kb_synonyms.yaml; None when it cannot be read."""
    try:
        doc = read_yaml((pathlib.Path(root) / SYNONYMS).read_text())
        if set(doc) != {'groups'} or not isinstance(doc['groups'], list) or not all(isinstance(g, list) and all(isinstance(p, str) for p in g) for g in doc['groups']): return None      # a word where a list belongs would be read letter by letter
        return [[words(p) for p in g] for g in doc['groups']]
    except (OSError, UnicodeError, yaml.YAMLError, KeyError, TypeError, AttributeError): return None


SYNONYM = .8          # a synonym's weight beside the word asked for (1.0)
CURATED, PRIOR = ('pl', 'dr', 'pb', 'sf', 'af'), 1.5          # pages written to be the statement of a lesson, against its raw copies


def concepts(q, groups):
    """-> [{word: weight}], one per word asked for: the word, and the words of every synonym group one of whose phrases it is part of."""
    said, out = ' ' + ' '.join(q) + ' ', []
    for w in dict.fromkeys(q):
        c = {x: SYNONYM for g in groups or [] if any(p and w in p and f' {" ".join(p)} ' in said for p in g) for p in g for x in p}
        c[w] = 1.0
        out.append(c)
    return out


SAYING = 1.5          # a saying of the query ("double charge") found as a saying of the same group in an item ("pay twice")


def sayings(q, groups):
    """The two-or-more-word phrases of every synonym group one of whose such phrases stands in the query, as " stem stem "."""
    said = f' {" ".join(q)} '
    hit = [[f' {" ".join(p)} ' for p in g if len(p) > 1] for g in groups or []]
    return [p for g in hit if any(x in said for x in g) for p in g]


def text_of(r):
    return ' '.join([*(str(r[k]) for k in ('id', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix')), *(r['also'] if r['kind'] != 'design-rule' else [])])


def search(records, query, n=10, groups=None):
    """BM25 over every text field, the item's own words ("what") counted twice. Each word asked for counts once, by its best match (itself, or
    a synonym), an item holding more of the words asked for ranks higher, and a curated page over a raw line; equal scores by id.
    -> [(score, record)]"""
    docs = [words(text_of(r)) + words(r['what']) for r in records]
    if not docs: return []
    avg = sum(map(len, docs)) / len(docs)
    asked, says = concepts(words(query), groups), sayings(words(query), groups)
    sets = [set(d) for d in docs]
    df = {w: sum(w in d for d in sets) for c in asked for w in c}
    got = []
    for r, d in zip(records, docs):
        c = collections.Counter(d)
        each = [max((k * math.log(1 + (len(docs) - df[w] + .5) / (df[w] + .5)) * c[w] * 2.2 / (c[w] + 1.2 * (.5 + .5 * len(d) / avg)) for w, k in sorted(one.items()) if c[w]), default=0) for one in asked]
        if not any(each): continue
        boost = (PRIOR if r['id'].split(':')[0] in CURATED else 1) * (SAYING if says and any(x in f' {" ".join(d)} ' for x in says) else 1)
        got.append((round(sum(each) * (sum(map(bool, each)) / len(each)) ** .5 * boost, 6), r))
    return sorted(got, key=lambda x: (-x[0], x[1]['id']))[:n]


def nowhere(records, query):
    """The words asked for that no item holds."""
    held = set().union(*(set(words(text_of(r))) for r in records)) if records else set()
    return [w for w in dict.fromkeys(re.findall(r'[a-z0-9_]+', query.lower())) if w not in STOP and stem(w) not in held]


def log_query(root, query, got):
    """One line per search in an untracked file: what still fails there decides whether a meaning-based search is worth building."""
    try:
        f = pathlib.Path(root) / QUERY_LOG; f.parent.mkdir(parents=True, exist_ok=True)
        with open(f, 'a') as h: h.write(json.dumps(dict(day=clock.today().isoformat(), query=query, top=got[0]['id'] if got else '', found=len(got))) + '\n')
    except OSError as e: print(f'(the query log was not written: {type(e).__name__})')


def line(r, width=150):
    tags = f'{r["kind"]}{", seen " + str(r["seen"]) if r["seen"] > 1 else ""}{", " + r["status"].split(":")[0].upper() if r["status"].startswith(("dropped", "duplicate")) else ""}'
    like = r.get('like') or []
    return (f'{r["id"]}  [{tags}]  {r["what"][:width]}' + ('...' if len(r['what']) > width else '')
            + (f'  (and {len(like)} like it: {", ".join(like[:2])}{"..." if len(like) > 2 else ""})' if like else ''))


def top(records, n):
    return sorted((r for r in records if r['seen'] > 1), key=lambda r: (-r['seen'], r['kind'] != 'design-rule', r['id']))[:n]


def head(records, rep):
    s = f'kb: {len(records)} items ({sum(rep["read"].values())} rows read from {len(rep["read"])} files)'
    s += '; NOT READ: ' + ' | '.join(rep['problems']) if rep['problems'] else '; every declared source read'
    n = sum(rep['loose'].values())
    return s + (f'\nkb: {n} rows read loosely (another number of cells than their table: id and text only, or later fields empty): '
                + ', '.join(f'{f} {c}' for f, c in sorted(rep['loose'].items())) if n else '')


def areas(root):
    try: got = {k: v or [] for k, v in (read_yaml((pathlib.Path(root) / 'ops/fix_areas.yaml').read_text()) or {}).items()}
    except (OSError, UnicodeError, yaml.YAMLError, AttributeError): return None
    return got if got and all(isinstance(v, list) and all(isinstance(g, str) for g in v) for v in got.values()) else None


def full_names(root):
    """-> {bare file name: path}, for the names only one file of the repo has."""
    by = collections.defaultdict(list)
    for f in repo_files(root) or []: by[f.rsplit('/', 1)[-1]].append(f)
    return {n: v[0] for n, v in by.items() if len(v) == 1}


def about(records, target, amap):
    """Items for a path, a folder, a stage or an area word -> (items, how they were found)."""
    t = target.strip().rstrip('/')
    t = t.removeprefix('./').removeprefix(str(ROOT_OF[0]) + '/')
    mine = [a for a, gs in (amap or {}).items() if a == t.lower() or any(fnmatch.fnmatch(t, g) for g in gs or [])]
    full = full_names(ROOT_OF[0])
    def hit(r):
        fs = [full.get(f, f) for f in r['files'].split(';') if f]
        if any(f == t or f.startswith(t + '/') or t.endswith('/' + f) or ('/' not in t and f.rsplit('/', 1)[-1] == t) for f in fs): return 0
        if r['area'].lower() == t.lower() or t.lower() in re.split(r'[^a-z0-9]+', r['area'].lower()) or r['area'] in mine: return 1
        if any(fnmatch.fnmatch(f, g) for a in mine for g in amap[a] for f in fs): return 1
        return None
    rank = lambda r: (hit(r), -r['seen'], 0 if r['status'] == 'REAL' else 1 if r['kind'] == 'process-problem' else 2)
    got = sorted((r for r in records if hit(r) is not None), key=lambda r: r['id'])
    got.sort(key=lambda r: r['date'][:10], reverse=True)          # newest first inside one rank
    return sorted(got, key=rank), f'by file, then by area ({", ".join(mine) or "none holds it"})'


def once(records):
    """Copies that differ only in their "_(branch, model)_" tail are shown once, "and N like it" (they stay separate items with their own ids)."""
    by = {}
    for r in records: by.setdefault(re.sub(r'\s*_\([^)]*\)_\s*$', '', r['what']).lower(), []).append(r)
    return [dict(g[0], like=[x['id'] for x in g[1:]]) if g[1:] else g[0] for g in by.values()]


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
    if not (num.isdigit() and len(num) <= 6) or (since and not re.fullmatch(r'\d{4}-\d\d-\d\d', since)) or any(a.startswith('--') for a in argv):
        print('kb: --n takes a whole number of at most 6 digits, --since a date YYYY-MM-DD; unknown options are refused', file=sys.stderr); return 2
    if cmd == 'for':
        def late(*_): print(f'kb: no answer within {LIMIT} s; carry on (advisory only)', flush=True); os._exit(0)
        signal.signal(signal.SIGALRM, late); signal.alarm(LIMIT)
    records, rep = load(root)
    kinds_held = sorted({r['kind'] for r in records})
    if records and kind and kind not in kinds_held: print(f'kb: no kind "{kind}"; the kinds: {", ".join(kinds_held)}', file=sys.stderr); return 2
    if records and area and not any(area.lower() in r['area'].lower() for r in records): print(f'kb: no item has "{area}" in its area (nothing is searched by that; try `for {area}`)', file=sys.stderr); return 2
    if not records: print(head(records, rep), file=sys.stderr); print('kb: nothing could be read', file=sys.stderr); return 2
    print(head(records, rep), file=sys.stderr if cmd == 'export' else sys.stdout)
    if cmd == 'check':
        if load(root)[0] != records: rep['problems'].append('two builds differ')
        if rep['uncovered']: rep['problems'].append(f'{len(rep["uncovered"])} lessons-like file(s) that no source covers')
        if areas(root) is None: rep['problems'].append('ops/fix_areas.yaml cannot be read'); print('ops/fix_areas.yaml cannot be read: `for` matches nothing by area')
        if synonyms(root) is None: rep['problems'].append(f'{SYNONYMS} cannot be read'); print(f'{SYNONYMS} cannot be read (every entry is text; quote words like "yes")')
        for f in rep['uncovered']: print(f'WARNING not covered by any source (add it to {CONFIG}, sources or not_a_source): {f}')
        print('check: FAIL' if rep['problems'] else f'check: ok, {len(records)} items, ids unique, two builds equal')
        return 2 if rep['problems'] else 0
    if cmd == 'stats':
        print('\n'.join(stats(records, rep))); return 2 if rep['problems'] else 0
    if cmd == 'export':
        text = ''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in records)
        if not out: sys.stdout.write(text); return 0
        try: pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(out).write_text(text)
        except OSError as e: print(f'kb: cannot write {out} ({type(e).__name__}: {e.strerror}): the export was not written', file=sys.stderr); return 2      # a folder, or a path under a file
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
        query, groups = ' '.join(argv), synonyms(root)
        if groups is None: print(f'({SYNONYMS} cannot be read: no synonyms are used)')
        got = once([r for _, r in search(keep, query, 3 * int(num), groups)])[:int(num)]
        missing = nowhere(keep, query)
        if missing: print(f'no item holds the word(s): {", ".join(missing)}')
        log_query(root, query, got)
        print('\n'.join(map(line, got)) + f'\n{MORE}' if got else f'no item holds these words (searched {len(keep)} items; only words and the sayings of {SYNONYMS} are matched)')
        return 0
    if cmd == 'show':
        by = {r['id']: r for r in records}
        for want in argv or ['']:
            r = by.get(want)
            if not r:
                near = [i for i in by if want and (i.split(':', 1)[1] == want or i.endswith(':' + want))]
                print(f'no item {want} among {len(records)}' + (f'; did you mean {", ".join(near[:5])}?' if near else '')); continue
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
            print(f'\n{t or "(no target)"}: no item is filed under it (try: kb.py search "{t}"). The three commonest review-finding kinds overall: ' + ', '.join(f'{k} {v}' for k, v in kinds.most_common(3)))
            print('The traps seen most:\n' + '\n'.join('- ' + line(r) for r in top(keep, 5)))
    print(f'\n{MORE}')
    return 0


if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except BrokenPipeError: os._exit(0)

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

FIELDS = ['id', 'date', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix', 'held', 'status', 'seen', 'source', 'more', 'also']      # more: the cells of the row that are no other field, each under its column's name
CONFIG, SYNONYMS, QUERY_LOG = 'ops/kb_sources.yaml', 'ops/kb_synonyms.yaml', 'WORK/kb/queries.log'
LOOKS = ('lesson', 'learning', 'flaw', 'problem', 'finding', 'retro', 'correction', 'error', 'bug', 'mistake', 'gotcha')
PAGES = ('.md', '.yaml', '.yml', '.jsonl', '.json', '.csv', '.txt')
# The pages the reader must ALWAYS read, each by its own reader. ops/kb_sources.yaml must hold every one of them as a `required: true` line of
# this type and pattern: a line removed, retyped, given to another reader or no longer required is a refusal, not a smaller answer.
CORE = (('ledger', 'ops/review_findings/*.csv'), ('problems', 'learning/PROBLEMS.md'), ('corrections', 'memory/CORRECTIONS.md'), ('inbox', 'evals/INBOX.md'),
        ('pilot', 'channel/PILOT_LESSONS.md'), ('flaws', 'channel/SCRIPT_FLAWS.md'), ('bullets', 'memory/MEMORY.md'), ('bullets', 'memory/ARCHIVE.md'), ('bullets', '**/LEARNINGS.md'),
        ('retros', 'learning/retros/*.json*'), ('failures', 'learning/agent_failures.yaml'), ('design', 'ops/design_rules.yaml'))
LESSON_FOLDERS = ('learning/', 'memory/')          # every text page in them is a source or a named non-source: scripts/learn.py and scripts/retro.py write there


def lesson_like(f):
    """Is this a page that should hold lessons or findings? Any text page under learning/ or memory/; elsewhere one whose NAME holds one of the words
    (or its plural) as a whole word. Never
    a video's own folder (content/, but its audits), a saved review report (docs/reviews/, held by the findings ledger), sessions/ or tests/."""
    name = f.rsplit('/', 1)[-1].lower()
    if not name.endswith(PAGES) or f.startswith(('sessions/', 'tests/', 'docs/reviews/')) or (f.startswith('content/') and '/audits/' not in f): return False
    return f.startswith(LESSON_FOLDERS) or any(w in LOOKS or (w.endswith('s') and w[:-1] in LOOKS) for w in re.split(r'[^a-z]+', name.rsplit('.', 1)[0]))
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


GONE = []          # the files of the last repo_files() that git tracks and the folder no longer has


def repo_files(root):
    """Tracked and new (not ignored) files. None when git cannot say."""
    try: r = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard'], cwd=root, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired): return None
    if r.returncode: return None
    listed = sorted(set(f for f in r.stdout.split('\0') if f))
    GONE[:] = [f for f in listed if not (pathlib.Path(root) / f).is_file()]          # in git's index, not in the folder: deleted and not yet committed
    return [f for f in listed if f not in GONE]


def removed_files(root, globs):
    """-> (the files of these patterns that a commit of this history removed and that are not there now, a note). A file moved to another
    name is not removed. None when git cannot say; a repository with no commit yet has removed nothing. The note says when the history
    here is cut short (a shallow copy), so older removals cannot be seen."""
    run = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True, timeout=20)
    try:
        if run('rev-parse', '-q', '--verify', 'HEAD').returncode: return [], ''
        spec = [f':(glob){g}' for g in globs]
        r = run('log', '-m', '-M', '--diff-filter=D', '--name-only', '--format=', '-z', 'HEAD', '--', *spec)          # -m: also what a merge commit itself removed
        s = run('diff', '--cached', '-M', '--diff-filter=D', '--name-only', '-z', 'HEAD', '--', *spec)          # removed with `git rm`, not yet committed
        if s.returncode: return None, ''
        r.stdout += '\0' + s.stdout
        shallow = run('rev-parse', '--is-shallow-repository').stdout.strip() == 'true'
    except (OSError, subprocess.TimeoutExpired): return None, ''
    if r.returncode: return None, ''
    gone = sorted({f for f in r.stdout.replace('\n', '\0').split('\0') if f and not (pathlib.Path(root) / f).is_file()})
    return gone, 'git history is cut short here (a shallow copy): a source file removed by an older commit cannot be seen' if shallow else ''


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


# ---- THE ONE READING LAYER. SCHEMA declares, per source type, every column (table), key (YAML list, JSON lines) and its type that a reader
# takes. place() is the ONE matcher of a column name, for reading and for the faults alike. A reader below gets only what the layer placed:
# every table of a page is read or named, every column and key is used or named, every value has its type before any command sees it.
NEEDED, MAY = 'needed', 'may be absent'
TEXT, WORDS = (str,), ('words',)          # 'words' = a list whose every entry is text
SAYINGS = ('sayings',)          # one saying, a list of sayings, or a set of named sayings: every one of them text
SCHEMA = {
    'inbox': dict(kind='table', cols={'id': NEEDED, 'date': NEEDED, 'source': NEEDED, 'agent': NEEDED, 'suggestion': NEEDED, 'flaw id': MAY, 'seen': MAY, 'status': NEEDED, 'due': MAY}),
    'pilot': dict(kind='table', cols={'#': NEEDED, 'what': NEEDED, 'found by': NEEDED, 'guard': NEEDED, 'kind': MAY, 'how': MAY},
                  names={'what': ('what went', 'what happened'), 'found by': ('found by', 'who'), 'guard': ('guard', 'rule')}),
    'flaws': dict(kind='table', cols={'id': NEEDED, 'flaw': NEEDED, 'wrong': MAY, 'right': MAY, 'check': MAY}, names={'wrong': ('wrong', 'example'), 'right': ('right', 'fix')}),
    'problems': dict(kind='table', cols={'id': NEEDED, 'first seen': MAY, 'problem': NEEDED, 'cause': NEEDED, 'fix': NEEDED, 'status': NEEDED, 'times': NEEDED}),
    'index': dict(kind='table', cols={'#': NEEDED, 'lesson': MAY, 'held by': NEEDED}, left={'lesson': 'a copy of the pilot page\'s own words, made by scripts/evals.py'}),          # evals/LESSONS_INDEX.md, read beside the pilot page
    'failures': dict(kind='yaml', top='failures', keys={'id': (NEEDED, TEXT), 'agent': (MAY, TEXT), 'date': (MAY, TEXT), 'failure': (NEEDED, TEXT), 'prevented_by': (MAY, TEXT)}),
    'design': dict(kind='yaml', top='rules', keys={'id': (NEEDED, TEXT), 'text': (NEEDED, TEXT), 'findings': (NEEDED, WORDS)}),
    'retros': dict(kind='jsonl', keys={'id': (NEEDED, TEXT), 'utc': (MAY, TEXT), 'day': (MAY, TEXT), 'branch': (MAY, TEXT), 'task': (MAY, TEXT), 'gotchas': (MAY, SAYINGS),
                                       'gotcha': (MAY, SAYINGS), 'time_lost_on': (MAY, SAYINGS), 'time_lost': (MAY, SAYINGS)},
                   # written by scripts/retro.py (learning/retro.schema.json) and read by scripts/learn.py, not here: their lessons reach the other pages
                   unread=('agent', 'agents', 'correction_flaws', 'correction_refs', 'correction_sources', 'corrections', 'external', 'fingerprint', 'guardrail_ideas', 'model', 'outcome',
                           'procedures', 'project', 'scope', 'skill_feedback', 'skills_used', 'went_well')),
    'corrections': dict(kind='bullets'), 'bullets': dict(kind='bullets'),
    # the ledger's columns that place a review (round, verdict, size, commit and its ancestry, the report's sha256) are scripts/review_stats.py's to count; an item is a finding
    'ledger': dict(kind='ledger', left={c: 'the review\'s own bookkeeping, counted by scripts/review_stats.py' for c in ('record', 'round', 'verdict', 'lines', 'sha', 'source', 'commit', 'commit_date', 'date_from', 'ancestors', 'descendants')}),
}


def place(head, spec):
    """-> ({declared column: position}, faults). A header stands for the declared column whose name (or one of its other names) it is, or begins
    with before a character that is no letter or digit ("status/decision", "agent (who)", "date added"); the longest such name wins."""
    at, faults = {}, []
    names = {c: spec.get('names', {}).get(c, (c,)) for c in spec['cols']}
    for n, h in enumerate(head):
        fits = [(len(a), c) for c, alts in names.items() for a in alts if h == a or (h.startswith(a) and not h[len(a)].isalnum())]
        if not fits: faults.append(f'a table has a column the reader does not know: "{h[:40]}" (renamed? it knows: {", ".join(spec["cols"])})'); continue
        c = max(fits)[1]
        if c in at: faults.append(f'a table has two columns for "{c}": "{head[at[c]][:30]}" and "{h[:30]}"'); continue
        at[c] = n
    return at, [f'a table has no "{c}" column (it has: {", ".join(head)[:80]})' for c, need in spec['cols'].items() if need == NEEDED and c not in at] + faults


def table_rows(text, bad, kind, loose=None):
    """-> {declared column: cell} for every data row of every table of the page ('' for a column the table does not have). A header is a row with a
    |---| line under it. A table whose header cannot be placed (a column not known, a needed one missing, as in a second table of another
    shape) is named with its line and none of its rows is read. A row with another number of cells is named in `bad`; with `loose` (two
    append-only pages whose old rows cannot be edited) its first two cells are still read and it is counted in `loose`; fewer cells at the
    end only leave fields empty."""
    spec, lines, head, at = SCHEMA[kind], text.splitlines(), None, None
    sep = lambda l: l.lstrip().startswith('|') and set(l.strip()) <= set('|-: ')
    table = None          # [the line of the header that was placed last, the rows seen under it]
    def closed():
        if table and not table[1]: bad.append(f'line {table[0]}: a table with a header and no row under it (its rows are gone, or written another way)')
    for n, line in enumerate(lines):
        if not line.lstrip().startswith('|'):
            if line.startswith('#'): head = None; closed(); table = None
            elif head is not None and line.strip() and ((line.rstrip().endswith('|') and n and lines[n - 1].lstrip().startswith('|')) or bars(line) >= len(head) - 1):
                bad.append(f'line {n + 1}: looks like a table row without its first bar (bars that are text go inside code marks, or are written \\|)')
            continue
        if sep(line): continue
        c = cells(line)
        if n + 1 < len(lines) and sep(lines[n + 1]):
            closed(); head = [h.lower() for h in c]; at, faults = place(head, spec); table = None if faults else [n + 1, 0]
            if faults: bad.extend(f'line {n + 1}: {f}' for f in faults); at = None          # named; its rows are not half-read
            continue
        if head is None: bad.append(f'line {n + 1}: a table row under no header'); continue
        if at is None: continue
        table[1] += 1
        row = lambda cs: {col: (cs[at[col]] if col in at and at[col] < len(cs) else '') for col in spec['cols']} | {'~cols': {col for col in at if at[col] < len(cs)}}          # ~cols: the columns this row really has
        if len(c) == len(head): yield row(c)
        elif loose is None or len(c) < 2: bad.append(f'line {n + 1}: {len(c)} cells where the table has {len(head)}')
        else:
            loose.append((n + 1, c[0]))
            yield row(c) if len(c) < len(head) else row(c[:2]) | {'~loose': True, '~rest': ' | '.join(x for x in c[2:] if x)}
    closed()


def rest(r, kind, used):
    """The cells of a row that the reader puts in no other field, each under its column's name: nothing a row holds is dropped."""
    return '; '.join([f'{c}: {r[c]}' for c in SCHEMA[kind]['cols'] if c not in used and c not in SCHEMA[kind].get('left', {}) and r.get(c)] + ([f'further cells: {r["~rest"]}'] if r.get('~rest') else []))


def seen_count(cell):
    """How often an inbox lesson was seen: the number in its cell, or one and one more for every "seen +1" that scripts/evals.py wrote there."""
    return int(cell) if re.fullmatch(r'[0-9]{1,6}', cell.strip()) else 1 + len(re.findall(r'\bseen \+1\b', cell))


def outside(text, dashes_read=True):
    """How many lines of a table or bullet page are part of no item: headings, text outside the tables and bullets, "* " and numbered lines,
    comments, and "- " lines on a page where only the rows are items. A lesson written there in another form cannot be told from prose, so
    these lines are COUNTED and the count is printed with every answer (`check` and `stats` list the pages): the number moves when one is added."""
    n, cur = 0, False
    for l in text.splitlines():
        if not l.strip() or l.lstrip().startswith('|'): cur = False
        elif l.startswith('- ') and dashes_read: cur = True
        elif cur and l[:1] in (' ', '\t'): pass          # a bullet's further lines
        else: cur = False; n += 1
    return n


def is_a(v, t):
    if t == 'sayings': return type(v) is str or (type(v) in (list, dict) and all(type(x) is str for x in (v.values() if type(v) is dict else v)))
    return (isinstance(v, list) and all(type(x) is str for x in v)) if t == 'words' else type(v) is t          # type(): true is not a number, a number not text


def typed(d, keys, unread=()):
    """-> why an entry cannot be used (a key not known, a needed one missing or empty, a value of another type), or ''."""
    if not isinstance(d, dict): return 'not a set of keys and values'
    said = {str: 'words', list: 'a list', dict: 'a set of keys', 'words': 'a list of words', 'sayings': 'words, a list of words or a set of named words'}
    out = [f'a key the reader does not know: "{str(k)[:30]}"' for k in d if k not in keys and k not in unread]
    for k, (need, types) in keys.items():
        if k not in d: out += [f'no "{k}"'] if need == NEEDED else []
        elif not any(is_a(d[k], t) for t in types): out.append(f'"{k}" is not {" or ".join(said[t] for t in types)}')
        elif need == NEEDED and d[k] == '': out.append(f'"{k}" is empty')
    return '; '.join(out)


def entries(text, bad, kind):
    """-> every entry of a YAML page's one list, each with exactly the declared keys ('' for one that may be absent). An entry that cannot be
    used is named by its number and id, and the entries after it are still read."""
    spec = SCHEMA[kind]; top = spec['top']
    try: doc = read_yaml(text)
    except yaml.YAMLError as e: bad.append(f'not a list of {top}: {type(e).__name__} ({str(e).splitlines()[0][:80]})'); return
    more = [str(k) for k in doc if k != top] if isinstance(doc, dict) else []
    if more: bad.append(f'a top key the reader does not know: "{more[0][:40]}" (what stands under it is not read)')
    if not isinstance(doc, dict) or not isinstance(doc.get(top), list): bad.append(f'not a list of {top}: the page holds no "{top}:" list'); return
    for n, d in enumerate(doc[top], 1):
        why = typed(d, spec['keys'])
        if why: bad.append(f'not a list of {top}: entry {n}{" (" + d["id"] + ")" if isinstance(d, dict) and isinstance(d.get("id"), str) else ""}: {why}'); continue
        yield {k: d.get(k, '') for k in spec['keys']}


def json_lines(text, bad, kind):
    """-> (line number, object) for every line of a JSON-lines page, each with the declared keys in their types (None for one that is absent)."""
    spec = SCHEMA[kind]
    if not text.strip(): bad.append('holds no retro line (an empty file)')
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip(): continue
        try: d = json.loads(line)
        except ValueError: bad.append(f'line {n} is not a retro (JSON with an id)'); continue
        why = typed(d, spec['keys'], spec['unread'])
        if why: bad.append(f'line {n} is not a retro (JSON with an id): {why}'); continue
        yield n, {k: d.get(k) for k in spec['keys']}


# ---- one reader per source type: (path, text, bad) -> records, from what the layer placed
def read_inbox(path, text, bad):
    for r in table_rows(text, bad, 'inbox'):
        if not re.fullmatch(r'i\d+', r['id']): bad.append(f'a row with no i-number: "{r["id"][:30]}"'); continue
        st = r['status']; s = st.lower()
        if r['date'] and ledger.day_fault(r['date'], '9999-12-31', '0001-01-01'): bad.append(f'row {r["id"]}: its date "{r["date"][:20]}" is not YYYY-MM-DD (--since compares dates as written)'); continue
        yield rec(f'in:{r["id"]}', 'lesson', r['suggestion'], path, date=r['date'], area=r['agent'], status=st,
                  held='check' if s.startswith('check:') else 'nothing' if s.startswith('open') else 'unknown',
                  cause=r['source'], recur=r['flaw id'], more=rest(r, 'inbox', ('id', 'date', 'source', 'agent', 'suggestion', 'flaw id', 'status'))) | {'seen': seen_count(r['seen'])}


def read_pilot(path, text, bad):
    held = {}
    idx = ROOT_OF[0] / 'evals/LESSONS_INDEX.md'
    if not idx.is_file(): bad.append('evals/LESSONS_INDEX.md is not there: what holds each pilot lesson is not known')
    else:
        faults = []
        try: index = idx.read_text()
        except (OSError, UnicodeError) as e: index = ''; faults.append(f'cannot be read ({type(e).__name__})')
        if '\0' in index: faults.append('holds a NUL byte')
        OUTSIDE['evals/LESSONS_INDEX.md'] = outside(index, False)
        rows = list(table_rows(index, faults, 'index')); held = {r['#']: r['held by'] for r in rows}
        mine = {r['#'] for r in table_rows(text, [], 'pilot', [])}
        faults += [f'index row "{r["#"][:20]}": not a number' for r in rows if not r['#'].isdigit()][:1] + [f'lesson {n} twice in the index' for n, c in collections.Counter(r['#'] for r in rows).items() if c > 1][:1]
        faults += [f'lesson {r["#"]} of the index is not on this page' for r in rows if r['#'].isdigit() and r['#'] not in mine][:1]
        if not held or faults or '\n<<<<<<< ' in '\n' + index: bad.append('evals/LESSONS_INDEX.md: ' + (faults[0][:90] if faults else 'no table of "#" and "held by" rows, or a merge conflict') + ': what holds each pilot lesson is not known')
    loose = []
    LOOSE[path] = loose
    for r in table_rows(text, bad, 'pilot', loose):
        if not r['#'].isdigit(): bad.append(f'a row with no number or no "what" column: "{r["#"][:30]}"'); continue
        h = held.get(r['#'], '')
        yield rec(f'pl:PL{r["#"]}', 'lesson', r['what'], path, fix=r['guard'], cause=r['found by'], more='; '.join(x for x in (rest(r, 'pilot', ('#', 'what', 'found by', 'guard')), f'held by: {h}' if h else '') if x),
                  held='check' if h.lower().startswith(('tool', 'test', 'check')) else 'rule' if h else 'unknown', area='video')
    for _, line in bullets(text): yield bullet('pl', 'lesson', line, path, 'video')          # the lessons and the row notes written under the tables


def read_flaws(path, text, bad):
    LOOSE[path] = loose = []
    for r in table_rows(text, bad, 'flaws', loose):
        if not re.fullmatch(r'[A-Z]+\d+[a-z]?', r['id']): bad.append(f'a row with no flaw id: "{r["id"][:30]}"'); continue
        yield rec(f'sf:{r["id"]}', 'lesson', r['flaw'], path, recur=r['wrong'], fix=r['right'] or r['check'], area='video script and pictures',          # a table with no "right" column writes the remedy in "check"
                  more=rest(r, 'flaws', ('id', 'flaw', 'wrong', 'right') + (() if r['right'] else ('check',))), held='check' if '[auto]' in r['check'].lower() else 'rule' if 'check' in r['~cols'] else 'unknown')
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


PARTS = ("Albert's exact", 'What Albert said', 'Not from Albert')          # the three parts of memory/CORRECTIONS.md: the part a bullet stands under is its kind


def read_corrections(path, text, bad):
    heads = [l.lstrip('# ') for l in text.splitlines() if l.startswith('#')]
    for part in PARTS:
        n = sum(h.startswith(part) for h in heads)
        if n != 1: bad.append(f'the part "{part} ..." stands {n} times (once is the rule): the bullets under a missing part heading would be read as the part above')
    for head, line in bullets(text, bad):
        if head.startswith("Albert's exact"): yield bullet('ow', 'owner-words', line, path, 'owner')
        elif head.startswith('What Albert said'): yield bullet('oc', 'owner-correction', line, path, 'owner')
        elif head.startswith('Not from Albert'): yield bullet('mem', 'lesson', line, path)
        else: bad.append(f'a bullet outside the three parts: "{line[:40]}"')


def read_bullets(path, text, bad):
    skill = re.search(r'skills/([^/]+)/', path) or re.search(r'external-skills/([^/]+)\.md$', path)
    for _, line in bullets(text, bad): yield bullet('sl' if skill else 'mem', 'lesson', line, path, skill.group(1) if skill else '')


def read_retros(path, text, bad):
    for n, d in json_lines(text, bad, 'retros'):
        items = [x for k in ('gotchas', 'gotcha', 'time_lost_on', 'time_lost') for v in [d[k] or []] for x in ([v] if isinstance(v, str) else [f'{name}: {said}' for name, said in v.items()] if isinstance(v, dict) else v)]          # the layer has made every one of them text; a mapping's words are each name with what is said under it
        for k, g in enumerate(items):
            yield rec(f'rt:{d["id"]}:{k}', 'lesson', g, path, date=(d['utc'] or d['day'] or '')[:10], area=d['branch'] or '', cause=d['task'] or '')


MONTHS = ('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec')
REGISTER_BEGAN = (2026, 12)          # the register writes "24 Dec 03:17", with no year


def register_date(said, last=REGISTER_BEGAN):
    """"24 Dec 03:17" -> ('2026-12-24', (2026, 12)). The rows stand in the order they were first seen, so a month EARLIER in the year than the
    row before it is the next year ("2 Jan" after "24 Dec" is 2027). Any other spelling has no date (--since counts it)."""
    m = re.search(r'\b([0-3]?\d) (' + '|'.join(MONTHS) + r')[a-z]*\b', said.lower())
    if not m: return '', last
    month = MONTHS.index(m[2]) + 1; year = last[0] + (month < last[1])
    return f'{year}-{month:02d}-{int(m[1]):02d}', (year, month)


def read_problems(path, text, bad):
    last = REGISTER_BEGAN
    for r in table_rows(text, bad, 'problems'):
        if not re.fullmatch(r'P\d+', r['id']): bad.append(f'a row with no P-number: "{r["id"][:30]}"'); continue
        st, times = r['status'], r['times']
        n = re.match(r'\d+', times)
        s = st.upper()
        date, last = register_date(r['first seen'], last)
        yield rec(f'pb:{r["id"]}', 'process-problem', r['problem'], path, date=date, cause=r['cause'], fix=r['fix'],
                  more=rest(r, 'problems', ('id', 'problem', 'cause', 'fix', 'status')), status=st, held='tool' if s.startswith(('TOOL', 'VERIFIED')) else 'rule' if s.startswith('RULE') else 'nothing' if s.startswith('OPEN') else 'unknown',
                  area='process', recur=f'times: {times}' if times and not n else '') | {'seen': int(n.group()) if n else 2 if times else 1}          # "many", "several": more than once, no number is made up


def read_ledger(path, text, bad):
    try: rows = ledger.read_file(ROOT_OF[0] / path, ledger.kinds(ROOT_OF[0])[0])
    except Exception as e: bad.append(str(e)); return
    for x in rows:
        if x['record'] != 'finding': continue
        report = x['report'].removesuffix('.md')
        yield rec(f'rf:{report}:{x["id"]}', 'review-finding', x['description'], path, date=x['date'], area=x['change'], files=x['files'],
                  cause=x['kind'], status=x['label'], fix=x['prevention'], more=f'caught by: {x["caught_by"]}' if x['caught_by'] else '',
                  held='check' if x['prevention'].startswith('test:') else 'rule' if x['prevention'].startswith('reviewer') else 'unknown')


def read_failures(path, text, bad):
    for d in entries(text, bad, 'failures'):
        yield rec(f'af:{d["id"]}', 'lesson', d['failure'], path, date=d['date'], area=d['agent'], fix=d['prevented_by'], held='check' if d['prevented_by'] else 'nothing')


def read_design(path, text, bad):
    for d in entries(text, bad, 'design'):
        yield rec(f'dr:{d["id"]}', 'design-rule', d['text'], path, area='design', held='rule') | {'seen': len(d['findings']), 'also': list(d['findings'])}


READERS = {k: globals()['read_' + k] for k in SCHEMA if k != 'index'}          # from the declarations: a kind with no declaration has no reader
ROOT_OF = [ROOT]
MORE = 'full text and fix: kb.py show <id>'
LIMIT = 10          # seconds `for` may take before it gives up
LOOSE = {}          # path -> (line number, id) of the rows read loosely in the last load()
OUTSIDE = {}          # path -> the lines of a table page that nobody reads, in the last load()


def conf_fault(conf):
    """Why ops/kb_sources.yaml cannot be used, or '' when every part of it can."""
    if not isinstance(conf, dict) or not isinstance(conf.get('sources'), list) or not conf['sources']: return 'holds no list of sources'
    if set(conf) - {'sources', 'not_a_source', 'removed'}: return f'has a top key the reader does not know: "{sorted(map(str, set(conf) - {"sources", "not_a_source", "removed"}))[0]}"'
    meant = conf.get('removed') or {}
    if not isinstance(meant, dict) or not all(type(f) is str and type(w) is str and w.strip() for f, w in meant.items()): return 'has a removed list that is not "file": why (each in words)'
    for s in conf['sources']:
        if not isinstance(s, dict) or set(s) - {'type', 'glob', 'required', 'loose'} or not isinstance(s.get('glob'), str) or s.get('type') not in READERS or not isinstance(s.get('loose', []), list) or type(s.get('required', False)) is not bool: return f'has a source that is not {{type: one of {", ".join(READERS)}; glob: text; required: true or false; loose: a list}} and nothing else: {str(s)[:60]}'
    held = {(s['type'], s['glob']) for s in conf['sources'] if s.get('required') is True}
    gone = [f'{g} (read as {k})' for k, g in CORE if (k, g) not in held]
    if gone: return f'does not hold the source line the reader must always read, as required: true: {", ".join(gone)}'
    skip = conf.get('not_a_source') or {}
    return '' if isinstance(skip, dict) and all(isinstance(g, str) for g in skip) else 'has a not_a_source that is not a list of "pattern": why'


def same_item(a, b):
    """Every field but where it was read. A bullet (h: id) takes its area from the skill it sits in, so two skills may hold one line."""
    skip = {'source', 'also'} | ({'area', 'files'} if ':h:' in b['id'] else set())
    return all(a[k] == b[k] for k in FIELDS if k not in skip) and (b['kind'] != 'design-rule' or a['also'] == b['also'])


def load(root=ROOT):
    """-> (records sorted by id, report). report: read {path: items}, problems [..], uncovered [..]."""
    ROOT_OF[0] = root = pathlib.Path(root)
    rep = dict(read={}, problems=[], uncovered=[], loose={}, outside={}, notes=[])
    LOOSE.clear(); OUTSIDE.clear()
    try: conf = read_yaml((root / CONFIG).read_text())
    except (OSError, UnicodeError, yaml.YAMLError) as e: rep['problems'].append(f'{CONFIG} cannot be read ({type(e).__name__}): no source is read'); return [], rep
    if conf_fault(conf): rep['problems'].append(f'{CONFIG} {conf_fault(conf)}: no source is read'); return [], rep
    GONE.clear(); files = repo_files(root)
    if files is None:
        rep['problems'].append('git cannot list the files: searched the folders instead')
        files = sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and not {'.git', 'WORK'} & set(p.parts))
    out, taken = {}, set()
    for s in conf['sources']:
        rx = glob_re(s['glob'])
        match = [f for f in files if rx.match(f) and f not in taken]
        if not match and s.get('required'): rep['problems'].append(f'{s["glob"]}: not there, not yet ingested')
        rep['problems'] += [f'{f}: gone from the folder while git still tracks it (deleted? what it held is not read)' for f in GONE if rx.match(f) and f not in taken and not taken.add(f)]
        for f in match:
            taken.add(f)
            bad, got = [], []
            try:
                text = (root / f).read_text()
                if '\0' in text: bad.append(f'{text.count(chr(0))} NUL byte(s) (a write that was cut off, or not a text file)')
                bad += [f'line {n}: a merge conflict marker' for n, l in enumerate(text.splitlines(), 1) if l.startswith(('<<<<<<< ', '>>>>>>> '))]
                if SCHEMA[s['type']]['kind'] in ('table', 'bullets'): OUTSIDE[f] = outside(text, s['type'] not in ('inbox', 'problems'))          # on those two pages only the rows are items
                got = list(READERS[s['type']](f, text, bad))
            except (OSError, UnicodeError) as e: bad.append(f'cannot be read ({type(e).__name__})')
            except Exception as e: bad.append(f'the reader failed ({type(e).__name__}: {str(e)[:80]})')
            odd = [r for r in got if not (all(type(r[k]) is str for k in FIELDS if k not in ('seen', 'also')) and type(r['seen']) is int and all(type(x) is str for x in r['also']))]
            if odd: bad.append(f'{len(odd)} item(s) with a value that is not text, e.g. {str(odd[0]["id"])[:40]}: not read'); got = [r for r in got if r not in odd]
            new = [n for n, i in LOOSE.get(f, []) if i not in map(str, s.get('loose', []))]
            if new: bad.append(f'{len(new)} row(s) read loosely that are not in the known list (line {", ".join(map(str, new[:5]))}): another number of cells than the table; write a pipe inside a cell as \\|')
            empty = [r for r in got if not r['what']]
            if empty: bad.append(f'{len(empty)} item(s) with no text, e.g. {empty[0]["id"]}')
            if not got and not bad and s['type'] != 'retros': bad.append('no item found in it')
            if SCHEMA[s['type']]['kind'] == 'table' and not bad and all(':h:' in r['id'] for r in got): bad.append('no table row read from it (its tables are gone, or written another way)')
            if bad: rep['problems'].append(f'{f}: {len(bad)} row(s) or fault(s) not read, e.g. {bad[0][:160]}')
            if got or not bad: rep['read'][f] = len(got)
            for r in got:
                if r['id'] not in out: out[r['id']] = r
                elif same_item(out[r['id']], r): out[r['id']]['also'].append(f)          # the same item twice: one item
                else: rep['problems'].append(f'{f}: id {r["id"]} is used twice with different words or fields')
    was, note = removed_files(root, [s['glob'] for s in conf['sources']])
    if was is None: rep['problems'].append('git log cannot say which source files were removed by a commit: not checked')
    rep['problems'] += [f'{f}: removed by a commit (or by `git rm`, not yet committed) and not there now: what it held is not read (put it back, or state it under removed: in {CONFIG} with the reason)' for f in was or [] if f not in (conf.get('removed') or {}) and f not in GONE]
    if note: rep['notes'].append(note)
    if any(s['type'] == 'ledger' for s in conf['sources']) and not any(p.startswith(ledger.LEDGER + '/') for p in rep['problems']):
        try: ledger.read_rows(root)          # the ledger's own check of the whole folder: one report under two names, a file that is not .csv
        except ledger.Unreadable as e: rep['problems'].append(f'{ledger.LEDGER}/: {str(e)[:200]}')
    rep['loose'] = {f: len(v) for f, v in LOOSE.items() if v}; rep['outside'] = {f: n for f, n in OUTSIDE.items() if n}
    skip = [glob_re(g) for g in conf.get('not_a_source') or {}]
    rep['uncovered'] = [f for f in files if lesson_like(f) and f not in taken and not any(x.match(f) for x in skip)]
    # a lesson that names exactly one other item (a pilot lesson or inbox id) is another source line of that item, not a second item
    by_ref = {r['id'].split(':', 1)[1]: r for r in out.values() if r['id'].startswith(('pl:', 'in:'))}
    for r in [r for r in out.values() if r['id'].startswith(('mem:', 'sl:', 'rt:'))]:
        tag = ENDS.search(r['what'])          # only a bullet that is ABOUT the item: its id in brackets at the end, or first
        named = {next(g for g in tag.groups() if g)} if tag else set()
        if named and named <= set(by_ref):
            to = by_ref[named.pop()]; to['also'].append(f'{r["source"]}: {r["what"]}'); del out[r['id']]
            to['date'] = max(to['date'], r['date']); to['files'] = ';'.join(dict.fromkeys(x for x in (to['files'] + ';' + r['files']).split(';') if x))          # the newest date, every file: --since and `for <file>` still find the line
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
    return ' '.join([*(str(r[k]) for k in ('id', 'kind', 'area', 'files', 'what', 'cause', 'recur', 'fix', 'more')), *(r['also'] if r['kind'] != 'design-rule' else [])])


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
    tags = f'{r["kind"]}{", seen " + str(r["seen"]) if r["seen"] > 1 else ""}{", " + r["status"].split(":")[0].upper() if r["status"].lower().startswith(("dropped", "duplicate")) else ""}'
    like = r.get('like') or []
    return (f'{r["id"]}  [{tags}]  {r["what"][:width]}' + ('...' if len(r['what']) > width else '')
            + (f'  (and {len(like)} like it: {", ".join(like[:2])}{"..." if len(like) > 2 else ""})' if like else ''))


def top(records, n):
    return sorted((r for r in records if r['seen'] > 1), key=lambda r: (-r['seen'], r['kind'] != 'design-rule', r['id']))[:n]


def head(records, rep):
    s = f'kb: {len(records)} items ({sum(rep["read"].values())} rows read from {len(rep["read"])} files)'
    s += '; NOT READ: ' + ' | '.join(rep['problems']) if rep['problems'] else '; every declared source read'
    n = sum(rep['loose'].values())
    s += (f'\nkb: {n} rows read loosely (another number of cells than their table: id and text only, or later fields empty): '
          + ', '.join(f'{f} {c}' for f, c in sorted(rep['loose'].items())) if n else '')
    m = sum(rep['outside'].values())
    return s + (f'\nkb: {m} lines on {len(rep["outside"])} pages are part of no item (headings, text outside tables and bullets, "* " and numbered lines; `check` lists the pages)' if m else '')


def areas(root):
    try: got = {k: v or [] for k, v in (read_yaml((pathlib.Path(root) / 'ops/fix_areas.yaml').read_text()) or {}).items()}
    except (OSError, UnicodeError, yaml.YAMLError, AttributeError): return None
    return got if got and all(isinstance(v, list) and all(isinstance(g, str) for g in v) for v in got.values()) else None


def full_names(root):
    """-> {bare file name: path}, for the names only one file of the repo has."""
    by = collections.defaultdict(list)
    for f in repo_files(root) or []: by[f.rsplit('/', 1)[-1]].append(f)
    return {n: v[0] for n, v in by.items() if len(v) == 1}


def about(records, target, amap, full=None):
    """Items for a path, a folder, a stage or an area word -> (items, how they were found)."""
    t = target.strip().rstrip('/')
    t = t.removeprefix('./').removeprefix(str(ROOT_OF[0]) + '/')
    mine = [a for a, gs in (amap or {}).items() if a == t.lower() or any(fnmatch.fnmatch(t, g) for g in gs or [])]
    full = full_names(ROOT_OF[0]) if full is None else full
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


def also_by_word(t, keep, got, groups, n):
    """For an area or stage WORD (not a path): the items filed under it are only those whose files or area name it, so a finding filed under its
    own change is not among them. Say how many more items hold the word or its sayings, and show the first: REAL findings, rules and curated lessons first."""
    if '/' in t or '.' in t or not t.strip(): return
    have = {r['id'] for r in got} | {i for r in got for i in r.get('like') or []}
    more = [r for _, r in search(keep, t, len(keep), groups) if r['id'] not in have]
    if not more: return
    first = lambda r: 0 if (r['kind'] == 'review-finding' and r['status'] == 'REAL') or r['kind'] == 'design-rule' else 1 if r['id'].split(':')[0] in CURATED else 2
    more = once(sorted(more, key=first))          # sorted() keeps the search order inside each group
    print(f'{t}: {len(more)} more item(s) are not filed under it but hold the word or its sayings (REAL review findings and design rules first):')
    print('\n'.join('- ' + line(r) for r in more[:n]))
    print(f'  all of them: kb.py for {t} --n {max(len(more), len(got), 1)}')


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
    if i + 1 >= len(argv): print(f'kb: {name} needs a value', file=sys.stderr); sys.exit(2)
    v = argv[i + 1]; del argv[i:i + 2]
    return v


def main(argv, root=ROOT):
    argv = list(argv)
    for s in (sys.stdout, sys.stderr):          # a terminal that is not UTF-8 gets the sign written out (\xb7), not a traceback
        if s is not None and hasattr(s, 'reconfigure') and (s.encoding or '').lower().replace('-', '') != 'utf8': s.reconfigure(errors='backslashreplace')
    cmd = argv.pop(0) if argv else ''
    if cmd not in ('search', 'for', 'show', 'stats', 'check', 'index', 'export'): print(__doc__); return 2
    kind, area, since, out, num = opt(argv, '--kind'), opt(argv, '--area'), opt(argv, '--since', None), opt(argv, '--out'), opt(argv, '--n', '10')
    top_only = '--top' in argv
    if top_only: argv.remove('--top')
    if not re.fullmatch(r'[0-9]{1,6}', num) or (since is not None and ledger.day_fault(since, '9999-12-31', '0001-01-01')) or any(a.startswith('--') for a in argv):
        print('kb: --n takes a whole number of at most 6 digits, --since a day of the calendar as YYYY-MM-DD; unknown options are refused', file=sys.stderr); return 2
    since = since or ''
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
        if rep['outside']: print('lines that are part of no item, by page: ' + ', '.join(f'{f} {c}' for f, c in sorted(rep['outside'].items())))
        for n in rep['notes']: print(f'NOTE {n}')
        for f in rep['uncovered']: print(f'WARNING not covered by any source (add it to {CONFIG}, sources or not_a_source): {f}')
        print('check: FAIL' if rep['problems'] else f'check: ok, {len(records)} items, ids unique, two builds equal')
        return 2 if rep['problems'] else 0
    if cmd == 'stats':
        if rep['outside']: print('lines that are part of no item, by page: ' + ', '.join(f'{f} {c}' for f, c in sorted(rep['outside'].items())))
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
    amap, full, groups = areas(root), full_names(root), synonyms(root)
    if amap is None: print('(ops/fix_areas.yaml cannot be read: no matching by area)')
    for t in argv or ['']:
        got, how = about(keep, t, amap, full)
        got = once(got)
        if t and got:
            print(f'\n{t}: {len(got)} item(s), {how}')
            print('\n'.join('- ' + line(r) for r in got[:int(num)]))
            if len(got) > int(num): print(f'  ... {len(got) - int(num)} more: --n {len(got)}')
            also_by_word(t, keep, got, groups, int(num))
        else:
            also_by_word(t, keep, [], groups, int(num))
            kinds = collections.Counter(r['cause'] for r in records if r['kind'] == 'review-finding' and r['status'] == 'REAL')
            print(f'\n{t or "(no target)"}: no item is filed under it (try: kb.py search "{t}"). The three commonest review-finding kinds overall: ' + ', '.join(f'{k} {v}' for k, v in kinds.most_common(3)))
            print('The traps seen most:\n' + '\n'.join('- ' + line(r) for r in top(keep, 5)))
    print(f'\n{MORE}')
    return 0


if __name__ == '__main__': ledger.finish(main, 'kb')

#!/usr/bin/env python3
"""One search over everything we know, and the way a new lesson gets in at once (Albert, 31 Dec 2026 22:12 ET; docs/KB.md).

  python3 scripts/kb.py before <agent> <stage> "<the task in plain words>" [--video content/<folder>]
        READ THIS BEFORE THE WORK: one short card: Albert's words, the rules, what went wrong before, this video's own findings, how-to. Logs that it was read.
  python3 scripts/kb.py find "<words>" [--kind K] [--k 8] [--here] [--json]      search everything (--here: this branch only)
  python3 scripts/kb.py learn "<what went wrong>" --fix "<what to do instead>" --agent A [--stage S] [--cost "..."] [--source "..."]
        saves one lesson in learning/live/<branch>.jsonl: every helper on this machine finds it from the next search on, before any merge
  python3 scripts/kb.py lock <id> --by "<check, test or page that now holds it>"   |   lock <id> --once "<why it cannot come back>"
  python3 scripts/kb.py open [--here]         lessons nothing holds yet (exit 1 when there are any)
  python3 scripts/kb.py from-review <report>  file each REAL finding of a saved review as a lesson (review.py save does it)
  python3 scripts/kb.py eval [--mode words|meaning|both]     the test questions (rules/kb_eval.json, and rules/kb_unseen.json when someone else wrote it)
  python3 scripts/kb.py stats | rebuild

The pages stay the source of truth: nothing is copied by hand. The index is a cache in .git/kb/ (never committed, shared by all work copies), brought up to date
by content hash at every call. Main's pages are the base; of every other recent branch (and of every work copy, uncommitted edits included) only what it ADDED or changed is read,
so an old branch never serves a rule main has changed since.
Search = words (SQLite FTS5, BM25) and meaning (model2vec, a 30 MB model on this machine: no key, no cost), joined by rank. Without the model it is words only, and it says so."""
import sys, os, re, json, pathlib, hashlib, subprocess, sqlite3, time

HOME = pathlib.Path(__file__).resolve().parent.parent


def _root():
    """The work copy you stand in (another copy of this repo may run this file by its full path), else the copy this file is in."""
    ask = lambda d, *a: subprocess.run(['git', '-C', str(d), 'rev-parse', '--path-format=absolute', *a], capture_output=True, text=True).stdout.strip()
    top = ask('.', '--show-toplevel')
    return pathlib.Path(top) if top and ask('.', '--git-common-dir') == ask(HOME, '--git-common-dir') else HOME


ROOT = _root()
sys.path.insert(0, str(HOME / 'scripts'))
from clock import now      # Albert's day, never the machine's
VERSION = '6'                        # change it when chunking changes: the index is rebuilt
MODEL = 'minishlab/potion-base-8M'
DAYS = 14                            # a branch with no commit for longer is left out (main holds what was merged)
LIVE = 'learning/live'
# (pattern, kind): the first that fits. What is not listed is not indexed.
PAGES = [
    (r'learning/live/.*\.jsonl$', 'lesson'), (r'learning/PROBLEMS\.md$', 'problem'), (r'learning/agent_failures\.yaml$', 'problem'), (r'learning/RESOLVED\.md$', 'problem'),
    (r'memory/CORRECTIONS\.md$', 'albert'), (r'memory/APPROVALS\.md$', 'albert'), (r'memory/DECISIONS\.md$', 'decision'), (r'memory/MEMORY\.md$', 'problem'),
    (r'channel/(SCRIPT_FLAWS|PILOT_LESSONS)\.md$', 'flaw'), (r'channel/(CHECKLIST|STYLE_V7_CHECKLISTS)\.md$', 'checklist'),
    (r'channel/(STYLE|STYLE_V7|voice)\.md$', 'style'), (r'channel/style_v7_examples\.yaml$', 'style'),
    (r'channel/CURRENT_RULES\.md$', None), (r'channel/.*\.md$', 'rule'), (r'(AGENTS\.md|\.claude/CLAUDE\.md)$', 'rule'),
    (r'docs/reviews/.*\.md$', 'finding'), (r'content/[^/]+/audits/.*review.*\.md$', 'finding'),
    (r'content/_template/.*\.md$', 'checklist'), (r'docs/[^/]+\.md$', 'howto'), (r'docs/handover/.*/HANDOVER\.md$', 'howto'),
    (r'integrations/.*\.md$', 'howto'), (r'projects/[^/]+/RUNBOOK\.md$', 'howto'), (r'playbooks/.*\.md$', 'howto'),
    (r'\.claude/agents/.*\.md$', 'agent'), (r'learning/agents/.*\.md$', 'agent'), (r'\.claude/skills/[^/]+/(SKILL|LEARNINGS)\.md$', 'skill'),
    (r'evals/INBOX\.md$', 'idea')]
PAGES = [(re.compile('^' + p), k) for p, k in PAGES]
KINDS = list(dict.fromkeys(k for _, k in PAGES if k))
DEAD = re.compile(r'\bSUPERSEDED\b|\bNOT IN FORCE\b|\(superseded\b')
REAL = re.compile(r'\bREAL\b')
STOP = set('a an and are as at be before by can do does for from has have how i if in into is it its may my no not of on or our should so that the their them then there these they this to too was what when where which who why will with without you your'.split())


def die(m): print('kb: ' + m, file=sys.stderr); sys.exit(2)


def git(*a, root=None, data=None):
    r = subprocess.run(['git', '-C', str(root or ROOT), *a], input=data, capture_output=True)
    return r.stdout if r.returncode == 0 else b''


def home():
    d = git('rev-parse', '--path-format=absolute', '--git-common-dir').decode().strip()
    p = pathlib.Path(d or ROOT / '.git') / 'kb'; p.mkdir(parents=True, exist_ok=True); return p


def branch(root=None): return git('rev-parse', '--abbrev-ref', 'HEAD', root=root).decode().strip() or 'HEAD'


def kind_of(rel):
    return next((k for p, k in PAGES if p.match(rel)), None)


# ---------------------------------------------------------------- pieces
def squash(t): return ' '.join(t.split())


def pieces(rel, kind, text, least=5):
    """-> [(line, heading, words)]: one table row, bullet (with its continuation lines) or paragraph each, under the heading it stands in."""
    out = []
    if rel.endswith('.jsonl'):
        rows = lessons_in(text)
        for n, r in rows.values():
            state = f'held by: {r["by"]}' if r.get('by') else (f'one-off: {r["once"]}' if r.get('once') else 'OPEN: nothing holds it yet')
            out.append((n, f'{r["id"]} lesson {r.get("agent", "")} {r.get("stage", "")}', f'{r["id"]} ({r.get("date", "")}) WRONG: {r["what"]} | DO INSTEAD: {r.get("fix") or "not written yet"} | {state}'
                        + (f' | cost: {r["cost"]}' if r.get('cost') else '') + (f' | from: {r["source"]}' if r.get('source') else '')))
        return out
    if rel.endswith('.yaml'):
        for m in re.finditer(r'(?ms)^  - .*?(?=^  - |\Z)', text): out.append((text.count('\n', 0, m.start()) + 1, pathlib.Path(rel).stem, squash(m.group(0))))
        return out
    head, last, fence = '', None, False
    for n, raw in enumerate(text.splitlines(), 1):
        if raw.lstrip().startswith('```'): fence = not fence; continue
        h = None if fence else re.match(r'#{1,4}\s+(.*)', raw)
        if h: head, last = h.group(1).strip(), None; continue
        if not raw.strip() or raw.startswith('<!--'): last = None; continue
        if raw.startswith('|'):
            last = None
            if re.match(r'^\|[\s:|-]+\|?\s*$', raw):
                if out and out[-1][0] == n - 1: out.pop()      # the row above the ruler is the table's head: no content
            else: out.append([n, head, squash(raw.strip().strip('|').replace(' | ', ' · '))])
            continue
        b = not fence and re.match(r'(?:[-*]|\d+\.)\s+(?:\[[ x~]\]\s+)?(.*)', raw)
        if b or last is None or re.match(r'\s*\((?:Added|Dated line)\b', raw): last = [n, head, (b.group(1) if b else raw.strip())]; out.append(last)
        else: last[2] += ' ' + raw.strip()
    return [(n, h, squash(t)) for n, h, t in out if len(t.split()) >= least]


def cut(rel, kind, text):
    got = pieces(rel, kind, text)
    if kind == 'finding':      # of a review only what it found and what it advises, never its method
        got = [(n, h, t) for n, h, t in got if re.search(r'finding|improve|review \d|verdict', h, re.I) or REAL.search(t) or t.startswith('Suggestion')]
    return [(n, h, t[:1800]) for n, h, t in got]


# ---------------------------------------------------------------- where the pages are
def worktrees():
    out = []
    for block in git('worktree', 'list', '--porcelain').decode().split('\n\n'):
        m = re.search(r'^worktree (.*)$', block, re.M); b = re.search(r'^branch refs/heads/(.*)$', block, re.M)
        if m and b and pathlib.Path(m.group(1)).is_dir(): out.append((pathlib.Path(m.group(1)), b.group(1)))
    if not any(w.resolve() == ROOT for w, _ in out): out.append((ROOT, branch()))
    return out


def tree(db, sha):
    """-> {page: blob id} of one commit (a commit never changes, so it is read once)."""
    got = db.execute('select tree from trees where sha=?', (sha,)).fetchone()
    if got: return json.loads(got[0])
    rows = {}
    for e in git('ls-tree', '-r', '-z', sha).decode(errors='replace').split('\0'):
        m = re.match(r'\d+ blob ([0-9a-f]+)\t(.*)', e)
        if m and kind_of(m.group(2)): rows[m.group(2)] = m.group(1)
    db.execute('insert or replace into trees values (?,?)', (sha, json.dumps(rows))); return rows


BASE = '~base'      # the place of a text a branch started from: when main no longer has it, it is out of date, whoever still shows it
def sources(db):
    """-> {content id: set((branch, page))}, {content id: how to read it}."""
    where, read = {}, {}
    def add(cid, br, rel, how): where.setdefault(cid, set()).add((br, rel)); read.setdefault(cid, how)
    main = git('rev-parse', '-q', '--verify', 'refs/remotes/origin/main').decode().strip() or git('rev-parse', '-q', '--verify', 'refs/heads/main').decode().strip()
    top = tree(db, main) if main else {}
    for rel, cid in top.items(): add(cid, 'main', rel, ('blob', cid))
    def base_of(ref):
        got = db.execute('select base from bases where a=? and b=?', (main, ref)).fetchone()
        if got: return got[0]
        b = git('merge-base', main, ref).decode().strip() if main else ''
        db.execute('insert or replace into bases values (?,?,?)', (main, ref, b)); return b
    def changed(br, pages, base, how):
        old = tree(db, base) if base else {}
        for rel, cid in pages.items():
            if old.get(rel) == cid or top.get(rel) == cid: continue
            add(cid, br, rel, how(rel, cid))
            if rel in old: add(old[rel], BASE, rel, ('blob', old[rel]))
    stat = {r[0]: (r[1], r[2]) for r in db.execute('select path, sig, cid from disk')}; fresh, live = [], set()
    for w, br in worktrees():
        live.add(br); pages = {}
        names = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', '*.md', '*.yaml', '*.jsonl', root=w).decode().split('\0')
        for rel in names:
            if not rel or not kind_of(rel): continue
            f = w / rel
            try: s = f.stat()
            except OSError: continue      # deleted between the listing and the reading
            sig = f'{s.st_size}:{s.st_mtime_ns}'; had = stat.get(str(f))
            if had and had[0] == sig: cid = had[1]
            else:
                try: data = f.read_bytes()
                except OSError: continue
                cid = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest(); fresh.append((str(f), sig, cid))
            pages[rel] = cid
        changed(br, pages, base_of(git('rev-parse', 'HEAD', root=w).decode().strip()), lambda rel, cid, w=w: ('file', w / rel))
    db.executemany('insert or replace into disk values (?,?,?)', fresh)
    edge = time.time() - DAYS * 86400
    for line in git('for-each-ref', '--format=%(refname:lstrip=3) %(objectname) %(committerdate:unix)', 'refs/remotes/origin').decode().splitlines():
        br, sha, when = (line.split() + ['', '', '0'])[:3]
        if br in ('HEAD', 'main') or br in live or float(when or 0) < edge: continue
        changed(br, tree(db, sha), base_of(sha), lambda rel, cid: ('blob', cid))
    return where, read


_model = None
def model():
    """The meaning model, or None (then it is words only). Loaded from the local cache; fetched once in a fresh workspace."""
    global _model
    if _model is None:
        try:
            from model2vec import StaticModel
            d = home() / 'model'
            if not (d / 'config.json').is_file(): StaticModel.from_pretrained(MODEL).save_pretrained(str(d))
            _model = StaticModel.from_pretrained(str(d))
        except Exception as e: _model = False; print(f'kb: words only, the meaning model is not here ({type(e).__name__}). Once: pip install --break-system-packages model2vec', file=sys.stderr)
    return _model or None


def vectors(texts):
    import numpy as np
    v = model().encode(texts).astype('float32'); return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)


def drop_index(old_only=False):
    for f in home().glob('index-*'):
        if not (old_only and f.name.startswith(f'index-v{VERSION}.')): f.unlink(missing_ok=True)


def whole(job):
    """Run a job on the index; a damaged index file is thrown away and built once more (it is only a cache). 'Locked' and the like are not damage."""
    try: return job()
    except sqlite3.DatabaseError as e:
        if isinstance(e, sqlite3.OperationalError) and 'malformed' not in str(e): raise
        print('kb: the index file was damaged: building it again', file=sys.stderr); drop_index(); return job()


def withdrawn(db):
    """-> {(content id, line)} of this work copy's rule pages that scripts/rules.py takes out (superseded, not in force, no longer true): one reader of that question. Kept until a page changes."""
    files = sorted((ROOT / 'channel').rglob('*.md')) + [ROOT / x for x in ('rules/meta.jsonl', 'AGENTS.md', '.claude/CLAUDE.md', 'scripts/rules.py', 'scripts/rules_kb.py')]; h = lambda d: hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
    ids = {f.relative_to(ROOT).as_posix(): h(f.read_bytes()) for f in files if f.is_file()}; key = hashlib.sha1(json.dumps(ids).encode()).hexdigest()
    got = db.execute('select rows from withdrawn where key=?', (key,)).fetchone()
    if got: return {tuple(x) for x in json.loads(got[0])}
    try:
        import rules_kb; units = rules_kb.all_units(ROOT)[0]      # the same units `rules.py find` judges
        rows = sorted({(ids.get(getattr(u, 'rel', None) or f'channel/{u.src}', ''), u.line) for u in units if u.out} - {('', 0)})
    except (Exception, SystemExit) as e: print(f'kb: the withdrawn rules could not be read from rules.py ({type(e).__name__}): only the page marks are used', file=sys.stderr); return set()
    with db: db.execute('insert or replace into withdrawn values (?,?)', (key, json.dumps(rows)))
    return {tuple(x) for x in rows}


def open_index():
    f = home() / f'index-v{VERSION}.sqlite'
    if not f.exists(): drop_index(old_only=True)
    db = sqlite3.connect(f, timeout=60); db.execute('pragma journal_mode=wal')
    db.executescript('''create table if not exists disk(path text primary key, sig text, cid text);
        create table if not exists trees(sha text primary key, tree text);
        create table if not exists bases(a text, b text, base text, primary key(a, b));
        create table if not exists done(cid text, kind text, primary key(cid, kind));
        create table if not exists piece(id integer primary key, cid text, kind text, line int, head text, body text, hash text, dead int, vec blob);
        create table if not exists withdrawn(key text primary key, rows text);
        create index if not exists piece_cid on piece(cid);
        create virtual table if not exists words using fts5(head, body, tokenize='porter unicode61');''')
    return db


def refresh(db):
    """Bring the index up to date: only content never seen before is read. -> {content id: places}"""
    try: from rules import dead_spans_in
    except ImportError: dead_spans_in = lambda text: []      # a copy without rules.py: only the marks on the line itself
    with db:
        db.execute('begin immediate')
        where, read = sources(db)
        seen = set(db.execute('select cid, kind from done')); todo = []
        for cid, places in where.items():
            for kind in {kind_of(rel) for _, rel in places}:
                if (cid, kind) not in seen: todo.append((cid, kind, next(rel for _, rel in sorted(places) if kind_of(rel) == kind)))
        blobs = list({c for c, _, _ in todo if read[c][0] == 'blob'}); text = {}
        if blobs:
            raw = git('cat-file', '--batch', data='\n'.join(blobs).encode()); p = 0
            while p < len(raw):
                e = raw.index(b'\n', p); h = raw[p:e].split(); size = int(h[2]); text[h[0].decode()] = raw[e + 1:e + 1 + size]; p = e + 2 + size
        new = []
        for cid, kind, rel in todo:
            try: data = text.get(cid) if read[cid][0] == 'blob' else read[cid][1].read_bytes()
            except OSError: continue
            body = (data or b'').decode(errors='replace'); dead = dead_spans_in(body) if rel.endswith('.md') else []
            for n, h, t in cut(rel, kind, body):
                new.append((cid, kind, n, h, t, hashlib.sha1((kind + t).encode()).hexdigest()[:16], int(bool(DEAD.search(h + ' ' + t) or any(a <= n <= b for a, b, _ in dead)))))
            db.execute('insert or ignore into done values (?,?)', (cid, kind))
        for r in new:
            i = db.execute('insert into piece(cid, kind, line, head, body, hash, dead) values (?,?,?,?,?,?,?)', r).lastrowid
            db.execute('insert into words(rowid, head, body) values (?,?,?)', (i, r[3], r[4]))
    want = db.execute('select id, head, body from piece where vec is null').fetchall()
    if want and model():
        v = vectors([f'{h}. {b}' for _, h, b in want])
        with db: db.executemany('update piece set vec=? where id=?', [(v[i].tobytes(), want[i][0]) for i in range(len(want))])
    return where


# ---------------------------------------------------------------- search
def asked(q): return [w for w in re.findall(r"[a-z0-9_.$%-]+", q.lower()) if w.strip('.-') and w not in STOP] or re.findall(r'\w+', q.lower())


class KB:
    def __init__(self):
        t = time.time(); self.db = open_index(); self.where = refresh(self.db); self.here = branch(); out = withdrawn(self.db)
        try: import numpy as np
        except ImportError: np = None      # words only
        self.np = np
        main = {}
        rows = self.db.execute('select id, cid, kind, line, head, body, hash, dead, vec from piece').fetchall()
        self.rows, by = {}, {}
        for i, cid, kind, line, head, body, h, dead, vec in rows:
            places = [(b, r) for b, r in self.where.get(cid, ()) if kind_of(r) == kind]
            if not places: continue                   # an older text of a page: no branch holds it now
            if h in by:
                old = self.rows[by[h]]; old['places'] |= {(b, r, line) for b, r in places}
                if any(b != BASE for b, _ in places): old['dead'] = old['dead'] and dead      # marked on one page, in force on another = in force
                continue
            by[h] = i; self.rows[i] = dict(id=i, kind=kind, head=head, body=body, hash=h, dead=dead, vec=vec, places={(b, r, line) for b, r in places})
        for i in [i for i, r in self.rows.items() if {b for b, _, _ in r['places']} & {BASE} and not any(b == 'main' for b, _, _ in r['places'])]: del self.rows[i]      # main has changed or dropped it
        for r in self.rows.values(): r['places'] = {x for x in r['places'] if x[0] != BASE}
        gone = {h for _, cid, _, line, _, _, h, _, _ in rows if (cid, line) in out}      # what rules.py takes out is out in every other branch's copy of the page too
        for r in self.rows.values():
            if r['hash'] in gone: r['dead'] = 1
        one = {}      # a lesson is one row, as all_lessons() says it stands now, however many branches hold an older row of it
        cur = {i: pieces('x.jsonl', 'lesson', json.dumps(r))[0][2] for i, (_, r) in all_lessons().items()}
        for i, r in list(self.rows.items()):
            k = r['body'].split()[0] if r['kind'] == 'lesson' else None
            if k not in cur: continue
            if k in one: self.rows[one[k]]['places'] |= r['places']; del self.rows[i]; by[r['hash']] = one[k]
            else: one[k] = i; r['body'] = cur[k]
        self.alias = {i: by[h] for i, _, _, _, _, _, h, _, _ in rows if by.get(h) in self.rows}
        self.vec_ids = [i for i, r in self.rows.items() if r['vec']]
        self.mat = np.frombuffer(b''.join(self.rows[i]['vec'] for i in self.vec_ids), dtype='float32').reshape(len(self.vec_ids), -1) if self.vec_ids and np else None
        self.load_ms = int((time.time() - t) * 1000)

    def find(self, q, kinds=None, k=8, here=False, video=None, mode='both'):
        ok = lambda r: (not kinds or r['kind'] in kinds) and (not here or any(b == self.here for b, _, _ in r['places'])) and (not video or any(f'content/{video}/' in p for _, p, _ in r['places']))
        score = {}
        if not asked(q): return []
        if mode != 'meaning':
            match = ' OR '.join('"%s"' % w.replace('"', '') for w in dict.fromkeys(asked(q))); n = 0
            for i, in self.db.execute('select rowid from words where words match ? order by bm25(words, 1.5, 1.0) limit 3000', (match,)):
                i = self.alias.get(i)
                if i is None or i not in self.rows or not ok(self.rows[i]) or ('w', i) in score: continue
                score[('w', i)] = 1 / (20 + n); n += 1
                if n >= 80: break
        if mode != 'words' and self.mat is not None and model():
            sim = self.mat @ vectors([q])[0]; n = 0
            for j in self.np.argsort(-sim):
                i = self.vec_ids[j]
                if not ok(self.rows[i]): continue
                score[('m', i)] = 1 / (20 + n); n += 1
                if n >= 80: break
        tot = {}
        for (_, i), s in score.items(): tot[i] = tot.get(i, 0) + s
        for i in tot:
            r = self.rows[i]
            if r['dead']: tot[i] *= 0.4
            if r['kind'] in ('idea', 'finding') and not kinds: tot[i] *= 0.7      # many and raw: a rule or a lesson that says the same comes first
        out, seen = [], []
        for i in sorted(tot, key=lambda i: -tot[i]):
            r = self.rows[i]; ws = set(re.findall(r'\w{4,}', r['body'].lower()))
            if any(len(ws & s) > 0.75 * max(1, min(len(ws), len(s))) for s in seen): continue      # the same lesson told on a second page
            seen.append(ws); out.append(r)
            if len(out) >= k: break
        return out

    def at(self, r):
        p = sorted(r['places'], key=lambda x: (x[0] != self.here, x[0] != 'main', x[0], x[1])); b, rel, n = p[0]
        known = {x[0] for x in p}
        return f'{rel}:{n}' + ('' if b == self.here or 'main' in known else f' [only on branch {b}]')


def snip(t, q, n):
    """The n words around the asked words: a long row is cut to the part that answers."""
    w = t.split()
    if len(w) <= n: return t
    keys = [x[:5] for x in asked(q)]; hit = [any(k in x.lower() for k in keys) for x in w]
    best = max(range(0, len(w) - n + 1), key=lambda i: (sum(hit[i:i + n]), -i))
    return ('... ' if best else '') + ' '.join(w[best:best + n]) + (' ...' if best + n < len(w) else '')


def show(kb, r, q, n=55): return f'- [{r["kind"]}{", NOT IN FORCE" if r["dead"] else ""}] {(r["head"][:60] + ": ") if r["head"] and r["kind"] != "lesson" else ""}{snip(r["body"], q, n)}\n    {kb.at(r)}'


CARD = [("ALBERT'S WORDS AND DECISIONS", ('albert', 'decision'), 3), ('RULES, CHECKLIST, STYLE', ('rule', 'checklist', 'style'), 6),
        ('WENT WRONG BEFORE: do not repeat', ('lesson', 'problem', 'flaw'), 6), ('FOUND BY REVIEWS', ('finding',), 3), ('HOW TO', ('howto', 'skill', 'agent'), 3)]


def log(row):
    with open(home() / 'log.jsonl', 'a') as f: f.write(json.dumps(row) + '\n')


def before(agent, stage, task, video=None, who=''):
    t = time.time(); kb = whole(KB); q = f'{task} {stage}' if stage not in ('every', 'ship', 'infra') else task
    print(f'BEFORE YOU START: {agent}, {stage}: {task}\n(what we already know that is nearest to this task. Full list for your stage: python3 scripts/rules.py for {agent} {stage}. More: python3 scripts/kb.py find "<words>")')
    ids, used = [], set()
    for title, kinds, k in CARD:
        got = [r for r in kb.find(q, kinds, k + 3) if not r['dead'] and r['hash'] not in used][:k]
        if got: print(f'\n{title}'); [print(show(kb, r, q, 42)) for r in got]
        ids += [r['hash'] for r in got]; used |= {r['hash'] for r in got}
    if video:
        got = [r for r in kb.find(task, ('finding',), 8, video=pathlib.Path(video).name) if r['hash'] not in used][:4]
        if got: print("\nTHIS VIDEO'S OWN REVIEWS"); [print(show(kb, r, q, 42)) for r in got]
    print(f'\nWhen something goes wrong, save it then, not later:  python3 scripts/kb.py learn "<what went wrong>" --fix "<what to do instead>" --agent {agent} --stage {stage}')
    log(dict(at=now().isoformat(timespec='seconds'), t=time.time(), what='before', agent=agent, stage=stage, task=task, who=who, branch=branch(), ms=int((time.time() - t) * 1000), ids=ids))


# ---------------------------------------------------------------- lessons
def live_file(root=None): return (root or ROOT) / LIVE / (re.sub(r'[/ ]', '-', branch(root)) + '.jsonl')


def lessons_in(text):
    """-> {id: (line, the lesson as it stands)}: the file only grows; a later row with the same id adds to the earlier one."""
    out = {}
    for n, l in enumerate(text.splitlines(), 1):
        try: r = json.loads(l)
        except ValueError: continue
        if isinstance(r, dict) and r.get('id'): out[r['id']] = (out.get(r['id'], (n,))[0], {**out.get(r['id'], (0, {}))[1], **r})
    return {i: v for i, v in out.items() if v[1].get('what')}


def all_lessons(here=False):
    """-> {id: (file of its newest row, the lesson as it stands)}. THE one reader of lessons (search, open, learn, lock): every branch on GitHub and every work copy. Rows are joined in the order they were WRITTEN (`t`), never by file name: a lesson closed on one branch and back on another is open."""
    rows, n, texts = [], 0, []
    if here: texts = [(live_file(), live_file().read_text(errors='replace'))] if live_file().is_file() else []
    else:
        blobs = {}      # what main and every branch on GitHub hold: a lesson may have come back in a work copy that is gone
        for ref in git('for-each-ref', '--format=%(refname)', 'refs/remotes/origin').decode().split():
            for e in git('ls-tree', '-r', ref, '--', LIVE).decode(errors='replace').splitlines():
                m = re.match(r'\d+ blob ([0-9a-f]+)\t(.*\.jsonl)$', e)
                if m: blobs.setdefault(m.group(1), ROOT / m.group(2))
        texts = [(f, git('cat-file', 'blob', b).decode(errors='replace')) for b, f in blobs.items()]
        for w, _ in worktrees():
            for f in sorted((w / LIVE).glob('*.jsonl')):
                try: texts.append((f, f.read_text(errors='replace')))
                except OSError: pass
    for f, text in texts:
        for l in text.splitlines():
            try: r = json.loads(l)
            except ValueError: continue
            if isinstance(r, dict) and r.get('id'): n += 1; rows.append((float(r.get('t') or 0), n, f, r))
    out = {}
    for _, _, f, r in sorted(rows, key=lambda x: x[:2]): out[r['id']] = (f, {**out.get(r['id'], (f, {}))[1], **r})
    return {i: v for i, v in out.items() if v[1].get('what')}


def append(f, row):
    if secret(' '.join(str(v) for v in row.values())): die('that looks like a key or token: nothing is saved')      # the one place that writes, so nothing gets past it
    f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, 'a') as h: h.write(json.dumps({**row, 't': round(time.time(), 3)}, ensure_ascii=False) + '\n')


def secret(text):
    import importlib.util
    f = ROOT / '.githooks/secret_patterns.py'
    try: spec = importlib.util.spec_from_file_location('secret_patterns', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return bool(m.find(text))
    except Exception as e: die(f'the secret list cannot be read ({type(e).__name__}): nothing is saved')


def learn(what, fix='', agent='', stage='', cost='', source=''):
    what, fix = squash(what), squash(fix)
    if len(what.split()) < 4: die('say what went wrong in a full line (4 words or more)')
    i = 'L' + hashlib.sha1(what.lower().encode()).hexdigest()[:7]; had = all_lessons().get(i)
    if had and source and had[1].get('source') == source: print(f'{i}: filed from this report already'); return i
    if had:
        n = int(had[1].get('seen', 1)) + 1; was = had[1].get('by') or had[1].get('once') or had[1].get('was_held_by') or ''; append(live_file(), dict(had[1], seen=n, by='', once='', **({'was_held_by': was} if was else {}), **({'fix': fix} if fix else {}), **({'source': source} if source else {}))); print(f'{i}: known already, seen {n} times now: its cause still stands, so it is OPEN again. {("It was held by: " + was + ". That did not hold") if was else "Nothing holds it: lock it"}'); return i
    append(live_file(), {k: v for k, v in dict(id=i, date=now().date().isoformat(), what=what, fix=fix, agent=agent, stage=stage, cost=cost, source=source).items() if v})
    print(f'{i} saved: {live_file().relative_to(ROOT)}. Every helper finds it from now on. Next, make it impossible: a check or test, then  python3 scripts/kb.py lock {i} --by "<it>"'); return i


def lock(i, by='', once=''):
    had = all_lessons().get(i)
    if not had: die(f'no lesson {i} on any branch or work copy')
    if by:
        named = re.findall(r'[\w./-]+\.(?:py|md|sh|yaml|json)', by)
        if not named: die('--by names the file that holds it: a check or test (pipeline/qa/x.py, tests/test_x.py), or a page with the line')
        gone = [f for f in named if not (ROOT / f).is_file()]
        if gone: die(f'no such file here: {", ".join(gone)}')
    elif len(once.split()) < 4: die('--once needs the reason, in words')
    append(live_file(), dict(had[1], **({'by': by, 'once': ''} if by else {'once': once, 'by': ''}), locked=now().date().isoformat())); print(f'{i} closed: {"held by " + by if by else "one-off: " + once}')


def open_lessons(here=False): return {i: r for i, (_, r) in all_lessons(here).items() if not r.get('by') and not r.get('once')}


HEADER = re.compile(r'(?i)^[*_ ]*(?:area|reviewers?|reviewed|base|verdict|result|score|fact integrity|real(?: findings?)?|(?:cosmetic|safe-but-noted)(?=[*_ ]*:[*_ ]*\d)|read|date|commit)\b[*_ ]*:')
COUNT = re.compile(r'(?mi)^[*_ ]*REAL(?: findings?)?[*_ ]*:[*_ ]*(\d+)\b')


def from_review(path, agent='', stage=''):
    """Each REAL finding of a report -> one open lesson: table rows and numbered lines labelled REAL, and the items under a lead-in such as "REAL, worst first:".
    The report's own count is the judge: 0 files nothing, and a difference is said out loud with the way to file the rest by hand."""
    p = pathlib.Path(path); text = p.read_text(errors='replace'); said = COUNT.search(text); said = int(said.group(1)) if said else None; ids = []
    if said == 0: return ids
    got = []
    part = re.search(r'(?ms)^#+ *Findings\b.*?\n(.*?)(?=^# |^## |\Z)', text); lead = None; src = str(p.resolve().relative_to(ROOT)) if p.resolve().is_relative_to(ROOT) else p.name
    body = '\n'.join('' if HEADER.match(l) else l for l in (part.group(1) if part else text).splitlines())
    for n, h, t in pieces('x.md', 'finding', body, 1):
        plain = re.sub(r'[*`]', '', t).strip(); cells = [c.strip(' *`') for c in t.split(' · ')]
        if len(plain.split()) < 16 and plain.endswith(':') and len(cells) < 3: lead = bool(REAL.search(plain)) and not re.search(r'(?i)\b(?:no|not|zero)\b', plain); continue
        labelled = re.search(r'(?<![:\w] )(?<!not )\*{0,2}REAL\b(?!:|S)', t) and not re.match(r'(?:REAL|Findings?)\b\s*(?:findings)?:?\s*(?:\d|none|$)', plain, re.I)
        other = re.match(r'(?i)(?:\[|\()?(?:cosmetic|safe-but-noted|safe but noted)\b', plain)
        if len(plain.split()) < 5 or other: continue
        if len(cells) >= 4 and cells[1] == 'REAL': what, fix = cells[3] + f' ({cells[2]})', cells[4] if len(cells) > 4 else ''
        elif labelled or lead or (lead is None and re.search(r'\bREAL\b', h) and not re.search(r'(?i)\bno\b', h)):
            b = re.split(r'\b(?:Fix|Rewrite|Exact fix):\s*', re.sub(r'\*\*', '', t), maxsplit=1); what, fix = b[0], b[1] if len(b) > 1 else ''
        else: continue
        if len(what.split()) >= 4: got.append((0 if len(cells) >= 4 and cells[1] == 'REAL' or re.match(r'(?:[\w-]+[.:)]? )?\W*REAL\b', plain) else 1, what[:600], fix[:400]))
    found = len(got); got = sorted(got, key=lambda x: x[0])[:said]      # more found than the report counts: the clearest labels first, never more than it counts
    for _, what, fix in got: ids.append(learn(what, fix, agent, stage, source=src))
    ids = list(dict.fromkeys(ids))
    if said is None and ids: print(f'NOTE: this report states no count of REAL findings: read the {len(ids)} filed here, and close what is none')
    if said is not None and not found == said == len(ids): print(f'NOTE: the report counts {said} REAL, {found} were read and {len(ids)} filed. Read it and file or close the difference: python3 scripts/kb.py learn "<what>" --fix "<fix>" --source {src}')
    return ids


# ---------------------------------------------------------------- proof
def evaluate(mode='both', k=8):
    kb = whole(KB); bad = 0
    for name in ('rules/kb_eval.json', 'rules/kb_unseen.json'):
        f = ROOT / name
        if not f.is_file(): print(f'{name}: not there'); continue
        cases = json.loads(f.read_text())['cases']; got = top = 0; miss = []; ms = []
        for c in cases:
            t = time.time(); texts = [f'{r["head"]} {r["body"]} {kb.at(r)}' for r in kb.find(c['q'], k=k, mode=mode)]; ms.append((time.time() - t) * 1000)
            pos = next((n for n, x in enumerate(texts) if any(re.search(h, x) for h in c['hit'])), None)
            got += pos is not None; top += pos is not None and pos < 3
            if pos is None: miss.append(c['q'])
        rate = got / len(cases); print(f'{name} [{mode}]: answer in the first {k}: {got}/{len(cases)} = {rate:.2f}; in the first 3: {top}/{len(cases)}; {sum(ms) / len(ms):.0f} ms a question')
        for q in miss: print('   missed: ' + q)
        if name.endswith('kb_eval.json') and rate < 0.9: bad = 1
    return bad


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd, a = a[0], a[1:]; opt, pos = {}, []
    while a:
        x = a.pop(0)
        if x in ('--here', '--json'): opt[x[2:]] = True
        elif x.startswith('--'):
            if not a: die(f'{x} needs a value')
            opt[x[2:]] = a.pop(0)
        else: pos.append(x)
    if cmd == 'before' and len(pos) >= 3: before(pos[0], pos[1], ' '.join(pos[2:]), opt.get('video'), opt.get('who') or os.environ.get('AGENT_ID', '')); return 0
    if cmd == 'find' and pos:
        q = ' '.join(pos); kinds = opt['kind'].split(',') if 'kind' in opt else None
        if kinds and set(kinds) - set(KINDS): die(f'kinds: {" ".join(KINDS)}')
        t = time.time(); kb, got = whole(lambda: (lambda kb: (kb, kb.find(q, kinds, int(opt.get('k', 8)), 'here' in opt)))(KB()))
        if 'json' in opt: print(json.dumps([dict(kind=r['kind'], text=r['body'], head=r['head'], at=kb.at(r), in_force=not r['dead']) for r in got], indent=1)); return 0
        for r in got: print(show(kb, r, q))
        print(f'({len(got)} of {len(kb.rows)} pieces, {int((time.time() - t) * 1000)} ms)'); log(dict(at=now().isoformat(timespec='seconds'), what='find', q=q, n=len(got))); return 0 if got else 1
    if cmd == 'learn' and pos: learn(' '.join(pos), *(opt.get(x, '') for x in ('fix', 'agent', 'stage', 'cost', 'source'))); return 0
    if cmd == 'lock' and pos: lock(pos[0], opt.get('by', ''), opt.get('once', '')); return 0
    if cmd == 'from-review' and pos: print(f'{len(from_review(pos[0], opt.get("agent", ""), opt.get("stage", "")))} lesson(s) filed'); return 0
    if cmd == 'open':
        rows = open_lessons('here' in opt)
        for i, r in rows.items(): print(f'{i} [{r.get("agent", "?")}] {snip(r["what"], r["what"], 30)}')
        print(f'{len(rows)} open lesson(s)'); return 1 if rows else 0
    if cmd == 'eval': return evaluate(opt.get('mode', 'both'))
    if cmd == 'rebuild':
        drop_index()
        cmd = 'stats'
    if cmd == 'stats':
        kb = whole(KB); n = {}
        for r in kb.rows.values(): n[r['kind']] = n.get(r['kind'], 0) + 1
        print(f'{len(kb.rows)} pieces from {len({p for r in kb.rows.values() for p in {(x[0]) for x in r["places"]}})} branches, ready in {kb.load_ms} ms; meaning search {"on" if kb.mat is not None else "OFF"}'); print('  '.join(f'{k} {v}' for k, v in sorted(n.items(), key=lambda x: -x[1]))); return 0
    die('usage: python3 scripts/kb.py --help')


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

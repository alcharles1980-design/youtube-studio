#!/usr/bin/env python3
"""records.py: the money ledger and the review-log events (docs/RECORDS.md; Albert, 23 Dec 2026: "Build it now").

A cost row is one event file, not a line appended to a tracked CSV, so it counts in every work copy the moment it is logged and two branches never
write the same path. A review-log row is one small tracked file beside its report.

  python3 scripts/records.py add costs --what W --est E [--actual A] [--service S] [--branch B] [--approved-by X]
  python3 scripts/records.py status | check | show costs [--month YYYY-MM]
  python3 scripts/records.py sync [--prune]        share this machine's cost events (GitHub branch `records`)
  python3 scripts/records.py fold                  (landing) add the events main does not hold yet to records/costs/<month>.jsonl
  python3 scripts/records.py adopt-legacy [--base REF]     turn rows an old branch added to the frozen costs.csv into events; restore the file
  python3 scripts/records.py adopt-worktrees [--dry-run]   turn cost rows that exist only in some work copy's costs.csv into events
  python3 scripts/records.py export-legacy         (rollback) append every event to the CSV
  python3 scripts/records.py freeze                write records/legacy.sha256 for the frozen CSV

The money is added up by pipeline/qa/spend.py, never here. Every git call that uses the network has a time limit, returns a failure instead of
raising, and never waits for a prompt."""
import argparse, collections, contextlib, csv, datetime, hashlib, importlib.util, io, json, math, os, pathlib, re, secrets, signal, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parents[1]
COSTS_CSV, ROUNDS_CSV, LEGACY_PIN = 'sessions/costs.csv', 'ops/fix_rounds.csv', 'records/legacy.sha256'
# The CSV files that are frozen, adopted and exported: the costs one. ops/fix_rounds.csv joins with the fix-round events (step 5 of the design), when
# scripts/fix_rounds.py writes and reads them; adopting its rows before that would hide reviews from it.
CSVS = {'costs': COSTS_CSV}
COLS = {'costs': ['utc', 'branch', 'project', 'service', 'what', 'est_usd', 'actual_usd', 'approved_by'],
        'fix_rounds': ['date', 'area', 'event', 'real', 'findings', 'source', 'sha']}
REF_REMOTE, REF_MAIN = 'refs/records/remote', 'refs/records/main'
STAMP = re.compile(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ')      # a row without this has no month: the month total would miss it
EVENT_KEYS = {'v', 'kind', 'id', 'utc', 'seq', 'by', 'machine', 'data'}
LEDGER_REFS = (REF_REMOTE, 'refs/remotes/origin/records')      # a normal clone brings origin/records; a fetch here brings refs/records/remote
MAIN_REFS = (REF_MAIN, 'refs/remotes/origin/main')             # what main holds: an event pruned from `records` is in main's month files
TIMEOUT = 20              # seconds, every network git call
LOCK_WAIT = 90
UNSHARED_MINUTES = 60     # check(): an event this long only on this machine is a problem
_BLOBS = {}
_WARNED = set()


class Damaged(Exception):
    """a cost record that cannot be read: nothing is spent until it is repaired"""


class Secret(ValueError):
    """the row holds something key-shaped: it is not written"""


def _root(root): return pathlib.Path(root or HERE).resolve()


# ---------- where things are ----------
def git_dir(root):
    """the git folder of `root` itself, never of a folder above it (a scratch copy inside a repo must not reach the real ledger)"""
    dot = _root(root) / '.git'
    if dot.is_dir(): return dot
    if dot.is_file():
        m = re.match(r'gitdir:\s*(.+)', dot.read_text().strip())
        if m: return (_root(root) / m.group(1)).resolve()
    return None


def common_dir(root):
    g = git_dir(root)
    if g is None: return None
    c = g / 'commondir'
    return (g / c.read_text().strip()).resolve() if c.is_file() else g


def spool_dir(root=None):
    c = common_dir(root)
    return c / 'ys_records' if c else _root(root) / 'WORK/ys_records'


def amount_ok(v):
    """'' or a finite sum of money (a cent below zero is rounding noise). 'nan' would make every budget comparison false, so it never passes."""
    if not v: return True
    try: x = float(v)
    except ValueError: return False
    return math.isfinite(x) and x >= -0.01


def machine(root=None):
    """a random id of this clone's ledger (no host name)"""
    f = spool_dir(root) / 'machine'
    with contextlib.suppress(OSError):
        if f.read_text().strip(): return f.read_text().strip()
    tmp = f.with_name(f'.machine.{os.getpid()}.{secrets.token_hex(3)}')
    _write(tmp, secrets.token_hex(3))
    try:
        with contextlib.suppress(FileExistsError): os.link(tmp, f)      # whole, and the first writer's id stays
    finally: tmp.unlink(missing_ok=True)
    if not f.read_text().strip(): _write(f, secrets.token_hex(3))
    return f.read_text().strip()


def _state(root):
    try: return json.loads((spool_dir(root) / 'sync.json').read_text())
    except (OSError, ValueError): return {}


def _note(root, **kv):
    d = spool_dir(root); d.mkdir(parents=True, exist_ok=True)
    _write(d / 'sync.json', json.dumps(dict(_state(root), **kv)))


def _write(path, data):
    """temp file, fsync, rename, fsync the folder: on disk before this returns, and never half a file"""
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.{os.getpid()}.{secrets.token_hex(3)}.tmp')
    with open(tmp, 'wb') as fh:
        fh.write(data if isinstance(data, bytes) else data.encode()); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)


# ---------- git ----------
def _env(extra=None):
    e = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_PREFIX', 'GIT_OBJECT_DIRECTORY')}
    e.update(GIT_TERMINAL_PROMPT='0', LC_ALL='C', **(extra or {})); return e


def _git(root, *a, input=None, timeout=None, env=None):
    """-> (return code, stdout bytes, stderr text). Never raises; a call that outlives its time is killed with its helpers."""
    try:
        p = subprocess.Popen(['git', *a], cwd=_root(root), stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_env(env), start_new_session=True)
    except OSError as e: return 127, b'', str(e)
    try: out, err = p.communicate(input, timeout=timeout or TIMEOUT)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError): os.killpg(p.pid, signal.SIGKILL)
        with contextlib.suppress(Exception): p.communicate(timeout=5)
        return 124, b'', f'git {a[0]} did not answer in {timeout or TIMEOUT} s'
    return p.returncode, out, err.decode(errors='replace')


def _refs(root):
    """-> {ref: sha} of the ledger's refs; None when git cannot say, or a ref is there but broken (the money guard then refuses)"""
    c = common_dir(root)
    if c is None: return {}
    for _try in range(3):
        # looked at BEFORE git lists: a background sync may create a ref in between, which is not a broken one (seen 24 Dec 2026: 4 of 14 runs refused)
        there = [r for r in (*LEDGER_REFS, *MAIN_REFS) if (c / r).exists()]
        rc, out, err = _git(root, 'for-each-ref', '--format=%(refname) %(objectname)', 'refs/records', 'refs/remotes/origin/records', 'refs/remotes/origin/main')
        if not rc and 'broken ref' not in err:
            got = dict(l.split() for l in out.decode().splitlines())
            # git drops an empty or zeroed ref file from the list and exits 0: the file is the proof that something should be there
            if all(r in got for r in there): return got
        time.sleep(0.1)
    return None


def _repair_refs(root):
    """before a fetch: remove a broken copy of GitHub's refs (they are caches; git refuses to fetch over one)"""
    c = common_dir(root)
    for r in (*LEDGER_REFS, *MAIN_REFS):
        if c and (c / r).exists() and _git(root, 'cat-file', '-e', f'{r}^{{tree}}')[0]:
            print(f'records: the ref {r} is broken: removed, and read again from GitHub', file=sys.stderr)
            with contextlib.suppress(OSError): (c / r).unlink()


def _names(folder, suffix):
    """the files of a folder, sorted. A folder that is not there is empty; one that cannot be read RAISES (Path.glob would call it empty)."""
    try: names = os.listdir(folder)
    except FileNotFoundError: return []
    return [pathlib.Path(folder) / n for n in sorted(names) if n.endswith(suffix) and not n.startswith('.')]


def _tree(root, ref, prefix):
    """-> {path: blob sha} under `prefix` at `ref`; None when it cannot be read"""
    rc, out, _ = _git(root, 'ls-tree', '-r', '-z', ref, '--', prefix)
    if rc: return None
    res = {}
    for rec in out.split(b'\0'):
        if rec: meta, path = rec.split(b'\t', 1); res[path.decode()] = meta.split()[2].decode()
    return res


def _blobs(root, shas):
    want = [s for s in dict.fromkeys(shas) if s not in _BLOBS]
    if want:
        rc, out, _ = _git(root, 'cat-file', '--batch', input=('\n'.join(want) + '\n').encode(), timeout=60)
        i = 0
        while rc == 0 and i < len(out):
            nl = out.index(b'\n', i); head = out[i:nl].split(); i = nl + 1
            if len(head) != 3: continue
            n = int(head[2]); _BLOBS[head[0].decode()] = out[i:i + n]; i += n + 1
    return {s: _BLOBS.get(s) for s in shas}


# ---------- events ----------
def canonical(o): return json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def _digest(kind, data): return hashlib.sha256(canonical({'kind': kind, 'data': data}).encode()).hexdigest()[:12]


def _event_id(kind, utc, data): return f"{re.sub(r'[-:]', '', utc)}-{_digest(kind, data)}"


def _clean(kind, data):
    extra = set(data) - set(COLS[kind])
    if extra: raise ValueError(f'records: unknown column(s) {sorted(extra)} for {kind}')
    return {c: '' if data.get(c) is None else str(data.get(c)) for c in COLS[kind]}


def row_key(kind, row): return tuple(row.get(c) or '' for c in COLS[kind])


def line_of(kind, row):
    b = io.StringIO(); csv.writer(b, lineterminator='').writerow(row_key(kind, row)); return b.getvalue()


def _legacy_id(kind, row): return 'L-' + hashlib.sha256(line_of(kind, row).encode()).hexdigest()[:16]


def _key_shaped(*texts):
    """why nothing of this may be published, or None. A pattern list that cannot be loaded refuses too."""
    hit = _secret_in('\n'.join(texts))
    return None if hit is False else 'it holds something key-shaped' if hit else 'the list of key shapes (.githooks/secret-patterns.txt) cannot be loaded'


def _parse(kind, raw, stem=None):
    """-> (event, None) or (None, why it cannot be trusted)"""
    try:
        e = json.loads(raw); d = e['data']
        if set(e) != EVENT_KEYS or not all(isinstance(e[k], str) for k in ('by', 'machine')): return None, 'not a ledger event: a field is missing or unknown'
        if e['v'] != 1 or e['kind'] != kind or set(d) != set(COLS[kind]) or not all(isinstance(v, str) for v in d.values()): return None, 'not a ledger event of this kind'
        if not isinstance(e['id'], str) or not isinstance(e['utc'], str) or not isinstance(e['seq'], int): return None, 'bad id, utc or seq'
        if stem is not None and e['id'] != stem: return None, 'its id does not match its file name'
        if e['id'].startswith('L-'):
            if e['id'] != _legacy_id(kind, d): return None, 'its content does not match its id'
        elif not e['id'].endswith('-' + _digest(kind, d)): return None, 'its content does not match its id'
        if kind == 'costs' and not (STAMP.fullmatch(e['utc']) and e['utc'] == d['utc']): return None, 'its time is not YYYY-MM-DDTHH:MM:SSZ'
        if kind == 'costs' and not (amount_ok(d['est_usd']) and amount_ok(d['actual_usd'])): return None, 'its amount is not a sum of money'
    except (ValueError, KeyError, TypeError, AttributeError) as x: return None, f'unreadable ({type(x).__name__})'
    return e, None


def _month_lines(text): return [l for l in text.split('\n') if l.strip()]


def _main_month_files(root, refs):
    """-> [(where, text)] of records/costs/*.jsonl at main's refs; None when one cannot be read"""
    out = []; seen = set()
    for ref in MAIN_REFS:
        if ref not in refs or refs[ref] in seen: continue
        seen.add(refs[ref]); tree = _tree(root, refs[ref], 'records/costs')
        if tree is None: return None
        blobs = _blobs(root, list(tree.values()))
        for path, sha in tree.items():
            if path.endswith('.jsonl'):
                if blobs[sha] is None: return None
                out.append((f'{ref}:{path}', blobs[sha].decode(errors='replace')))
    return out


def _collect(kind, root, tracked=False):
    """-> ({id: (event, where)}, [damaged]). `tracked`: only what the files of this checkout hold (generated pages)."""
    root = _root(root); got = {}; bad = []

    def take(raw, where, stem=None):
        e, why = _parse(kind, raw, stem)
        if why: bad.append(f'{where}: {why}')
        else: got.setdefault(e['id'], (e, where))

    def files(folder):
        try: found = _names(folder, '.json')
        except OSError as x: bad.append(f'{folder}: cannot be read ({x.strerror})'); return
        for f in found:
            try: take(f.read_bytes(), str(f), f.stem)
            except OSError as x: bad.append(f'{f}: cannot be read ({x.strerror})')

    if kind == 'fix_rounds':
        try: months = [f for f in _names(root / 'records/fix_rounds', '') if f.is_dir()]
        except OSError as x: months = []; bad.append(f'records/fix_rounds: cannot be read ({x.strerror})')
        for m in months: files(m)
        return got, bad
    try: month_files = _names(root / 'records/costs', '.jsonl')
    except OSError as x: month_files = []; bad.append(f'records/costs: cannot be read ({x.strerror})')
    for f in month_files:
        try: lines = _month_lines(f.read_text(errors='replace'))
        except OSError as x: bad.append(f'{f}: cannot be read ({x.strerror})'); continue
        if not lines: bad.append(f'{f}: empty (a month file is never written empty)')
        for n, l in enumerate(lines, 1): take(l, f'{f}:{n}')
    if tracked: return got, bad
    refs = _refs(root)
    if refs is None: return got, bad + [f'{root}: git cannot list the ledger refs']
    main = _main_month_files(root, refs)
    if main is None: bad.append(f'{root}: git cannot read the month files of main'); main = []
    for where, text in main:
        for n, l in enumerate(_month_lines(text), 1): take(l, f'{where}:{n}')
    files(spool_dir(root) / 'costs')
    seen = set()
    for ref in LEDGER_REFS:
        if ref not in refs or refs[ref] in seen: continue
        seen.add(refs[ref]); tree = _tree(root, refs[ref], 'costs')
        if tree is None: bad.append(f'{ref}: cannot be read'); continue
        blobs = _blobs(root, list(tree.values()))
        for path, sha in tree.items():
            if not path.endswith('.json'): continue
            if blobs[sha] is None: bad.append(f'{ref}:{path}: cannot be read')
            else: take(blobs[sha], f'{ref}:{path}', pathlib.PurePosixPath(path).stem)
    return got, bad


def _order(kind):
    return (lambda e: (e['utc'], e['seq'], e['id'])) if kind == 'costs' else (lambda e: (e['seq'], e['utc'], e['id']))


def read(kind, *, root=None, tracked=False):
    """the events, one per id, in the same order on every machine. A damaged one is left out with a warning (damaged() lists them)."""
    got, bad = _collect(kind, root, tracked)
    for b in bad:
        if b not in _WARNED: _WARNED.add(b); print(f'records: WARNING, not counted: {b}', file=sys.stderr)
    return sorted((e for e, _ in got.values()), key=_order(kind))


def damaged(root=None, kind='costs'):
    """everything that makes the total unknowable: an unreadable or altered event, a source that cannot be read, a frozen row gone. -> [why]; [] = the sum can be trusted"""
    bad = _collect(kind, root)[1]
    if kind != 'costs': return bad
    root = _root(root)
    if common_dir(root) is None: bad.append(f'{root}: not a git copy, so the ledger of the other work copies cannot be read')
    try: _csv_sound((root / COSTS_CSV).read_bytes(), COSTS_CSV, bad)
    except OSError as x: bad.append(f'{COSTS_CSV}: cannot be read ({x.strerror})')
    main_csv_rows(kind, root, bad)
    return bad + _frozen_lost(root)


def _csv_sound(raw, where, bad):
    """a cost CSV that reads as fewer rows than it holds is damaged: the header, eight columns in every row, a sum of money in both amounts"""
    try: rows = _csv_rows(raw.decode())
    except (UnicodeDecodeError, csv.Error) as x: bad.append(f'{where}: cannot be read ({type(x).__name__})'); return
    if not rows or rows[0] != COLS['costs']: bad.append(f'{where}: empty, or its first line is not the column names'); return
    for r in rows[1:]:
        if len(r) != len(COLS['costs']): bad.append(f'{where}: a row does not have {len(COLS["costs"])} columns: {",".join(r)[:80]}')
        elif not (amount_ok(r[5]) and amount_ok(r[6])): bad.append(f"{where}: a row's amount is not a sum of money: {r[4][:60]}")


def unproven(root=None):
    """damaged(), plus: with an origin, GitHub's ledger must have been read at least once, and its refs must be there. Both money guards use this."""
    root = _root(root); bad = damaged(root)
    if common_dir(root) is None: return bad
    rc = _git(root, 'config', '--get', 'remote.origin.url')[0]
    if rc == 1: return bad      # no origin: there is nothing elsewhere to read
    if rc: return bad + ['git cannot say whether there is an origin']
    st = _state(root); refs = _refs(root) or {}
    if not st.get('fetched'): bad.append("GitHub's ledger has never been read from this clone (python3 scripts/records.py sync, with the network up)")
    else:
        if not any(r in refs for r in MAIN_REFS): bad.append("main's copy of the ledger cannot be found (no ref for GitHub's main)")
        if st.get('there') and not any(r in refs for r in LEDGER_REFS): bad.append("GitHub has a `records` branch and this clone's copy of it is gone")
    return bad


def _frozen_lost(root):
    """the frozen rows must still be there (rows added after them are counted, so they do not matter here; check() reports them)"""
    pin = root / LEGACY_PIN
    if not pin.is_file(): return []
    out = []
    try:
        for l in pin.read_text().splitlines():
            sha, path, n = l.split(); f = root / path
            if not f.is_file() or hashlib.sha256(b''.join(f.read_bytes().splitlines(True)[:int(n)])).hexdigest() != sha:
                out.append(f'{path}: a frozen row is missing or changed. First python3 scripts/records.py adopt-worktrees (it keeps an actual that was filled in), then git checkout -- {path}')
    except (OSError, ValueError) as x: out.append(f'{LEGACY_PIN}: cannot be read ({type(x).__name__})')
    return out


def main_csv_rows(kind, root=None, bad=None):
    """rows of the frozen CSV as main holds it (an old-style branch that landed appends there). bad: gets a line for each ref that cannot be read"""
    refs = _refs(root); out = []; seen = set()
    if refs is None:
        if bad is not None: bad.append('git cannot list the ledger refs')
        return out
    for ref in MAIN_REFS:
        if ref not in refs or refs[ref] in seen: continue
        seen.add(refs[ref]); tree = _tree(root, refs[ref], CSVS[kind])
        if tree is None and bad is not None: bad.append(f'{ref}: {CSVS[kind]} cannot be read')
        if tree == {} and bad is not None: bad.append(f'{ref}: {CSVS[kind]} is not there')
        if tree:
            raw = _blobs(root, list(tree.values()))[tree[CSVS[kind]]]
            if raw is None and bad is not None: bad.append(f'{ref}: {CSVS[kind]} cannot be read')
            if raw is not None and bad is not None: _csv_sound(raw, f'{ref}:{CSVS[kind]}', bad)
            if raw is not None: out += list(csv.DictReader(io.StringIO(raw.decode(errors='replace'))))
    return out


def _secret_in(text):
    """True / False; None when the list of key shapes cannot be used (then nothing is published)"""
    try:
        spec = importlib.util.spec_from_file_location('ys_secret_patterns', HERE / '.githooks/secret_patterns.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        return bool(m.find(text))
    except Exception: return None


def _now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def add(kind, data, *, root=None, sync=True):
    """write one event, on disk before this returns. The same row gives the same id, so a retry writes nothing new. -> id"""
    root = _root(root); data = _clean(kind, data)
    if kind == 'costs' and not (amount_ok(data['est_usd']) and amount_ok(data['actual_usd'])): raise ValueError(f"records: REFUSED, not a sum of money: est {data['est_usd']!r}, actual {data['actual_usd']!r}")
    by = os.environ.get('YS_AGENT_ID', '')
    why = _key_shaped(*data.values(), canonical(data), by)
    if why: raise Secret(f'records: REFUSED, {why}: the {kind} row was not written')
    now = _now()
    if kind == 'costs':
        utc = data['utc'] = data['utc'] or now; folder = spool_dir(root) / 'costs'; seq = time.time_ns()
        if not STAMP.fullmatch(utc): raise ValueError(f'records: REFUSED, the time {utc!r} is not YYYY-MM-DDTHH:MM:SSZ')
    else:
        utc = now; data['date'] = data['date'] or now[:10]; folder = root / 'records/fix_rounds' / data['date'][:7]
        have = read(kind, root=root); seq = 1 + max((e['seq'] for e in have), default=0)
    eid = _event_id(kind, utc, data)
    f = folder / f'{eid}.json'
    if not (f.is_file() and _parse(kind, f.read_bytes(), eid)[0]):      # a damaged file of this id is written again, whole
        ev = dict(v=1, kind=kind, id=eid, utc=utc, seq=seq, by=by, machine=machine(root), data=data)
        _write(f, canonical(ev) + '\n')
    if sync and kind == 'costs': _spawn_sync(root)
    return eid


def write_cost(row, root=None):
    """the writers' one door. The spool cannot be written: the row goes to this work copy's costs.csv, loudly (adopt-legacy converts it later).
    Both fail: it raises, and a launcher that has not uploaded yet stops there."""
    row = dict(row, utc=row.get('utc') or _now())      # stamped before either door is tried
    try: add('costs', row, root=root); return 'spool'
    except OSError as e:
        print(f'records: the cost ledger cannot be written ({e}): the row is appended to {COSTS_CSV} instead; then run python3 scripts/records.py adopt-legacy', file=sys.stderr)
        append_csv('costs', _root(root) / COSTS_CSV, _clean('costs', row)); return 'csv'


def append_csv(kind, path, row):
    path = pathlib.Path(path); new = not path.exists() or path.stat().st_size == 0
    path.parent.mkdir(parents=True, exist_ok=True)
    glue = '' if new or path.read_bytes().endswith(b'\n') else '\n'
    with open(path, 'a', newline='') as fh:
        fh.write(glue)
        if new: fh.write(','.join(COLS[kind]) + '\n')
        fh.write(line_of(kind, row) + '\n'); fh.flush(); os.fsync(fh.fileno())


# ---------- sharing ----------
def _spawn_sync(root):
    """push in a process of its own: add() never waits for the network"""
    if os.environ.get('YS_RECORDS_SYNC') == 'off' or common_dir(root) is None: return
    with contextlib.suppress(OSError):
        subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), 'sync', '--root', str(root)], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=_env(), start_new_session=True)


def has_origin(root=None):
    return common_dir(root) is not None and _git(root, 'config', '--get', 'remote.origin.url')[0] == 0


def _fetch(root):
    """-> (ok, records branch there, why). Reads `records` and main into refs/records/*; moves no branch of this clone."""
    rc, out, err = _git(root, 'ls-remote', 'origin', 'refs/heads/records', 'refs/heads/main')
    if rc: return False, False, err.strip()[-200:]
    _repair_refs(root)      # only with GitHub answering: offline a broken ref stays and refuses, rather than falling back to an older copy
    there = {l.split()[1] for l in out.decode().splitlines()}
    specs = [f'+{r}:{to}' for r, to in (('refs/heads/records', REF_REMOTE), ('refs/heads/main', REF_MAIN)) if r in there]
    if specs:
        rc, _, err = _git(root, 'fetch', '--quiet', '--atomic', '--no-tags', '--refmap=', 'origin', *specs)      # both or neither: a pruned event must never be seen without the main that holds it
        if rc: return False, False, err.strip()[-200:]
    _note(root, fetched=time.time(), there='refs/heads/records' in there)
    return True, 'refs/heads/records' in there, ''


def refresh(max_age=60, *, root=None):
    """read GitHub's ledger unless it was read in the last `max_age` seconds. -> True when it is that fresh"""
    root = _root(root)
    if not has_origin(root): return False
    if max_age and 0 <= time.time() - float(_state(root).get('fetched') or 0) < max_age: return True
    try:
        with _lock(root) as mine:      # never beside a sync: two fetches of one ref fail on git's ref lock, and both write sync.json
            return _fetch(root)[0] if mine else False
    except OSError: return False


@contextlib.contextmanager
def _lock(root):
    import fcntl
    d = spool_dir(root); d.mkdir(parents=True, exist_ok=True)
    with open(d / 'sync.lock', 'a') as fh:
        end = time.time() + LOCK_WAIT
        while True:
            try: fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB); yield True; return
            except BlockingIOError:
                if time.time() > end: yield False; return
                time.sleep(0.1)


def _ids_of(files):
    out = set()
    for _, text in files:
        for l in _month_lines(text):
            e, _why = _parse('costs', l)
            if e: out.add(e['id'])
    return out


def _spool_events(root):
    out = []
    for f in _names(spool_dir(root) / 'costs', '.json'):
        e, why = _parse('costs', f.read_bytes(), f.stem)
        if e: out.append((e, f))
    return out


def _commit(root, parent, add_files, drop):
    """a commit of the `records` tree: the parent's files, plus add_files {path: bytes}, minus drop. -> sha or None"""
    index = spool_dir(root) / f'index.{os.getpid()}'; env = dict(GIT_INDEX_FILE=str(index), GIT_AUTHOR_NAME='Claude', GIT_AUTHOR_EMAIL='noreply@anthropic.com',
                                                             GIT_COMMITTER_NAME='Claude', GIT_COMMITTER_EMAIL='noreply@anthropic.com')
    try:
        index.unlink(missing_ok=True)
        if _git(root, 'read-tree', parent or '--empty', env=env)[0]: return None
        lines = []
        for path, data in add_files.items():
            rc, out, _ = _git(root, 'hash-object', '-w', '--stdin', input=data, env=env)
            if rc: return None
            lines.append(f'100644 {out.decode().strip()}\t{path}')
        lines += [f'0 {"0" * 40}\t{p}' for p in drop]
        if _git(root, 'update-index', '--index-info', input=('\n'.join(lines) + '\n').encode(), env=env)[0]: return None
        rc, tree, _ = _git(root, 'write-tree', env=env)
        if rc: return None
        msg = f'records: +{len(add_files)} -{len(drop)}'
        rc, out, _ = _git(root, 'commit-tree', tree.decode().strip(), *(['-p', parent] if parent else []), '-m', msg, env=env)
        return None if rc else out.decode().strip()
    finally: index.unlink(missing_ok=True)


def sync(*, root=None, prune=False):
    """the union of GitHub's `records` tree and this machine's events, pushed. `prune` removes what main now holds. -> one line; never raises"""
    root = _root(root)
    try: return _sync(root, prune)
    except Exception as e: return f'failed: {type(e).__name__}: {str(e)[:200]}'


def _sync(root, prune):
    if not has_origin(root): return 'skipped: no origin to share with'
    with _lock(root) as mine:
        if not mine: return 'failed: another sync holds the lock'
        why = ''
        for _try in range(3):
            ok, there, why = _fetch(root)
            if not ok: return f'failed: GitHub cannot be read ({why})'
            refs = _refs(root)
            main = None if refs is None else _main_month_files(root, {k: v for k, v in refs.items() if k == REF_MAIN})
            if main is None: return 'failed: git cannot read what main holds'
            held = _ids_of(main); parent = refs.get(REF_REMOTE)
            tree = _tree(root, parent, 'costs') if parent else {}
            if tree is None: return 'failed: the records tree cannot be read'
            new = {}; refused = 0
            for e, f in _spool_events(root):
                path = f"costs/{e['utc'][:7]}/{e['id']}.json"
                if e['id'] in held or path in tree: continue
                raw = f.read_bytes(); hit = _secret_in('\n'.join([*e['data'].values(), e['by'], raw.decode(errors='replace')]))
                if hit is None: return 'failed: the list of key shapes cannot be read, so nothing is published'
                if hit: refused += 1; continue
                new[path] = raw
            drop = [p for p in tree if pathlib.PurePosixPath(p).stem in held] if prune else []
            tail = f', {refused} held back as key-shaped' if refused else ''
            if not new and not drop and (there or not parent): return 'ok: nothing to push' + tail
            sha = _commit(root, parent, new, drop)
            if not sha: return 'failed: the records commit could not be built'
            rc, _, err = _git(root, 'push', '--quiet', '--no-verify', 'origin', f'{sha}:refs/heads/records')
            if rc == 0:
                _git(root, 'update-ref', REF_REMOTE, sha); _note(root, pushed=time.time(), there=True)
                return f'ok: pushed {len(new)}, pruned {len(drop)}' + tail
            why = err.strip()[-200:]
        return f'failed: the push was refused 3 times ({why})'


def only_here(root=None):
    """-> [(event, spool file)] that GitHub does not hold, as last read"""
    root = _root(root); refs = _refs(root) or {}; held = set()
    held |= _ids_of(_main_month_files(root, refs) or [])
    held |= _ids_of([(str(f), f.read_text(errors='replace')) for f in (root / 'records/costs').glob('*.jsonl')])
    for ref in LEDGER_REFS:
        if ref in refs: held |= {pathlib.PurePosixPath(p).stem for p in (_tree(root, refs[ref], 'costs') or {})}
    return [(e, f) for e, f in _spool_events(root) if e['id'] not in held]


def unseen_minutes(root=None):
    """None when no other machine logged a cost in the last 7 days; else the minutes since GitHub's ledger was last read (inf: never)"""
    root = _root(root); me = machine(root); since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ')
    at = _state(root).get('fetched')
    stale = has_origin(root) and (not at or time.time() - float(at) > 86400)      # a day unread: another machine may have spent without this one knowing
    if not stale and not any(e.get('machine') not in (me, '', 'legacy') and e['utc'] >= since for e in read('costs', root=root)): return None
    at = _state(root).get('fetched')
    return float('inf') if not at else (time.time() - float(at)) / 60


# ---------- landing, the old files, rollback ----------
def _csv_rows(text):
    return [r for r in csv.reader(io.StringIO(text)) if r]


def _dicts(path):
    f = pathlib.Path(path)
    return list(csv.DictReader(io.StringIO(f.read_text(errors='replace')))) if f.is_file() else []


def fold(root=None):
    """append the events main does not hold yet to records/costs/<month>.jsonl (a tracked file of a public repo, so each line is scanned). -> how many"""
    root = _root(root); refs = _refs(root)
    main = None if refs is None else _main_month_files(root, refs)
    if main is None: raise ValueError('git cannot read what main holds: nothing was folded')
    held = _ids_of([(str(f), f.read_text(errors='replace')) for f in _names(root / 'records/costs', '.jsonl')]) | _ids_of(main)
    frozen = {row_key('costs', r) for r in _dicts(root / COSTS_CSV)}
    months = collections.defaultdict(list)
    for e in read('costs', root=root):
        if e['id'] in held or row_key('costs', e['data']) in frozen: continue
        line = canonical(e); why = _key_shaped(line, *e['data'].values(), e['by'])
        if why and 'loaded' in why: raise ValueError(f'{why}: nothing was folded')
        if why: print(f"records: NOT folded, {why}: event {e['id']} stays on this machine; remove the key from it", file=sys.stderr); continue
        months[e['utc'][:7]].append(line)
    for month, lines in sorted(months.items()):
        f = root / 'records/costs' / f'{month}.jsonl'; old = f.read_text() if f.exists() else ''
        if old and not old.endswith('\n'): old += '\n'
        _write(f, old + ''.join(l + '\n' for l in lines))
    return sum(map(len, months.values()))


def _row_ok(r): return len(r) == len(COLS['costs']) and bool(STAMP.fullmatch(r[0])) and amount_ok(r[5]) and amount_ok(r[6])


def _settled(old, new):
    """the same row with only its actual filled in: what the old `settle` did"""
    return len(old) == len(new) == 8 and not old[6] and bool(new[6]) and old[:6] == new[:6] and old[7] == new[7]


def supersede(rows):
    """a cost row and the same row with its actual filled in are one purchase: the one without the actual is left out. -> rows"""
    six = lambda r: tuple(r.get(c) or '' for c in COLS['costs'][:6])
    done = {six(r) for r in rows if r.get('actual_usd') and r.get('est_usd')}
    return [r for r in rows if r.get('actual_usd') or six(r) not in done]


def _put_legacy(kind, row, root):
    """one old CSV row as an event with an id every machine agrees on. -> True when it is new"""
    d = dict(zip(COLS[kind], row)); eid = _legacy_id(kind, d)
    if any(e['id'] == eid for e in read(kind, root=root)): return False
    why = _key_shaped(*row)
    if why: raise Secret(f'records: a {kind} row is not adopted: {why}')
    if kind == 'costs' and not _row_ok(row): raise ValueError(f'a row without a time (YYYY-MM-DDTHH:MM:SSZ) or a sum of money is not adopted: {",".join(row)[:100]}')
    if kind == 'costs':
        utc, folder, seq = d['utc'], spool_dir(root) / 'costs', 0
    else:
        utc, folder = d['date'] + 'T00:00:00Z', root / 'records/fix_rounds' / d['date'][:7]
        seq = 1 + max((e['seq'] for e in read(kind, root=root)), default=0)
    _write(folder / f'{eid}.json', canonical(dict(v=1, kind=kind, id=eid, utc=utc, seq=seq, by='', machine='legacy', data=d)) + '\n')
    return True


def _show(root, ref, path):
    rc, out, _ = _git(root, 'show', f'{ref}:{path}')
    return None if rc else out


def adopt_legacy(base, root=None):
    """rows a branch added to the frozen CSVs, against `base`: each becomes an event, then the file is put back byte for byte. -> events made"""
    root = _root(root); plan = []
    for kind, path in CSVS.items():
        was = _show(root, base, path); f = root / path
        if was is None: raise ValueError(f'{path} cannot be read at {base}')
        now = f.read_bytes() if f.exists() else b''
        if now == was: continue
        old = collections.Counter(map(tuple, _csv_rows(was.decode()))); extra = []
        left = old.copy()
        for r in map(tuple, _csv_rows(now.decode())):
            if left[r]: left[r] -= 1
            else: extra.append(r)
        gone = [r for r in (+left).elements() if not any(_settled(r, e) for e in extra)]
        if gone: raise ValueError(f'{path}: a line that is at {base} is gone or changed: that is edited history, not an added row. If it holds an actual that was filled in, run adopt-worktrees first; then put the line back by hand')
        wrong = [r for r in extra if not _row_ok(r)]
        if wrong: raise ValueError(f'{path}: an added row needs {len(COLS[kind])} columns, a time (YYYY-MM-DDTHH:MM:SSZ) and sums of money; put it right by hand: {",".join(wrong[0])[:120]}')
        plan.append((kind, f, was, extra))
    n = 0
    for kind, f, was, extra in plan:      # every file is checked before any is touched; events first, so a kill between loses nothing
        n += sum(_put_legacy(kind, r, root) for r in extra)
        _write(f, was)
    return n


def adopt_worktrees(root=None, dry_run=False, skipped=None):
    """cost rows that are in some work copy's costs.csv and not in main's: each becomes an event. No work copy is changed. -> [(work copy, row)]"""
    root = _root(root)
    base = next((t for t in (_show(root, r, COSTS_CSV) for r in ('origin/main', REF_MAIN, 'HEAD')) if t is not None), None)
    if base is None: raise ValueError('main\'s costs.csv cannot be read')
    have = {tuple(r) for r in _csv_rows(base.decode())}
    have |= {row_key('costs', e['data']) for e in read('costs', root=root)}
    rc, out, err = _git(root, 'worktree', 'list', '--porcelain')
    if rc: raise ValueError(f'git worktree list failed: {err[:200]}')
    found = []
    for wt in [l[9:] for l in out.decode().splitlines() if l.startswith('worktree ')]:
        f = pathlib.Path(wt) / COSTS_CSV
        if not f.is_file(): continue
        for r in map(tuple, _csv_rows(f.read_text(errors='replace'))):
            if r in have or (len(r) == 8 and r[2] != 'youtube-studio'): continue      # (the column names are such a row)
            why = 'not 8 columns, a time and sums of money' if not _row_ok(r) else _key_shaped(*r)
            if why:
                print(f'records: NOT adopted ({why}), in {f}: {r[0] if "key" in why else ",".join(r)[:100]}', file=sys.stderr); have.add(r)
                if skipped is not None: skipped.append((wt, r))
                continue
            have.add(r); found.append((wt, r))
    if not dry_run:
        for _, r in found: _put_legacy('costs', r, root)
    return found


def export_legacy(root=None):
    """rollback: every event appended to the CSV, at the end, so the old readers see every row. -> how many"""
    root = _root(root); n = 0
    for kind, path in CSVS.items():
        f = root / path; have = {row_key(kind, r) for r in _dicts(f)}
        for data in supersede([e['data'] for e in read(kind, root=root)]):
            k = row_key(kind, data)
            why = _key_shaped(*data.values())
            if why: print(f'records: NOT exported, {why}: {data["utc"]}', file=sys.stderr)
            elif k not in have: append_csv(kind, f, data); have.add(k); n += 1
    return n


def freeze(root=None):
    root = _root(root)
    lines = [f"{hashlib.sha256(b).hexdigest()}  {p}  {b.count(chr(10).encode())}" for p, b in ((p, (root / p).read_bytes()) for p in CSVS.values())]
    _write(root / LEGACY_PIN, '\n'.join(lines) + '\n')


def _as_frozen(root, f, path, sha, n):
    """the pinned bytes, or main's own file while its pinned first lines are intact (an old-style branch that landed appended a row there)"""
    if not f.is_file(): return False
    now = f.read_bytes()
    if hashlib.sha256(now).hexdigest() == sha: return True
    if hashlib.sha256(b''.join(now.splitlines(True)[:n])).hexdigest() != sha: return False
    return any(_show(root, ref, path) == now for ref in MAIN_REFS)


def frozen_problems(root=None):
    root = _root(root); pin = root / LEGACY_PIN
    if not pin.is_file(): return []
    out = []
    for l in pin.read_text().splitlines():
        sha, path, n = l.split()
        f = root / path
        if not _as_frozen(root, f, path, sha, int(n)):
            out.append(f'{path} is frozen and differs from {LEGACY_PIN}: rows added by older code become events with python3 scripts/records.py adopt-legacy')
    return out


def against(base, root=None):
    """what history forbids, against `base`: an event file changed or deleted, a month file not grown at its end only, a frozen file changed. -> problems"""
    root = _root(root); out = []
    rc, listed, err = _git(root, 'ls-tree', '-r', '--name-only', base, '--', 'records', *CSVS.values())
    if rc: return [f'records: {base} cannot be read: {err.strip()[:150]}']
    listed = listed.decode().splitlines(); frozen = LEGACY_PIN in listed
    for path in listed:
        f = root / path
        if path.startswith('records/fix_rounds/'):
            if not f.is_file() or f.read_bytes() != _show(root, base, path): out.append(f'{path}: an event that was there at {base[:10]} is removed or changed (events are only added)')
        elif path.startswith('records/costs/') and path.endswith('.jsonl'):      # a union merge of two landings may interleave lines; none may go
            was = _show(root, base, path)
            if was is None or not f.is_file() or collections.Counter(was.split(b'\n')) - collections.Counter(f.read_bytes().split(b'\n')):
                out.append(f'{path}: month files only grow; a line that was there at {base[:10]} is removed or changed')
        elif frozen and (path == LEGACY_PIN or path in CSVS.values()):
            # a copy that is still exactly the pinned file is fine: main may have got a row from an old branch that this copy has not merged yet
            pinned = path in CSVS.values() and f.is_file() and f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {path} " in (_show(root, base, LEGACY_PIN) or b'').decode()
            if not f.is_file() or (not pinned and f.read_bytes() != _show(root, base, path)): out.append(f'{path} is frozen and was changed since {base[:10]}: added rows become events with python3 scripts/records.py adopt-legacy')
    return out


def check(root=None):
    """-> problems"""
    root = _root(root); out = [f'damaged: {b}' for k in ('costs', 'fix_rounds') for b in damaged(root, k)]
    out += frozen_problems(root)      # (the same event twice in a month file, after a union merge, counts once: nothing to report)
    old = [e for e, f in only_here(root) if time.time() - f.stat().st_mtime > UNSHARED_MINUTES * 60]
    if old and has_origin(root): out.append(f'{len(old)} cost row(s) older than {UNSHARED_MINUTES} min exist only on this machine: python3 scripts/records.py sync')
    return out


# ---------- command line ----------
def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['add', 'sync', 'status', 'check', 'fold', 'adopt-legacy', 'adopt-worktrees', 'export-legacy', 'freeze', 'show'])
    ap.add_argument('kind', nargs='?', default='costs', choices=['costs'])
    ap.add_argument('--root', default=None); ap.add_argument('--prune', action='store_true'); ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--base', default='')
    ap.add_argument('--what'); ap.add_argument('--est', default=''); ap.add_argument('--actual', default=''); ap.add_argument('--service', default='huggingface')
    ap.add_argument('--branch', default=''); ap.add_argument('--approved-by', default='run limit $3 on the estimate'); ap.add_argument('--month', default='')
    o = ap.parse_args(argv); root = _root(o.root)
    try:
        if o.cmd == 'add':
            if not o.what or o.est + o.actual == '': ap.error('add costs needs --what and --est or --actual')
            for v in (o.est, o.actual):
                if v: float(v)
            branch = o.branch or _git(root, 'rev-parse', '--abbrev-ref', 'HEAD')[1].decode().strip() or 'unknown'
            write_cost(dict(utc='', branch=branch, project='youtube-studio', service=o.service, what=o.what, est_usd=o.est, actual_usd=o.actual, approved_by=o.approved_by), root)
            print('logged; ' + sync(root=root))
        elif o.cmd == 'sync':
            line = sync(root=root, prune=o.prune); print(line); return 1 if line.startswith('failed') else 0
        elif o.cmd == 'status':
            st = _state(root); ago = lambda k: f"{(time.time() - st[k]) / 60:.0f} min ago" if st.get(k) else 'never'
            print(f"ledger of this clone: {spool_dir(root)}\nevents written here: {len(_spool_events(root))}; only on this machine: {len(only_here(root))}\nGitHub read {ago('fetched')}, pushed {ago('pushed')}; damaged: {len(damaged(root))}")
        elif o.cmd == 'check':
            bad = check(root); print('\n'.join(bad) if bad else 'records: ok'); return 1 if bad else 0
        elif o.cmd == 'fold':
            if has_origin(root) and not refresh(0, root=root): raise ValueError('GitHub cannot be read, and folding against an old main puts events in twice: nothing was folded')
            print(f'folded {fold(root)} event(s) into records/costs/')
        elif o.cmd == 'adopt-legacy':
            base = o.base
            if not base:      # origin/main when this copy holds all of its rows; else where this branch left it
                rows = lambda t: collections.Counter(map(tuple, _csv_rows(t.decode())))
                ok = all((w := _show(root, 'origin/main', p)) is not None and not (rows(w) - rows((root / p).read_bytes())) for p in CSVS.values())
                base = 'origin/main' if ok else _git(root, 'merge-base', 'HEAD', 'origin/main')[1].decode().strip()
            print(f'adopted {adopt_legacy(base, root)} row(s) added against {base[:12]}; the frozen CSV is as it is there')
        elif o.cmd == 'adopt-worktrees':
            sys.path.insert(0, str(HERE / 'pipeline/qa')); import spend
            refresh(0, root=root); month = o.month or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m')
            rows = spend.read(root=root); before = spend.spend(month=month, rows=rows)
            skipped = []; found = adopt_worktrees(root, o.dry_run, skipped)
            for wt, r in found: print(f'{pathlib.Path(wt).name}: {r[0]} est {r[5] or "-"} actual {r[6] or "-"}  {r[4][:90]}')
            after = spend.spend(month=month, rows=rows + [dict(zip(COLS['costs'], r)) for _, r in found])
            print(f'{len(found)} row(s) {"would be" if o.dry_run else ""} adopted; {month}: ${before:.2f} before, ${after:.2f} with them' + ('' if o.dry_run else '; ' + sync(root=root)))
            if skipped: print(f'{len(skipped)} row(s) NOT adopted (named above): put them right and run again'); return 1
        elif o.cmd == 'export-legacy': print(f'exported {export_legacy(root)} row(s) into the CSV')
        elif o.cmd == 'freeze': freeze(root); print(f'wrote {LEGACY_PIN}')
        elif o.cmd == 'show':
            for e in read('costs', root=root):
                if e['utc'].startswith(o.month): print(line_of('costs', e['data']))
    except (ValueError, OSError) as e: print(f'records: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

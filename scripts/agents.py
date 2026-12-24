#!/usr/bin/env python3
"""Parallel agents: who is working where, and what stops them clashing (Albert, 21 Dec 2026 23:58 ET). Plain words: docs/AGENTS_PARALLEL.md.

State lives in the repo's common git folder (.git/agents/), so every worktree of this clone sees it and git never tracks it.
A SEPARATE CLONE (another machine, a fresh cloud session, a GitHub runner) does NOT see it.

  agents.py register ID --role R [--parent SESSION] [--worktree DIR] [--branch B] [--area PATH ...] [--read-only]
  agents.py heartbeat ID            agents.py done ID [--force "why"]         agents.py list [--all]        agents.py check
  agents.py lease ID PATH ...       agents.py release ID [PATH ...]
  agents.py whoami                  your name: AGENT_ID, or the id of the chat working in this folder (main-<folder>-xxxx)
  agents.py lead [ID] [--check]     the one orchestrator lease (exit 3 = someone else holds it)
  agents.py report ID FILE          agents.py evidence [ID] | --cite FILE
  agents.py reviewed BRANCH REPORT COMMIT
  agents.py ship-acquire BRANCH PID | ship-phase BRANCH PHASE | ship-release BRANCH PID | ship-release --force "why" | ship-review BRANCH [--no-review-check "why"]
  agents.py hook-commit             (.githooks/pre-commit)

Names come from the AGENT_ID environment variable; every chat has its own id (whoami). An agent is STALE after AGENTS_STALE_MIN minutes (30) without a
heartbeat, or after a restart of the machine. A convention backed by hooks, not a lock against someone who sets the wrong name on purpose."""
import collections
import argparse, pathlib, contextlib, csv, io, fcntl, fnmatch, hashlib, json, os, re, subprocess, sys, time

STALE_MIN = float(os.environ.get('AGENTS_STALE_MIN', '30'))
SHIP_HOLD_MIN = float(os.environ.get('SHIP_HOLD_MIN', '90'))      # a cut-off ship with an open pull request keeps its turn this long
HELD = ('pushed', 'green', 'merged')                              # ship phases that have a pull request open or merged
# Pages every agent may write in its own worktree (the step and state tools rebuild them); never part of a lease.
RECORDS = ('sessions/*', 'learning/retros/*', 'content/BOARD.md', 'projects/*/STATE.md',
           'evals/LESSONS_INDEX.md', 'learning/agents/*.md', 'learning/carried/*.txt', 'channel/CURRENT_RULES.md', 'docs/reviews/*.md')   # ship's prepare commits the generated ones
# ops/fix_rounds.csv (APPEND_ONLY_RECORDS below) is also never part of a lease, but only for a commit that adds lines at its end.
# After a review, these may still change without a new one: record pages only, never a script.
RECORD_DIRS = ('sessions/', 'learning/', 'memory/', 'evals/', 'content/BOARD.md', 'projects/')
RECORD_EXT = ('.md', '.json', '.jsonl', '.csv', '.txt')
AGENT_PAGES = ('*CLAUDE.md', '*CLAUDE.local.md', '*AGENTS.md', '*GEMINI.md', '*/.claude/*')      # loaded as instructions from any folder
NOT_RECORDS = ('memory/DECISIONS.md', 'memory/APPROVALS.md', 'memory/CORRECTIONS.md', '*.schema.json', 'content/*/status.md', 'learning/LOOP.md', 'evals/README.md', 'evals/golden/*',
               'projects/*/PROJECT.md', 'projects/*/RUNBOOK.md', *AGENT_PAGES)   # decisions, approvals, contracts, his boxes, instructions.
# A page that can carry his words or his approval is never a free record and never passes after a PASS (memory/CORRECTIONS.md is read as his
# approval by scripts/rules_kb.py; ops/asks.yaml holds his answers).
RECORD_FILES = ('content/*/handoff/*.md', 'content/*/audits/*.md', '.claude/skills/*/LEARNINGS.md',
                'channel/CURRENT_RULES.md', 'docs/reviews/*.md')     # generated (state.py check holds it to a fresh build) · saved review reports
APPEND_ONLY_RECORDS = ('ops/fix_rounds.csv', 'ops/review_debt.csv')  # a record only while the rows the reviewer saw are all still there, unchanged
# Line files two branches both add to. After a merge of main, main's lines then exactly the branch's own reviewed lines is proof that nothing else
# was written (scripts/merge_main.sh writes them that way), so no new review is needed for them (Albert, 23 Dec 2026 20:28 ET).
MERGE_LINES = APPEND_ONLY_RECORDS + ('memory/DECISIONS.md', 'memory/ARCHIVE.md', 'sessions/costs.csv', 'evals/gate_log.csv')

# What may ship with NO review at all, and does not count against the review-after limit (Albert, 23 Dec 2026 about 21:10 ET, question card:
# records- and docs-only changes ship with no review: "Yes (Recommended)"): record pages, and plain pages under docs/ that no agent loads as
# instructions. Everything not named here needs a review. docs/SHIPPING.md holds the same lists in words.
FREE_RECORDS = ('sessions/*', 'memory/*.md', 'ops/*.csv', 'learning/*.md', 'learning/*.jsonl', 'learning/*.txt', 'evals/*.md', 'evals/*.csv',
                'evals/*.jsonl', 'docs/reviews/*.md', 'content/BOARD.md', 'projects/*/STATE.md')
FREE_EXT = ('.md', '.json', '.jsonl', '.csv', '.txt')
NOT_FREE = ('memory/APPROVALS.md', 'memory/CORRECTIONS.md', 'learning/LOOP.md', 'evals/README.md', 'evals/golden/*', '*.schema.json')      # approvals and instructions
INSTRUCTION_DOCS = ('docs/SHIPPING.md', 'docs/CLOUD_CHECKS.md', 'docs/AGENTS_PARALLEL.md', 'docs/redesign/*')
LOADERS = ('AGENTS.md', '.claude', 'channel', 'continuity', '.agent-team.yaml', 'pipeline', 'scripts', '.github', '.githooks')


class Refused(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg); self.code = code


def git(*args, cwd=None, check=True):
    env = None
    if cwd is not None:      # a hook hands down its own GIT_DIR: clear it before asking about another folder
        env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR')}
    r = subprocess.run(['git', *args], cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode and check: raise Refused(f'git {" ".join(args)} failed: {r.stderr.strip()[:200]}')
    return r.stdout.strip() if not r.returncode else None


def answer(*args):
    """git for a question whose "no" is exit 1 (no such ref, no common commit): None then. Any other failure refuses: it is never read as "no"
    (24 Dec 2026, FI-3: a failing read of origin/main made the review check fall back to the local main and say the record was fine)."""
    r = subprocess.run(['git', *args], capture_output=True, text=True)
    if r.returncode not in (0, 1): raise Refused(f'git {" ".join(args)} failed: {r.stderr.strip()[:200]}')
    return r.stdout.strip() if not r.returncode else None


def show(rev, path):
    """-> PATH's text at REV ('' = the staged one), or None when it is not there. A git call that fails refuses: it is never read as an empty page."""
    listed = git('ls-files', '-s', '--full-name', '--', f':/{path}') if rev == '' else git('ls-tree', '--full-tree', rev, '--', path)
    if not listed: return None
    return git('cat-file', 'blob', listed.split('\t', 1)[0].split()[1 if rev == '' else 2])


def store():
    return os.path.join(os.path.abspath(git('rev-parse', '--git-common-dir')), 'agents')


def boot_id():
    try: return open('/proc/sys/kernel/random/boot_id').read().strip()
    except OSError: return ''


def read_json(path, empty):
    try:
        with open(path) as f: return json.load(f)
    except FileNotFoundError: return empty
    except ValueError: raise Refused(f'{path} is damaged, so nothing can be checked. Look at it; if no agent is running, delete it.')


def write_json(path, data):
    with open(path + '.new', 'w') as f: json.dump(data, f, indent=1)
    os.replace(path + '.new', path)


@contextlib.contextmanager
def registry(write=True):
    d = store(); path = os.path.join(d, 'agents_live.json')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'lock'), 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        reg = read_json(path, {'agents': {}, 'lead': None})
        yield reg
        if write: write_json(path, reg)


def log(event, **kw):
    d = store(); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'log.jsonl'), 'a') as f:
        f.write(json.dumps({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'event': event, 'by': whoami(), **kw}) + '\n')


def fresh(row):
    return row.get('boot') == boot_id() and time.time() - row['heartbeat'] < STALE_MIN * 60


def beat(row):
    row['heartbeat'] = time.time(); row['boot'] = boot_id()


def live_agents(reg):
    return {i: a for i, a in reg['agents'].items() if not a.get('done') and fresh(a)}


def live_lead(reg):
    l = reg.get('lead')
    return l if l and fresh(l) else None


def chat_id(top=None):
    top = top or toplevel()
    name = re.sub(r'[^A-Za-z0-9._-]+', '-', os.path.basename(top)) or 'repo'
    return f'main-{name}-{hashlib.sha256(top.encode()).hexdigest()[:4]}'


def whoami():
    return os.environ.get('AGENT_ID') or chat_id()


def is_sub_agent(row):
    """A registered row (finished ones too) that is not a top-level orchestrator."""
    return bool(row) and (row['role'] != 'orchestrator' or bool(row['parent']))


def builders(reg):
    """The writer sub-agents not yet closed (stale ones too)."""
    return [(i, a) for i, a in reg['agents'].items() if not a.get('done') and not a['read_only'] and is_sub_agent(a)]


def builder_behind(reg, name):
    """-> the builder whose folder's chat id `name` is, or None. Such an id is NOT a chat: it is what that builder's `whoami` says."""
    return next((i for i, a in builders(reg) if chat_id(a['worktree']) == name), None)


def builder_here(reg):
    """-> the builder whose folder we are standing in, or None."""
    top = toplevel()
    return next((i for i, a in builders(reg) if a['worktree'] == top), None)


def as_sub_agent(reg, name):
    """-> why `name` counts as a sub-agent (a registered one, or the chat id of a builder's folder), or ''."""
    if is_sub_agent(reg['agents'].get(name)): return f'{name} is a sub-agent'
    b = builder_behind(reg, name)
    return f'{name} is the folder id of the builder {b}, so it is that sub-agent, not a chat' if b else ''


def may_act(reg, who):
    """May `who` (not a registered row) commit or ship here while agents are live: the lease holder, or the chat of this folder."""
    if builder_behind(reg, who): return False
    l = live_lead(reg)
    return bool(l and who == l['id']) or who == chat_id()


def say_who(reg):
    l = live_lead(reg)
    return f'The orchestrator ({l["id"]}): AGENT_ID={l["id"]}. ' if l else f'This chat: AGENT_ID={chat_id()}. '


def norm(p):
    q = p.strip()
    while q.startswith('./'): q = q[2:]
    q = q.rstrip('/') or ('.' if p.strip() else '')
    if not q or os.path.isabs(q) or '..' in q.split('/'): raise Refused(f'"{p}" is not a repo-relative path or pattern')
    return q


def wild(p):
    return any(c in p for c in '*?[')


def covers(spec, path):
    return spec == '.' or path == spec or path.startswith(spec + '/') or fnmatch.fnmatch(path, spec)


def overlap(a, b):
    """True when two leases could name the same file. With patterns it errs on the side of refusing."""
    if covers(a, b) or covers(b, a): return True
    if not (wild(a) or wild(b)): return False
    lit = b if wild(a) else a
    if not (wild(a) and wild(b)) and os.path.splitext(os.path.basename(lit))[1]: return False      # a file name: the pattern either matched it above or not
    pa, pb = (re.split(r'[*?\[]', x)[0] for x in (a, b))
    return pa.startswith(pb) or pb.startswith(pa)


def clashes(reg, me, worktree, paths):
    """-> why agent `me` may not hold this worktree (None = no writer lock) and these paths, or ''."""
    for i, a in live_agents(reg).items():
        if i == me: continue
        if worktree and not a['read_only'] and a['worktree'] == worktree: return f'{i} ({a["role"]}) already writes in this worktree: {worktree}'
        for p in paths:
            for q in a['paths']:
                if overlap(p, q): return f'{i} ({a["role"]}) holds "{q}", which overlaps "{p}"'
    return ''


def known(reg, i):
    a = reg['agents'].get(i)
    if not a: raise Refused(f'{i} is not registered (python3 scripts/agents.py list --all)')
    if a.get('done'): raise Refused(f'{i} is done; register it again under the same name if it really is still working')
    return a


def revive(reg, i):
    """Heartbeat. A stale agent comes back only if nobody has taken its worktree or paths meanwhile."""
    a = known(reg, i)
    if not fresh(a):
        why = clashes(reg, i, None if a['read_only'] else a['worktree'], a['paths'])
        if why: raise Refused(f'{i} went stale and lost its place: {why}. Stop writing and report to the main chat.')
    beat(a)
    return a


def toplevel(d=None):
    return os.path.realpath(git('rev-parse', '--show-toplevel', cwd=d))


# ---- registry commands ----
def cmd_register(a):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', a.id): raise Refused('an agent id is letters, digits, . _ -')
    if a.id == 'main' or a.id.startswith('main-'): raise Refused('"main" ids are reserved for chats: use  agents.py lead')
    if not a.worktree and not a.read_only: raise Refused('a writer needs  --worktree DIR  (its own folder; never taken from where you stand)')
    wt = toplevel(a.worktree or '.')
    by = os.environ.get('AGENT_ID', '')
    paths = [norm(p) for p in a.area or []]
    if a.read_only and paths: raise Refused('a read-only agent holds no paths')
    with registry() as reg:
        why = as_sub_agent(reg, by or whoami())
        if why: raise Refused(f'{why}: sub-agents start and register nobody')
        if not a.read_only and (a.role != 'orchestrator' or a.parent):
            lead = live_lead(reg)
            if (lead and lead['worktree'] == wt) or (whoami() == chat_id() and toplevel() == wt):
                raise Refused(f'a writer needs a folder of its own, not the one the chat or orchestrator works in: {wt}  (scripts/worktree.sh new <branch>)')
        old = reg['agents'].get(a.id)
        if (old and not old.get('done') and fresh(old)) or (reg['lead'] and reg['lead']['id'] == a.id):
            raise Refused(f'{a.id} is already in use (heartbeat it, or  agents.py done {a.id})')
        why = clashes(reg, a.id, None if a.read_only else wt, paths)
        if why: raise Refused(why)
        row = {'role': a.role, 'parent': a.parent or '', 'by': by or whoami(), 'worktree': wt, 'branch': a.branch or git('branch', '--show-current', cwd=wt),
               'paths': paths, 'read_only': a.read_only, 'started': time.time(), 'reports': old['reports'] if old else []}
        beat(row); reg['agents'][a.id] = row
    print(f'registered {a.id} ({a.role}) in {wt}' + (' read-only' if a.read_only else ''))


def cmd_heartbeat(a):
    with registry() as reg:
        l = reg['lead']
        if l and l['id'] == a.id:
            beat(l)
            if a.id in reg['agents']: revive(reg, a.id)
        elif a.id not in reg['agents'] and l and fresh(l): raise Refused(f'{a.id} is not registered; the orchestrator lease is held by {l["id"]}')
        else: revive(reg, a.id)
    print(f'{a.id}: alive')


def cmd_done(a):
    me = whoami()
    if a.force is not None and len(a.force.split()) < 3: raise Refused('--force needs the reason in words')
    with registry() as reg:
        sub = as_sub_agent(reg, me)
        if sub and a.force is not None: raise Refused(f'{sub}: a sub-agent never forces anything closed')
        hit = False
        l = reg['lead']
        if l and l['id'] == a.id:
            if (me != a.id or (sub and me not in reg['agents'])) and live_lead(reg):
                if sub: raise Refused(f'{sub}: it cannot close the orchestrator lease')
                if a.force is None: raise Refused(f'done frees only your own lease: you are {me}, the holder is {a.id}. If that chat or job has really ended: --force "why"')
                log('lead-forced', holder=a.id, reason=a.force)
            reg['lead'] = None; hit = True
        row = reg['agents'].get(a.id)
        if row:
            # its own entry; or whoever started it, or the orchestrator
            owner = me == a.id or (not sub and (me in (row['parent'], row.get('by')) or (live_lead(reg) is not None and me == l['id'])))
            if not owner and not row.get('done'):
                if sub: raise Refused(f'{sub}: it closes only itself')
                if a.force is None: raise Refused(f'{a.id} was not started by {me}: to close it anyway, --force "why"')
                log('done-forced', agent=a.id, reason=a.force)
            row['done'] = time.time(); row['paths'] = []; hit = True
        if not hit:
            if a.id != me: raise Refused(f'{a.id} is not registered')
            print(f'{a.id}: nothing held'); return
    print(f'{a.id}: done, leases released')


def cmd_lease(a):
    paths = [norm(p) for p in a.paths]
    with registry() as reg:
        row = revive(reg, a.id)
        if row['read_only']: raise Refused(f'{a.id} is read-only and holds no paths')
        why = clashes(reg, a.id, None, paths)
        if why: raise Refused(why)
        row['paths'] = sorted(set(row['paths']) | set(paths))
    print(f'{a.id} holds: {" ".join(row["paths"])}')


def cmd_release(a):
    paths = [norm(p) for p in a.paths]
    with registry() as reg:
        row = known(reg, a.id)
        row['paths'] = [p for p in row['paths'] if paths and p not in paths]
    print(f'{a.id} holds: {" ".join(row["paths"]) or "(nothing)"}')


def cmd_list(a):
    with registry(write=False) as reg: pass
    l = reg['lead']
    print(f'orchestrator lease: {l["id"]} ({"LIVE" if fresh(l) else "STALE"}, from {l["worktree"]})' if l else 'orchestrator lease: free')
    for i, r in sorted(reg['agents'].items()):
        if r.get('done') and not a.all: continue
        state = 'done' if r.get('done') else 'LIVE' if fresh(r) else 'STALE'
        print(f'{i}  {state}  role={r["role"]}  parent={r["parent"] or "-"}  branch={r["branch"]}  worktree={r["worktree"]}  '
              f'{"read-only" if r["read_only"] else "holds=" + (",".join(r["paths"]) or "-")}  '
              f'started={time.strftime("%m-%d %H:%M", time.gmtime(r["started"]))}Z  heartbeat={int((time.time() - r["heartbeat"]) / 60)} min ago')


def cmd_check(a):
    bad = []
    with registry(write=False) as reg: pass
    live = live_agents(reg)
    for i, r in live.items():
        if not os.path.isdir(r['worktree']): bad.append(f'{i}: its worktree {r["worktree"]} is gone')
        why = clashes(reg, i, None if r['read_only'] else r['worktree'], r['paths'])
        if why: bad.append(f'{i}: {why}')
    for i, r in reg['agents'].items():
        if not r.get('done') and i not in live: print(f'note: {i} is stale (restart or no heartbeat); resume it or  agents.py done {i}')
    if bad: raise Refused('\n'.join(bad))
    print(f'agents ok: {len(live)} live')


def cmd_lead(a):
    caller = whoami()
    who = a.id or caller
    with registry(write=not a.check) as reg:
        if not a.check:
            if who == 'main': raise Refused('"main" is not a name any more: every chat has its own (agents.py whoami); plain  agents.py lead  uses it')
            for name in (who, caller):
                why = as_sub_agent(reg, name)
                if why: raise Refused(f'{why}: only a chat, or a job registered as orchestrator with no parent, leads')
        l = live_lead(reg)
        # a new lead is never taken from inside a builder's folder, under any name
        if not a.check and not (l and l['id'] == who) and builder_here(reg):
            raise Refused(f'this folder belongs to the builder {builder_here(reg)}: only a chat or a job takes the lead, from its own folder (close the builder first: agents.py done)')
        if l and l['id'] != who:
            raise Refused(f'the orchestrator lease is held by {l["id"]} (from {l["worktree"]}): do not write to the repo; report only.', 3)
        if not a.check:
            if not l: reg['lead'] = l = {'id': who, 'worktree': toplevel('.'), 'started': time.time()}
            beat(l)
    print(f'orchestrator lease: {"free for " + who if a.check and not l else "held by " + who}')


def cmd_whoami(a):
    print(whoami())


# ---- reports ----
def sha256(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()


def cmd_report(a):
    path = os.path.abspath(a.file)
    if not os.path.isfile(path): raise Refused(f'no such report file: {path}')
    with registry() as reg:
        row = reg['agents'].get(a.id)
        if not row: raise Refused(f'{a.id} is not registered')
        head = git('rev-parse', 'HEAD', cwd=row['worktree'], check=False) if os.path.isdir(row['worktree']) else None
        row['reports'].append({'path': path, 'sha256': sha256(path), 'commit': head or '', 'at': time.time()})
    print(f'recorded report of {a.id}: {path}')


def state_of(rec):
    if not os.path.isfile(rec['path']): return 'MISSING'
    return 'unchanged' if sha256(rec['path']) == rec['sha256'] else 'CHANGED'


def cmd_evidence(a):
    with registry(write=False) as reg: pass
    recs = [(i, r['role'], rec) for i, r in sorted(reg['agents'].items()) for rec in r['reports'] if a.id in (None, i)]
    if a.cite:
        path = os.path.abspath(a.cite)
        mine = [rec for _, _, rec in recs if rec['path'] == path]
        if not mine: raise Refused(f'not recorded, so it cannot be cited: {path}  (agents.py report <id> <file>)')
        if state_of(mine[-1]) != 'unchanged': raise Refused(f'{state_of(mine[-1])} since it was recorded: {path}')
    for i, role, rec in recs:
        if a.cite and rec['path'] != os.path.abspath(a.cite): continue
        print(f'{i} ({role}) {rec["path"]}  sha256 {rec["sha256"][:12]}  at commit {rec["commit"][:8] or "?"}  [{state_of(rec)}]  reported, not verified')
    if not recs: print('no reports recorded')


# ---- reviews ----
def reviews_path():
    return os.path.join(store(), 'reviews.json')


def plain_doc(f, revs):
    """A page under docs/ that nothing an agent or a program reads names, before or after the change."""
    if not (f.startswith('docs/') and f.endswith(('.md', '.txt'))) or any(fnmatch.fnmatch(f, p) for p in INSTRUCTION_DOCS): return False
    for rev in revs:      # git grep: 0 = named, 1 = not named, anything else = it was not read
        r = subprocess.run(['git', 'grep', '-q', '-F', f.rsplit('/', 1)[1], rev, '--', *LOADERS], capture_output=True)
        if r.returncode not in (0, 1): raise Refused(f'git grep failed on {rev[:8]}: {r.stderr.decode(errors="replace").strip()[:200]}')
        if r.returncode == 0: return False
    return True


def review_free(f, old, head):
    """True when this change of F (OLD..HEAD) needs no review: a record page or a plain doc. Lists that are records of events only grow."""
    if any(fnmatch.fnmatch(f, p) for p in AGENT_PAGES): return False      # .claude/skills/*/LEARNINGS.md at the root is not matched
    if not plain(head, f): return False
    record = any(fnmatch.fnmatch(f, p) for p in FREE_RECORDS) and f.endswith(FREE_EXT)
    if not (record and not any(fnmatch.fnmatch(f, p) for p in NOT_FREE)) and not plain_doc(f, (old, head)): return False
    if f == 'memory/DECISIONS.md' or fnmatch.fnmatch(f, 'ops/*.csv'): return appended_only(old, f, head)
    return True


def paid_path():
    return os.path.join(store(), 'paid.json')      # {commit: sha256 of the report}: written only by  review_after.py paid


DEBT_HEADER = ['date', 'branch', 'commit', 'lines', 'event', 'report', 'sha256', 'note']


def bad_debt_row(base, head):
    """-> '' or why a row added to ops/review_debt.csv since BASE may not ship. An ALLOW rule, so no other spelling of a payment gets through: an
    added row is a debt row (8 columns, a whole number of lines) or a "paid" row that  review_after.py paid  recorded on this machine."""
    def parsed(rev): return list(csv.reader(io.StringIO(show(rev, 'ops/review_debt.csv') or ''), strict=True))
    try: was, new = parsed(base) + parsed(main_ref()), parsed(head)
    except csv.Error as e: return f'ops/review_debt.csv cannot be read as a table ({e}): review_after.py did not record that'
    have = read_json(paid_path(), {})
    for i, r in enumerate(new):
        if not r or r in was or (i == 0 and r == DEBT_HEADER): continue
        if len(r) == 8 and not any('\n' in c or '\r' in c for c in r):
            if r[4] == 'debt' and re.fullmatch('[0-9]+', r[3]): continue
            if r[4] == 'paid' and have.get(r[2]) == r[6]: continue
        return (f'ops/review_debt.csv line {i + 1} is a row that  review_after.py  did not record: a debt row has 8 columns and a whole number of lines, '
                'and a "paid" row is written only by  python3 scripts/review_after.py paid  (no fresh review pays one)')
    return ''


def only_free(head='HEAD'):
    """True when everything HEAD changes against main needs no review (and there is something)."""
    base = left_main(head)
    files = changed(base, head) if base else []
    return bool(files) and all(review_free(f, base, head) for f in files) and not bad_debt_row(base, head)


def not_your_own(who):
    """Refuses when the one recording a verdict is not an independent reader: a builder, a writer, or the chat of a builder's folder."""
    with registry(write=False) as reg: pass
    row = reg['agents'].get(who)
    why = as_sub_agent(reg, who) if not row else ''
    if not who and builder_here(reg): why = f'this folder belongs to the builder {builder_here(reg)}'
    if why: raise Refused(f'{why}: nobody records a review of their own work')
    if not who and live_agents(reg): raise Refused(f'agents are running, so say who you are. {say_who(reg)}Or the reviewer\'s own id.')
    if row:
        if is_sub_agent(row) and ('review' not in row['role'].lower() or not row['read_only']):
            raise Refused(f'{who} is not a read-only reviewer: nobody records a review of their own work')
        for name in (row['parent'], row.get('by', '')):
            starter = builder_behind(reg, name) or name
            boss = reg['agents'].get(starter)
            if is_sub_agent(boss) and 'review' not in boss['role'].lower():
                raise Refused(f'{who} was started by {starter} ({boss["role"]}): that is a review of its starter\'s own work')
    elif who and live_agents(reg) and not may_act(reg, who): raise Refused(f'{who} is not registered and is not this chat: nobody records a review of their own work')


def cmd_reviewed(a):
    who = os.environ.get('AGENT_ID', '')
    path = os.path.abspath(a.report)
    if not os.path.isfile(path): raise Refused(f'no such report file: {path}')
    commit = git('rev-parse', '-q', '--verify', a.commit + '^{commit}', check=False)
    if not commit: raise Refused(f'no commit {a.commit} here')
    text = open(path, errors='replace').read()
    verdicts = [m.group(0).rstrip() for m in re.finditer(r'(?im)^[ \t#>*_-]*verdict[ \t*_]*:.*$', text)]
    if not verdicts or any(v != 'Verdict: PASS' for v in verdicts):
        raise Refused('the report needs the exact line  "Verdict: PASS"  (nothing else on it), and no other verdict line')
    if 'FIX FIRST' in text or any(int(n) for n in re.findall(r'(?i)REAL findings[ \t*_]*:[ \t*_]*(\d+)', text)):
        raise Refused('the report also says FIX FIRST or counts REAL findings above 0, so it is not a clean PASS')
    if commit[:7] not in text: raise Refused(f'the report does not name the commit it reviewed ({commit[:8]})')
    not_your_own(who)
    with registry(write=False):
        all_ = read_json(reviews_path(), {})
        all_[a.branch] = {'report': path, 'sha256': sha256(path), 'commit': commit, 'by': whoami(), 'at': time.time()}
        write_json(reviews_path(), all_)
    log('reviewed', branch=a.branch, commit=commit, report=path)
    print(f'recorded: {a.branch} reviewed PASS at {commit[:8]} ({path})')


def blob(rev, path):
    listed = git('ls-tree', '--full-tree', rev, '--', path)      # raises on a failure; None only for "not there"
    return ' '.join(listed.split('\t', 1)[0].split()[::2]) if listed else None      # "<mode> <id>": a changed mode or type is a change


def plain(rev, path):
    """False when PATH at REV is a symlink or a submodule entry: such a thing is never a record page, whatever its name."""
    got = blob(rev, path)
    return got is None or got.startswith('100')


def appended_only(old, path, new='HEAD'):
    """True when NEW's copy ('' = the staged one) is OLD's copy (or OLD had none) with lines added at the end."""
    now, was = show(new, path), show(old, path)
    if now is None or (new and not plain(new, path)): return False
    return was is None or now == was or now.startswith(was.rstrip('\n') + '\n')


def is_record(f):
    """A page that may change after a review without a new one: record and generated pages, never a script."""
    record = (f.startswith(RECORD_DIRS) and f.endswith(RECORD_EXT)) or any(fnmatch.fnmatch(f, p) for p in RECORD_FILES)
    return record and not any(fnmatch.fnmatch(f, p) for p in NOT_RECORDS)


def file_lines(rev, path):
    return (show(rev, path) or '').splitlines()


def union_lines(first, base, other):
    """FIRST's lines, then the lines OTHER added since BASE that FIRST does not already hold. None when OTHER removed or changed a BASE line."""
    had = collections.Counter(base)
    if had - collections.Counter(other): return None
    extras = []
    for l in other:
        if had[l]: had[l] -= 1
        else: extras.append(l)
    there = collections.Counter(first) - collections.Counter(base)      # the same line added on both sides is one event
    out = list(first)
    for l in extras:
        if there[l]: there[l] -= 1
        else: out.append(l)
    return out


def merged_lines_ok(old, base, merged, path, head='HEAD'):
    """True when HEAD's copy is main's lines followed by exactly the lines the reviewed commit had added (append-only records may grow at the end)."""
    if path not in MERGE_LINES or base == merged or not plain(head, path): return False
    want = union_lines(file_lines(merged, path), file_lines(base, path), file_lines(old, path))
    if want is None: return False
    have = file_lines(head, path)
    return have == want or (path in APPEND_ONLY_RECORDS and have[:len(want)] == want)


def changed(a, b):
    # --ignore-submodules=none: a setting (diff.ignoreSubmodules) must not hide a changed submodule entry
    got = [f for f in (git('diff', '--name-only', '--no-renames', '--ignore-submodules=none', '-z', a, b) or '').split('\0') if f]
    if not got:      # "no difference" is believed only when the two trees are the same one
        trees = [git('rev-parse', '-q', '--verify', r + '^{tree}', check=False) for r in (a, b)]
        if not trees[0] or trees[0] != trees[1]: raise Refused(f'git listed no difference between {a[:8]} and {b[:8]}, whose trees are not the same: nothing is judged from that')
    return got


def main_ref():
    full = 'refs/remotes/origin/main'      # in full: a local branch or tag called origin/main would be read first
    return full if answer('rev-parse', '-q', '--verify', full + '^{commit}') is not None else 'main'


def left_main(head):
    """-> the commit where HEAD left main, or None when there is no main or no common commit. A git call that fails refuses."""
    main = main_ref()
    if answer('rev-parse', '-q', '--verify', main + '^{commit}') is None: return None
    return answer('merge-base', head, main)


def review_problem(branch, head='HEAD'):
    """-> '' when the recorded PASS review still covers the code at HEAD, else why not.
    A merge of main needs no new review while no file other than record and generated pages changed on BOTH sides (Albert, 23 Dec 2026 20:28 ET:
    "Yes, skip it (Recommended)"); GitHub's tests on the merged result are still required (scripts/ship.sh)."""
    rec = read_json(reviews_path(), {}).get(branch)
    how = f'python3 scripts/agents.py reviewed {branch} <report> <commit>'
    if only_free(head): return ''      # records and plain docs only
    start = left_main(head)
    if not start: return f'git cannot find where {branch} left main, so nothing can be judged: git fetch origin main'
    forged = bad_debt_row(start, head)
    if forged: return forged
    if not rec: return f'no fresh review is recorded for {branch}: have a fresh agent review it, then  {how}'
    if not os.path.isfile(rec['report']) or sha256(rec['report']) != rec['sha256']:
        return f'the review report {rec["report"]} is gone or was changed after it was recorded: no fresh review'
    old = rec['commit']
    if git('merge-base', '--is-ancestor', old, head, check=False) is None:
        return f'the reviewed commit {old[:8]} is not part of this branch any more: no fresh review'
    main = main_ref()
    base = git('merge-base', old, main)      # a failure refuses: with no base the both-sides check below would not run
    merged = git('merge-base', head, main)     # the main commit the branch holds; main may have moved on since it was merged in
    if not base or not merged: return f'git named no common commit with main, so nothing can be judged: git fetch origin main'
    newer = []
    for f in changed(old, head):
        if is_record(f) and plain(head, f): continue
        if f in APPEND_ONLY_RECORDS and appended_only(old, f, head): continue
        # came in from main alone: the branch had not touched it when reviewed, and it now equals main's copy
        if base and merged and blob(old, f) == blob(base, f) and blob(head, f) == blob(merged, f): continue
        if base and merged and merged_lines_ok(old, base, merged, f, head): continue
        newer.append(f)
    # What main brought in since the review. A file the branch had not changed must be main's copy (a merge that keeps the old one, or drops a new
    # file, does not show in the diff from the reviewed commit). A file BOTH sides changed needs a review, however the merge came out.
    both = []
    if base and merged and base != merged:
        mine = set(changed(base, old))
        for f in changed(base, merged):
            if is_record(f) or merged_lines_ok(old, base, merged, f, head) or f in newer: continue
            if f in mine:
                if blob(old, f) != blob(merged, f) or blob(head, f) != blob(merged, f): both.append(f)
            elif blob(head, f) != blob(merged, f): newer.append(f)
    # What main changed that the branch does not hold yet: GitHub would merge the two, so the same file on both sides needs a review all the same.
    tip = git('rev-parse', '-q', '--verify', main + '^{commit}')
    if not tip: return f'git cannot name the tip of main, so nothing can be judged: git fetch origin main'
    if tip != merged:
        mine = set(changed(base, old))
        both += [f for f in changed(merged, tip) if f in mine and f not in both and not is_record(f) and f not in MERGE_LINES and blob(old, f) != blob(tip, f)]
    why = []
    if newer: why.append(f'code changed after the reviewed commit {old[:8]}: {", ".join(newer[:6])}')
    if both: why.append(f'changed both on main and on this branch since the review: {", ".join(both[:6])}')
    return f'no fresh review: {"; ".join(why)}. Review again, then  {how}' if why else ''


def train_problem(manifest, head='HEAD'):
    """-> '' when HEAD is main plus exactly reviewed branches (Albert, 23 Dec 2026 20:28 ET: "Yes, ship in batches (Recommended)"; scripts/ship_train.sh).
    MANIFEST: one "branch commit" per line, in the order merged. Every branch's recorded review must cover its commit, no code file may be changed by
    two of them or by one of them and main, and every code file of HEAD must be main's copy or the one branch's copy that changed it."""
    try: rows = [l.split() for l in open(manifest).read().splitlines() if l.strip()]
    except OSError as e: return f'the train list {manifest} cannot be read: {e}'
    if not rows or any(len(r) != 2 for r in rows): return f'the train list {manifest} must hold one "branch commit" per line'
    merged = left_main(head)
    if not merged: return 'the train does not start from main'
    owner, lines, problems = {}, {}, []
    for branch, sha in rows:
        why = review_problem(branch, head=sha)
        if why: problems.append(f'{branch}: {why}'); continue
        if git('merge-base', '--is-ancestor', sha, head, check=False) is None: problems.append(f'{branch}: {sha[:8]} is not in the train'); continue
        base = git('merge-base', sha, merged)
        for f in changed(base, sha):
            if is_record(f) and plain(sha, f): continue
            if f in MERGE_LINES and plain(sha, f):
                lines[f] = union_lines(lines.get(f, file_lines(merged, f)), file_lines(base, f), file_lines(sha, f))
                if lines[f] is None: problems.append(f'{branch}: removes or changes a line of {f}'); lines[f] = file_lines(merged, f)
                continue
            if f in owner: problems.append(f'{f} is changed by both {owner[f][0]} and {branch}')
            elif blob(merged, f) != blob(base, f) and blob(sha, f) != blob(merged, f): problems.append(f'{branch}: {f} changed both on main and on the branch')
            owner[f] = (branch, sha)
    if problems: return 'the train is not covered by the reviews: ' + '; '.join(problems[:6])
    for f, (branch, sha) in owner.items():
        if blob(head, f) != blob(sha, f): problems.append(f'{f} differs from what was reviewed on {branch}')
    for f, want in lines.items():
        if file_lines(head, f) != want: problems.append(f'{f} is not main\'s lines plus the branches\' own lines')
    for f in changed(merged, head):
        if not (is_record(f) and plain(head, f)) and f not in owner and f not in lines: problems.append(f'{f} was changed in the train itself')
    return 'the train is not covered by the reviews: ' + '; '.join(problems[:6]) if problems else ''


def cmd_ship_review(a):
    if a.no_review_check is not None:
        why = a.no_review_check.strip()
        if len(why.split()) < 3: raise Refused('--no-review-check needs the reason in words (at least three)')
        log('ship-without-review', branch=a.branch, commit=git('rev-parse', 'HEAD'), reason=why)
        print(f'ship: !!! NO REVIEW CHECK: {why} (logged) !!!', file=sys.stderr)
        return
    with registry(write=False):
        head = git('rev-parse', 'HEAD')
        why = train_problem(a.train) if a.train else review_problem(a.branch)
    if why:
        logp = os.path.join(store(), 'log.jsonl')      # --resume of a commit whose skip was logged by the run that opened the pull request
        skipped = os.path.isfile(logp) and any(f'"ship-without-review"' in l and head in l and json.loads(l).get('branch') == a.branch for l in open(logp))
        if not skipped: raise Refused(why)
    print('ship: review record ok')


# ---- one ship at a time ----
def ship_path():
    return os.path.join(store(), 'ship_lock.json')


def pid_start(pid):
    """When that process started (/proc/PID/stat field 22), so a reused pid is not taken for the ship. '' where there is no /proc."""
    try: return open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()[19]
    except (OSError, IndexError): return ''


def alive(row):
    if row.get('boot') != boot_id() or pid_start(row['pid']) != row.get('pstart', ''): return False
    try: os.kill(row['pid'], 0)
    except ProcessLookupError: return False
    except PermissionError: return True
    return True


def cmd_ship_acquire(a):
    who = os.environ.get('AGENT_ID', '')
    with registry(write=False) as reg:
        # A lead alone stops no ordinary (unnamed) ship: the ship lock below does that. It does stop another NAMED actor.
        l, busy, row = live_lead(reg), live_agents(reg), reg['agents'].get(who)
        why = ''
        sub = as_sub_agent(reg, who) if who else ''
        if not who and builder_here(reg): sub = f'this folder belongs to the builder {builder_here(reg)}'
        if sub: why = f'{sub}, and a sub-agent never ships'
        elif who and l and who != l['id']: why = f'the orchestrator lease is held by {l["id"]}'
        elif busy and not who: why = 'agents are running and you are unnamed (AGENT_ID not set)'
        elif busy and not may_act(reg, who): why = f'{who} is neither the orchestrator nor the chat of this folder'
        if why: raise Refused(f'no ship: {why}. {say_who(reg)}')
        lk = read_json(ship_path(), None)
        if lk:
            age = (time.time() - lk['heartbeat']) / 60
            running = alive(lk) and lk['pid'] != a.pid
            waiting = not running and lk['branch'] != a.branch and lk.get('phase') in HELD and age < SHIP_HOLD_MIN
            if running or waiting:
                raise Refused(f'another ship holds the queue: {lk["branch"]} from {lk["worktree"]}, phase {lk.get("phase") or "local checks"}, '
                              f'{"running (pid %d)" % lk["pid"] if running else "cut off %d min ago" % age}. '
                              + ('Wait for it.' if running else f'Finish it there:  bash scripts/ship.sh --resume   (or:  python3 scripts/agents.py ship-release --force "why")'))
        # the phase starts empty: --resume sets it again from its own record, a new full ship has no pull request of its own yet
        write_json(ship_path(), {'branch': a.branch, 'worktree': toplevel('.'), 'pid': a.pid, 'pstart': pid_start(a.pid), 'boot': boot_id(), 'phase': '',
                                 'started': time.time(), 'heartbeat': time.time(), 'by': whoami()})
    print(f'ship: you hold the ship queue ({a.branch})')


def cmd_ship_phase(a):
    with registry(write=False):
        lk = read_json(ship_path(), None)
        if lk and lk['branch'] == a.branch: lk['phase'] = a.phase; lk['heartbeat'] = time.time(); write_json(ship_path(), lk)


def cmd_ship_holds(a):
    with registry(write=False):
        lk = read_json(ship_path(), None)
    if not lk or lk['branch'] != a.branch or lk['pid'] != a.pid:
        raise Refused(f'this ship of {a.branch} no longer holds the ship queue (released by force, or taken over)')


def cmd_ship_release(a):
    with registry(write=False):
        lk = read_json(ship_path(), None)
        if a.force is not None:
            if len(a.force.split()) < 3: raise Refused('--force needs the reason in words')
            running = bool(lk) and alive(lk)
            log('ship-lock-forced', lock=lk, still_running=running, reason=a.force)
            if running: print(f'ship: the ship of {lk["branch"]} (pid {lk["pid"]}) looks alive; it will stop before merging. Stop it too if it is yours.', file=sys.stderr)
        else:
            if a.pid is None: raise Refused('ship-release needs the ship\'s BRANCH and PID (or --force "why")')
            if not lk or lk['branch'] != a.branch or lk['pid'] != a.pid or lk.get('pstart') != pid_start(a.pid): return      # not this run's lock
        if os.path.exists(ship_path()): os.remove(ship_path())


# ---- the pre-commit check ----
HOOK_GIT_SECONDS = 20      # each read of the lease exemption


def merge_of_main(staged):
    """-> the staged paths that need no lease because they are main's own, in a merge of main: the same (mode, blob) as MERGE_HEAD where main changed
    it since the merge base (a deletion likewise), or a line file holding main's lines and then this branch's. MERGE_HEAD must be one commit on the
    first-parent line of refs/remotes/origin/main (always by the full name). Any doubt, error or timeout: none, so the ordinary lease rules apply."""
    def read(*args):
        r = subprocess.run(['git', '--no-replace-objects', *args], capture_output=True, timeout=HOOK_GIT_SECONDS)
        if r.returncode: raise OSError(r.stderr)
        return r.stdout.decode('utf-8', 'surrogateescape')
    def entries(text):      # "<mode> [type] <blob> [stage]\t<path>", NUL separated
        out = {}
        for rec in filter(None, text.split('\0')):
            meta, path = rec.split('\t', 1); m = meta.split()
            out[path] = (m[0], m[2] if m[1] in ('blob', 'commit') else m[1])
        return out
    try:
        heads = pathlib.Path(read('rev-parse', '--git-path', 'MERGE_HEAD').strip()).read_text().split('\n')
        if len(heads) != 2 or heads[1] or not re.fullmatch('[0-9a-f]{40,64}', heads[0]): return set()
        theirs = heads[0]
        if theirs not in read('rev-list', '--first-parent', 'refs/remotes/origin/main').split(): return set()
        bases = read('merge-base', '--all', 'HEAD', theirs).split()
        if len(bases) != 1: return set()
        index = entries(read('ls-files', '-s', '-z', '--full-name'))
        main = entries(read('ls-tree', '-r', '-z', '--full-tree', theirs))
        base = entries(read('ls-tree', '-r', '-z', '--full-tree', bases[0]))
        head = entries(read('ls-tree', '-r', '-z', '--full-tree', 'HEAD'))
        def lines(e):      # through read(): a failure ends in "no exemption". Split on newline only, so a CR or a blank line is a difference
            t = read('cat-file', 'blob', e[1]) if e else ''
            return (t[:-1] if t.endswith('\n') else t).split('\n') if t else []
        def in_order(f):
            if f not in MERGE_LINES or f not in index or f not in main or index[f][0] != main[f][0]: return False
            want, have = union_lines(lines(main[f]), lines(base.get(f)), lines(head.get(f))), lines(index[f])
            return want is not None and (have == want or (f in APPEND_ONLY_RECORDS and have[:len(want)] == want))
        return {f for f in staged if index.get(f) == main.get(f) != base.get(f) or in_order(f)}
    except (OSError, ValueError, IndexError, subprocess.SubprocessError, Refused):
        return set()


def cmd_hook_commit(a):
    if not os.path.isfile(os.path.join(store(), 'agents_live.json')): return
    who = os.environ.get('AGENT_ID', '')
    top = toplevel()
    with registry() as reg:
        live, lead = live_agents(reg), live_lead(reg)
        row = reg['agents'].get(who)
        behind = builder_behind(reg, who) if who and not row else None
        if behind: raise Refused(f'{who} is the folder id of the builder {behind}: a sub-agent commits under its own id (AGENT_ID={behind})')
        if lead and who == lead['id']:
            beat(lead)
            return
        if not who:
            if not live: return                        # a lead alone blocks no ordinary commit
            raise Refused(f'agents are running ({", ".join(sorted(live))}), so say who is committing. {say_who(reg)}'
                          f'A sub-agent: AGENT_ID=<its own id>. List:  python3 scripts/agents.py list')
        if not row:
            if not live: return
            if who != chat_id(top): raise Refused(f'{who} is not registered and is not this chat. {say_who(reg)}')
            for i, o in live.items():
                if not o['read_only'] and o['worktree'] == top: raise Refused(f'{i} ({o["role"]}) is writing in this folder; wait, or take the orchestrator lease (agents.py lead)')
        else:
            row = revive(reg, who)
            if row['read_only']: raise Refused(f'{who} is read-only and never commits')
            if row['worktree'] != top: raise Refused(f'stray commit: {who} works in {row["worktree"]}, not in {top}')
        staged = [f for f in git('diff', '--cached', '--name-only', '--no-renames', '-z').split('\0') if f]
        own = merge_of_main(staged)      # scripts/merge_main.sh: main's own copies are not the committer's edits
        staged = [f for f in staged if f not in own]
        for f in staged:
            if any(fnmatch.fnmatch(f, p) for p in RECORDS): continue
            if f in APPEND_ONLY_RECORDS and appended_only('HEAD', f, ''): continue
            for i, o in live_agents(reg).items():
                if i != who and any(covers(p, f) for p in o['paths']): raise Refused(f'{f} is leased by {i}')
            if row and not any(covers(p, f) for p in row['paths']):
                held = row["paths"]; some = ", ".join(held[:6]) + (f" and {len(held) - 6} more" if len(held) > 6 else "")      # a long list buried the file's name
                raise Refused(f'{f} is outside what {who} holds ({some or "nothing: record pages only"}). Take it first:  agents.py lease {who} {f}')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='agents.py', description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    def add(name, fn, *args):
        p = sub.add_parser(name); p.set_defaults(fn=fn)
        for names, kw in args: p.add_argument(*names, **kw)
    A = lambda *n, **k: (n, k)
    add('register', cmd_register, A('id'), A('--role', required=True), A('--parent'), A('--worktree'), A('--branch'),
        A('--area', nargs='+', action='extend'), A('--read-only', action='store_true'))
    add('heartbeat', cmd_heartbeat, A('id'))
    add('done', cmd_done, A('id'), A('--force'))
    add('list', cmd_list, A('--all', action='store_true'))
    add('check', cmd_check)
    add('lease', cmd_lease, A('id'), A('paths', nargs='+'))
    add('release', cmd_release, A('id'), A('paths', nargs='*'))
    add('whoami', cmd_whoami)
    add('lead', cmd_lead, A('id', nargs='?'), A('--check', action='store_true'))
    add('report', cmd_report, A('id'), A('file'))
    add('evidence', cmd_evidence, A('id', nargs='?'), A('--cite'))
    add('reviewed', cmd_reviewed, A('branch'), A('report'), A('commit'))
    add('ship-review', cmd_ship_review, A('branch'), A('--no-review-check'), A('--train'))
    add('ship-acquire', cmd_ship_acquire, A('branch'), A('pid', type=int))
    add('ship-phase', cmd_ship_phase, A('branch'), A('phase'))
    add('ship-holds', cmd_ship_holds, A('branch'), A('pid', type=int))
    add('ship-release', cmd_ship_release, A('branch', nargs='?'), A('pid', nargs='?', type=int), A('--force'))
    add('hook-commit', cmd_hook_commit)
    a = ap.parse_args(argv)
    try: a.fn(a)
    except Refused as e:
        print(f'agents: REFUSED: {e}', file=sys.stderr); return e.code
    return 0


if __name__ == '__main__':
    sys.exit(main())

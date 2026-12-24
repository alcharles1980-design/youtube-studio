#!/usr/bin/env python3
"""Which change is this? One stated answer for every tool. Plain words: docs/CHANGES.md.

A change's id is CR<number>, the number of its change request on GitHub. Its card is records/changes/CR<number>.json on the branch.

  change.py open [--number N] [--title T] [--continues CR<M>]   write and commit this branch's card
  change.py current [--change CR<N>]                            print the id of the change in this work copy, or say why it cannot
  change.py show CR<N> [--all] [--json]                         one card   (--all: also the cards on origin's branches, as last fetched)
  change.py list [--all] [--json]                               every card

From another tool:  from change import current, is_id, NoChange

STATED, never guessed: --change, else YS_CHANGE, else the one card this branch added (at HEAD, not at the merge base with origin/main) that names this
branch. Report file names, commit trailers, patch content and other branches' rows are never read.
The network is used by `open` without --number only. Exit: 0 done, 1 refused, 2 could not check (git, gh or a card unreadable)."""
import argparse, datetime, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = 'records/changes'
MAIN = 'refs/remotes/origin/main'
ID = re.compile(r'CR[1-9][0-9]*')
ME = 'python3 scripts/change.py'
GH_LIMIT = 30


class NoChange(Exception):
    """No answer. The message says why and what to type. .code: 1 refused, 2 could not check."""
    def __init__(self, why, code=1):
        super().__init__(why)
        self.code = code


def is_id(s):
    return isinstance(s, str) and ID.fullmatch(s) is not None


def need_id(s, where):
    if not is_id(s): raise NoChange(f'{where}: {s!r} is not a change id. A change id is CR and the change request number, like CR156.')
    return s


def run(cmd, cwd, limit=60):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}      # a hook's GIT_DIR must not point this at another repo
    try: return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=limit)
    except (OSError, subprocess.SubprocessError, UnicodeError) as e: raise NoChange(f'could not run {cmd[0]}: {e}', 2)


def git(root, *a, rc_ok=(0,)):
    r = run(['git', *a], root)
    if r.returncode not in rc_ok: raise NoChange(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:300]}', 2)
    return r.stdout.strip()


def current_branch(root):
    return git(root, 'symbolic-ref', '-q', '--short', 'HEAD', rc_ok=(0, 1))      # '' when detached


def full_history(root):
    """Refuse when history is cut off. git also calls a copy shallow when the mark sits on the very first commit, where nothing is missing (this
    workspace's clone, 24 Dec 2026), so each marked commit is read: only one that has a parent hides anything."""
    if git(root, 'rev-parse', '--is-shallow-repository') == 'false': return
    mark = pathlib.Path(root, git(root, 'rev-parse', '--git-path', 'shallow'))
    try: shas = mark.read_text().split()
    except (OSError, UnicodeError): shas = []
    cut = not shas or any(line.startswith('parent ') for sha in shas for line in git(root, 'cat-file', 'commit', sha).split('\n\n')[0].split('\n'))
    if cut: raise NoChange('this is a shallow copy: it cannot tell which cards are already on main. Run: git fetch --unshallow origin  (or state --change CR<N>)', 2)


def bases(root, ref='HEAD'):
    if not git(root, 'rev-parse', '-q', '--verify', MAIN, rc_ok=(0, 1)): raise NoChange('origin/main is not here. Run: git fetch origin main', 2)
    out = git(root, 'merge-base', '--all', ref, MAIN, rc_ok=(0, 1)).split()
    if not out: raise NoChange(f'{ref} shares no history with origin/main', 2)
    return out


def names_at(root, ref):
    """the ids that have a card file at ref"""
    paths = git(root, 'ls-tree', '--name-only', ref, '--', DIR + '/').split('\n')
    return {m.group(1) for p in paths if (m := re.fullmatch(rf'{DIR}/({ID.pattern})\.json', p))}


def parse(text, cid, where):
    try:
        c = json.loads(text)
        ok = (c['v'] == 1 and c['id'] == cid and c['number'] == int(cid[2:]) and isinstance(c['branch'], str) and c['branch'] != ''
              and isinstance(c['title'], str) and (c['continues'] is None or is_id(c['continues'])))
    except (ValueError, KeyError, TypeError): ok = False
    if not ok: raise NoChange(f'the card {DIR}/{cid}.json at {where} is damaged or does not match its file name: restore it (git log -- {DIR}/{cid}.json)', 2)
    return c


def card_at(root, ref, cid):
    return parse(git(root, 'show', f'{ref}:{DIR}/{cid}.json'), cid, ref)


def added(root, ref='HEAD'):
    """{id: card} of the cards at ref that main did not have where ref left it"""
    names = names_at(root, ref)
    for b in bases(root, ref): names -= names_at(root, b)
    return {i: card_at(root, ref, i) for i in names}


def tips(cards):
    """the cards no other card in the set continues"""
    old = {c['continues'] for c in cards.values()}
    return sorted((i for i in cards if i not in old), key=lambda i: int(i[2:]))


def current(change=None, root=None):
    """-> 'CR<N>', or raise NoChange. change = the tool's own --change value (None when it was not given)."""
    if change is not None: return need_id(change, '--change')
    if os.environ.get('YS_CHANGE'): return need_id(os.environ['YS_CHANGE'], 'YS_CHANGE')
    root = pathlib.Path(root or ROOT)
    br = current_branch(root)
    if not br: raise NoChange('this work copy is not on a branch (detached HEAD), so state the change: --change CR<N>')
    full_history(root)
    cards = added(root)
    mine = {i: c for i, c in cards.items() if c['branch'] == br}
    live = tips(mine)
    if len(live) == 1: return live[0]
    if len(live) > 1:
        raise NoChange(f'branch {br} has {len(live)} cards that do not continue each other ({", ".join(live)}). State which: --change CR<N>, '
                       f'and remove the wrong card (git rm {DIR}/CR<N>.json)')
    if mine: raise NoChange(f'the cards of branch {br} continue each other in a circle ({", ".join(sorted(mine))}): fix the "continues" field')
    why = f'branch {br} has no card. Run: {ME} open  (after the change request exists; with --number N if GitHub cannot be read)'
    if cards:
        why += ('\n  the cards here name other branches: ' + ', '.join(f'{i} = {c["branch"]}' for i, c in sorted(cards.items()))
                + '\n  only if this very branch was renamed after its card was written: --change CR<N>')
    if pathlib.Path(root, DIR).is_dir() and git(root, 'status', '--porcelain', '--', DIR): why += f'\n  a card here is not committed yet: run {ME} open again'
    raise NoChange(why)


# ---- open ----
def repo_name(root):
    url = git(root, 'remote', 'get-url', 'origin')
    parts = [p for p in re.split(r'[/:]', url.removesuffix('/').removesuffix('.git')) if p]
    if len(parts) < 2: raise NoChange(f'cannot read owner and repository from origin ({url})', 2)
    return parts[-2], parts[-1]


def create_hint(owner, repo, br):
    return (f'gh api repos/{owner}/{repo}/pulls -f title=\'<title>\' -f head=\'{br}\' -f base=main -f body=\'work in progress; ships through scripts/ship.sh\'')


def look_up(root, br):
    """-> (number, title) of this branch's one open change request"""
    owner, repo = repo_name(root)
    r = run(['gh', 'api', f'repos/{owner}/{repo}/pulls?head={owner}:{br}&state=open'], root, GH_LIMIT)
    then = f'Or give the number: {ME} open --number N'
    if r.returncode: raise NoChange(f'GitHub could not be read: {r.stderr.strip()[:300]}\n  {then}', 2)
    try:      # GitHub ignores a head filter it does not understand and returns everything, so each answer is checked
        hits = [(p['number'], p['title']) for p in json.loads(r.stdout) if p['head']['ref'] == br and p['head']['label'].split(':')[0] == owner]
    except (ValueError, KeyError, TypeError, AttributeError): raise NoChange(f'GitHub answered with something that is not a list of change requests\n  {then}', 2)
    if not hits: raise NoChange(f'branch {br} has no open change request. Open one, then run open again:\n  {create_hint(owner, repo, br)}')
    if len(hits) > 1: raise NoChange(f'branch {br} has {len(hits)} open change requests ({", ".join(str(n) for n, _ in hits)}). State which: {ME} open --number N')
    return hits[0]


def origin_branches(root):
    return git(root, 'for-each-ref', '--format=%(refname)', 'refs/remotes/origin').split()


def unlanded(root, br):
    """cards this branch already carried and that are not on main: at HEAD, deleted or rewritten since, on origin's copy of the branch,
    or written under a name that no longer exists (a renamed branch)"""
    found = dict(added(root))
    landed = set().union(*(names_at(root, b) for b in bases(root)))
    log = git(root, 'log', '--format=@%H', '--name-only', '--diff-filter=AM', f'{MAIN}..HEAD', '--', DIR)
    sha = None
    for line in log.split('\n'):
        if line.startswith('@'): sha = line[1:]
        elif (m := re.fullmatch(rf'{DIR}/({ID.pattern})\.json', line)) and m.group(1) not in landed | found.keys():      # newest version first
            found[m.group(1)] = card_at(root, sha, m.group(1))
    remote = f'refs/remotes/origin/{br}'
    if git(root, 'rev-parse', '-q', '--verify', remote, rc_ok=(0, 1)):
        for i, c in added(root, remote).items(): found.setdefault(i, c)
    exists = lambda name: any(git(root, 'rev-parse', '-q', '--verify', f'{p}/{name}', rc_ok=(0, 1)) for p in ('refs/heads', 'refs/remotes/origin'))
    return {i: c for i, c in found.items() if c['branch'] == br or not exists(c['branch'])}


def agent_id(root):
    if os.environ.get('AGENT_ID'): return os.environ['AGENT_ID']
    tool = pathlib.Path(root, 'scripts/agents.py')
    if not tool.is_file(): return 'unknown'
    r = run([sys.executable, str(tool), 'whoami'], root)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else 'unknown'


def commit_card(root, cid):
    path = f'{DIR}/{cid}.json'
    who = [] if git(root, 'config', 'user.email', rc_ok=(0, 1)) else ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']
    r = run(['git', 'add', '--', path], root)
    if r.returncode == 0: r = run(['git', *who, 'commit', '-q', '-m', f'change {cid}: card [skip ci]\n\nCo-Authored-By: Claude <noreply@anthropic.com>', '--', path], root)
    if r.returncode: raise NoChange(f'the card is written but NOT committed ({(r.stderr or r.stdout).strip()[:300]}). Fix that and run the same command again.', 2)


def open_card(root, number=None, title=None, continues=None):
    """-> (id, True if a card was committed now)"""
    br = current_branch(root)
    if not br: raise NoChange('this work copy is not on a branch (detached HEAD): switch to the branch, then run open')
    if br == 'main': raise NoChange('main is not a change: switch to the change\'s own branch')
    if continues is not None: need_id(continues, '--continues')
    full_history(root)
    bases(root)
    looked = None
    if number is None: number, looked = look_up(root, br)
    cid = need_id(f'CR{number}', '--number (or the number GitHub gave)')
    if continues == cid: raise NoChange(f'{cid} cannot continue itself')

    if any(cid in names_at(root, b) for b in bases(root)) or cid in names_at(root, MAIN):
        raise NoChange(f'{cid} is already on main: a change request number is used once. Open a new change request for this work.')
    if cid in names_at(root, 'HEAD'):
        have = card_at(root, 'HEAD', cid)
        if have['branch'] != br:
            raise NoChange(f'{cid} already has a card that names branch {have["branch"]}. If this branch was renamed, use --change {cid} with the other tools.')
        if continues not in (None, have['continues']): raise NoChange(f'{cid} is already open and its card says continues={have["continues"]}')
        return cid, False
    for ref in origin_branches(root):
        if cid in names_at(root, ref) and (other := card_at(root, ref, cid))['branch'] != br:
            raise NoChange(f'{cid} belongs to branch {other["branch"]} (seen on {ref.removeprefix("refs/remotes/")}): check the number')

    earlier = unlanded(root, br)
    earlier.pop(cid, None)      # deleted and being written again
    live = tips(earlier) or sorted(earlier)
    if live and (len(live) > 1 or continues != live[0]):
        raise NoChange(f'this branch already has a change that has not landed ({", ".join(live)}). A new number does not start it afresh. '
                       + (f'Say so: {ME} open --number {number} --continues {live[0]}' if len(live) == 1 else 'Keep one card, then continue it with --continues.'))

    f = pathlib.Path(root, DIR, f'{cid}.json')
    if f.exists():      # killed between writing and committing
        have = parse(f.read_text(errors='replace'), cid, 'the work copy')
        if have['branch'] != br or have['continues'] != continues:
            raise NoChange(f'an uncommitted {DIR}/{cid}.json says something else (branch {have["branch"]}, continues {have["continues"]}): remove it and run again')
    else:
        subject = git(root, 'log', '-1', '--format=%s').replace('[skip ci]', '').strip()
        card = {'v': 1, 'id': cid, 'number': int(number), 'branch': br, 'title': title or looked or subject,
                'opened_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'opened_by': agent_id(root),
                'base': bases(root)[0], 'continues': continues}
        tmp = f.with_name(f'.{cid}.{os.getpid()}.tmp')
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(json.dumps(card, ensure_ascii=False) + '\n', encoding='utf-8')
            os.replace(tmp, f)
        except OSError as e: raise NoChange(f'could not write {DIR}/{cid}.json: {e}', 2)
    commit_card(root, cid)
    return cid, True


# ---- reading ----
def cards(root, everywhere=False):
    """-> (cards, problems): the cards at HEAD, and with everywhere those on origin's branches too; equal copies once"""
    out, bad, seen = [], [], set()
    for ref in ['HEAD'] + (origin_branches(root) if everywhere else []):
        for cid in names_at(root, ref):
            blob = git(root, 'rev-parse', f'{ref}:{DIR}/{cid}.json')
            if (cid, blob) in seen: continue
            seen.add((cid, blob))
            try: out.append(dict(card_at(root, ref, cid), seen_on=ref.removeprefix('refs/remotes/')))
            except NoChange as e: bad.append(str(e))
    return sorted(out, key=lambda c: (c['number'], c['seen_on'])), bad


def main(argv=None, root=None):
    ap = argparse.ArgumentParser(prog='change.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    sub = ap.add_subparsers(dest='cmd', required=True)
    o = sub.add_parser('open', allow_abbrev=False); o.add_argument('--number'); o.add_argument('--title'); o.add_argument('--continues')
    c = sub.add_parser('current', allow_abbrev=False); c.add_argument('--change')
    for name in ('show', 'list'):
        p = sub.add_parser(name, allow_abbrev=False); p.add_argument('--all', action='store_true'); p.add_argument('--json', action='store_true')
        if name == 'show': p.add_argument('id')
    a = ap.parse_args(argv)
    root = pathlib.Path(root or ROOT)
    try:
        if a.cmd == 'current': print(current(a.change, root)); return 0
        if a.cmd == 'open':
            cid, new = open_card(root, a.number, a.title, a.continues)
            print(f'{cid}: card {DIR}/{cid}.json ' + ('committed (push it with your next push)' if new else 'was already there'))
            return 0
        if a.cmd == 'show': need_id(a.id, 'show')
        found, bad = cards(root, a.all)
        if a.cmd == 'show':
            found = [x for x in found if x['id'] == a.id]
            bad = [b for b in bad if f'/{a.id}.json' in b]
        for b in bad: print('change: ' + b, file=sys.stderr)
        if a.cmd == 'show' and not found and not bad:
            raise NoChange(f'no card for {a.id} ' + ('here or on origin\'s branches as last fetched' if a.all else 'at HEAD (try --all)'))
        if a.json: print(json.dumps(found, ensure_ascii=False, indent=1))
        else:
            for x in found: print(f'{x["id"]}  {x["branch"]}  "{x["title"]}"  opened {x.get("opened_at", "?")}  continues {x["continues"] or "-"}  [{x["seen_on"]}]')
            if not found: print('no cards')
        return 2 if bad else 0
    except NoChange as e:
        print(f'change: REFUSED: {e}' if e.code == 1 else f'change: CANNOT CHECK: {e}', file=sys.stderr)
        return e.code


if __name__ == '__main__': sys.exit(main())

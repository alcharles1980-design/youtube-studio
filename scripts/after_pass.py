#!/usr/bin/env python3
"""The steps between a passed review and "READY TO SHIP" (docs/AFTER_PASS.md). Start it with  bash scripts/after_pass.sh --help.

Every check runs before the first write. Each step looks whether it is already done, so a run that stopped or was killed is simply run again.
Exit 0 = ready (or the dry run found nothing wrong); 1 = refused or a step failed; 2 = a check could not run, which is a refusal too;
3 = all done except recording the review, which the one running it may not do: the exact command for the main chat is printed."""
import argparse, fcntl, fnmatch, json, os, pathlib, re, shlex, signal, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent      # the work copy that is worked on; --work-copy changes it
CALLER = ROOT      # the folder agents.py is asked from: who may record a review depends on it
sys.dont_write_bytecode = True
NEEDS = ('agents.py', 'review.py', 'fix_rounds.py', 'retro.py', 'learn.py', 'evals.py', 'handoff_check.py', 'fingerprint.sh', 'ship.sh', 'stall.py')
SLOT = os.environ.get('AFTER_PASS_SLOT', '/home/claude/slot.sh')      # the shared local queue; absent or empty = run plainly
ASK = int(os.environ.get('AFTER_PASS_NET_TIMEOUT', '120'))            # seconds origin may take to say where a branch is
PUSH = int(os.environ.get('AFTER_PASS_NET_TIMEOUT', '2700'))          # a push runs the repo's pre-push hook (static checks, one to two minutes)
LOG = 'ops/fix_rounds.csv'
# what learn.py and the generators may write: anything else they changed is not committed
WRITTEN = ('sessions/*', 'learning/*', 'memory/MEMORY.md', 'memory/ARCHIVE.md', 'memory/CORRECTIONS.md', 'evals/*', 'content/BOARD.md',
           'projects/*/STATE.md', 'channel/CURRENT_RULES.md', '.claude/skills/*/LEARNINGS.md', '.claude/skills/BACKLOG.md')


class Stop(Exception):
    def __init__(self, msg, code=1, fix=''):
        super().__init__(msg); self.code = code; self.fix = fix


class Faults(list):
    """Every blocking fault of one run, so all are said at once (30 Dec 2026, P121: three runs, one fault each)."""
    def add(self, msg, fix='', code=1): self.append(Stop(msg, code, fix))

    def ask(self, fix, fn, *a, **kw):
        """-> fn's answer, or None with its fault noted. A check that cannot run is a fault too, never a pass."""
        try: return fn(*a, **kw)
        except Stop as e: e.fix = e.fix or fix; self.append(e)
        except Exception as e: self.add(f'{type(e).__name__}: {str(e)[:500]}', fix, 2)
        return None


def run(cmd, what, timeout=1200, env=None, cwd=None):
    """-> (exit code, stdout, stderr). The child has its own process group, so a timeout or a signal ends its children too."""
    try: p = subprocess.Popen(cmd, cwd=cwd or ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True, errors='replace',
                              start_new_session=True, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'PYTHONDONTWRITEBYTECODE': '1', **(env or {})})
    except OSError as e: raise Stop(f'{what} could not start: {e}', 2)
    try: out, err = p.communicate(timeout=timeout)
    except BaseException as e:
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait()
        if isinstance(e, subprocess.TimeoutExpired): raise Stop(f'{what} did not answer within {timeout} s and was stopped', 2)
        raise
    return p.returncode, out, err


def must(cmd, what, timeout=1200, env=None, cwd=None):
    rc, out, err = run(cmd, what, timeout, env, cwd)
    if rc: raise Stop(f'{what} failed (exit {rc}): ' + ' | '.join((out + err).strip().splitlines()[-8:])[:900])
    return out


def queued(*cmd):
    """A heavy step: through the shared local queue when this machine has one."""
    return (['env', 'SLOT_PRIO=1', 'bash', SLOT] if SLOT and os.path.isfile(SLOT) else []) + list(cmd)


def git(*a, **kw): return must(['git', *a], 'git ' + a[0], **kw).strip()


def is_ancestor(a, b): return run(['git', 'merge-base', '--is-ancestor', a, b], 'git merge-base')[0] == 0


def dirty():
    out = must(['git', 'status', '--porcelain', '-z', '--no-renames', '--untracked-files=all'], 'git status')
    return [e[3:] for e in out.split('\0') if e and not e[3:].startswith(('sessions/ledger/', 'sessions/logs/'))]


def remote_head(branch):
    out = must(['git', 'ls-remote', 'origin', f'refs/heads/{branch}'], 'asking origin for the branch', ASK)
    return out.split()[0] if out.split() else ''


# ---------- 1. the report ----------
# R2 is also Cloudflare's object store. ONLY these exact product words are set aside before looking for ids (30 Dec 2026, P120): no other word
# on the line excuses anything.
PRODUCT_R2 = re.compile(r"(?i)\bcloudflare(?:'s)? R2\b|\bR2 (?:buckets?|storage|objects?)\b")
ANY_ID = r'\b(?:PL|[A-Z])\d{1,3}[a-z]{0,2}\b'
# a table row's first cell is a finding's own name only when another cell of that row labels it
FINDING_ROW = re.compile(r'^[ \t]*\|[^|\n]*\|(?=(?:.*\|)?[ \t]*\**(?:REAL|cosmetic|safe-but-noted|fixed|not addressed|open)\b)', re.I)


def defined_ids():
    """-> every id our rule pages DEFINE: the R ids written in bold or as a heading (channel/RULES.md, CURRENT_RULES.md) and the first cell of
    every row of channel/SCRIPT_FLAWS.md (letter suffixes included). evals.flaw_list adds the PILOT_LESSONS rows. Both sets are empty when no page can be read."""
    rules, flaws = set(), set()
    for name in ('channel/RULES.md', 'channel/CURRENT_RULES.md'):
        try: rules |= set(re.findall(r'(?m)(?:\*\*|^#{1,6} +)(R\d{1,3}[a-z]{0,2})\b', (ROOT / name).read_text()))
        except (OSError, UnicodeDecodeError): pass
    try: flaws = set(re.findall(r'(?m)^\|[ \t]*\**([A-Z]\d{1,3}[a-z]?)\**[ \t]*\|', (ROOT / 'channel/SCRIPT_FLAWS.md').read_text()))
    except (OSError, UnicodeDecodeError): pass
    return rules, flaws


def bare_ids(text):
    """-> [(id, the line it is on)] for every id of OUR rule families named bare. Finding ids are names, not rule ids: the first cell of a
    finding row, and "<review report>:<id>" or "<review report>#<n>"."""
    import evals
    (rules, flaws), out = defined_ids(), {}
    for line in text.splitlines():
        prose = FINDING_ROW.sub('|', line)
        prose = re.sub(r'[\w.-]*(?:review|attack)[\w.-]*[:#][A-Z]{0,3}\d+\b', '', prose)
        prose = PRODUCT_R2.sub(' ', prose)
        # no rule page readable = every R<number> counts (the strict side)
        named = [i for i in re.findall(ANY_ID, prose) if i in flaws or i in rules or (not rules and re.fullmatch(r'R\d+[a-z]*', i))]
        for i in named + [i for i in evals.flaw_list(prose) if i.startswith('PL')]: out.setdefault(i, line.strip())
    return list(out.items())


def check_report(path, area, new_name, faults):
    """-> the area ('' when the report names none). Reads only; every fault of the report is noted."""
    import fix_rounds
    try: text = path.read_text()
    except FileNotFoundError: faults.add(f'no such report file: {path}', 'give the path of the saved review report'); return ''
    except (OSError, UnicodeDecodeError) as e: faults.add(f'the report cannot be read ({path}): {e}', f'ls -l {shlex.quote(str(path))}', 2); return ''
    q = shlex.quote(str(path))
    first = re.fullmatch(r'Area:\s*([A-Za-z0-9_-]+)\s*', (text.splitlines() or [''])[0])
    if not first and not area: faults.add('the first line of the report must be "Area: <area>" (or give --area)', f"sed -i '1i Area: <area>' {q}   (areas: {', '.join(fix_rounds.areas())})   or add  --area <area>")
    if first and area and first.group(1) != area: faults.add(f'--area {area} disagrees with the report\'s first line (Area: {first.group(1)})', f'leave --area out, or give  --area {first.group(1)}')
    area = area or (first.group(1) if first else '')
    if area and area != new_name and area not in fix_rounds.areas():
        faults.add(f'unknown area "{area}": it is not in {fix_rounds.AREAS} ({", ".join(fix_rounds.areas())})', f'when the changed files match no area, add to this command:  --new-area "{area}: [<path patterns of the new files>]"')
    verdicts = [m.group(0).rstrip() for m in re.finditer(r'(?im)^[ \t#>*_-]*verdict[ \t*_]*:.*$', text)]
    if verdicts != ['Verdict: PASS']:
        faults.add(f'the report needs exactly one verdict line and it must read "Verdict: PASS" (found {len(verdicts)}: {verdicts[:3]}). This script is only for a PASS.', 'fix the findings, then ask for a fresh review')
    counted = faults.ask(f'grep -n "REAL" {q}', fix_rounds.from_report, path, area or 'none')
    if counted and counted[1]: faults.add(f'the report counts {counted[1]} REAL finding(s): this script is only for a PASS', 'fix them, then ask for a fresh review')
    bare = bare_ids(text)
    if bare:
        lines = ''.join(f'\n      {i} in: "{l[:200]}"' for i, l in bare[:8])
        faults.add(f'the report names bare rule id(s) {", ".join(i for i, _ in bare[:8])}: say the rule or finding in words, then run again{lines}', f'grep -nwE "{"|".join(i for i, _ in bare[:8])}" {q}')
    return area


# ---------- a new fix area ----------
def parse_new_area(said):
    """'<name>: [glob, glob]' -> (name, globs)."""
    import yaml
    try: d = yaml.safe_load(said)
    except yaml.YAMLError: d = None
    if not (isinstance(d, dict) and len(d) == 1): d = {}
    name, globs = next(iter(d.items()), ('', None))
    how = '--new-area is "<name>: [path patterns]" (the name starts with a letter; quote a pattern that starts with *), e.g.  --new-area "share-page: [workers/share/*]"'
    if not (isinstance(name, str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', name) and isinstance(globs, list) and globs
            and all(isinstance(g, str) and re.fullmatch(r'[A-Za-z0-9_.*?/-]+', g) for g in globs)): raise Stop(how)
    try: same = yaml.safe_load(area_line(name, globs)) == {name: globs}
    except yaml.YAMLError: same = False
    if not same: raise Stop(f'"{name}" cannot be written as that area and read back: choose another name. ' + how)
    return name, globs


def area_line(name, globs): return f'{name}: {json.dumps(globs)}\n'


def check_new_area(name, globs):
    """-> True when the line has still to be written. Allowed only when no file this branch changes is in any area, and the new patterns match
    only files new on this branch: so a frozen area's files are never moved out of it."""
    import fix_rounds
    have = fix_rounds.areas()
    base = git('merge-base', 'HEAD', 'origin/main')
    fresh = set(git('diff', '--name-only', '--no-renames', '--diff-filter=A', base, 'HEAD').splitlines())
    changed = git('diff', '--name-only', '--no-renames', base, 'HEAD').splitlines()
    taken = [f'{f} ({a})' for f in changed for a, gs in have.items() if a != name and any(fnmatch.fnmatch(f, g) for g in gs or [])]
    if taken: raise Stop(f'--new-area is only for a change whose files match no area; these already do: {", ".join(taken[:5])}', fix='use that area: leave --new-area out and name it on the report\'s first line or with --area')
    if name in have and have[name] != globs: raise Stop(f'area "{name}" is already in {fix_rounds.AREAS} with other paths: an area is not changed here', fix='give the new area another name')
    why = fix_rounds.new_globs_problem(globs, git('ls-files').splitlines(), fresh)
    if why: raise Stop(f'--new-area refused: {why}', fix='git diff --name-only --diff-filter=A origin/main...HEAD   (the new files)')
    return name not in have


def half_written_area(files, line):
    """True when the only uncommitted change is this run's own area line, left by a run that stopped before committing it."""
    import fix_rounds
    if not line or files != [fix_rounds.AREAS]: return False
    was = must(['git', 'show', f'HEAD:{fix_rounds.AREAS}'], 'git show')
    return (ROOT / fix_rounds.AREAS).read_text() == was.rstrip('\n') + '\n' + line


def step_area(name, globs, sha):
    import fix_rounds, yaml
    f = ROOT / fix_rounds.AREAS
    text = f.read_text()
    if name not in fix_rounds.areas():
        new = text.rstrip('\n') + '\n' + area_line(name, globs)
        try: good = yaml.safe_load(new) == {**yaml.safe_load(text), name: globs}      # the whole file, read back BEFORE it is written
        except yaml.YAMLError: good = False
        if not good: raise Stop(f'adding "{name}" would leave {fix_rounds.AREAS} unreadable or changed, so nothing was written')
        f.write_text(new)
    commit([x for x in dirty() if x == fix_rounds.AREAS], f'Fix area "{name}" for the new files of this change', sha)
    print(f'  2 fix area added: {area_line(name, globs).strip()}')


# ---------- 2. the work copy and who may record ----------
def reviewed_commit(report, given):
    text = report.read_text()
    main = next((m for m in ('origin/main', 'main') if run(['git', 'rev-parse', '-q', '--verify', m + '^{commit}'], 'git rev-parse')[0] == 0), None)
    if given: named = [git('rev-parse', '--verify', given + '^{commit}')]
    else:
        if not main: raise Stop('there is no origin/main or main here to tell the branch\'s own commits by: give --commit', 2)
        named = []
        for tok in dict.fromkeys(re.findall(r'\b[0-9a-f]{7,40}\b', text)):
            rc, out, _ = run(['git', 'rev-parse', '-q', '--verify', tok + '^{commit}'], 'git rev-parse')
            c = out.strip()
            if rc == 0 and c not in named and is_ancestor(c, 'HEAD') and not is_ancestor(c, main): named.append(c)
        if len(named) != 1: raise Stop(f'the report names {len(named)} commits of this branch ({", ".join(c[:8] for c in named) or "none"}): say which was reviewed with --commit SHA')
    c = named[0]
    if not is_ancestor(c, 'HEAD'): raise Stop(f'the reviewed commit {c[:8]} is not part of this branch')
    return c


# Both questions go to agents.py itself, in a child process that cannot write: (a) has anything but records changed since the reviewed
# commit (asked in the work copy); (b) would `agents.py reviewed` accept this from me (asked from the caller's folder). Nothing is recorded.
PROBE = '''import os, sys
report, branch, commit, work, ask_who = sys.argv[1:]
caller = os.getcwd()
sys.path.insert(0, os.path.join(work, 'scripts')); import agents
os.chdir(work)
real = agents.read_json
rec = {'report': report, 'sha256': agents.sha256(report), 'commit': commit}
agents.read_json = lambda p, empty: {branch: rec} if p == agents.reviews_path() else real(p, empty)
why = agents.review_problem(branch)
if why: print(why, file=sys.stderr); sys.exit(1)
agents.read_json = real
os.chdir(caller)
agents.write_json = lambda *a, **k: None
agents.log = lambda *a, **k: None
if ask_who == '1': sys.exit(agents.main(['reviewed', branch, report, commit]))
'''


def recorded(branch, rev, sha):
    import agents
    rec = agents.read_json(agents.reviews_path(), {}).get(branch) or {}
    return rec.get('commit') == rev and rec.get('sha256') == sha and os.path.isfile(rec.get('report', ''))


def check_agents(report, branch, commit, ask_who):
    """-> True when the one running this may record the review; False when agents.py says it would be a review of their own work."""
    rc, out, err = run([sys.executable, '-c', PROBE, str(report), branch, commit, str(ROOT), '1' if ask_who else '0'], 'the check of scripts/agents.py', cwd=CALLER)
    if not rc: return True
    words = ' | '.join((err or out).strip().splitlines()[-4:])[:700]
    if rc == 1 and 'own work' in words: return False
    raise Stop('scripts/agents.py would not accept this review: ' + words, 1 if rc == 1 else 2)


def check_main_lines():
    """The push hook refuses a branch that lacks lines main added to an append-only file (main chat, 24 Dec 2026: merge main BEFORE pushing
    record commits). Asked before anything is written, with the repo's own check."""
    git('fetch', '-q', 'origin', 'main', timeout=ASK)
    code = 'import sys; sys.path.insert(0, "tests"); import test_append_only as t; p = t.check(); print(" | ".join(p)); sys.exit(1 if p else 0)'
    rc, out, err = run([sys.executable, '-c', code], 'the append-only check (tests/test_append_only.py)')
    if rc == 1 and out.strip(): raise Stop('the push would be refused; merge main into this branch first (bash scripts/merge_main.sh), then run again: ' + out.strip()[:400], fix='bash scripts/merge_main.sh')
    if rc: raise Stop('the append-only check could not run: ' + (err or out).strip()[-300:], 2)


def generators():
    """The generators ship.sh's prepare runs: read from ship.sh, so there is one list."""
    m = re.search(r'(?m)^GENERATORS=\((.*)\)[ \t]*$', (ROOT / 'scripts/ship.sh').read_text())
    cmds = shlex.split(m.group(1)) if m else []
    if not cmds: raise Stop('cannot read the GENERATORS=(...) list in scripts/ship.sh', 2)
    return cmds


# ---------- resume ----------
def journal_path(): return pathlib.Path(git('rev-parse', '--absolute-git-dir')) / 'after_pass.json'


def journal():
    try: return json.loads(journal_path().read_text())
    except (OSError, ValueError): return {}


def mark(stage, sha):
    p = journal_path(); tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps({'stage': stage, 'report': sha, 'head': git('rev-parse', 'HEAD')})); tmp.replace(p)


def leftovers(j, files, report, sha, dest_rel):
    """Uncommitted files are accepted only as the half-done work of an earlier run for THIS report."""
    ours = j.get('report') == sha and j.get('head') and is_ancestor(j['head'], 'HEAD')
    stage = j.get('stage') if ours else None
    if stage == 'save':
        allowed = {dest_rel, LOG}
        if set(files) <= allowed:
            if dest_rel in files and not report.read_bytes().startswith((ROOT / dest_rel).read_bytes()): raise Stop(f'{dest_rel} holds another report')
            if LOG in files:
                was = must(['git', 'show', f'HEAD:{LOG}'], 'git show'); now = (ROOT / LOG).read_text()
                tail = now[len(was):]
                whole = tail[:tail.rfind('\n') + 1]
                if not now.startswith(was) or any(sha not in l for l in whole.splitlines()): raise Stop(f'{LOG} has changes this script did not make: look at git diff {LOG}')
            return stage
    elif stage in ('retro', 'check') and all(any(fnmatch.fnmatch(f, p) for p in WRITTEN) for f in files): return stage
    raise Stop('the tree is not clean: ' + ', '.join(files[:8]) + '. Commit or remove these first.')


def check_pushed(branch, sha):
    head, there = git('rev-parse', 'HEAD'), remote_head(branch)
    push = f'git push -u origin {branch}'
    if not there: raise Stop(f'{branch} is not on origin: push it first', fix=push)
    if there == head: return
    if run(['git', 'cat-file', '-e', there + '^{commit}'], 'git cat-file')[0] or not is_ancestor(there, head):
        raise Stop(f'HEAD is not pushed: origin/{branch} holds {there[:8]}, which is not behind HEAD', fix=f'git fetch origin {branch} && git merge origin/{branch}, then  {push}')
    for c in git('rev-list', f'{there}..{head}').split():
        if f'After-pass: {sha[:12]}' not in git('log', '-1', '--format=%B', c): raise Stop(f'HEAD is not pushed: commit {c[:8]} is not on origin/{branch} and this script did not make it. Push it first.', fix=push)


# ---------- the steps ----------
def commit(files, message, sha):
    if not files: return
    must(['git', 'add', '--', *files], 'git add')
    msg = f'{message}\n\nAfter-pass: {sha[:12]}\nCo-Authored-By: Claude <noreply@anthropic.com>'
    must(['git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', msg, '--', *files], 'git commit (its hooks included)')


def ready_line(rev):
    """Were the quick checks clean on the reviewed commit BEFORE the review? (30 Dec 2026, INBOX i647) A note only: whatever goes wrong here stops nothing."""
    try:
        import ready_for_review
        if ready_for_review.was_ready(rev, ROOT): return 'Quick checks before the review: yes'
    except Exception: pass
    return 'Quick checks before the review: NOT on record'


def step_save(report, area, sha, dest, change, ready=''):
    import fix_rounds
    rel = str(dest.relative_to(ROOT))
    log = ROOT / LOG
    if LOG in dirty() and not log.read_bytes().endswith(b'\n'):      # our own half-written row (leftovers() proved it)
        log.write_bytes(log.read_bytes()[:log.read_bytes().rfind(b'\n') + 1])
    have = dest.is_file() and dest.read_bytes() == report.read_bytes() and any(r['event'] == 'review' and r['area'] == area and r['sha'] == sha for r in fix_rounds.rows())
    if have: print('  3 review already saved and logged')
    else:
        mark('save', sha)
        if dest.is_file() and dest.read_bytes() != report.read_bytes(): dest.unlink()      # our own half-written copy
        cmd = [sys.executable, 'scripts/review.py', 'save', 'code', str(report), '--area', area] + (['--change', change] if change else [])
        print(must(cmd, 'review.py save code').rstrip())
    commit([f for f in dirty() if f in (rel, LOG)], f'{area}: review PASS saved and logged' + (f'\n\n{ready}' if ready else ''), sha)


def step_record(branch, saved, rev, sha):
    if recorded(branch, rev, sha): print('  4 review already recorded'); return
    print(must([sys.executable, str(ROOT / 'scripts/agents.py'), 'reviewed', branch, str(saved), rev], 'agents.py reviewed', cwd=CALLER).rstrip())


def retro_done(branch, a):
    fp = must(['bash', 'scripts/fingerprint.sh', str(ROOT)], 'fingerprint.sh').strip()
    f = ROOT / 'learning/retros' / (branch.replace('/', '-') + '.jsonl')
    for line in f.read_text().splitlines() if f.is_file() else []:
        try: r = json.loads(line)
        except ValueError: continue
        if r.get('task') == a.task and retro_agent(a.agent) in (r.get('agents') or []) and r.get('fingerprint') == fp: return True
    return False


def redo():
    """A run died while learn.py or a generator was writing: put their pages back and make them again. The retro itself is kept."""
    for f in dirty():
        if f.startswith('learning/retros/') or not any(fnmatch.fnmatch(f, p) for p in WRITTEN): continue
        if run(['git', 'cat-file', '-e', f'HEAD:{f}'], 'git cat-file')[0] == 0: git('checkout', '-q', 'HEAD', '--', f)
        else:
            git('rm', '-q', '--cached', '--ignore-unmatch', '--', f); (ROOT / f).unlink(missing_ok=True)


def step_retro(branch, a, sha, gens, resumed):
    if resumed == 'retro': redo()
    mark('retro', sha)
    f = ROOT / 'learning/retros' / (branch.replace('/', '-') + '.jsonl')
    if f.is_file() and f.read_bytes() and not f.read_bytes().endswith(b'\n'):      # a half-written last line would swallow the next retro
        f.write_bytes(f.read_bytes() + b'\n')
    if retro_done(branch, a):
        print('  5 retro already filed for this work')
        if not dirty(): return      # its commit holds the learning pages too: nothing to make again
    else:
        cmd = [sys.executable, 'scripts/retro.py', f'--task={a.task}', '--outcome=success', f'--agent={retro_agent(a.agent)}']
        cmd += [f'--gotcha={g}' for g in a.gotcha] + ([f'--went-well={a.went_well}'] if a.went_well else [])
        print(must(cmd, 'retro.py').rstrip())
    must(queued(sys.executable, 'scripts/learn.py'), 'learn.py')
    # a fresh branch has an empty session page, and the hand-off check then stops (three merges running, 29 Dec 2026). A fill that fails stops nothing here: that check still decides
    if run(queued(sys.executable, 'scripts/state.py', 'fill', f'--task={a.task}'), 'state.py fill')[0]: print('  the session page could not be filled in; the hand-off check will say what is missing')
    for c in gens:
        parts = c.split()
        if (ROOT / 'scripts' / parts[0]).is_file(): must(queued(sys.executable, 'scripts/' + parts[0], *parts[1:]), c)
    files = dirty()
    odd = [f for f in files if not any(fnmatch.fnmatch(f, p) for p in WRITTEN)]
    if odd: raise Stop('learn.py or a generator changed files that are not records, so nothing was committed: ' + ', '.join(odd[:8]))
    commit(files, f'retro and generated pages: {a.task[:60]}', sha)
    mark('check', sha)      # from here a changed record page (say a fixed session note) is committed, never put back


def marked():
    """True when the head commit carries the mark that makes GitHub start no run (one list: scripts/stall.py, the same words as ship.sh's)."""
    import stall
    return bool(re.search(stall.SKIP_CI.pattern, git('log', '-1', '--format=%B'), re.I))      # any case, as ship.sh reads it


def finish(branch, left, report, rev, sha):
    if marked():      # P116: a ship refuses such a head. One plain commit ON TOP; nothing older is touched
        must(['git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '--allow-empty', '-m',
              f'run the checks\n\nAfter-pass: {sha[:12]}\nCo-Authored-By: Claude <noreply@anthropic.com>'], 'git commit of the plain commit (its hooks included)')
        print('  the head commit carried the skip-tests mark: added one plain commit')
    out = run(queued(sys.executable, 'scripts/handoff_check.py', '--before-push'), 'handoff_check.py')
    if out[0]: raise Stop('the hand-off check failed; nothing was pushed: ' + ' | '.join(l.strip() for l in (out[1] + out[2]).splitlines() if 'FAIL' in l or 'Error' in l)[:900])
    for l in out[1].splitlines():
        if l.startswith('WARNING '): print('  ' + l)
    check_agents(report, branch, rev, False)      # again, now that learn.py and the generators have written: ship asks the same question
    head = git('rev-parse', 'HEAD')
    if remote_head(branch) != head: must(['git', 'push', '-q', 'origin', f'HEAD:refs/heads/{branch}'], 'git push', PUSH)
    if remote_head(branch) != head or dirty(): raise Stop(f'after the push, origin/{branch} is not at a clean HEAD {head[:8]}: not ready')
    journal_path().unlink(missing_ok=True)
    if left:
        print(f'NOT READY YET: {branch} {head}. All done except recording the review: that would be a review of your own work.\nThe main chat runs:\n  {left}')
        return 3
    line = f'READY TO SHIP {branch} {head}'      # the tests are not judged here: ship.sh merges only when GitHub's run of this commit is green
    queue = pathlib.Path(git('rev-parse', '--git-common-dir'))
    queue = (ROOT / queue if not queue.is_absolute() else queue) / 'ready_to_ship'
    fd = os.open(queue, os.O_RDWR | os.O_CREAT, 0o644)
    with os.fdopen(fd, 'r+') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        old = fh.read()
        if line not in old.splitlines(): fh.write(('\n' if old and not old.endswith('\n') else '') + line + '\n')
    print(line)
    return 0


def main_chat_command(a, dest, rev):
    main = git('worktree', 'list', '--porcelain').splitlines()[0].removeprefix('worktree ')
    agents_py = shlex.quote(str(ROOT / 'scripts/agents.py'))
    cmd = ['bash', str(ROOT / 'scripts/after_pass.sh'), str(dest), '--work-copy', str(ROOT), '--commit', rev, '--task', a.task, '--agent', a.agent]
    cmd += ['--change', a.change] if a.change else []
    cmd += ['--new-area', a.new_area] if a.new_area else []
    return f'cd {shlex.quote(main)} && AGENT_ID=$(python3 {agents_py} whoami) ' + shlex.join(cmd)


def parse(argv):
    ap = argparse.ArgumentParser(prog='bash scripts/after_pass.sh', description='After a fresh review PASSED: check, save, record, retro, push, queue (docs/AFTER_PASS.md).')
    ap.add_argument('report'); ap.add_argument('--area', default=''); ap.add_argument('--task', required=True); ap.add_argument('--agent', default='')
    ap.add_argument('--change', default=''); ap.add_argument('--work-copy', default='')
    ap.add_argument('--gotcha', action='append', default=[]); ap.add_argument('--went-well', default=''); ap.add_argument('--commit', default=''); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--new-area', default='', help='"<name>: [path patterns]": add a fix area for files new on this branch, when the changed files match none')
    return ap.parse_args(argv)


# A general agent's card (builder, integrator, reviewer ...) is a real name for tooling work, but only a specialist is scored and owns lessons
# (evals/levels.yaml), so its retro is filed under the one who handles changes to the repo's tools and agents.
TOOLING_OWNER = 'coach'


def cards(): return {p.stem for p in (ROOT / '.claude/agents').glob('*.md')}


def retro_agent(name):
    import evals
    return name if name in evals.specialists() else TOOLING_OWNER if name in cards() else ''


def common_dir(d):
    rc, out, _ = run(['git', 'rev-parse', '--git-common-dir'], 'git rev-parse', cwd=d)
    return os.path.realpath(os.path.join(d, out.strip())) if rc == 0 else None


def work_copy(given):
    """Sets ROOT and CALLER. Without --work-copy both are the copy this script is in."""
    global ROOT, CALLER
    if not given: CALLER = ROOT; return
    here = pathlib.Path.cwd()
    rc, out, err = run(['git', 'rev-parse', '--show-toplevel'], 'git rev-parse', cwd=(here / given) if os.path.isdir(here / given) else '/')
    if rc or not os.path.isdir(here / given): raise Stop(f'--work-copy {given} is not a work copy')
    ROOT, CALLER = pathlib.Path(out.strip()), here
    if common_dir(str(here)) != common_dir(str(ROOT)) or common_dir(str(ROOT)) is None:
        raise Stop(f'run this from a work copy of the same clone as {ROOT} (yours is {here}): the record of reviews lives there')


def main(argv):
    a = parse(argv)
    report = pathlib.Path.cwd() / a.report      # relative to where the caller stands, before anything moves
    work_copy(a.work_copy)
    missing = [n for n in NEEDS if not (ROOT / 'scripts' / n).is_file()]
    if missing: raise Stop('this copy lacks scripts/' + ', scripts/'.join(missing) + ': the checks cannot run', 2)
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT / 'scripts'))
    report = report.resolve()
    import fix_rounds
    faults = Faults()
    if not a.task.strip() or '\n' in a.task: faults.add('--task must be one line of words', '--task "<one line>"')
    if a.change and not re.fullmatch(r'[A-Za-z0-9._-]+', a.change): faults.add('--change is one word of letters, digits, . _ -', '--change <one-word>')
    new = faults.ask('', parse_new_area, a.new_area) if a.new_area else None
    # 1: the report
    area = faults.ask('', check_report, report, a.area, new[0] if new else '', faults)
    if not a.agent.strip(): faults.add('--agent <name> is required: a retro lesson with no agent name fails the ship later', '--agent <a card name: ls .claude/agents>')
    elif not retro_agent(a.agent): faults.add(f'--agent "{a.agent}" is not a specialist in evals/levels.yaml and has no card in .claude/agents', f'--agent <one of: {", ".join(sorted(cards()))}>')
    takes_change = '--change' in (ROOT / 'scripts/review.py').read_text()
    if takes_change and not a.change: faults.add('--change <id> is required: this copy\'s review.py counts review rounds per change', 'add  --change <id>')
    # 2: the work copy (without a branch of its own there is nothing more to ask)
    branch = git('branch', '--show-current')
    if not branch or branch in ('main', 'master'):
        faults.add(f'you are on {branch or "no branch"}: work on the reviewed branch', 'git switch <the reviewed branch>')
        return refuse(faults)
    lock = open(journal_path().with_name('after_pass.lock'), 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: raise Stop('another after_pass run is at work in this work copy')
    there = report.is_file()
    sha = fix_rounds.file_sha(report) if there else ''
    dest = ROOT / fix_rounds.REVIEWS / report.name
    rel = str(dest.relative_to(ROOT))
    files = dirty()
    if new and half_written_area(files, area_line(*new)):
        if not a.dry_run: git('checkout', '-q', 'HEAD', '--', fix_rounds.AREAS)      # written again below, after the checks
        files = []
    resumed = faults.ask('git status   then  git add <files> && git commit  (or remove them)', leftovers, journal(), files, report, sha, rel) if files and there else None
    if files and not there: faults.add('the tree is not clean: ' + ', '.join(files[:8]) + '. Commit or remove these first.', 'git status')
    if LOG not in files: faults.ask(f'git log -p -3 -- {LOG}', fix_rounds.rows)      # a damaged log refuses here, not after a write
    unreachable = False
    if faults.ask('', check_pushed, branch, sha) is None and faults:
        unreachable = any('asking origin' in str(f) for f in faults)
    if there and dest.is_file() and dest.read_bytes() != report.read_bytes() and rel not in files:
        faults.add(f'{rel} already holds another report: give this one its own name', f'mv {shlex.quote(str(report))} {shlex.quote(str(report.with_name(report.stem + "_2.md")))}')
    write_area = faults.ask('', check_new_area, *new) if new else False
    rev = faults.ask('give  --commit <the reviewed sha>', reviewed_commit, report, a.commit) if there else None
    can_record = True
    if rev: can_record = faults.ask('python3 scripts/ready_for_review.py, have a fresh agent review that commit, then run this with the new report', check_agents, report, branch, rev, not recorded(branch, rev, sha))
    saved = there and not files and dest.is_file() and faults.ask('', lambda: any(r['event'] == 'review' and r['sha'] == sha for r in fix_rounds.rows()))
    if not unreachable and (marked() or not (saved and retro_done(branch, a))):      # something will be committed and pushed here
        faults.ask('bash scripts/merge_main.sh', check_main_lines)
        faults.ask('AGENT_ID=<your id> (python3 scripts/agents.py list), or python3 scripts/agents.py lead', must, [sys.executable, 'scripts/agents.py', 'hook-commit'], 'the commit check (agents.py hook-commit): you cannot commit in this work copy (let its builder run this first, or take the lead)')
    gens = faults.ask('grep -n "^GENERATORS=" scripts/ship.sh', generators)
    if faults: return refuse(faults)
    if a.change and not takes_change: print('  note: this review.py does not take --change yet, so it is not passed on')
    if retro_agent(a.agent) != a.agent: print(f'  note: {a.agent} is a general agent card, not a scored specialist: the retro is filed under {TOOLING_OWNER}')
    if a.dry_run:
        who = 'records it' if can_record else 'leaves the recording to the main chat'
        adds = f' adds the fix area "{new[0]}",' if write_area else ''
        print(f'dry run: every check passed ({branch}, reviewed {rev[:8]}, area {area}). A real run{adds} saves the review, {who}, files the retro, runs {len(gens)} generators, pushes and queues. Nothing was written.')
        return 0
    print(f'after_pass: {branch}, reviewed {rev[:8]}, area {area}: checks passed')
    ready = ready_line(rev)
    if ready.endswith('NOT on record'): print(f'  note: {ready} for {rev[:8]}. This review stands; next time run  python3 scripts/ready_for_review.py  before asking for one')
    if write_area: step_area(*new, sha)
    step_save(report, area, sha, dest, a.change if takes_change else '', ready)
    if can_record: step_record(branch, dest, rev, sha)
    step_retro(branch, a, sha, gens, resumed)
    return finish(branch, '' if can_record else main_chat_command(a, dest, rev), dest, rev, sha)


def refuse(faults):
    n = len(faults)
    print('after_pass: STOPPED: ' + ('' if n == 1 else f'{n} faults, all of them below; nothing was written:'), end='' if n == 1 else '\n', file=sys.stderr)
    for i, f in enumerate(faults, 1):
        print(('' if n == 1 else f'  {i}. ') + str(f) + (f'\n     fix: {f.fix}' if f.fix else ''), file=sys.stderr)
    return 2 if any(f.code == 2 for f in faults) else 1


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try: sys.exit(main(sys.argv[1:]))
    except Stop as e: print(f'after_pass: STOPPED: {e}', file=sys.stderr); sys.exit(e.code)
    except KeyboardInterrupt: sys.exit(130)
    except Exception as e:      # a check that cannot run is a refusal, never a pass
        print(f'after_pass: STOPPED: {type(e).__name__}: {str(e)[:500]}', file=sys.stderr); sys.exit(2)

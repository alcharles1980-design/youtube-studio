#!/usr/bin/env python3
"""The pre-review gate (docs/PREREVIEW.md): the cheap static checks that run before anyone asks for a review. Local, no cloud job, no money.

  cd <a clean checkout of origin/main> && python3 scripts/prereview.py --work <the branch's work copy> [--commit <sha>]
  python3 scripts/prereview.py --report <a reviewer's report file>       its format only

It judges the work copy's HEAD against its merge base with origin/main: the tree is clean and pushed, every changed file it knows parses, the rules in
ops/prereview.yaml on the changed lines, three contract checks and the listed commands. Every changed file it did not judge is named.
Exit: 0 ready for review, 1 not ready, 2 could not judge (never "ready"). It does not replace the fresh reviewer."""
import argparse, ast, fnmatch, hashlib, json, pathlib, re, shlex, subprocess, sys, tempfile
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIN = 'origin/main'
OWN = ['scripts/prereview.py', 'ops/prereview.yaml']      # the gate: this checkout's copies must be main's
MIN_REASON = 15
WORDS = {0: 'ready for review', 1: 'not ready', 2: 'could not judge: not ready'}


class Cannot(Exception):
    """no verdict"""


def run(cmd, cwd, limit=90):
    try: return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors='replace', timeout=limit)
    except subprocess.TimeoutExpired: raise Cannot(f'{" ".join(map(str, cmd[:3]))} gave no answer in {limit} s')


def git(work, *a):
    r = run(['git', '-c', 'core.quotePath=false', *a], work)
    if r.returncode: raise Cannot(f'git {a[0]} failed: {r.stderr.strip()[-200:]}')
    return r.stdout


def trust(work):
    """-> why this run can never answer "ready": it is not main's gate looking at another folder"""
    out = []
    if pathlib.Path(git(work, 'rev-parse', '--show-toplevel').strip()).resolve() == ROOT: out.append('started inside the work copy it judges')
    for p in OWN:
        r = run(['git', 'show', f'{MAIN}:{p}'], ROOT)
        if r.returncode: out.append(f'main has no {p} yet')
        elif r.stdout != (ROOT / p).read_text(): out.append(f"this checkout's {p} is not main's")
    return out


# ---------- what changed ----------
def changes(work, base, sha):
    """-> ({path: changed line numbers} for files that exist at sha, deleted paths, removed line count)"""
    fields = git(work, 'diff', '--no-renames', '--name-status', '-z', base, sha).split('\0')
    files, deleted, removed = {}, [], 0
    for status, path in zip(fields[::2], fields[1::2]):
        if status == 'D': deleted.append(path); continue
        lines = set()
        for l in git(work, 'diff', '-U0', '--no-ext-diff', '--no-textconv', '--text', base, sha, '--', path).split('\n'):
            m = re.match(r'@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', l)
            if not m: continue
            removed += int(m[1] or 1); a, n = int(m[2]), int(m[3] or 1); lines.update(range(a, a + n))
        files[path] = lines
    return files, deleted, removed


def kind(path, text):
    """-> what the file is, or None when no check here knows it"""
    first = text.split('\n', 1)[0]
    if path.endswith('.py') or re.match(r'#!.*\bpython', first): return 'py'
    if path.endswith('.sh') or re.match(r'#!.*\b(ba)?sh\b', first): return 'sh'
    if path.endswith(('.yaml', '.yml')): return 'yaml'
    if path.endswith('.json'): return 'json'
    if path.endswith('.jsonl'): return 'jsonl'
    if path.endswith(('.js', '.mjs', '.cjs')): return 'js'
    if fnmatch.fnmatch(path, '.claude/agents/*.md'): return 'agent'
    return None


# ---------- findings ----------
def finding(check, path, line, source, what):
    """the id holds the line's text and which of the identical lines it is, out of how many: accepting one never accepts a second"""
    text = source.split('\n') if source else []
    code = text[line - 1].strip() if 0 < line <= len(text) else ''
    same = [i for i, l in enumerate(text, 1) if l.strip() == code]
    nth = f'{same.index(line) + 1}/{len(same)}' if line in same else ''
    fid = hashlib.sha1(f'{check}|{path}|{code}|{what}|{nth}'.encode()).hexdigest()[:10]
    return dict(id=fid, check=check, file=path, line=line, code=code[:110], what=what)


def syntax(path, k, source):
    """-> [(line, message)]: does the file parse"""
    try:
        if k == 'py': compile(source, path, 'exec')
        elif k == 'yaml': list(yaml.safe_load_all(source))
        elif k == 'json': json.loads(source)
        elif k == 'jsonl':
            for n, l in enumerate(source.split('\n'), 1):
                if l.strip():
                    try: json.loads(l)
                    except ValueError as e: return [(n, f'does not parse: {e}')]
        elif k == 'agent':
            m = re.match(r'---\n(.*?)\n---\n', source, re.S)
            head = yaml.safe_load(m[1]) if m else None
            if not (isinstance(head, dict) and head.get('name') and head.get('description')): return [(1, 'an agent card needs a header with name and description')]
        elif k in ('sh', 'js'):
            with tempfile.TemporaryDirectory() as t:
                f = pathlib.Path(t, 'f' + (pathlib.PurePosixPath(path).suffix if k == 'js' else '.sh')); f.write_text(source)
                r = run(['bash', '-n', str(f)] if k == 'sh' else ['node', '--check', str(f)], t, 60)
            if r.returncode:
                m = re.search(r'(?:line |\.[cm]?js:)(\d+)', r.stderr)
                return [(int(m[1]) if m else 1, 'does not parse: ' + ([l for l in r.stderr.split('\n') if 'rror' in l] or ['?'])[-1].split(': ', 1)[-1][-150:])]
    except (SyntaxError, ValueError, yaml.YAMLError) as e:
        mark = getattr(e, 'problem_mark', None)
        return [(getattr(e, 'lineno', None) or (mark.line + 1 if mark else 1), f'does not parse: {str(e).split(chr(10))[0][:150]}')]
    return []


# ---------- Python rules ----------
def _name(n):
    if isinstance(n, ast.Attribute): return f'{_name(n.value)}.{n.attr}'
    return n.id if isinstance(n, ast.Name) else ''


HUB = re.compile(r'^(get_paths_info|create_commit|upload_file|upload_folder|list_repo_tree|list_repo_files|repo_info|dataset_info|model_info|run_job|inspect_job|fetch_job_logs|cancel_job|list_jobs|whoami|delete_file|delete_files|preupload_lfs_files|create_repo|file_exists)$')


def python_rules(source):
    """-> [(rule, first line, last line, message)]"""
    tree = ast.parse(source); out = []
    parent = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}

    def up(n):
        while n in parent:
            n = parent[n]; yield n

    def hit(rule, n, what, end=None): out.append((rule, n.lineno, end or n.end_lineno, what))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
    workers = set()
    for c in calls:
        f = _name(c.func).rsplit('.', 1)[-1]
        if f in ('map', 'submit') and isinstance(c.func, ast.Attribute) and c.args: workers.add(_name(c.args[0]))
        if f == 'Thread': workers |= {_name(k.value) for k in c.keywords if k.arg == 'target'}
    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler):
            broad = n.type is None or any(_name(t) in ('Exception', 'BaseException') for t in getattr(n.type, 'elts', [n.type]))
            inside = [x for s in n.body for x in ast.walk(s)]
            if broad and not any(isinstance(x, (ast.Raise, ast.Call)) or (isinstance(x, ast.Name) and x.id == n.name) for x in inside):
                hit('swallowed-error', n, 'a bare or broad except that swallows the error', max(n.body[0].lineno - 1, n.lineno))
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in workers:
            for x in ast.walk(n):
                silent = isinstance(x, ast.ExceptHandler) and all(isinstance(s, ast.Pass) for s in x.body)
                if silent or (isinstance(x, ast.With) and any(_name(getattr(i.context_expr, 'func', None)).endswith('suppress') for i in x.items)):
                    hit('worker-swallows', x, 'a worker run once per item swallows its error: in an outage every item fails and nothing is said')
    for c in calls:
        name = _name(c.func); f = name.rsplit('.', 1)[-1]; kw = {k.arg: k.value for k in c.keywords}
        if f in ('Popen', 'run') and name.startswith(('subprocess.', 'Popen')) and (getattr(kw.get('start_new_session'), 'value', None) is True or _name(kw.get('preexec_fn')) == 'os.setsid'):
            hit('child-own-session', c, 'a child in its own session outlives a killed parent: it needs a handler that kills the group')
        bounded = any(isinstance(p, ast.Call) and _name(p.func).rsplit('.', 1)[-1] in ('bounded', '_bounded') for p in up(c))
        no_limit = 'timeout' not in kw or getattr(kw['timeout'], 'value', 0) is None
        hub = not bounded and (f in ('hf_hub_download', 'snapshot_download') or (isinstance(c.func, ast.Attribute) and HUB.match(c.func.attr)))
        if (f == 'urlopen' and no_limit and len(c.args) < 3 and None not in kw) or hub:
            hit('hub-or-urlopen-no-limit', c, 'urlopen or a Hugging Face call with no time limit (their client has none of its own)')
        if name == 'subprocess.run' and 'check' not in kw and None not in kw:
            p = parent[c]
            ignored = isinstance(p, ast.Expr) or (isinstance(p, ast.Attribute) and p.attr in ('stdout', 'stderr'))
            if isinstance(p, ast.Assign) and isinstance(p.targets[0], ast.Name):
                v = p.targets[0].id; scope = next((s for s in up(p) if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))), tree)
                uses = [x for x in ast.walk(scope) if isinstance(x, ast.Name) and x.id == v and isinstance(x.ctx, ast.Load)]
                # used only for its text: nothing reads returncode and the result is never handed on whole
                ignored = all(isinstance(parent[x], ast.Attribute) and parent[x].attr in ('stdout', 'stderr') for x in uses)
            if ignored: hit('exit-code-ignored', c, "the command's exit code is never looked at")
    return out


# ---------- rules read line by line: (rule, which files, pattern, message) ----------
SHELLISH = ('*.sh', '.githooks/*')
LINE_RULES = [
    ('stages-untracked', ('*.py', *SHELLISH), r'''(ls-files['",\s]+(-\w*o\w*|--others)\b)|(--untracked-files=(all|normal))|(\badd['",\s]+(-A|--all|\.)['"\s,)\]])|(\bcommit['",\s]+(-a|-am|--all)\b)''',
     "lists or stages untracked files: another chat's stray files get committed unreviewed"),
    ('missing-input-passes', (*SHELLISH, '*.yaml', '*.yml'), r'(\[\[?\s+-[fersd]\s+[^\]]+\]\]?\s*\|\|\s*(return|exit)\s+0\b)|(\[\[?\s+!\s+-[fersd]\s+[^\]]+\]\]?\s*&&\s*(return|exit)\s+0\b)|(\[\[?\s+-z\s+[^\]]+\]\]?\s*&&\s*(return|exit)\s+0\b)|(\[\[?\s+-n\s+[^\]]+\]\]?\s*\|\|\s*(return|exit)\s+0\b)',
     'a guard that finds its input missing ends in success'),
    ('shell-network-no-limit', (*SHELLISH, '.agent-team.yaml', '.github/workflows/*.yml'),
     r'''^(?!.*\btimeout\s+(-\S+\s+)*["$\{\w:.-]+\s)[^#]*?\b((sudo\s+)?apt-get\s+(-\S+\s+)*(update|install)|git\s+(-\S+\s+\S+\s+)*(push|fetch|pull|clone|ls-remote)\b|gh\s+(pr|run|api|repo|workflow)\b|pip3?\s+install\b|hf\s+(jobs|upload|download)\b)''',
     'a network command with no `timeout N` in front'),
    ('ignored-failure', SHELLISH, r'^[^#]*\|\|\s*(true|:)(\s|$|\)|;)', 'the failure is ignored (|| true)'),
]
HEAVY = re.compile(r"""chromium\.launch\(|\bapi\.run_job\(|\[\s*['"]ffmpeg['"]|['"]ffmpeg |\[\s*['"]ffprobe['"]|WhisperModel\(|whisper\.load_model\(|sync_playwright\(""")


def matches(path, patterns): return any(fnmatch.fnmatch(path, p) for p in patterns)


def rule_hits(path, k, source, lines):
    """-> [(rule, line, message)] on the changed lines"""
    text = source.split('\n'); inside = [i for i in sorted(lines) if i <= len(text)]; out = []
    if path.startswith('tests/'):      # tests plant faults on purpose: only the bare-id note
        return [('bare-id', i, 'a bare id in a test comment: the rules view files this test under it') for i in inside if re.search(r'#.*\b(PL|RF-|[A-Z])\d{1,3}\b', text[i - 1])]
    if k == 'py':
        for rule, a, b, what in python_rules(source):
            here = lines & set(range(a, max(a, b) + 1))
            if here: out.append((rule, min(here), what))
        if matches(path, ('pipeline/*.py', 'scripts/*.py')) and not re.search(r'heavylock\.(acquire|held)\(', source):
            out += [('heavy-lock', i, 'starts heavy work in a file that never takes the heavy lock') for i in inside if HEAVY.search(text[i - 1]) and not text[i - 1].lstrip().startswith('#')]
    for rule, where, pattern, what in LINE_RULES:
        if matches(path, where) or (k == 'sh' and '*.sh' in where) or (k == 'py' and '*.py' in where):
            out += [(rule, i, what) for i in inside if not text[i - 1].lstrip().startswith('#') and re.search(pattern, text[i - 1])]
    if k == 'sh':
        errexit = False
        for i, l in enumerate(text, 1):
            code = re.sub(r'(^|\s)#.*', '', l)
            m = re.search(r'(^|[;\s])set\s+([-+])[a-df-z]*e', code)
            if m: errexit = m[2] == '-'
            if i in lines and errexit and re.search(r'(^\s*|;\s*)\w+=\$\?', code): out.append(('set-e-skips', i, 'under set -e a failed command leaves before $? is read'))
    return out


# ---------- contract checks: two places that must agree, and the ship path ----------
NEST = ['.agent-team.yaml', 'scripts/repo_ci.sh', '.github/workflows/validate.yml', 'scripts/ship.sh']
SEEDS = ('scripts/ship.sh', 'scripts/repo_ci.sh', 'scripts/handoff_check.py', 'scripts/state.py', 'scripts/rules.py', '.github/workflows/validate.yml', '.agent-team.yaml')


def contracts(work, base, sha, files, tracked):
    """-> ([(rule, path, message)], notes)"""
    def at(p, ref=sha):
        r = run(['git', 'show', f'{ref}:{p}'], work)
        return r.stdout if r.returncode == 0 else ''
    out, notes = [], []

    def number(path, pattern, what):
        m = re.search(pattern, at(path))
        if not m: out.append(('limits-nest', path, f'{what} cannot be read'))
        return int(m[1]) if m else None
    if all(p in tracked for p in NEST):
        inner = sum(int(x) for x in re.findall(r'\btimeout\s+(?:--\S+\s+|-k\s+\d+\s+)*(\d+)\s', at(NEST[0])))
        outer = number(NEST[1], r'REPO_CI_SETUP_LIMIT:-(\d+)', "the setup line's outer limit")
        jobs = [int(x) * 60 for x in re.findall(r'timeout-minutes:\s*(\d+)', at(NEST[2]))]
        wait = number(NEST[3], r'SHIP_TIMEOUT:-(\d+)', "ship.sh's wait")
        if outer is not None and inner >= outer: out.append(('limits-nest', NEST[0], f"the setup line's own limits add up to {inner} s, not under the outer {outer} s"))
        if wait is not None and (not jobs or max(jobs) >= wait): out.append(('limits-nest', NEST[2], f"the longest job limit {max(jobs, default=0)} s is not under ship.sh's wait of {wait} s"))
    else: notes.append('limits-nest not run: not in the commit: ' + ', '.join(p for p in NEST if p not in tracked))
    if 'channel/RULES.md' in files:
        ids = lambda t: set(re.findall(r'^(?:- \*\*|## )(R\d+[a-z]?)\b', t, re.M))
        view = at('channel/CURRENT_RULES.md')
        for i in sorted(ids(at('channel/RULES.md')) - ids(at('channel/RULES.md', base))):
            if not re.search(rf'\b{i}\b', view): out.append(('rule-in-view', 'channel/RULES.md', f'the new rule {i} is not in channel/CURRENT_RULES.md (python3 scripts/rules.py build)'))
    # the ship path: what ship.sh, the hooks, CI and this gate's commands run or read, two steps deep
    reach = {p for p in tracked if p in SEEDS or p.startswith('.githooks/')}; ring = reach
    for _ in range(2):
        named = {t.lstrip('./') for p in ring for t in re.findall(r'[\w./-]*[\w-]+\.(?:py|sh|yaml|yml|json|txt)\b', at(p))}
        ring = {p for p in tracked if p in named or p.removeprefix('scripts/') in named} - reach; reach = reach | ring
    for p in sorted(files):
        if p in reach or p in OWN or p.startswith('ops/prereview/'): out.append(('ship-path', p, 'on the ship path: it can change what judges or ships this branch'))
    return out, notes


# ---------- the listed commands (ops/prereview.yaml `checks`) ----------
def command_findings(check, rc, output):
    """a match is a finding; a non-zero exit is one even when nothing matches; an exit code the tool does not use is no verdict"""
    name = check['name']
    if rc not in check.get('ok_exit', [0, 1]): raise Cannot(f'check {name} could not run (exit {rc}): {output.strip()[-200:]}')
    out = [finding(name, '.', 0, '', m[0].strip()[:200]) for m in re.finditer(check.get('match') or r'(?!)', output, re.M)]
    if rc != 0 and not out: out = [finding(name, '.', 0, '', 'failed: ' + ' | '.join(output.strip().split('\n')[-3:])[:200])]
    return out


# ---------- accepted findings (the branch's own file, so the reviewer sees each one) ----------
def accepted(work, sha, files):
    """-> ({id: reason}, faults)"""
    ok, faults = {}, []
    for path in sorted(p for p in files if fnmatch.fnmatch(p, 'ops/prereview/*.yaml')):
        try:
            for a in (yaml.safe_load(git(work, 'show', f'{sha}:{path}')) or {}).get('accept') or []:
                why = str(a.get('reason') or '').strip()
                if len(re.sub(r'\s', '', why)) < MIN_REASON: faults.append(f"{path}: {a.get('id')} is accepted with no real reason (write why, at least {MIN_REASON} letters)")
                else: ok[str(a['id'])] = why
        except (yaml.YAMLError, AttributeError, TypeError, KeyError) as e: faults.append(f'{path} cannot be read ({type(e).__name__}): accept: [{{id, reason}}]')
    return ok, faults


def preflight(work, sha):
    """-> faults: the work copy is on the commit, clean, and the commit is what is pushed"""
    if git(work, 'rev-parse', 'HEAD').strip() != sha: raise Cannot(f'the work copy {work} is not on {sha[:12]}: check it out (--work)')
    faults = []
    dirty = git(work, 'status', '--porcelain').splitlines()
    if dirty: faults.append('uncommitted files: ' + '; '.join(dirty[:4]))
    if sha not in [l.split('\t')[0] for l in git(work, 'ls-remote', '--heads', 'origin').splitlines()]: faults.append(f'commit {sha[:8]} is not the tip of any pushed branch: push it')
    return faults


def judge(work, commit):
    for d in (ROOT, work): git(d, 'fetch', '-q', '--no-tags', 'origin', '+refs/heads/main:refs/remotes/origin/main')
    cfg = yaml.safe_load((ROOT / 'ops/prereview.yaml').read_text()); rules = cfg['rules']
    sha = git(work, 'rev-parse', '--verify', f'{commit}^{{commit}}').strip()
    base = git(work, 'merge-base', MAIN, sha).strip()
    untrusted = trust(work)
    faults = preflight(work, sha)
    files, deleted, removed = changes(work, base, sha)
    if not files and not deleted: raise Cannot(f'commit {sha[:12]} changes nothing against {MAIN}: nothing to judge')
    tracked = set(git(work, 'ls-tree', '-r', '--name-only', '-z', sha).split('\0'))
    ok, bad_accept = accepted(work, sha, files); faults += bad_accept
    found, listed, judged, skipped, notes = [], [], [], [], []

    def add(rule, f):
        mode = rules.get(rule, 'block')      # a rule nobody listed blocks
        if mode != 'off': (found if mode == 'block' else listed).append(f)

    for path, lines in sorted(files.items()):
        source = run(['git', 'show', f'{sha}:{path}'], work).stdout
        k = kind(path, source)
        if not k: skipped.append((path, 'no check here knows this kind of file')); continue
        judged.append(path)
        broken = syntax(path, k, source)
        for line, what in broken: add('syntax', finding('syntax', path, line, source, what))
        if broken and k == 'py': continue
        for rule, line, what in rule_hits(path, k, source, lines): add(rule, finding(rule, path, line, source, what))
    hits, more = contracts(work, base, sha, files, tracked); notes += more
    for rule, path, what in hits: add(rule, finding(rule, path, 0, '', what))
    for c in cfg['checks']:
        absent = [p for p in c.get('needs', []) if p not in tracked]
        if absent: notes.append(f"{c['name']} not run: not in the commit: {', '.join(absent)}"); continue
        picked = [p for p in judged if matches(p, c['files'])] if c.get('files') else None
        if picked == []: continue
        r = run(shlex.split(c['run'].replace('{files}', shlex.join(picked or []))), work, c.get('limit_s', 300))
        for f in command_findings(c, r.returncode, r.stdout + r.stderr): (found if c.get('blocking') else listed).append(f)
    good = [dict(f, reason=ok[f['id']]) for f in found if f['id'] in ok]
    found = [f for f in found if f['id'] not in ok]
    stale = sorted(set(ok) - {f['id'] for f in good})
    if stale: notes.append('accepted ids that match nothing now (remove them): ' + ', '.join(stale))
    if removed or deleted: notes.append(f"NOT JUDGED: {removed} removed line(s), {len(deleted)} deleted file(s): a guard taken away is the reviewer's to see")
    off = sorted(r for r, m in rules.items() if m == 'off')
    if off: notes.append('rules switched off in ops/prereview.yaml: ' + ', '.join(off))
    if not files: notes.append('only deletions: nothing to judge')
    cannot = [f"{w}: run main's copy from a clean checkout of main, with --work" for w in untrusted]
    if files and not judged: cannot.append('no changed file could be judged')
    code = 2 if untrusted else 1 if found or faults else 2 if cannot else 0
    return dict(commit=sha, base=base, exit=code, judged=judged, not_judged=skipped, deleted=deleted, findings=found, listed=listed, accepted=good, faults=faults, cannot=cannot, notes=notes,
                read_these=sorted(f['file'] for f in listed if f['check'] == 'ship-path'), rules_on=sorted(r for r, m in rules.items() if m != 'off'), commands=[c['name'] for c in cfg['checks']])


def show(rep):
    print(f"\nPRE-REVIEW GATE  commit {rep['commit'][:12]}  base {rep['base'][:12]}  judged {len(rep['judged'])} changed file(s), {len(rep['rules_on'])} rules, commands: {', '.join(rep['commands']) or 'none'}")
    for p, why in rep['not_judged']: print(f'  NOT JUDGED: {p}: {why}')
    if rep['read_these']: print('  READ THESE, REVIEWER (on the ship path, trusted from the branch): ' + ', '.join(rep['read_these']))
    for title, rows in (('MUST FIX OR ACCEPT', rep['findings']), ('LISTED for the reviewer (does not block)', [f for f in rep['listed'] if f['check'] != 'ship-path'])):
        print(f'  {title}: {len(rows)}')
        for f in rows: print(f"  [{f['id']}] {f['file']}:{f['line']} {f['check']}: {f['what']}" + (f"\n      {f['code']}" if f['code'] else ''))
    for f in rep['accepted']: print(f"  accepted [{f['id']}] {f['file']}:{f['line']} {f['check']}: {f['reason']}")
    for x in rep['faults'] + rep['cannot'] + rep['notes']: print('  ' + x)
    if rep['findings']: print('  To accept one, with the reason the reviewer reads, commit in ops/prereview/<branch>.yaml:\n    accept:\n    - {id: <id>, reason: "why this is right"}')


def report_format(text):
    """-> faults of a reviewer's report"""
    lines = [l for l in text.split('\n') if l.strip()]
    verdicts = [l for l in text.split('\n') if re.match(r'\W*verdict\b', l, re.I)]
    faults = [] if lines and lines[0].startswith('Area:') else ['the first line must be "Area: <area>"']
    if len(verdicts) != 1 or verdicts[0] not in ('Verdict: PASS', 'Verdict: FAIL'): faults.append(f'exactly one line "Verdict: PASS" or "Verdict: FAIL" (found: {verdicts})')
    return faults


def main(argv):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--work'); a.add_argument('--commit', default='HEAD'); a.add_argument('--report')
    o = a.parse_args(argv)
    try:
        if o.report:
            faults = report_format(pathlib.Path(o.report).read_text())
            print('\n'.join(faults) or 'report format: ok'); return 1 if faults else 0
        if not o.work: raise Cannot('--work <the work copy of the branch to judge> is needed')
        work = pathlib.Path(o.work).resolve()
        rep = judge(work, o.commit); show(rep)
        f = pathlib.Path(work, git(work, 'rev-parse', '--git-common-dir').strip(), 'ys_prereview', f"{rep['commit']}.json")
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(rep, indent=1)); print(f'  for the reviewer brief: {f}')
        why = rep['faults'] + rep['cannot'] + ([f"{len(rep['findings'])} finding(s) to fix or accept"] if rep['findings'] else [])
        print(WORDS[rep['exit']] + (': ' + '; '.join(why)[:300] if why and rep['exit'] else ''))
        return rep['exit']
    except Cannot as e: print(f'could not judge: not ready: {e}'); return 2
    except Exception as e: print(f'could not judge: not ready: the gate broke ({type(e).__name__}: {str(e)[:300]})'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

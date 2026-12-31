#!/usr/bin/env python3
"""Which test files does a change exercise? (CI speed: a red answer before the whole suite has run.)

  python3 scripts/affected.py [--first] <base> [<head>]      head is HEAD by default; the change is merge-base(base, head) .. head
  --first: of those, only the files recorded at FIRST_SECONDS or less, for an early red. The ones left out are named; it is not the list.

stdout: the test files, space-separated, for `python3 pipeline/cloud_checks.py tests <files> --commit <head>`.
stderr: why, warnings, and the command to run. Exit 0 = a list (or "no change"); 2 = could not tell, and stdout then holds nothing.

It errs towards MORE tests. A test is picked when it is the changed file; when it names the changed file (path, file name or import), directly
or through the code that names it; when it is in the hand map below; or when it judges the whole tree (WHOLE_TREE). A changed file that
no rule maps gives EVERY test file, with a warning naming it. It reads the commit, never the working copy.
The links are followed ONE step: a test that runs a script that imports a script that imports the changed file is not seen by name.
A list is not a green run: tests/check_repo.py's own lints are not test files, and the whole suite still decides."""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST = re.compile(r'tests/test_[^/]+\.py')
# judge the repo as a whole (every page, record, tracked file or a copy of all of it), so no changed file's name appears in them
# (29 Dec 2026: the scans of all code, test_machinery_deps and test_clock_use, were not in this list: a reviewed change went red twice in one hour.
# tests/test_affected.py now fails when a test that lists a folder of the repo is in neither list nor excused there by name)
WHOLE_TREE = ('test_agents_paths.py', 'test_agents_tools.py', 'test_agents_untrusted.py', 'test_append_only.py', 'test_c9_clean_tree.py',
              'test_card_ownership.py', 'test_check_tracked_only.py', 'test_clock_use.py', 'test_docs_order.py', 'test_docs_quotes.py',
              'test_fresh_clone.py', 'test_heavy_lock.py', 'test_heavy_wiring.py', 'test_machinery_deps.py', 'test_machinery_secrets.py',
              'test_no_bare_review_tags.py', 'test_no_external_fonts.py', 'test_one_record.py', 'test_pipeline_pilot.py', 'test_pipeline_spoken_dates.py',
              'test_pre_albert_evidence.py', 'test_render_fg.py', 'test_review_structure.py', 'test_rules_kb.py', 'test_rules_view.py', 'test_shellcheck.py',
              'test_spend_one_source.py', 'test_spoken_text.py', 'test_state_slug.py', 'test_test_budget.py')
# read the world outside the change (GitHub's branch list, origin/main, today's date, the real report): no changed file predicts their red,
# so every change gets them and the output says which they are
OUTSIDE = ('test_append_only.py', 'test_c9_clean_tree.py', 'test_cold_start_fixes.py', 'test_final_fixes_pages.py', 'test_fresh_clone.py', 'test_pm.py')
FIRST_SECONDS = 20
UNKNOWN = 5      # seconds counted for a test file nobody has measured, when judging whether one job can hold them all
# what name search cannot see: (changed path pattern, the tests that run it, is that enough to call the file mapped?)
HAND = (
    # the cards and pages that test_agents_cards reads (it lists .claude/agents)
    (r'\.claude/agents/|\.claude/skills/capital-unwrapped-brand/|channel/(PRODUCTION_PROCESS|ENGINE|FIRST_CUT)\.md$|pipeline/(voice|qa)/README\.md$', ('test_agents_cards.py',), False),
    # test_his_word reads every video's page and the ledger (every recorded word of his must still read)
    (r'content/[^/]+/status\.md$|memory/APPROVALS\.md$', ('test_his_word.py',), False),
    (r'\.github/workflows/', ('test_ci_shards.py', 'test_ci_timeouts.py', 'test_machinery_workflows.py', 'test_cloud_checks.py', 'test_ci_image.py', 'test_ci_reuse.py'), True),
    (r'\.githooks/|\.claude/hooks/', ('test_machinery_ship.py', 'test_machinery_install.py', 'test_machinery_secrets.py', 'test_push_secrets.py',
                                'test_push_fast.py', 'test_ship_fast.py'), True),
    # a shell script of scripts/ that no test names is still unknown: these run a few of them, not any
    (r'scripts/[^/]+\.sh$', ('test_machinery_ship.py', 'test_machinery_install.py', 'test_machinery_secrets.py'), False),
)
HOOKS_SH = r'\.githooks/|\.claude/|tests/test_hooks\.sh'
# a file of these kinds changes what every test sees
EVERYTHING = r'(^|/)requirements[^/]*\.txt$|^\.agent-team\.yaml$|^\.gitattributes$|^\.gitignore$|^tests/ci_'
# pages and records: with no test naming one, the whole-tree tests are its tests
DOCS = r'\.md$|^(channel|docs|memory|sessions|learning)/|^ops/[^/]+\.csv$'
CODE = r'\.(py|sh|yml|yaml|jq)$|^\.githooks/[^./]+$'
# named by so much prose that following them would pick by accident; a change to one is still looked up directly
NOT_A_LINK = r'\.md$'
# these run everything: that they name a file says nothing about which tests exercise it
HUBS = ('tests/check_repo.py', 'scripts/ship.sh', 'scripts/session.sh', 'scripts/repo_ci.sh', '.github/workflows/validate.yml', 'scripts/affected.py')


def git(*args):
    r = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True)
    if r.returncode:
        raise SystemExit(cannot(f'git {" ".join(args[:3])} failed: {r.stderr.decode(errors="replace").strip()}'))
    return r.stdout


def cannot(why):
    print(f'affected: CANNOT TELL ({why}). Run the whole suite: python3 pipeline/cloud_checks.py suite --commit <sha>', file=sys.stderr)
    return 2


def changes(base, head):
    """-> the paths touched; a rename or copy gives both names"""
    fork = git('merge-base', base, head).decode().strip()
    parts = git('diff', '--name-status', '-M', '-z', fork, head).decode().split('\0')
    out, i = [], 0
    while i < len(parts) - 1:
        n = 2 if parts[i][:1] in 'RC' else 1
        out += parts[i + 1:i + 1 + n]
        i += 1 + n
    return list(dict.fromkeys(out))


def tree(head):
    """-> {path: text} of the tests and the code in the commit"""
    paths = [p for p in git('ls-tree', '-r', '-z', '--name-only', head).decode().split('\0')
             if p and (p.startswith('tests/') and p.endswith(('.py', '.sh', '.txt')) or re.search(CODE, p))]
    r = subprocess.run(['git', '-C', str(ROOT), 'cat-file', '--batch'], input=''.join(f'{head}:{p}\n' for p in paths).encode(), capture_output=True)
    if r.returncode:
        raise SystemExit(cannot('git cat-file failed'))
    out, at = {}, 0
    for p in paths:
        end = r.stdout.index(b'\n', at)
        head_line = r.stdout[at:end].split()
        if len(head_line) != 3:
            raise SystemExit(cannot(f'{p} could not be read from the commit'))
        size = int(head_line[2])
        out[p] = r.stdout[end + 1:end + 1 + size].decode(errors='replace')
        at = end + size + 2
    return out


def names(path):
    """-> the pattern under which other files refer to this one"""
    p = pathlib.PurePosixPath(path)
    pats = [rf'(?<![\w.-]){re.escape(p.name)}(?![\w-])']
    if p.suffix == '.py' and p.stem != '__init__':
        s = re.escape(p.stem)
        pats += [rf'^\s*(?:from\s+[\w.]+\s+)?import\s+[^\n#]*\b{s}\b', rf'^\s*from\s+(?:[\w.]+\.)?{s}\s+import\b',
                 rf'(?:import_module|__import__|load\w*)\(\s*[\'"](?:[\w.]+\.)?{s}[\'"]']
    return re.compile('|'.join(pats), re.M)


def uncommented(text):
    """code without comment lines and docstrings: prose naming a file is not a link to it"""
    text = re.sub(r'(?ms)^[ \t]*[rR]?("""|\'\'\').*?\1', '', text)
    return '\n'.join(line for line in text.split('\n') if not line.lstrip().startswith('#'))


def pick(changed, files):
    """-> ({test path: why}, [warnings], run test_hooks.sh too?)"""
    tests = sorted(p for p in files if TEST.fullmatch(p))
    if not tests:
        raise SystemExit(cannot('the commit holds no tests/test_*.py'))
    code = {p: uncommented(t) for p, t in files.items() if not TEST.fullmatch(p) and not re.search(NOT_A_LINK, p)}
    picked, warnings, everything = {}, [], []

    def add(test, why):
        if test in files:
            picked.setdefault(test, why)

    for c in changed:
        found = 0
        if TEST.fullmatch(c):
            if c in files:
                add(c, 'changed'); found = 1
            else:
                warnings.append(f'{c} is deleted or renamed away: it cannot run')
                found = 1
        if re.search(EVERYTHING, c):
            everything.append(c); continue
        # the file itself, then the code that names it (a test that runs a script that imports the changed module). One step only:
        # followed to the end, the links join nearly every script to nearly every other
        pat = names(c)
        via = [c] + ([] if re.search(DOCS, c) else [p for p, text in code.items() if p != c and p not in HUBS and pat.search(text)])
        for at in via:
            pat = names(at)
            for t in tests:
                if t != c and pat.search(files[t]):
                    add(t, f'names {at}' + ('' if at == c else f', which names {c}')); found += 1
        for pattern, hand, enough in HAND:
            if re.match(pattern, c):
                for h in hand:
                    add('tests/' + h, f'hand map for {c}')
                    found += enough and 'tests/' + h in files
        if not found:
            if re.search(DOCS, c):
                warnings.append(f'no test names {c}: only the whole-tree tests cover it')
            else:
                warnings.append(f'no test is mapped to {c}: picking EVERY test file')
                everything.append(c)
    if changed:
        for h in WHOLE_TREE:
            add('tests/' + h, 'judges the whole tree')
        for h in OUTSIDE:
            add('tests/' + h, 'judges the world outside the change')
    if everything:
        for t in tests:
            add(t, f'everything, because of {everything[0]}')
    hooks = bool(everything) or any(re.match(HOOKS_SH, c) for c in changed)
    return picked, warnings, hooks


def weigh(test):
    """-> recorded seconds of one test file (ci_shards' weights; a file split into parts is their sum), or None if never measured"""
    try:
        sys.path.insert(0, str(ROOT / 'scripts'))
        import ci_shards
        w = ci_shards.weights()
        n = pathlib.PurePosixPath(test).name
        parts = [v for k, v in w.items() if k.startswith(n + '#')]
        return sum(parts) if parts else w.get(n)
    except Exception:      # an estimate only: without it nothing is left out and nothing is added
        return None


def main(argv):
    first = argv[:1] == ['--first']
    argv = argv[1:] if first else argv
    if len(argv) not in (1, 2) or any(a.startswith('-') for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    base, head_ref = argv[0], argv[1] if len(argv) == 2 else 'HEAD'
    head = git('rev-parse', '--verify', head_ref + '^{commit}').decode().strip()
    changed = changes(base, head)
    if head_ref == 'HEAD' and git('status', '--porcelain', '--untracked-files=normal').strip():
        print('affected: WARNING: uncommitted changes are NOT counted (the list is for the commit)', file=sys.stderr)
    if not changed:
        print(f'affected: no change between {base} and {head[:12]}', file=sys.stderr)
        return 0
    files = tree(head)
    picked, warnings, hooks = pick(changed, files)
    for w in warnings:
        print(f'affected: WARNING: {w}', file=sys.stderr)
    total = sum(1 for p in files if TEST.fullmatch(p))
    out = sorted(picked)
    secs = {t: weigh(t) for t in out}
    known = sum(v for v in secs.values() if v)
    print(f'affected: {len(changed)} changed files -> {len(out)} of {total} test files, about {known:.0f} recorded test seconds '
          f'({sum(v is None for v in secs.values())} never measured)', file=sys.stderr)
    outside = [t for t in out if t.split('/')[-1] in OUTSIDE]
    if outside:
        print(f'affected: these read the world outside your change (branches, origin/main, the date): a red there may not be yours: {" ".join(outside)}', file=sys.stderr)
    if first:
        left = [t for t in out if (secs[t] or 0) > FIRST_SECONDS]
        out = [t for t in out if t not in left]
        print(f'affected: --first is NOT the list: {len(left)} slower files are left out: {" ".join(left) or "none"}', file=sys.stderr)
    if not first and (len(out) > total / 2 or known + UNKNOWN * sum(v is None for v in secs.values()) > 900):
        print(f'affected: too many for one job (it stops at 1200 s): python3 pipeline/cloud_checks.py suite --commit {head}', file=sys.stderr)
    else:
        print(f'affected: python3 pipeline/cloud_checks.py tests $(python3 scripts/affected.py {"--first " if first else ""}{base} {head}) --commit {head}', file=sys.stderr)
    if hooks:
        print('affected: also run bash tests/test_hooks.sh (hooks are touched; cloud_checks `tests` cannot take it)', file=sys.stderr)
    print(' '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

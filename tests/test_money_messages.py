"""Every file path and every command that a refusal, a note or a docstring of the money files prints must be there: a refusal that sends the reader to a file that does not
exist (second counted pass: the pictures run limit named pipeline/imagery/imagery_targets.json; the figure is read from channel/imagery_targets.json) is worse than none.
Generated: every string constant of the files below is read (ast), every path with a file ending and every `python3 <script> <word>` command is checked against the repo.
Run: python3 tests/test_money_messages.py"""
import ast, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ('pipeline/spend_guard.py', 'pipeline/paidjob.py', 'pipeline/cloud_checks.py', 'pipeline/render/cloud_render.py', 'pipeline/imagery/gpu_images.py', 'pipeline/qa/spend.py',
         'scripts/tooling_spend.py', 'scripts/engine.py')
PATH = re.compile(r'(?<![\w./<{$-])((?:[A-Za-z_.][\w.-]*/)+[\w.-]+\.(?:py|json|md|csv|yaml|yml|sh|txt))(?![\w/])')
CMD = re.compile(r'python3? ((?:[\w.-]+/)*[\w.-]+\.py)((?: [a-z][a-z_-]{2,}(?![\w.]))?)')      # the script, and the word after ONE space when it is a plain word (a subcommand, not a value like t4-small)
TOP = {p.name for p in ROOT.iterdir() if p.is_dir()} - {'WORK'}      # WORK is a git-ignored scratch folder that a test or a job may make; a path is checked when it starts at the repo's top (pipeline/..., sessions/...); others are inside a video folder or a work folder
# made on purpose, never in the repo: run records and job files in the git folder or WORK, files of a job on the hub, examples in a docstring
NOT_REPO_FILES = {'tests/a.py', 'tests/b.py'}      # the two example names in cloud_checks.py's usage text


def strings(path):
    """-> [(line, text)]: every string constant of the file, f-string pieces joined with {} where a value goes"""
    out = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.JoinedStr): out.append((node.lineno, ''.join(v.value if isinstance(v, ast.Constant) and isinstance(v.value, str) else '{}' for v in node.values)))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str): out.append((node.lineno, node.value))
    return out


def findings():
    """-> (paths checked, commands checked, [problem])"""
    paths, cmds, bad = set(), set(), []
    for rel in FILES:
        for line, text in strings(ROOT / rel):
            for m in PATH.finditer(text):
                p = m.group(1)
                if '{}' in text[max(0, m.start() - 2):m.end() + 2] or p in NOT_REPO_FILES or p.split('/')[0] not in TOP: continue      # a path with a value in it is checked where the value is made
                paths.add(p)
                if not (ROOT / p).is_file(): bad.append(f'{rel}:{line} names the file {p}, which is not in the repo')
            for m in CMD.finditer(text):
                script, word = m.group(1), m.group(2).strip(); cmds.add((script, word))
                if not (ROOT / script).is_file(): bad.append(f'{rel}:{line} prints the command "python3 {script}", and that script is not in the repo'); continue
                if word and not re.search(r"""['"]""" + re.escape(word) + r"""['"]""", (ROOT / script).read_text()): bad.append(f'{rel}:{line} prints the command "python3 {script} {word}", and {script} knows no {word!r}')
    return paths, cmds, bad


def test_every_path_and_command_a_money_message_prints_is_there():
    paths, cmds, bad = findings()
    assert not bad, f'{len(bad)} message(s) name something that is not there:\n  ' + '\n  '.join(sorted(set(bad)))
    assert len(paths) >= 20 and len(cmds) >= 8, f'the scan found only {len(paths)} paths and {len(cmds)} commands: it is not reading the messages'
    for need in ('sessions/costs.csv', 'ops/engine.json', 'memory/APPROVALS.md', 'pipeline/cloud_checks.py'): assert need in paths, f'{need} is named by the money messages and the scan missed it'
    assert ('pipeline/paidjob.py', 'status') in cmds and ('pipeline/paidjob.py', 'reconcile') in cmds, cmds
    sys.path.insert(0, str(ROOT / 'pipeline/imagery')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
    import test_test_budget      # noqa: F401  (its stand-in for the hub module, where that cannot be imported)
    import gpu_images, imagery_plan, spend_guard, engine      # the paths that are built from a value, checked where the value is made
    assert imagery_plan.TARGETS_FILE.is_file() and engine.SETTINGS.is_file() and engine.COSTS.is_file()
    real = imagery_plan.targets; imagery_plan.targets = lambda: {}
    try: gpu_images.run_cap(); raise AssertionError('no refusal')
    except SystemExit as e:
        named = str(e).split('REFUSED: ')[1].split(' spend.max_run_usd')[0]; assert (ROOT / named).is_file() and ROOT / named == imagery_plan.TARGETS_FILE, f'the pictures limit refusal names {named}, which is not the file that is read'
    finally: imagery_plan.targets = real
    return len(paths), len(cmds)


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'tests'))
    try: n, c = test_every_path_and_command_a_money_message_prints_is_there()
    except BaseException as e: print(f'FAIL test_every_path_and_command_a_money_message_prints_is_there: {type(e).__name__}: {e}'); sys.exit(1)
    print(f'ok   money messages: {n} file paths and {c} commands named, every one is in the repo')

"""What the cloud gate reads from the commit, and part d's words (pipeline/cloud_gate.py). The engine's lists and invariants: test_cloud_engine.py. NOTHING IS LAUNCHED.
Run: python3 tests/test_cloud_gate.py"""
import pathlib, shutil, subprocess
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect, git, tmp, patched
import sys
sys.path.insert(0, str(fx.ROOT / 'pipeline'))
import cloud_checks as cc, cloud_gate as g

_BUILT = []


def refused(fn, *a):
    try: fn(*a)
    except cc.NoVerdict as e: return str(e)
    return ''


class Built:
    def __init__(self):
        self.d = tmp('ys_gate_'); r = self.r = self.d / 'repo'
        for n in ('pipeline', 'scripts', 'tests', 'docs'): (r / n).mkdir(parents=True)
        (r / 'pipeline/mod.py').write_text('def f(a):\n    return a\n'); (r / 'tests/helper.py').write_text('import mod\n')
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'one'); self.first = git(r, 'rev-parse', 'HEAD')
        (r / 'docs/a.md').write_text('a\n'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'two'); self.main = git(r, 'rev-parse', 'HEAD')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True); git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        git(r, 'checkout', '-q', '-b', 'work')
        (r / 'pipeline/mod.py').write_text('def f(a):\n    return a or 1\n')
        (r / 'tests/test_new.py').write_text('print("new")\n'); (r / 'tests/test_mod.py').write_text('import mod\n'); (r / 'scripts/x.sh').write_text('exit 1\n'); (r / 'docs/b.md').write_text('b\n'); (r / 'tests/notes.py').write_text('x = 1\n')
        git(r, 'rm', '-q', 'docs/a.md')
        git(r, 'add', '-A'); git(r, 'commit', '-qm', 'work'); self.sha = git(r, 'rev-parse', 'HEAD'); git(r, 'push', '-q', 'origin', 'work')


class Scratch:
    """a repo with an origin: main, and a pushed branch that changes a module, adds two tests, a shell script and a page. Built once, then copied."""
    def __init__(self):
        if not _BUILT: _BUILT.append(Built())
        b = _BUILT[0]; self.d = tmp('ys_gate_'); r = self.r = self.d / 'repo'
        shutil.copytree(b.r, r); shutil.copytree(b.d / 'origin.git', self.d / 'origin.git')
        git(r, 'remote', 'set-url', 'origin', str(self.d / 'origin.git')); self.first, self.main, self.sha = b.first, b.main, b.sha

    def commit(self, files, msg='more'):
        for f, text in files.items(): (self.r / f).write_text(text)
        git(self.r, 'add', '-A'); git(self.r, 'commit', '-qm', msg); return git(self.r, 'rev-parse', 'HEAD')


def test_the_diff_is_read_from_the_commit():
    S = Scratch()
    with patched(cc, ROOT=S.r):
        expect(g.base_of(S.sha) == S.main, 'base: where the branch left origin\'s main')
        expect(g.base_of(S.main) == S.first, 'base: a commit already on main is compared with its first parent')
        git(S.r, 'update-ref', '-d', 'refs/remotes/origin/main')
        expect(g.base_of(S.sha) == S.main, 'base: origin is asked itself, a clone without the tracking ref still finds it')
        other = S.d / 'other'; subprocess.run(['git', 'clone', '-q', '-b', 'main', str(S.d / 'origin.git'), str(other)], check=True); (other / 'docs/z.md').write_text('z\n'); git(other, 'add', '-A'); git(other, 'commit', '-qm', 'ahead'); git(other, 'push', '-q', 'origin', 'main')
        expect(g.base_of(S.sha) == S.main, 'base: a main that moved on at origin is fetched first, and the base is still where the branch left it')
        files = g.diff_files(S.main, S.sha)
        expect(sorted(files) == ['docs/b.md', 'pipeline/mod.py', 'scripts/x.sh', 'tests/notes.py', 'tests/test_mod.py', 'tests/test_new.py'], f'changed files: every kind but a deletion: {files}')
        expect('failed' in refused(g.git_out, 'rev-parse', '--verify', 'nosuchref'), 'a git command that fails is no verdict, never an empty answer')
        git(S.r, 'push', '-q', str(S.d / 'origin.git'), ':main')
        expect('no branch main' in refused(g.base_of, S.sha), 'base: an origin without main is no verdict')


def test_base_origin_is_fetched():
    S = Scratch(); seen = []; real = g.git_out
    with patched(cc, ROOT=S.r), patched(g, git_out=lambda *a: seen.append(a[0]) or real(*a)): expect(g.base_of(S.sha) == S.main and 'fetch' in seen, f'main is fetched before the base is taken: {seen}')


def test_a_copied_or_renamed_test_is_repeated_whatever_git_is_set_to():
    body = ''.join(f'x{i} = {i}\n' for i in range(40))
    for setting in ('copies', 'true', 'false'):
        S = Scratch(); git(S.r, 'checkout', '-q', 'main'); S.commit({'tests/test_a.py': body, 'tests/test_r.py': body + 'y = 0\n' * 30}); git(S.r, 'push', '-q', 'origin', 'main')
        git(S.r, 'checkout', '-q', '-b', 'q'); git(S.r, 'config', 'diff.renames', setting); git(S.r, 'mv', 'tests/test_r.py', 'tests/test_z.py'); git(S.r, 'rm', '-q', 'tests/test_mod.py') if (S.r / 'tests/test_mod.py').exists() else None
        c = S.commit({'tests/test_b.py': body + 'raise SystemExit(1)\n', 'tests/test_a.py': body + 'pass\n'})
        with patched(cc, ROOT=S.r): files = g.diff_files(g.base_of(c), c)
        expect(sorted(files) == ['tests/test_a.py', 'tests/test_b.py', 'tests/test_z.py'], f'diff.renames={setting}: a copy, a change and a rename are all listed, a deleted name is not: {files}')


def steps(f, oks, secs=None, rcs=None):
    return [dict(name=f'{f} #{k + 1}', ok=ok, rc=(rcs or [0 if o else 1 for o in oks])[k], seconds=(secs or [1.0] * len(oks))[k]) for k, ok in enumerate(oks)]


def test_ten_runs_of_a_test_are_judged():
    f = 'tests/test_a.py'; other = steps('tests/test_a.py #1 x', [False] * 10) + steps('tests/test_ab.py', [False] * 3)
    end, line = g.judge_repeat(f, other + steps(f, [True] * 10, secs=[3, 1, 2, 9, 4, 5, 6, 7, 8, 10]))
    expect(end == 'ok' and '10 runs, 1 / 6 / 10 s' in line and 'red' not in line, f'ten green runs: ok, with the fastest, median and slowest time, counting only this file\'s runs: {line}')
    end, line = g.judge_repeat(f, steps(f, [True] * 9 + [False]))
    expect(end == 'FLAKY' and '1 of 10 red' in line, f'one red run in ten is FLAKY: {line}')
    expect(g.judge_repeat(f, steps(f, [False] * 9 + [True]))[0] == 'FLAKY', 'nine red runs in ten are FLAKY too')
    expect(g.judge_repeat(f, steps(f, [False] * 10))[0] == 'FAILS', 'ten red runs: the test FAILS')
    expect(g.judge_repeat(f, steps(f, [True] * 9 + [False], rcs=[0] * 9 + [None]))[0] == 'SLOW', 'a run stopped at the limit is SLOW')
    expect(g.judge_repeat(f, steps(f, [True] * 8 + [False]))[0] == 'FLAKY' and g.judge_repeat(f, steps(f, [False] * 3))[0] == 'FAILS' and g.judge_repeat(f, steps(f, [True] * 3, rcs=[0, 0, None]))[0] == 'SLOW', 'a red run stays red: a red or stopped run is a failure however few runs there are')
    expect(g.judge_repeat(f, steps(f, [True] * 9))[0] == 'NO VERDICT' and g.judge_repeat(f, steps(f, [True] * 11))[0] == 'NO VERDICT', 'fewer or more than ten runs: no verdict')
    end, line = g.judge_repeat(f, [])
    expect(end == 'NO VERDICT' and 'no run' in line, f'no run at all: no verdict: {line}')


def test_the_base_of_a_branch_two_commits_deep_and_what_a_cut_run_counts_for():
    S = Scratch(); c = S.commit({'docs/c.md': 'c\n'}); git(S.r, 'push', '-q', 'origin', 'work')
    with patched(cc, ROOT=S.r): expect(g.base_of(c) == S.main, 'where the branch left main, not the parent')
    f = 'tests/test_a.py'; ran = steps(f, [True] * 10)
    cut = dict(name=f'{f} #11', ok=False, rc=None, seconds=1.0, failing=['x'], cut=True, none='n'); killed = dict(name=f'{f} #12', ok=False, rc=137, seconds=1.0, failing=['x'], none='killed')
    end, line = g.judge_repeat(f, ran + [cut]); expect(end == 'ok', f'a cut run is no run: {line}')
    end, line = g.judge_repeat(f, ran + [killed]); expect(end == 'ok', f'a killed run is no run: {line}')
    end, line = g.judge_repeat(f, steps(f, [True] * 10)); expect(line.endswith('(fastest / median / slowest)'), f'nothing more when all is green: {line}')
    bad = steps(f, [True] * 9 + [False]); bad[-1]['failing'] = ['first', 'z' * 300]; end, line = g.judge_repeat(f, bad); expect(line.endswith(': ' + 'z' * 200), f'why, from the last failing line: {line}')


def test_which_changed_files_are_repeated_and_which_are_named():
    files = ['tests/test_a.py', 'tests/test_cloud_states.py', 'tests/test_hooks.sh', 'tests/sub/test_deep.py', 'tests/notes.py', 'pipeline/test_x.py', 'docs/a.md']
    expect(g.unrepeated(files) == ['tests/test_cloud_states.py', 'tests/test_hooks.sh', 'tests/sub/test_deep.py'], f'{g.unrepeated(files)}')
    expect(g.repeated(files) == ['tests/test_a.py'], f'{g.repeated(files)}')


def test_part_d_groups_one_file_each_up_to_16():
    for n, groups in ((0, 0), (1, 1), (16, 16), (17, 16), (40, 16)):
        files = [f'tests/test_{i:02}.py' for i in range(n)]
        with patched(cc, shard_slots=lambda *a, **k: [], ci_plan=lambda s: (['setup'], [], None)):
            slots = g.slots_of('s' * 40, 'src', files)
        got = [f for s in slots for f in s['spec']['files']]
        expect(len(slots) == groups and sorted(got) == files and all(s['label'] == 'd' and len(s['steps']) == 10 * len(s['spec']['files']) for s in slots), f'{n} files: {len(slots)} groups')
        if 0 < n <= 16: expect(all(len(s['spec']['files']) == 1 for s in slots), 'one file each')


if __name__ == '__main__': fx.main(globals(), "what the gate reads from the commit and says of ten runs")

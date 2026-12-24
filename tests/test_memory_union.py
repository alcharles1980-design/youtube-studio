"""check_repo refuses a memory/MEMORY.md that a union merge left with archived or doubled dated lines (23 Dec 2026)."""
import pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'tests' / 'check_repo.py').read_text()
i = src.index("_mem = [l for l in (ROOT / 'memory/MEMORY.md')"); j = src.index('\n\n', i)
block = src[i:j]

def run(mem, arch):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / 'memory').mkdir()
        (d / 'memory/MEMORY.md').write_text(mem); (d / 'memory/ARCHIVE.md').write_text(arch)
        env = {'ROOT': d, 'fails': []}
        exec(block, env)
        return env['fails']

A = '- 2026-12-19 · a lesson that was archived'
B = '- 2026-12-23 · a live lesson'
assert run(f'# M\n{B}\n', f'# A\n{A}\n') == [], 'a clean pair passes'
f = run(f'# M\n{A}\n{B}\n', f'# A\n{A}\n'); assert len(f) == 1 and 'already in memory/ARCHIVE.md' in f[0], f
f = run(f'# M\n{B}\n{B}\n', '# A\n'); assert len(f) == 1 and 'twice' in f[0], f
assert run('# M\n\n\n- not dated\n- not dated\n', '# A\n') == [], 'undated or blank repeats are not counted'
print('memory union check: all good')

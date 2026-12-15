"""engine.py start fills media.json's own folder (review 01: it left "videos/<this folder name>/"), and two open boxes for one approval are warned
about and listed once. Run: python3 tests/test_state_engine_start.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo()
try:
    r = fx.run([sys.executable, 'scripts/engine.py', 'start', '31', '--date', '2026-12-15'], d)
    if r.returncode: fails.append('start failed: ' + (r.stdout + r.stderr)[-300:])
    made = sorted(p for p in (d / 'content').iterdir() if p.name.startswith('2026-12-15-'))
    if not made: fails.append('no folder made')
    else:
        m = json.loads((made[0] / 'media.json').read_text())
        if m['folder'] != f'videos/{made[0].name}/': fails.append(f"media.json folder is {m['folder']!r}")
    # duplicate approvals on one video
    v = d / 'content/2026-12-14-nvidia-jensen-huang/status.md'
    t = v.read_text()
    if t.count('**Albert approved the opening**') < 2: print('note: the real page no longer has the duplicate; test adds one')
    v.write_text(t.replace('## 9.', '- [ ] **Albert approved the opening** (date) (asked 14 Dec 2026)\n\n## 9.', 1) if t.count('**Albert approved the opening**') < 2 else t)
    out = fx.run([sys.executable, 'scripts/engine.py', 'check'], d).stdout
    if 'two open boxes ask for the same approval' not in out: fails.append('duplicate approval boxes not warned about')
    b = fx.run([sys.executable, 'scripts/engine.py', 'board'], d).stdout
    if b.count('opening test v4') > 1 and b.count('nvidia-opening-v4') > 1: fails.append('the same approval is listed twice on the board')
finally:
    fx.cleanup(d)
print('\n'.join(fails) if fails else 'state engine start test: all good'); sys.exit(1 if fails else 0)

"""engine.py start (round 2): works while the pilot has a STOP (the STOP holds only its video); fills media.json's own folder; a second open box for
the same approval is warned about and listed once. Run: python3 tests/test_state_engine_start.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo('fix2/x')
try:
    if fx.engine(d, 'check', '--json').returncode != 3: fails.append('setup: the pilot STOP should make check exit 3')
    r = fx.engine(d, 'start', '3', '--date', '2026-12-15')
    if r.returncode: fails.append('start refused because the pilot has a STOP: ' + (r.stdout + r.stderr)[-300:])
    made = sorted(p for p in (d / 'content').iterdir() if p.name.startswith('2026-12-15-'))
    if not made: fails.append('no folder made')
    else:
        m = json.loads((made[0] / 'media.json').read_text())
        if m['folder'] != f'videos/{made[0].name}/': fails.append(f"media.json folder is {m['folder']!r}")
    # a second box for the same approval on one video
    v = f'content/{fx.SECOND}/status.md'
    fx.edit(d, v, '## 5. Lines', '- [ ] **Albert approved the opening** (date) (asked 14 Dec 2026)\n\n## 5. Lines')
    out = fx.engine(d, 'check').stdout
    if 'two open boxes ask for the same approval' not in out: fails.append('duplicate approval boxes not warned about')
    q = json.loads(fx.engine(d, 'check', '--json').stdout)
    if not any(i['code'] == 'duplicate-approval' for i in q['items']): fails.append('no duplicate-approval item in check --json')
    b = fx.engine(d, 'board').stdout
    if b.count('Albert approved the opening') > 1: fails.append('the same approval is listed twice on the board')
finally:
    fx.cleanup(d)
fx.report('state engine start test', fails)

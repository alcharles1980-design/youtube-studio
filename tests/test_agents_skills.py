"""skills/INDEX.md lists every skill folder that exists and nothing that does not, with the version each SKILL.md carries; every yt-* skill carries
the 14 Dec 2026 'channel rules win' banner and none still tells the reader to start from the home voice file (setup review finding 4).
Run: python3 tests/test_agents_skills.py. Fails on the old tree (5 version rows, 7 yt skills without the banner, 6 skills starting at the home voice file)."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT / '.claude/skills'
fails = []
folders = {p.parent.name: p.read_text() for p in S.glob('*/SKILL.md')}
rows = {}
for line in (S / 'INDEX.md').read_text().splitlines():
    m = re.match(r'^\| ([\w-]+) \|.*\| ([^|]+) \| (\d{4}-\d\d-\d\d) \|$', line)
    if m and m.group(1) != 'Skill': rows[m.group(1)] = (m.group(2).strip(), m.group(3))
for n in folders:
    if n not in rows: fails.append(f'INDEX.md has no row for skill {n}')
for n in rows:
    if n not in folders: fails.append(f'INDEX.md lists {n}, which has no folder')
for n, (ver, date) in rows.items():
    if n not in folders: continue
    v = re.search(r'^version:\s*(.+)$', folders[n], re.M); lv = re.search(r'^last_verified:\s*(.+)$', folders[n], re.M)
    norm = lambda x: re.sub(r'(\.0)+$', '', x.strip().split(' ')[0])
    if v and norm(ver) != norm(v.group(1)): fails.append(f'INDEX.md: {n} version {ver}, SKILL.md says {v.group(1).strip()}')
    if lv and date != lv.group(1).strip(): fails.append(f'INDEX.md: {n} date {date}, SKILL.md says {lv.group(1).strip()}')
for n, t in folders.items():
    if n.startswith('yt-') and 'Capital Unwrapped (local change, 14 Dec 2026' not in t: fails.append(f'{n}: no 14 Dec banner')
    if re.search(r'^\d\. Read `~/.claude/youtube/voice.md` if it exists', t, re.M): fails.append(f'{n}: step 1 still starts at the home voice file')
if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print(f'ok: INDEX matches {len(folders)} skill folders; banners and voice step in place')

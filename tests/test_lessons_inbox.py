"""Every new mistake reaches the learning loop (PL69; Albert, 16 Dec 2026, 22:45 ET: "Are you self learning and updating our rules and
checklists as we make these mistakes ??", sessions/active/video-nvidia-jensen-huang.md). From row 70 on (the first rows filed after
evals/INBOX.md existed), every numbered row of channel/PILOT_LESSONS.md must have:
  - an INBOX row that names it (flaw column PL<n>, or "PILOT_LESSONS.md row <n>" / "PILOT_LESSONS <n>" in its source or suggestion);
  - a line in channel/CHECKLIST.md or content/_template/status.md that names "PILOT_LESSONS <n>" (the checklist and the template are
    where a maker meets it);
  - a guard column that is not empty.
A lesson written into the flaw list alone fails here. Run: python3 tests/test_lessons_inbox.py"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 70
fails = []
lessons = {}
for line in (ROOT / 'channel/PILOT_LESSONS.md').read_text().splitlines():
    m = re.match(r'\| (\d+) \| (.+)', line)
    if m and int(m.group(1)) >= FIRST:
        cells = [c.strip() for c in m.group(2).split(' | ')]
        lessons[int(m.group(1))] = cells
inbox = (ROOT / 'evals/INBOX.md').read_text()
rows = [l for l in inbox.splitlines() if re.match(r'\| i\d+ \|', l)]
check = (ROOT / 'channel/CHECKLIST.md').read_text() + (ROOT / 'content/_template/status.md').read_text()
for n, cells in sorted(lessons.items()):
    pat = re.compile(rf'\bPL{n}\b|PILOT_LESSONS(?:\.md)?(?: row)? {n}\b')
    if not any(pat.search(r) for r in rows): fails.append(f'PILOT_LESSONS row {n} has no row in evals/INBOX.md (flaw PL{n}, with a due date): python3 scripts/evals.py inbox')
    if not re.search(rf'PILOT_LESSONS {n}\b', check): fails.append(f'PILOT_LESSONS row {n} is named by no line of channel/CHECKLIST.md or content/_template/status.md')
    if len(cells) < 3 or not cells[2].strip(): fails.append(f'PILOT_LESSONS row {n} has an empty guard column')
if not lessons: fails.append(f'channel/PILOT_LESSONS.md has no rows from {FIRST} on: the parser or the file changed')
print('\n'.join(fails) if fails else f'lessons reach the loop: {len(lessons)} rows from {FIRST} each have an INBOX row and a checklist line'); sys.exit(1 if fails else 0)

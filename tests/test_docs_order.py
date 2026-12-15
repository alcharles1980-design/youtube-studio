#!/usr/bin/env python3
"""The stage order (added 14 Dec 2026, setup review). No network. Exit 1 on any failure.

The one list of stages is `content/_template/status.md` (its `## N.` headings, in file order). Since 14 Dec 2026 the opening
test is section 4b, straight after gate 4 (the viewer test is inside gate 4), and sections 5-7 (body lines, pictures, voice)
start only after Albert approves it. Every page that keeps its own order must say so in a marker `[stage-order: 4 > 4b > 5 > 6 > 7 > 9]`
whose sequence equals the template's order of those sections.
Checks:
 O1  the template: sections 4, 4b, 5, 6, 7, 9 appear in that order; the viewer test box is inside section 4; the opening approval
     box is inside 4b and appears once in the template; section 8 is a stub that points to 4b.
 O2  each page (FIRST_CUT, TEAM, PILOT_LESSONS, PRODUCTION_PROCESS, QUALITY_STANDARD, CHECKLIST, ENGINE, AGENT_STANDARDS) has a
     stage-order marker equal to the template's order.
 O3  PRODUCTION_PROCESS says step 7c (the viewer test) runs inside gate 4, before the opening test.
 O4  (note only) .claude/CLAUDE.md and the brand skill, owned by another builder: printed when they still put the opening
     after the voice.
Usage: python3 tests/test_docs_order.py [ROOT]
"""
import os, re, sys
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(p):
    try: return open(os.path.join(ROOT, p), encoding='utf-8').read()
    except OSError: return None
fails = []
tpl = rd('content/_template/status.md') or ''
heads = [(m.group(1), m.start()) for m in re.finditer(r'^## (\d+b?)\.', tpl, re.M)]
keys = [k for k, _ in heads]
want = ['4', '4b', '5', '6', '7', '9']
canon = [k for k in keys if k in want]
if canon != want:
    fails.append(f'O1 template sections 4, 4b, 5, 6, 7, 9 are not in that order (found {canon})')
def section(k):
    for n, (kk, st) in enumerate(heads):
        if kk == k:
            return tpl[st: heads[n + 1][1] if n + 1 < len(heads) else len(tpl)]
    return ''
if 'viewer test' not in section('4').lower(): fails.append('O1 the viewer test box is not inside template section 4')
if 'viewer test' in section('4b').lower() and 'value_review' in section('4b'): fails.append('O1 the viewer test box is in 4b')
if len(re.findall(r'Albert approved the opening', tpl)) != 1 or 'Albert approved the opening' not in section('4b'):
    fails.append('O1 the opening approval box must appear once, in section 4b')
s8 = section('8')
if s8 and '4b' not in s8: fails.append('O1 template section 8 does not point to 4b')
PAGES = ['channel/FIRST_CUT.md', 'channel/TEAM.md', 'channel/PILOT_LESSONS.md', 'channel/PRODUCTION_PROCESS.md',
         'channel/QUALITY_STANDARD.md', 'channel/CHECKLIST.md', 'channel/ENGINE.md', 'channel/AGENT_STANDARDS.md']
for p in PAGES:
    t = rd(p)
    if t is None: fails.append(f'O2 {p} is missing'); continue
    ms = re.findall(r'\[stage-order:\s*([^\]]+)\]', t)
    if not ms: fails.append(f'O2 {p} has no [stage-order: ...] marker (it may still put the opening test after the voice)'); continue
    for m in ms:
        seq = [x.strip() for x in m.split('>')]
        if seq != canon: fails.append(f'O2 {p}: marker says {seq}, the template says {canon}')
pp = rd('channel/PRODUCTION_PROCESS.md') or ''
if not re.search(r'7c[^\n]{0,200}inside gate 4[^\n]{0,200}before[^\n]{0,60}(Phase 2b|opening test)', pp):
    fails.append('O3 PRODUCTION_PROCESS does not say step 7c (viewer test) runs inside gate 4, before the opening test')
for p in ('.claude/CLAUDE.md', '.claude/skills/capital-unwrapped-brand/SKILL.md'):
    t = rd(p)
    if t is None: continue
    i, j = t.lower().find('voice'), t.lower().find('opening test')
    if j != -1 and 'stage-order' not in t and (i != -1 and i < j) :
        print(f'NOTE (O4, not mine): {p} still lists the opening test after the voice')
if fails:
    print('\n'.join(fails)); print(f'FAIL: {len(fails)} problem(s)'); sys.exit(1)
print(f'ok: template order {canon}; {len(PAGES)} pages agree')

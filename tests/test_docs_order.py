#!/usr/bin/env python3
"""The stage order, one source (added 14 Dec 2026, setup review; rebuilt in round 2). No network. Exit 1 on any failure.

The order of the stages is the order of the numbered `## N.` sections of `content/_template/status.md` (the engine reads them).
The words of it are written ONCE, in `channel/AGENT_STANDARDS.md` section 2a, with a marker `[stage-order: 4 > 4b > 5 > 6 > 7 > 9]`.
Every other page that needs it carries a one-line pointer with the same marker.
 O1  (a) the order is read from the template's own headings: sections 4, 4b, 5, 6, 7, 9 appear in that order; the viewer test box is
     inside section 4; the opening approval box is in 4b, once; section 8 points to 4b.
 O2  (b) AGENT_STANDARDS states the order in words (each stage's heading title, in the order stated), and the words and the marker
     both equal the template's order. A different order in the words fails.
 O3  every page in POINTERS has the marker, and it equals the template's order.
 O4  (c) no other page under channel/ or content/_template/ states, in its own words, that the voice comes before the opening test
     ("voice, then the opening test"; "opening test after the voice") unless a dated correction or the marker stands beside it.
 O4b (15 Dec 2026) the same rule reads every .claude/skills/**/SKILL.md too, and also catches a comma list of gates that puts the voice before the opening test.
 O5  PRODUCTION_PROCESS says step 7c (the viewer test) runs inside gate 4, before the opening test.
Run as a script (python3 tests/test_docs_order.py [ROOT]) or under pytest.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(HERE)
POINTERS = ['channel/FIRST_CUT.md', 'channel/TEAM.md', 'channel/PILOT_LESSONS.md', 'channel/PRODUCTION_PROCESS.md',
            'channel/QUALITY_STANDARD.md', 'channel/CHECKLIST.md', 'channel/ENGINE.md']
SOURCE = 'channel/AGENT_STANDARDS.md'
WANT = ['4', '4b', '5', '6', '7', '9']
SEQ1 = re.compile(r'\bvoice\b[^.;|\n]{0,60}?(?:\bthen\b|\bbefore\b|->|→|>)[^.;|\n]{0,40}?\bopening test\b', re.I)
SEQ3 = re.compile(r'\bvoice\b[^.;|\n]{0,70}?,\s*\**opening test\b', re.I)       # a list of gates: "..., R13 voice (four takes), opening test for Albert, full render"
SEQ2 = re.compile(r'\bopening test\b[^.;|\n]{0,40}?\bafter\b[^.;|\n]{0,30}?\b(?:body )?(?:voice|pictures)\b', re.I)


def check(root):
    def rd(p):
        try: return open(os.path.join(root, p), encoding='utf-8').read()
        except OSError: return None
    fails = []
    tpl = rd('content/_template/status.md') or ''
    heads = [(m.group(1), m.group(2).strip(), m.start()) for m in re.finditer(r'^## (\d+b?)\.\s*([^\n]*)', tpl, re.M)]
    keys = [k for k, _, _ in heads]
    canon = [k for k in keys if k in WANT]
    if canon != WANT:
        fails.append(f'O1 template sections 4, 4b, 5, 6, 7, 9 are not in that order (found {canon})')
    def section(k):
        for n, (kk, _, st) in enumerate(heads):
            if kk == k: return tpl[st: heads[n + 1][2] if n + 1 < len(heads) else len(tpl)]
        return ''
    if 'viewer test' not in section('4').lower(): fails.append('O1 the viewer test box is not inside template section 4')
    if len(re.findall(r'Albert approved the opening', tpl)) != 1 or 'Albert approved the opening' not in section('4b'):
        fails.append('O1 the opening approval box must appear once, in section 4b')
    if section('8') and '4b' not in section('8'): fails.append('O1 template section 8 does not point to 4b')
    # O2: the one statement of the order, in words
    src = rd(SOURCE)
    if src is None: fails.append(f'O2 {SOURCE} is missing')
    else:
        paras = [p for p in re.split(r'\n\s*\n', src) if '[stage-order:' in p]
        if len(paras) != 1: fails.append(f'O2 {SOURCE} must state the order in exactly one paragraph with a marker (found {len(paras)})')
        else:
            p = paras[0]
            marker = [x.strip() for x in re.search(r'\[stage-order:\s*([^\]]+)\]', p).group(1).split('>')]
            if marker != canon: fails.append(f'O2 {SOURCE}: marker says {marker}, the template says {canon}')
            low = re.sub(r'\s+', ' ', p.lower()); pos = []
            for k in WANT:
                title = re.sub(r'\(.*', '', dict((kk, t) for kk, t, _ in heads).get(k, '')).strip().lower()
                title = {'opening': 'opening'}.get(title, title)
                i = low.find(title) if title else -1
                if i < 0: fails.append(f'O2 {SOURCE}: the words do not name section {k} ("{title}")'); break
                pos.append(i)
            else:
                if pos != sorted(pos): fails.append(f'O2 {SOURCE}: the words give a different order from the template (sections {WANT}, positions {pos})')
    for pg in POINTERS:
        t = rd(pg)
        if t is None: fails.append(f'O3 {pg} is missing'); continue
        ms = re.findall(r'\[stage-order:\s*([^\]]+)\]', t)
        if not ms: fails.append(f'O3 {pg} has no [stage-order: ...] pointer'); continue
        for m in ms:
            seq = [x.strip() for x in m.split('>')]
            if seq != canon: fails.append(f'O3 {pg}: marker says {seq}, the template says {canon}')
    # O4: any page that says the opposite in its own words
    pages = sorted(set(glob.glob(os.path.join(root, 'channel/**/*.md'), recursive=True) + glob.glob(os.path.join(root, 'content/_template/**/*.md'), recursive=True) + glob.glob(os.path.join(root, '.claude/skills/**/SKILL.md'), recursive=True)))
    for f in pages:
        rel = os.path.relpath(f, root)
        if rel == SOURCE: continue
        paras = [(m.start(), m.group(0)) for m in re.finditer(r'(?:[^\n]+\n?)+', open(f, encoding='utf-8', errors='ignore').read())]
        text = open(f, encoding='utf-8', errors='ignore').read()
        for n, (st, para) in enumerate(paras):
            for pat in (SEQ1, SEQ2, SEQ3):
                m = pat.search(para)
                if not m: continue
                near = ' '.join(x for _, x in paras[max(0, n - 1):n + 3]).lower()
                if '[stage-order:' in near or 'correction' in near or re.search(r'\bhook\b', m.group(0).lower()) or 'hook' in para.lower()[max(0, m.start() - 80):m.end() + 40]:
                    continue
                line = text.count('\n', 0, st + m.start()) + 1
                fails.append(f'O4 {rel}:{line}: states an order in its own words (voice before the opening test): "{m.group(0)[:90]}"')
    pp = rd('channel/PRODUCTION_PROCESS.md') or ''
    if not re.search(r'7c[^\n]{0,200}inside gate 4[^\n]{0,200}before[^\n]{0,60}(Phase 2b|opening test)', pp):
        fails.append('O5 PRODUCTION_PROCESS does not say step 7c (viewer test) runs inside gate 4, before the opening test')
    return fails, canon


def test_docs_order():
    fails, canon = check(DEFAULT_ROOT)
    assert not fails, '\n'.join(fails)


if __name__ == '__main__':
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else DEFAULT_ROOT
    fails, canon = check(root)
    if fails:
        print('\n'.join(fails)); print(f'FAIL: {len(fails)} problem(s)'); sys.exit(1)
    print(f'ok: template order {canon}; AGENT_STANDARDS states it once; {len(POINTERS)} pages point to it')

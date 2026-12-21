"""Every box has an owner and every tool has a card that names it (17 Dec 2026, audit of video 2; Albert, 03:47 ET: "ensure that all the
various separate agents we have are up to date ... they're looking in the right places ... and they know the process").
What it checks (structure only; it never judges how an agent works):
 1. every tool or command (`<name>.py` / `<name>.sh`) cited in content/_template/status.md and channel/CHECKLIST.md is named by at least one
    file in .claude/agents/ (on video 2, plan_holds.py, render_video.py --stop and prep_lines.py were in the checklists and on no card);
 2. every numbered section of the template that holds boxes has exactly ONE primary owner card, and it is the first agent scripts/engine.py
    names for that section; the one documented shared section is 4b (voice-producer, art-director, render-engineer: engine.OPENING_BOXES);
    a card may also own PART of a section, written "... of status.md section N" (the claims box, the fact half, the safety boxes ...);
    no card claims a section that holds no box (section 8 has been an empty pointer since 14 Dec 2026);
 3. no card tells an agent to write "(asked <date>)" on Albert's box by hand (scripts/approve.py ask writes it);
 3b. channel/ENGINE.md says no more of it than its three known old lines, and carries the dated correction (the main chat runs `approve.py ask`);
 3c. box by box: engine.agent_for(section title, box text) names a card, and that card's Owns line names the box's section (the section has no box nobody owns);
 4. every maker card carries the shared end-of-task duty line (a handoff/NN-<you>-to-<next>.md note with all six lines).
Primary ownership is read from each card's **Owns:** line: `status.md section(s) N[, M and K]` (text in brackets is ignored).
Run: python3 tests/test_card_ownership.py   (exit 1 on a failure). Self-test mutations run first."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import engine  # noqa: E402

MAKERS = ['scout', 'source-researcher', 'story-editor', 'scriptwriter', 'voice-producer', 'art-director', 'render-engineer', 'packager',
          'analyst', 'coach']
SHARED = {'4b': {'voice-producer', 'art-director', 'render-engineer'}, '12': {'analyst', 'showrunner'}}      # 12: the analyst's boxes, and the showrunner's "Lessons written back" box (engine.BOX_OWNERS, 17 Dec 2026)
# ENGINE.md still holds three undated rule lines that tell an agent to type "(asked <date>)" (its rule pages are append-only); a dated correction below them says the main chat asks.
# Any OTHER undated line that says so fails; the dated correction must stay.
ENGINE_KNOWN_ASKED = ('When he has been asked, the agent adds', 'and due reviews come before any other work.', '(section 4), send it, add')
TOOL = re.compile(r'\b([A-Za-z0-9_]+\.(?:py|sh))\b')


def cards():
    return {p.stem: p.read_text() for p in sorted((ROOT / '.claude/agents').glob('*.md'))}


def sections(template):
    """-> {section id: (title, [box texts])} for the template's '## N. Title' sections."""
    out, cur = {}, None
    for line in template.splitlines():
        m = re.match(r'^## (\d+[ab]?)\. (.*)$', line)
        if m: cur = m.group(1); out[cur] = (m.group(2), []); continue
        if line.startswith('## '): cur = None; continue
        if cur and re.match(r'^- \[[ x~]\] ', line): out[cur][1].append(line)
    return out


def owns(text):
    """-> (primary section ids, partial section ids) read from a card's **Owns:** line."""
    line = next((l for l in text.splitlines() if l.startswith('**Owns:**')), '')
    line = re.sub(r'\([^)]*\)', '', line)
    prim, part = set(), set()
    for m in re.finditer(r'(\bof )?status\.md sections? ([^;.]*)', line):
        ids = set(re.findall(r'\b(\d+[ab]?)\b', m.group(2)))
        (part if m.group(1) else prim).update(ids)
    return prim, part


def first_agent(who, names):
    hits = [(who.find(n), n) for n in names if re.search(rf'(?<![a-z-]){re.escape(n)}(?![a-z-])', who)]
    hits = [(i, n) for i, n in hits if i >= 0]
    return min(hits)[1] if hits else None


def check(cs, template, checklist, engine_md=''):
    f = []
    allcards = ' '.join(cs.values())
    for tool in sorted(set(TOOL.findall(template + '\n' + checklist))):
        if tool not in allcards: f.append(f'tool {tool} is cited in the template or CHECKLIST.md but named by no card in .claude/agents/')
    secs = sections(template)
    claims = {n: owns(t) for n, t in cs.items()}
    for sid, (title, boxes) in secs.items():
        prim = {n for n, (p, _) in claims.items() if sid in p}
        if not boxes:
            if prim: f.append(f'section {sid} holds no box, but {sorted(prim)} claim it in their Owns line')
            continue
        if sid in SHARED:
            if prim != SHARED[sid]: f.append(f'section {sid} is shared by {sorted(SHARED[sid])}; the Owns lines that claim it: {sorted(prim)}')
            for b in boxes:
                try: a = engine.agent_for(title, b)
                except TypeError: f.append(f'section {sid}: engine.agent_for cannot name one agent per box (it takes no box text)'); break
                if a not in SHARED[sid]: f.append(f'section {sid}: engine names {a!r} for box {b[:60]!r}, not one of the shared owners')
            continue
        want = first_agent(engine.agent_for(title), list(cs))
        if want is None: f.append(f'section {sid} ({title}): engine names no card ({engine.agent_for(title)!r})'); continue
        if prim != {want}: f.append(f'section {sid} ({title}): primary owner should be exactly {want} (engine.py), the Owns lines claim {sorted(prim) or "nobody"}')
    for n, (p, q) in claims.items():
        for sid in (p | q) - set(secs): f.append(f'{n}: Owns line names section {sid}, which the template does not have')
    for n, t in cs.items():
        for i, line in enumerate(t.splitlines(), 1):
            if re.search(r'add "\(asked <date>\)" to the box|carries "\(asked <date>\)"|marked "\(asked <date>\)"', line):
                f.append(f'{n}:{i} tells the agent to write "(asked <date>)" on Albert\'s box by hand (scripts/approve.py ask writes it)')
    for i, line in enumerate(engine_md.splitlines(), 1):
        if '17 Dec 2026' in line or '(asked <date>)' not in line: continue
        if not line.strip().startswith(ENGINE_KNOWN_ASKED) and not any(k in line for k in ENGINE_KNOWN_ASKED): f.append(f'channel/ENGINE.md:{i} tells the agent to write "(asked <date>)" by hand (a dated line may correct it: approve.py ask writes it)')
    if engine_md and not any('17 Dec 2026' in l and 'approve.py ask' in l and 'asked <date>' in l for l in engine_md.splitlines()): f.append('channel/ENGINE.md has no dated correction saying the main chat asks with approve.py ask')
    for sid, (title, boxes) in secs.items():
        for b in boxes:
            who = first_agent(engine.agent_for(title, b), list(cs))
            if who is None: f.append(f'section {sid} box {b[:50]!r}: engine.agent_for names no card ({engine.agent_for(title, b)!r})'); continue
            p, q = claims[who]
            if sid not in (p | q): f.append(f'section {sid} box {b[:50]!r}: engine names {who}, whose Owns line does not name section {sid}')
    for n in MAKERS:
        t = cs.get(n, '')
        if not re.search(r'handoff/NN-<you>-to-<next>\.md', t) or 'all six lines' not in t: f.append(f'{n}: no shared end-of-task duty line (handoff/NN-<you>-to-<next>.md, all six lines)')
    return f


def selftest(cs, template, checklist, engine_md=''):
    muts = [('cited tool', lambda c, t, k: (c, t + '\n- [ ] run `nosuchtool_zz.py`\n', k)),
            ('second primary owner', lambda c, t, k: ({**c, 'packager': c['packager'].replace('**Owns:**', '**Owns:** status.md section 6;', 1)}, t, k)),
            ('owner drops its section', lambda c, t, k: ({**c, 'analyst': c['analyst'].replace('status.md section 12', 'the scoreboard', 1)}, t, k)),
            ('empty section claimed', lambda c, t, k: ({**c, 'coach': c['coach'].replace('**Owns:**', '**Owns:** status.md section 8;', 1)}, t, k)),
            ('hand-written ask', lambda c, t, k: ({**c, 'scout': c['scout'] + '\nprepare, ask, add "(asked <date>)" to the box\n'}, t, k)),
            ('owner for one box drops its section', lambda c, t, k: ({**c, 'showrunner': c['showrunner'].replace('and, in section 12,', 'and, in the last section,', 1)}, t, k)),
            ('duty line gone', lambda c, t, k: ({**c, 'story-editor': c['story-editor'].replace('handoff/NN-<you>-to-<next>.md', 'handoff/')}, t, k))]
    base = len(check(cs, template, checklist, engine_md))
    out = [f'selftest: mutation "{w}" was not caught' for w, m in muts if len(check(*m(cs, template, checklist), engine_md)) <= base]
    if len(check(cs, template, checklist, engine_md + '\n     and then add `(asked <date>)` to the box by hand\n')) <= base: out.append('selftest: a new hand-written "(asked <date>)" line in ENGINE.md was not caught')
    return out


def main():
    cs = cards()
    template = (ROOT / 'content/_template/status.md').read_text()
    checklist = (ROOT / 'channel/CHECKLIST.md').read_text()
    engine_md = (ROOT / 'channel/ENGINE.md').read_text()
    f = check(cs, template, checklist, engine_md)
    if not f: f = selftest(cs, template, checklist, engine_md)
    if f: print('\n'.join(f)); print(f'FAIL: {len(f)}'); sys.exit(1)
    print(f'ok: {len(sections(template))} template sections, one primary owner each (4b shared by three, 12 by two); every box has an owner whose Owns line names its section; every cited tool on a card; '
          f'no hand-written ask; {len(MAKERS)} maker cards carry the handoff duty line')


if __name__ == '__main__': main()

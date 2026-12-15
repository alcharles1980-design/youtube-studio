#!/usr/bin/env python3
"""The agents' training ground (on trial, 13 Dec 2026; evals/README.md): golden tests built from our own mistakes, a
log of how each gate went, and a scorecard per specialist agent.

usage:
  python3 scripts/evals.py run [--quiet]        run every golden set in evals/golden/ (exit 1 if a case fails)
  python3 scripts/evals.py lessons [--write]    every logged lesson and what holds it: a check, a test, or only words
  python3 scripts/evals.py log VIDEO SECTION AGENT rounds=N [note="..."]
                                                 one row in evals/gate_log.csv when a checklist section is finished
                                                 (rounds = how many tries its gate took; 1 = passed first time)
  python3 scripts/evals.py log VIDEO SECTION AGENT escaped=N found_by=WHO [note="..."]
                                                 later, when a LATER stage or Albert finds N problems in that section's
                                                 work: the section then no longer counts as passed first time
  python3 scripts/evals.py scorecard             per agent: first-pass yield, problems that got past it, its level

A golden case is one line of YAML: the input, what must happen, and the lesson it came from. Code graders only here;
rubric judges and Albert's own reading are described in evals/README.md."""
import csv, datetime, json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLD, LOG, LEVELS = ROOT / 'evals/golden', ROOT / 'evals/gate_log.csv', ROOT / 'evals/levels.yaml'
COLS = ['date', 'video', 'section', 'agent', 'rounds', 'first_pass', 'escaped', 'found_by', 'note']
sys.path.insert(0, str(ROOT / 'pipeline/qa'))


def grade_safety(case):
    """-> the level safety_check gives one sentence of narration: FAIL, WARN or NONE."""
    import safety_check as sc
    t = case['text']
    if sc.hits(sc.ADVICE, t) or sc.hits(sc.PERSONA, t): return 'FAIL'
    told = re.search(sc.IMPERATIVE, t, re.I) and re.search(r"\byou(r|rself)?\b", t, re.I) and re.search(sc.MONEY_WORD, t, re.I)
    return 'WARN' if sc.hits(sc.RECOMMEND, t) or told else 'NONE'


def grade_contract(case):
    """Builds a tiny video folder from the case and runs contract_check on it -> 'PASS' or the first FAIL line."""
    import yaml
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2026-01-01-case'; v.mkdir()
        body = '## Hook\n' + '\n'.join(f'[note] {l}' for l in case['script'])
        if case.get('chapter'): body += '\n\n## Chapter 1\n' + '\n'.join(f'[note] {l}' for l in case['chapter'])     # a second section, for scope cases
        (v / 'script.md').write_text('# case\n\n' + body + '\n\n## Sources\n- none\n')
        if 'claims' in case: (v / 'claims.yaml').write_text(yaml.safe_dump(dict(scope=case.get('scope', 'all'), claims=case['claims'])))
        if case.get('brief'): (v / 'brief.md').write_text('# Brief\n\n**After watching, the viewer can explain:**\n' + '\n'.join(f'{i}. {l}' for i, l in enumerate(case['brief'], 1)) + '\n')
        import hashlib
        if case.get('study_md'): (v / 'research').mkdir(exist_ok=True); (v / 'research' / 'study.md').write_text(case['study_md'])     # the study page as it stands now (study_kept: as it stood when the result was kept)
        if case.get('type'): (v / 'metadata.json').write_text(json.dumps(dict(structure=dict(type=case['type']))))      # A B C M E (research/structure/codebook.yaml)
        names = case.get('files', [])
        for name in names:
            if not name.endswith('.manifest.json'): (v / name).parent.mkdir(parents=True, exist_ok=True); (v / name).write_text('date,value\n2025-12-31,1\n')
        for name in names:                             # a manifest as pipeline/facts/facts.py writes it; "manifest: empty | wrong" breaks it on purpose
            if not name.endswith('.manifest.json'): continue
            data = v / name.replace('.manifest.json', '.csv'); (v / name).parent.mkdir(parents=True, exist_ok=True)
            sha = hashlib.sha256(data.read_bytes()).hexdigest() if data.exists() else ''
            man = dict(file=data.name, source='invented for the test', url='https://example.com', retrieved_utc='2026-12-13T00:00:00Z', rows=1, sha256='0' * 64 if case.get('manifest') == 'wrong' else sha)
            if case.get('manifest_source') and data.name.startswith(('lab_', 'study_')):      # as facts.py keep writes it
                man.update(source_id=case['manifest_source'], tool=case.get('manifest_tool', 'pipeline/facts/facts.py v1 keep'))
                if case['manifest_source'] == 'video_study': man['study_sha256'] = hashlib.sha256(str(case.get('study_kept', case.get('study_md', ''))).split('\n## 4.')[0].encode()).hexdigest()
            (v / name).write_text('' if case.get('manifest') == 'empty' else json.dumps(man))
        if case.get('hook_page'): (v / 'visuals').mkdir(exist_ok=True); (v / 'visuals' / 'hook_page.py').write_text(case['hook_page'])      # numbers the hook draws (NUMBERS)
        if case.get('stage', 'script') != 'script':        # from the voice stage on a video has a closed gate 4 and a fact review of this script, unless the case breaks them
            ticked = '## 4. Script cold review (gate 4)\n- [x] Fresh agent cold review\n- [x] Viewer test\n'
            (v / 'status.md').write_text('# Status\n\n' + case.get('status', ticked))
            rv = case.get('review', 'current')
            if rv != 'none':
                (v / 'audits').mkdir(exist_ok=True)
                ss = hashlib.sha256((v / 'script.md').read_bytes()).hexdigest()[:12]
                cs = hashlib.sha256((v / 'claims.yaml').read_bytes()).hexdigest()[:12] if (v / 'claims.yaml').exists() else '0' * 12
                stamp = {'current': f'Fact integrity: PASS\nScript sha: {ss}\nClaims sha: {cs}', 'stale': f'Fact integrity: PASS\nScript sha: 000000000000\nClaims sha: {cs}', 'unstamped': 'Fact integrity: PASS',
                         'noclaims': f'Fact integrity: PASS\nScript sha: {ss}', 'staleclaims': f'Fact integrity: PASS\nScript sha: {ss}\nClaims sha: 000000000000',
                         'fail': f'Fact integrity: FAIL\nScript sha: {ss}\nClaims sha: {cs}', 'noverdict': f'Script sha: {ss}\nClaims sha: {cs}',
                         'oldok': f'Facts: OK (0 REAL)\nScript sha: {ss}\nClaims sha: {cs}'}[rv]
                (v / 'audits' / '2026-01-01_fact_review_draft1.md').write_text('# Fact review\n\n' + stamp + '\n')
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(v), '--stage', case.get('stage', 'script'), '--json'], capture_output=True, text=True)
        try: out = json.loads(r.stdout)
        except ValueError: return 'CRASH: ' + r.stderr[-200:]
        fails = [m for l, m in out['lines'] if l == 'FAIL']
        if fails: return 'FAIL: ' + ' / '.join(fails)[:2000]
        warns = [m for l, m in out['lines'] if l == 'WARN']
        return 'WARN: ' + ' / '.join(warns)[:600] if warns and str(case['expect']).startswith('WARN') else 'PASS'


def grade_ai_tells(case):
    """Runs ai_tells.py on one spoken paragraph -> 'FLAG: <ids of the must-be-empty lists that print a line>' or 'NONE' (14 Dec 2026)."""
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'script.md'; f.write_text('## Hook\n[note] ' + case['text'] + '\n')
        out = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(f)], capture_output=True, text=True).stdout
    ids = sorted(set(re.findall(r'^\s+\[(F29|N\d+|M\d+)\]', out, re.M)))
    return 'FLAG: ' + ' '.join(ids) if ids else 'NONE'


def grade_spoken_sha(case):
    """Review state after an edit to the script (15 Dec 2026): the review is stamped on the base script, then `edit` is applied.
    edit: header | sources | changes | note (the leading picture note) = notes only; spoken = a spoken word changes; inner = a [bracket] inside
    the spoken words changes (prep_lines voices it, so it counts as spoken); none. stamp: new (Script + Spoken sha), old (Script sha only) or
    spokenonly (Spoken sha with no Script sha). key: scorecard | value_review | fact_review. -> versions.review_status()['state'] only
    (current, current-spoken, stale, unstamped ...; the fact_diff Sources-quote list has its own selftest, not a golden grader)."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
    base = '# Title\n\nIntro line.\n\n## Hook\n[Drawn box.] It sold more than it ever had.\n\n## Sources\n- Hook: said as "It sold more than it ever had" (c1)\n\n## Changes\n- first\n'
    edits = {'header': ('Intro line.', 'Intro line, edited.'), 'sources': ('(c1)', '(c1, re-read)'), 'changes': ('- first', '- first\n- second'), 'note': ('[Drawn box.]', '[Drawn box, red.]'), 'spoken': ('ever had.\n', 'ever had before.\n'), 'inner': ('more than', 'more [x] than'), 'none': ('Title', 'Title')}
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / 'content' / '2026-01-01-case'; (v / 'audits').mkdir(parents=True)
        (v / 'script.md').write_text(base); (v / 'claims.yaml').write_text('claims: []\n')
        key = case.get('key', 'scorecard'); ss, cs, sp = versions.sha(v / 'script.md'), versions.sha(v / 'claims.yaml'), versions.spoken_sha(v / 'script.md')
        head = {'scorecard': 'Score: 90/100, fact integrity PASS', 'value_review': 'Viewer test: PASS', 'fact_review': 'Fact integrity: PASS'}[key]
        mode = case.get('stamp', 'new')
        stamp = ('' if mode == 'spokenonly' else f'Script sha: {ss}\nClaims sha: {cs}\n') + (f'Spoken sha: {sp}\n' if mode in ('new', 'spokenonly') else '')
        (v / 'audits' / f'2026-01-01_{key}_draft1.md').write_text(stamp + head + '\n')
        a, b = edits[case.get('edit', 'none')]; (v / 'script.md').write_text(base.replace(a, b, 1))
        return versions.review_status(v, key)['state']


GRADERS = {'spoken_sha': grade_spoken_sha, 'safety_check': grade_safety, 'contract_check': grade_contract, 'ai_tells': grade_ai_tells}


def run(quiet=False):
    import yaml
    total = bad = 0
    for f in sorted(GOLD.glob('*.yaml')):
        doc = yaml.safe_load(f.read_text()); grader = GRADERS.get(doc.get('grader'))
        if not grader: print(f'{f.name}: unknown grader {doc.get("grader")!r}'); bad += 1; continue
        n = miss = 0
        for c in doc.get('cases', []):
            got = grader(c); want = str(c['expect']); n += 1
            ok = got == want or (want[:5] in ('FAIL:', 'WARN:') and got.startswith(want[:4]) and want[5:].strip().lower() in got.lower())
            if c.get('expect_not') and str(c['expect_not']).lower() in got.lower(): ok = False      # words that must NOT be in the result (a check that must stay quiet)
            if not ok: miss += 1; print(f"  MISS {f.stem}/{c.get('id', n)}: expected {want}, got {got[:160]}")
        total += n; bad += miss
        if not quiet: print(f'{f.stem}: {n - miss} of {n} cases pass (agent: {doc.get("agent", "-")})')
    print(f'golden sets: {total - bad} of {total} cases pass')
    return 1 if bad else 0


def lessons(write=False):
    """Each row of channel/PILOT_LESSONS.md, and whether a tool holds it (its guard names a script) or only words do."""
    rows = []
    for line in (ROOT / 'channel/PILOT_LESSONS.md').read_text().splitlines():
        m = re.match(r'\| (\d+) \| (.+)', line)
        if not m: continue
        cells = [c.strip() for c in m.group(2).split(' | ')]
        what, guard = cells[0], (cells[2] if len(cells) > 2 else '')
        tools = sorted(set(re.findall(r'`([A-Za-z0-9_./-]+\.(?:py|sh|tsv|yaml|yml))', guard)))
        tests = sorted(p.stem for p in GOLD.glob('*.yaml') if re.search(rf'\blesson: *{m.group(1)}\b', p.read_text()))
        rows.append((int(m.group(1)), what, 'test: ' + ', '.join(tests) if tests else ('tool named: ' + ', '.join(t.split('/')[-1] for t in tools) if tools else 'words only')))
    proven = sum(r[2].startswith('test') for r in rows); named = sum(r[2].startswith('tool') for r in rows); held = proven + named
    out = ['# Lessons and what holds each one (generated by `python3 scripts/evals.py lessons --write`; do not edit by hand)', '',
           f'{len(rows)} lessons in `channel/PILOT_LESSONS.md`: **{proven} proven by a golden test, {named} whose guard names a tool or file, {len(rows) - held} held by words only**.',
           '"Tool named" means only that the lesson\'s guard mentions a tool: it is likely held, not proven. A golden case with the lesson\'s number is the proof.',
           'Words only, then tool named, is the coach\'s to-do list: a check, a golden case or a wrong-and-right example for each (evals/README.md).', '',
           '| # | Lesson | Held by |', '|---|---|---|'] + [f'| {n} | {w[:150].replace("|", "/")} | {h} |' for n, w, h in rows] + ['']
    text = '\n'.join(out)
    if write: (ROOT / 'evals/LESSONS_INDEX.md').write_text(text); print(f'wrote evals/LESSONS_INDEX.md ({proven} proven by a test, {named} name a tool, {len(rows) - held} words only)')
    else: print(text)
    return 0


def log(a):
    if len(a) < 4: print(__doc__); return 1
    kv = dict(x.split('=', 1) for x in a[3:] if '=' in x)
    if not (ROOT / 'content' / a[0]).is_dir(): sys.exit(f'evals: no video folder content/{a[0]}')
    import yaml
    team = (yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}
    if a[2] not in team: sys.exit(f'evals: {a[2]} is not a specialist in evals/levels.yaml (' + ', '.join(sorted(team)) + ')')
    try: rounds, escaped = (int(kv['rounds']) if 'rounds' in kv else None), int(kv.get('escaped', 0))
    except ValueError: sys.exit('evals: rounds= and escaped= are whole numbers (rounds=1 means it passed first time)')
    if rounds is None and escaped < 1: sys.exit('evals: give rounds=N when a section is finished, or escaped=N found_by=WHO when a later stage finds problems in it')
    if (rounds is not None and rounds < 1) or escaped < 0: sys.exit('evals: rounds starts at 1; escaped cannot be negative')
    if escaped and not kv.get('found_by'): sys.exit('evals: escaped=N needs found_by=WHO (the stage or person that found it)')
    row = dict(date=datetime.date.today().isoformat(), video=a[0], section=a[1], agent=a[2], rounds='' if rounds is None else rounds,
               first_pass='' if rounds is None else ('yes' if rounds == 1 and not escaped else 'no'), escaped=escaped, found_by=kv.get('found_by', ''), note=kv.get('note', ''))
    new = not LOG.exists()
    with open(LOG, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n')
        if new: w.writeheader()
        w.writerow(row)
    print(f"logged: {a[0]} / {a[1]} / {a[2]}: " + (f'{rounds} round(s)' if rounds is not None else 'found later') + (f', {escaped} escaped (found by {kv["found_by"]})' if escaped else ''))
    return 0


def scorecard():
    import yaml
    levels = yaml.safe_load(LEVELS.read_text()) if LEVELS.exists() else {}
    rows = list(csv.DictReader(open(LOG))) if LOG.exists() else []
    agents = sorted(p.stem for p in (ROOT / '.claude/agents').glob('*.md') if p.stem in (levels.get('agents') or {}))
    print(f"{'agent':20} {'level':16} {'gates':>5} {'first pass':>11} {'avg rounds':>11} {'escaped':>8} {'videos':>7}")
    for a in agents:
        mine = [x for x in rows if x['agent'] == a]
        r = [x for x in mine if x['rounds']]                                                       # a finished section; rows without rounds are later finds
        late = {(x['video'], x['section']) for x in mine if int(x['escaped'] or 0)}                  # sections where something got past
        fp = sum(x['first_pass'] == 'yes' and (x['video'], x['section']) not in late for x in r)
        print(f"{a:20} {str(levels['agents'][a]):16} {len(r):5} {(f'{100 * fp / len(r):.0f}%' if r else '-'):>11} {(f'{sum(int(x['rounds']) for x in r) / len(r):.1f}' if r else '-'):>11} {sum(int(x['escaped'] or 0) for x in mine):8} {len({x['video'] for x in mine}):7}")
    if not rows: print('\nNo gates logged yet: the log starts with video 2 (the pilot was not measured gate by gate).')
    print('\nLevels and the rules for moving up or down: evals/README.md.')
    return 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'run': return run('--quiet' in a)
    if a[0] == 'lessons': return lessons('--write' in a)
    if a[0] == 'log': return log(a[1:])
    if a[0] == 'scorecard': return scorecard()
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

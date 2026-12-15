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
  python3 scripts/evals.py scorecard --by-video  per video: review rounds per gate, Albert's notes (and how many repeated an earlier lesson),
                                                 cost, elapsed days; and per agent the first-pass rate (setup review, 14 Dec 2026)
  python3 scripts/evals.py inbox [--count]       the coach inbox: open items with their age in days; a "pointer" older than 7 days is OVERDUE.
                                                 Exit code 0 always (a date must never turn the automatic checks red by itself). --count: one line
  python3 scripts/evals.py lessons               ... and, at the end, the lessons with no automatic check or golden case, oldest first
  python3 scripts/evals.py cards [--write]       one lesson card per agent (learning/agents/<agent>.md, at most 40 lines)
  (reviews are logged by scripts/review.py save; `log` accepts every agent that has a file in .claude/agents/)

A golden case is one line of YAML: the input, what must happen, and the lesson it came from. Code graders only here;
rubric judges and Albert's own reading are described in evals/README.md."""
import csv, datetime, json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLD, LOG, LEVELS = ROOT / 'evals/golden', ROOT / 'evals/gate_log.csv', ROOT / 'evals/levels.yaml'
INBOX = ROOT / 'evals/INBOX.md'
OLD_COLS = ['date', 'video', 'section', 'agent', 'rounds', 'first_pass', 'escaped', 'found_by', 'note']
# one row per finished section (rounds=N) or per later find (escaped=N), as before; plus, from 14 Dec 2026 (setup review), one row per saved
# review round (kind, draft, round, score, verdict, real, who, report; `rounds` stays empty on those rows so the old figures do not change)
COLS = OLD_COLS + ['kind', 'draft', 'round', 'score', 'verdict', 'real', 'who', 'report']
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import clock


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
            # from the voice stage on, contract_check also wants a current passing cold review and viewer test (setup review, 14 Dec 2026; review 02 finding 7)
            if True:
                (v / 'audits').mkdir(exist_ok=True)
                ss = hashlib.sha256((v / 'script.md').read_bytes()).hexdigest()[:12]
                cold, viewer = case.get('cold', 'current'), case.get('viewer', 'current')
                shas = {'current': ss, 'stale': '000000000000'}
                if cold != 'none': (v / 'audits' / '2026-01-01_scorecard_draft1.md').write_text(f'Script sha: {shas.get(cold, ss)}\nScore: {"80" if cold == "fail" else "90"}/100, fact integrity PASS\n')
                if case.get('stage') in ('render', 'upload') and case.get('pictures', 'current') != 'none':
                    scr = hashlib.sha256(b'\0'.join(((v / 'visuals' / n).read_bytes() if (v / 'visuals' / n).is_file() else b'') for n in ('spec.py', 'hook_page.py'))).hexdigest()[:12] if any((v / 'visuals' / n).is_file() for n in ('spec.py', 'hook_page.py')) else 'none'
                    (v / 'audits' / '2026-01-01_pictures_review_draft1.md').write_text(f'Script sha: {ss}\nScreen sha: {scr}\nPictures review: PASS\n')
                if viewer != 'none': (v / 'audits' / '2026-01-01_value_review_draft1.md').write_text(f'Script sha: {shas.get(viewer, ss)}\nViewer test: {"FIX FIRST" if viewer == "fail" else "PASS"}\n')
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(v), '--stage', case.get('stage', 'script'), '--json'], capture_output=True, text=True, timeout=300)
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
        out = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(f)], capture_output=True, text=True, timeout=120).stdout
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


def grade_safety_legal(case):
    """safety_check's accusation tier (setup review 10, F2): one spoken sentence (plus optional ledger rows and a saved file) in a throw-away folder ->
    the sorted tags safety_check prints (ACCUSATION-NO-ROW, -NO-SOURCE, -NOT-SENSITIVE, -NO-ATTRIBUTION, -STRONGER, -WEAK, SENSITIVE-SENTENCE) or NONE."""
    import yaml
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2026-01-01-case'; v.mkdir()
        (v / 'script.md').write_text('# case\n\n## Hook\n' + '\n'.join(f'[note] {t}' for t in ([case['text']] if 'text' in case else case['lines'])) + '\n\n## Sources\n- none\n')
        if case.get('rows'): (v / 'claims.yaml').write_text(yaml.safe_dump(dict(scope='all', claims=case['rows'])))
        if case.get('saved'): (v / case['saved']).parent.mkdir(parents=True, exist_ok=True); (v / case['saved']).write_text('saved source')
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/safety_check.py'), str(v), '--json'], capture_output=True, text=True, timeout=120)
        try: out = json.loads(r.stdout)
        except ValueError: return 'CRASH: ' + r.stderr[-200:]
    tags = sorted({m.group(1) for l, msg in out['lines'] for m in [re.match(r'\s*((?:ACCUSATION-[A-Z-]+)|SENSITIVE-SENTENCE)\b', msg)] if m})
    return ' '.join(tags) if tags else 'NONE'


GRADERS = {'safety_legal': grade_safety_legal, 'spoken_sha': grade_spoken_sha, 'safety_check': grade_safety, 'contract_check': grade_contract, 'ai_tells': grade_ai_tells}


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


def _tool_ties(tool, n, flaws=()):
    """True when the tool's own source (or a test that names it) says the lesson number ('PILOT_LESSONS 59', 'lesson 31', 'PL 18', 'rows 59, 60') or one of
    the flaw ids the lesson's guard column gives (F29, P26 ...)."""
    f = next(iter(list(ROOT.glob(f'pipeline/**/{tool}')) + list(ROOT.glob(f'scripts/{tool}')) + list(ROOT.glob(f'.claude/**/{tool}'))), None)
    if f is None or not f.is_file() or f.suffix not in ('.py', '.sh'): return f is not None and f.suffix in ('.tsv', '.yaml', '.yml')      # a data file (known_wrong.tsv) holds its lessons by being a list
    texts = [f.read_text(errors='ignore')] + [t.read_text(errors='ignore') for t in ROOT.glob('tests/*.py') if f.stem in t.read_text(errors='ignore')]
    pat = re.compile(rf'(?:PILOT_LESSONS|pilot lessons?|lessons?|\bPL|rows?)\W{{0,3}}(?:[\d,/ and-]*[^\d])?\b{n}\b', re.I)
    return any(pat.search(t) or any(re.search(rf'\b{fl}\b', t) for fl in flaws) for t in texts)


def _named_by_any_tool(n):
    """The first tool or test file whose own text names pilot lesson n ('pilot lesson 31', 'PILOT_LESSONS 59, 60', 'PL 18')."""
    pat = re.compile(rf'(?:PILOT_LESSONS|pilot lessons?|\bPL)\W{{0,3}}(?:rows?\W{{0,3}})?(?:[\d,/ and-]*[^\d])?\b{n}\b', re.I)
    for f in list((ROOT / 'pipeline').glob('**/*.py')) + list((ROOT / 'scripts').glob('*.py')) + list((ROOT / 'tests').glob('*.py')):
        if f.name == 'evals.py': continue
        if pat.search(f.read_text(errors='ignore')): return f.name
    return None


def lessons(write=False):
    """Each row of channel/PILOT_LESSONS.md and what holds it: a golden case (test), a tool whose own source or tests name the lesson (tool),
    a tool only named in the lesson's guard column (tool-unproven: the lesson says it is held, the tool does not say so) or only words."""
    rows = []
    for line in (ROOT / 'channel/PILOT_LESSONS.md').read_text().splitlines():
        m = re.match(r'\| (\d+) \| (.+)', line)
        if not m: continue
        cells = [c.strip() for c in m.group(2).split(' | ')]
        what, guard = cells[0], (cells[2] if len(cells) > 2 else '')
        tools = sorted(set(re.findall(r'`([A-Za-z0-9_./-]+\.(?:py|sh|tsv|yaml|yml))', guard)))
        tests = sorted(p.stem for p in GOLD.glob('*.yaml') if re.search(rf'\blesson: *{m.group(1)}\b', p.read_text()))
        n = int(m.group(1)); names = [t.split('/')[-1] for t in tools]
        if tests: held = 'test: ' + ', '.join(tests)
        elif names and any(_tool_ties(t, n, re.findall(r'\b[A-Z]\d{1,3}\b', guard)) for t in names): held = 'tool named: ' + ', '.join(names)
        elif _named_by_any_tool(n): held = 'tool named: ' + _named_by_any_tool(n)
        elif names: held = 'tool not tied: ' + ', '.join(names)
        else: held = 'words only'
        rows.append((n, what, held))
    proven = sum(r[2].startswith('test') for r in rows); named = sum(r[2].startswith('tool named') for r in rows); loose = sum(r[2].startswith('tool not') for r in rows)
    words = len(rows) - proven - named - loose; open_ = [r for r in rows if not r[2].startswith(('test', 'tool named'))]
    out = ['# Lessons and what holds each one (generated by `python3 scripts/evals.py lessons --write`; do not edit by hand)', '',
           f'{len(rows)} lessons in `channel/PILOT_LESSONS.md`: **{proven} proven by a golden test, {named} held by a tool that names the lesson, {loose} whose guard names a tool that does not name the lesson, {words} held by words only**.',
           '"Tool named" counts only when the tool\'s own source or a test names the lesson number (setup review, 14 Dec 2026: the index used to count a tool named in the guard column, though lesson 18 was listed as held by a tool that says it cannot see it).',
           'A golden case with the lesson\'s number is the proof. The last list is the coach\'s to-do list, oldest first (rule in `learning/LOOP.md` section 7: a lesson seen on two videos gets a check or is dropped on purpose, with the reason written).', '',
           '| # | Lesson | Held by |', '|---|---|---|'] + [f'| {n} | {w[:150].replace("|", "/")} | {h} |' for n, w, h in rows] + ['',
           f'## No automatic check or golden case ({len(open_)} lessons, oldest first)', ''] + [f'- {n}: {w[:110].replace("|", "/")} ({h})' for n, w, h in sorted(open_)] + ['']
    text = '\n'.join(out)
    if write: (ROOT / 'evals/LESSONS_INDEX.md').write_text(text); print(f'wrote evals/LESSONS_INDEX.md ({proven} proven by a test, {named} tool named, {loose} tool not tied, {words} words only)')
    else: print(text)
    return 0


def known_agents():
    import yaml
    names = set((yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}) if LEVELS.exists() else set()
    return names | {p.stem for p in (ROOT / '.claude/agents').glob('*.md')}


def _rows():
    return list(csv.DictReader(open(LOG))) if LOG.exists() else []


def _write_rows(rows):
    with open(LOG, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n', extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, '') for c in COLS})


def _append_row(row):
    if LOG.exists():
        head = open(LOG).readline().strip().split(',')
        if head != COLS: _write_rows(_rows())                  # an old header: the new columns are added, nothing else changes
    else: _write_rows([])
    with open(LOG, 'a', newline='') as f:
        csv.DictWriter(f, fieldnames=COLS, lineterminator='\n', extrasaction='ignore').writerow({c: row.get(c, '') for c in COLS})


def log_review(video, section, agent, kind, draft, round, score, verdict, real, who, report, date=None):
    """One row per saved review round (scripts/review.py save). `rounds` stays empty, so first-pass and average-rounds figures do not move."""
    note = f'{kind} review round {round} of draft {draft}: ' + (f'score {score}, ' if score else '') + f'{verdict}, {real} REAL ({report})'
    _append_row(dict(date=date or clock.today().isoformat(), video=video, section=section, agent=agent, rounds='', first_pass='', escaped=0, found_by='', note=note,
                     kind=kind, draft=draft, round=round, score=score, verdict=verdict, real=real, who=who, report=report))


def log(a):
    if len(a) < 4: print(__doc__); return 1
    kv = dict(x.split('=', 1) for x in a[3:] if '=' in x)
    if not (ROOT / 'content' / a[0]).is_dir(): sys.exit(f'evals: no video folder content/{a[0]}')
    team = known_agents()
    if a[2] not in team: sys.exit(f'evals: {a[2]} is not an agent in .claude/agents/ or evals/levels.yaml (' + ', '.join(sorted(team)) + ')')
    try: rounds, escaped = (int(kv['rounds']) if 'rounds' in kv else None), int(kv.get('escaped', 0))
    except ValueError: sys.exit('evals: rounds= and escaped= are whole numbers (rounds=1 means it passed first time)')
    if rounds is None and escaped < 1: sys.exit('evals: give rounds=N when a section is finished, or escaped=N found_by=WHO when a later stage finds problems in it')
    if (rounds is not None and rounds < 1) or escaped < 0: sys.exit('evals: rounds starts at 1; escaped cannot be negative')
    if escaped and not kv.get('found_by'): sys.exit('evals: escaped=N needs found_by=WHO (the stage or person that found it)')
    row = dict(date=kv.get('date') or clock.today().isoformat(), video=a[0], section=a[1], agent=a[2], rounds='' if rounds is None else rounds,
               first_pass='' if rounds is None else ('yes' if rounds == 1 and not escaped else 'no'), escaped=escaped, found_by=kv.get('found_by', ''), note=kv.get('note', ''))
    _append_row(row)
    print(f"logged: {a[0]} / {a[1]} / {a[2]}: " + (f'{rounds} round(s)' if rounds is not None else 'found later') + (f', {escaped} escaped (found by {kv["found_by"]})' if escaped else ''))
    return 0


# ---------- the coach inbox ----------
def _inbox_rows():
    out = []
    for line in INBOX.read_text().splitlines() if INBOX.exists() else []:
        if not re.match(r'\| i\d+ \|', line): continue
        c = [x.strip() for x in line.strip().strip('|').split(' | ')]
        c += [''] * (8 - len(c))
        out.append(dict(id=c[0], date=c[1], source=c[2], agent=c[3], suggestion=c[4], flaw=c[5], seen=c[6], status=c[7]))
    return out


def _norm(t): return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', t.lower()).split())


def inbox_add(source, agent, suggestion, flaw='NEW', status='open'):
    """One new INBOX row; None (nothing written) when the same suggestion is already there. -> the new id."""
    rows = _inbox_rows()
    if any(_norm(r['suggestion']) == _norm(suggestion) for r in rows): return None
    nxt = max([int(r['id'][1:]) for r in rows] + [0]) + 1
    row = f'| i{nxt:03d} | {clock.today().isoformat()} | {source.replace("|", "/")} | {agent} | {suggestion.replace("|", "/").strip()} | {flaw} |  | {status} |'
    t = INBOX.read_text() if INBOX.exists() else ''
    INBOX.write_text(t.rstrip('\n') + '\n' + row + '\n')
    return f'i{nxt:03d}'


def inbox(count_only=False):
    """Open items with their age in days (Albert's date). A pointer older than 7 days is OVERDUE (the rule: locked with a check or a golden case within 7 days).
    Exit code 0 always: a date alone must never turn an automatic check red."""
    today = clock.today(); rows = _inbox_rows(); openr = []
    for r in rows:
        st = r['status'].lower()
        if st.startswith(('locked', 'declined', 'done', 'closed')): continue
        try: age = (today - datetime.date.fromisoformat(r['date'])).days
        except ValueError: age = 0
        openr.append((r, age, 'pointer' in st and age > 7))
    over = sum(1 for _, _, o in openr if o)
    print(f'inbox: {len(openr)} open, {over} overdue pointer(s)' + (f' (oldest {max(a for _, a, _ in openr)} days)' if openr else ''))
    if count_only: return 0
    for r, age, o in sorted(openr, key=lambda x: -x[1]):
        print(f"  {r['id']}  {age:3d} d  {'OVERDUE ' if o else ''}{r['status'] or 'open':8} {r['agent']:16} {r['flaw'][:12]:12} {r['suggestion'][:100]}")
    if over: print('  An overdue pointer is locked with a check or a golden case, or declined with the reason written (evals/README.md); never dropped silently.')
    return 0


# ---------- the scoreboard ----------
def _git_days(folder):
    import versions
    r = versions.git('log', '--format=%cs', '--', f'content/{folder}', cwd=ROOT)
    ds = sorted(x for x in r.stdout.split() if x)
    if not ds: return None
    return (datetime.date.fromisoformat(ds[-1]) - datetime.date.fromisoformat(ds[0])).days + 1


def _cost(folder):
    f = ROOT / 'sessions/costs.csv'
    if not f.exists(): return 0.0
    tot = 0.0
    for r in csv.DictReader(open(f)):
        if folder in (r.get('what') or '') or folder == r.get('branch'):
            try: tot += float(r.get('actual_usd') or r.get('est_usd') or 0)
            except ValueError: pass
    return tot


def scorecard_by_video():
    rows = _rows(); vids = sorted({r['video'] for r in rows} | {p.name for p in (ROOT / 'content').iterdir() if p.is_dir() and re.match(r'\d{4}-\d\d-\d\d-', p.name)})
    keys = [('cold', 'scorecard'), ('facts', 'fact_review'), ('viewer', 'value_review'), ('pictures', 'pictures_review')]
    print('Per video (review rounds from the files saved in audits/; Albert\'s notes from evals/gate_log.csv; a repeat = the note says "repeat-of:")\n')
    print(f"{'video':44} {'cold':>4} {'facts':>5} {'view':>4} {'pict':>4} {'notes':>5} {'repeat':>6} {'cost $':>7} {'days':>5}")
    for v in vids:
        a = ROOT / 'content' / v / 'audits'
        n = [len([p for p in a.glob(f'*{k}*.md')]) if a.is_dir() else 0 for _, k in keys]
        mine = [r for r in rows if r['video'] == v and r['found_by'] == 'Albert']
        notes = sum(int(r['escaped'] or 0) or 1 for r in mine); rep = sum(1 for r in mine if 'repeat-of' in r['note'].lower())
        d = _git_days(v)
        print(f"{v[:44]:44} {n[0]:4d} {n[1]:5d} {n[2]:4d} {n[3]:4d} {notes:5d} {rep:6d} {_cost(v):7.2f} {('-' if d is None else d):>5}")
    print('\nPer agent: finished sections, first pass, average rounds, escaped problems (all videos)')
    scorecard()
    return 0


def scorecard():
    import yaml
    levels = yaml.safe_load(LEVELS.read_text()) if LEVELS.exists() else {}
    rows = _rows()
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


# ---------- one lesson card per agent ----------
def catchers(flaw):
    """The files that now name a flaw id as a check, a golden case or a gate: -> sorted file names, [] when only words hold it."""
    ids = re.findall(r'\b[A-Z]\d{1,3}\b', flaw or '')
    if not ids: return None
    files = list((ROOT / 'pipeline/qa').glob('*.py')) + list((ROOT / 'scripts').glob('*.py')) + list(GOLD.glob('*.yaml')) + list((ROOT / 'tests').glob('*.py')) + list((ROOT / 'pipeline/qa').glob('*.tsv'))
    hit = set()
    for f in files:
        t = f.read_text(errors='ignore')
        if any(re.search(rf'\b{i}\b', t) for i in ids): hit.add(f.name)
    return sorted(hit)


def cards(write=False):
    import yaml
    team = sorted((yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}) if LEVELS.exists() else []
    rows, ib = _rows(), _inbox_rows(); outdir = ROOT / 'learning/agents'; n = 0
    for a in team:
        items = []
        for r in rows:
            if r['agent'] == a and int(r['escaped'] or 0): items.append((r['date'], f"{r['note'][:150]} (found by {r['found_by']}, {r['video'][:10]})", r['note']))
        for r in ib:
            if r['agent'] == a: items.append((r['date'], f"{r['id']}: {r['suggestion'][:150]} [{r['status'] or 'open'}]", r['flaw'] + ' ' + r['suggestion']))
        items.sort(key=lambda x: x[0], reverse=True)
        L = [f'# Lesson card: {a} (generated by `python3 scripts/evals.py cards --write` from evals/gate_log.csv and evals/INBOX.md; do not edit by hand)', '',
             'Read this with your stage row in `channel/AGENT_STANDARDS.md`. Newest first; each line ends with what now catches it.', '']
        for d, text, key in items[:30]:
            c = catchers(key)
            L.append(f'- {d} {text}' + ('' if c is None else f' -> caught by: {", ".join(c[:4])}' if c else ' -> words only: a check or golden case is still owed'))
        if not items: L.append('- No findings against this stage yet.')
        L = L[:40]
        if write: outdir.mkdir(parents=True, exist_ok=True); (outdir / f'{a}.md').write_text('\n'.join(L) + '\n')
        n += 1
    print(f'{"wrote" if write else "would write"} {n} cards to learning/agents/')
    return 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'run': return run('--quiet' in a)
    if a[0] == 'lessons': return lessons('--write' in a)
    if a[0] == 'log': return log(a[1:])
    if a[0] == 'scorecard': return scorecard_by_video() if '--by-video' in a else scorecard()
    if a[0] == 'inbox': return inbox('--count' in a)
    if a[0] == 'cards': return cards('--write' in a)
    print(f'evals: unknown command {a[0]!r}. Commands: run, lessons, log, scorecard, inbox, cards (python3 scripts/evals.py --help)', file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

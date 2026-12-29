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
  python3 scripts/evals.py inbox [--count]       the coach inbox: every row has a due date (filed + 7 days) and one status: open, check (the id of the test
                                                 or golden case that now catches it), duplicate (of another row) or dropped (reason + who decided).
                                                 An open row past its date is OVERDUE. Exit code 0 always (a date must never turn the automatic checks
                                                 red by itself). --count prints ONE line: "inbox: N open, M overdue, K due in 3 days" (scripts/state.py show prints it).
                                                 The listing also names open rows no specialist owns (PROBLEM) and open rows whose flaw id has a fix in
                                                 learning/RESOLVED.md dated on or after the row (CANDIDATE: reported, never closed by itself)
  python3 scripts/evals.py inbox close iNNN --check golden:SET/CASE|test:tests/FILE.py --failed-without "how you showed it fails without the fix"
  python3 scripts/evals.py inbox dup iNNN --of iMMM
  python3 scripts/evals.py inbox drop iNNN --reason "..." --by WHO
  python3 scripts/evals.py inbox move iNNN --due YYYY-MM-DD --why "..." --by WHO     a later date for an open row, or a row closed wrongly opened again; the old date and status stay in "seen"
  python3 scripts/evals.py lessons [--write|--check]   (--check fails when evals/LESSONS_INDEX.md differs from a fresh build; it never writes)
  python3 scripts/evals.py cards [--write|--check]     one lesson card per agent (learning/agents/<agent>.md, at most 12 lines, no clock time);
                                                 --check fails when a committed card differs from a fresh build, or when an open INBOX row's agent
                                                 is '-' or not a specialist in evals/levels.yaml (no card would show it)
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
# 15 Dec 2026 (round 2, contract C5): ONE new last column, report_sha256 = sha256 of the saved report file (empty when there is none). Readers go by column NAME
# and tolerate a file that lacks it (or any other column): _rows() fills what is missing with ''.
COLS = OLD_COLS + ['kind', 'draft', 'round', 'score', 'verdict', 'real', 'who', 'report', 'report_sha256']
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
    f = next(iter(sorted(ROOT.glob(f'pipeline/**/{tool}')) + sorted(ROOT.glob(f'scripts/{tool}')) + sorted(ROOT.glob(f'.claude/**/{tool}'))), None)   # sorted (20 Dec 2026): glob order differs between machines
    if f is None or not f.is_file() or f.suffix not in ('.py', '.sh'): return f is not None and f.suffix in ('.tsv', '.yaml', '.yml')      # a data file (known_wrong.tsv) holds its lessons by being a list
    texts = [f.read_text(errors='ignore')] + [t.read_text(errors='ignore') for t in ROOT.glob('tests/*.py') if f.stem in t.read_text(errors='ignore')]
    pat = re.compile(rf'(?:PILOT_LESSONS|pilot lessons?|lessons?|\bPL|rows?)\W{{0,3}}(?:[\d,/ and-]*[^\d])?\b{n}\b', re.I)
    return any(pat.search(t) or any(re.search(rf'\b{fl}\b', t) for fl in flaws) for t in texts)


LOOP_FILES = ('evals.py', 'learn.py', 'retro.py', 'test_learn_flow.py', 'test_learn_loop_owners.py')     # the learning loop itself: never counted as a check of a lesson


CLAIM_ROW = re.compile(r"\bPL,\d+,\w*")      # an id-claims CSV row ('PL,215,one' in tests/test_ids.py) is sample data, not a lesson reference (review 12, R12-3)


def _named_by_any_tool(n):
    """The first tool or test file whose own text names pilot lesson n ('pilot lesson 31', 'PILOT_LESSONS 59, 60', 'PL 18')."""
    pat = re.compile(rf'(?:PILOT_LESSONS|pilot lessons?|\bPL)\W{{0,3}}(?:rows?\W{{0,3}})?(?:[\d,/ and-]*[^\d])?\b{n}\b', re.I)
    for f in sorted((ROOT / 'pipeline').glob('**/*.py')) + sorted((ROOT / 'scripts').glob('*.py')) + sorted((ROOT / 'tests').glob('*.py')):   # sorted (20 Dec 2026): the first match decided the index, and glob order differed on GitHub
        if f.name in LOOP_FILES: continue                     # the loop's own scripts and tests name lesson ids as examples; they hold no lesson
        if pat.search(CLAIM_ROW.sub('', f.read_text(errors='ignore'))): return f.name
    return None


def lessons(write=False, check=False):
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
    text = '\n'.join(out).rstrip('\n') + '\n'
    f = ROOT / 'evals/LESSONS_INDEX.md'
    if check:
        if not f.is_file() or f.read_text() != text: print('evals/LESSONS_INDEX.md differs from a fresh build: run python3 scripts/evals.py lessons --write'); return 1
        print('evals/LESSONS_INDEX.md is current'); return 0
    if write:
        if not f.is_file() or f.read_text() != text: f.write_text(text)             # idempotent: an unchanged index is not touched
        print(f'wrote evals/LESSONS_INDEX.md ({proven} proven by a test, {named} tool named, {loose} tool not tied, {words} words only)')
    else: print(text, end='')
    return 0


def known_agents():
    import yaml
    names = set((yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}) if LEVELS.exists() else set()
    return names | {p.stem for p in (ROOT / '.claude/agents').glob('*.md')}


def _rows():
    """The gate log as dicts keyed by column NAME. A file without a column (an old one, or one without report_sha256) reads that column as ''; extra columns are kept."""
    if not LOG.exists(): return []
    out = []
    for r in csv.DictReader(open(LOG, newline='')):
        d = {c: (r.get(c) or '') for c in COLS}
        d.update({k: (v or '') for k, v in r.items() if k and k not in d and isinstance(v, (str, type(None)))})
        out.append(d)
    return out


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


def file_sha256(path):
    import hashlib
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def log_review(video, section, agent, kind, draft, round, score, verdict, real, who, report, date=None, report_sha256=None):
    """One row per saved review round (scripts/review.py save). `rounds` stays empty, so first-pass and average-rounds figures do not move.
    report_sha256: the sha256 of the saved report; when the caller gives none it is taken from content/<video>/<report> if that file exists (else empty)."""
    if report_sha256 is None:
        f = ROOT / 'content' / video / report
        report_sha256 = file_sha256(f) if report and f.is_file() else ''
    note = f'{kind} review round {round} of draft {draft}: ' + (f'score {score}, ' if score else '') + f'{verdict}, {real} REAL ({report})'
    _append_row(dict(date=date or clock.today().isoformat(), video=video, section=section, agent=agent, rounds='', first_pass='', escaped=0, found_by='', note=note,
                     kind=kind, draft=draft, round=round, score=score, verdict=verdict, real=real, who=who, report=report, report_sha256=report_sha256))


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
# One table, one row per suggestion, read and written BY COLUMN NAME (a file without the `due` column still reads; the next write adds it).
# Every row has a due date (the day it was filed + INBOX_DAYS, Albert's day from scripts/clock.py) and ONE status:
#   open                                    nothing catches it yet; past its due date it is OVERDUE and learn.py makes it Urgent
#   check: golden:SET/CASE | test:tests/F.py (failed without the fix: <how it was shown>)
#                                           a row is handled ONLY with the id of a test or golden case that fails without the fix
#   duplicate: iNNN                         the same lesson as an earlier row
#   dropped: <reason>; decided by <who>     dropped on purpose
INBOX_HEAD = ['id', 'date', 'source', 'agent', 'suggestion', 'flaw ID', 'seen', 'status/decision', 'due']
INBOX_KEYS = ['id', 'date', 'source', 'agent', 'suggestion', 'flaw', 'seen', 'status', 'due']
INBOX_DAYS = 7
_HEAD_TO_KEY = dict(zip([h.lower() for h in INBOX_HEAD], INBOX_KEYS))
STOPWORDS = set('a an and are as at be been but by for from has have had if in is it its of on or so that the their then there these this to was we were what when which while with you your '
                'not no than too into over also can will should must may more most only any all each one two do does did done now new still just they them he she his her our out up down '
                'how why who whom about again very much many such like make made get got let said say says albert albert\'s found issue issues want wants need needs every always'.split())


# words that say nothing about WHICH lesson a row is (17 Dec 2026, fresh review: "never", "check", "test", "lesson", "video" made unrelated short rows
# match long ones); compared after stemming, so "checks" and "videos" go too
STOPWORDS |= set('never ask asks check test lesson video after before register own nothing something add'.split())


def _stem(w):
    for suf in ('ing', 'ed', 'ly', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3: return w[:-len(suf)]
    return w


_AGENTS = None


def _agent_names():
    """Every agent name (evals/levels.yaml and .claude/agents/): an agent's name says who owns a lesson, not what it is about."""
    global _AGENTS
    if _AGENTS is None:
        try: _AGENTS = sorted(known_agents(), key=len, reverse=True)
        except Exception: _AGENTS = []
    return _AGENTS


def content_words(t):
    """The words that say what a lesson is about: no stop words, no agent names, no leading '<agent>:' (17 Dec 2026)."""
    t = re.sub(r'^\s*\[?[a-z][a-z-]*\]?(?:\s+and\s+[a-z][a-z-]*)?\s*:', ' ', (t or '').lower())
    for a in _agent_names(): t = re.sub(rf'(?<![a-z-]){re.escape(a)}(?![a-z-])', ' ', t)
    out = set()
    for w in re.findall(r'[a-z0-9]+', t):
        if len(w) <= 2 or w in STOPWORDS or re.fullmatch(r'\d+', w): continue
        st = _stem(w)
        if st not in STOPWORDS and w.rstrip('s') not in STOPWORDS: out.add(st)
    return out


def similar(a, b):
    """The second net for repeats: a plain word-overlap score on content words (no outside service). Strong overlap = 3+ shared words that make up at least
    half of the shorter text, or 2 shared that make up two thirds of it; AND (17 Dec 2026) at least a quarter of the LONGER text, so a short lesson
    no longer matches a long unrelated row by sharing two or three common words."""
    A, B = content_words(a), content_words(b)
    if not A or not B: return False
    n = len(A & B); r = n / min(len(A), len(B))
    return ((n >= 3 and r >= 0.5) or (n >= 2 and r >= 0.66)) and n / max(len(A), len(B)) >= 0.25


FLAW_RE = re.compile(r'\b(?:PL|[A-Z])\d{1,3}\b')                    # the SHAPE of an id: F29, P26, V14 ... and PL69 (a PILOT_LESSONS row)
_PL_WORDS = re.compile(r'\bPILOT_LESSONS(?:\.md)?(?:\s+rows?)?\s+(\d{1,3})\b')
_VALID = {}


def valid_ids():
    """The flaw ids that really exist (17 Dec 2026: R13, H100, H264, Q3, C6 were read as flaw ids): the ID column of channel/SCRIPT_FLAWS.md's tables
    and PL<n> for every row n of channel/PILOT_LESSONS.md. Read once per process."""
    if ROOT not in _VALID:
        sf, pl = ROOT / 'channel/SCRIPT_FLAWS.md', ROOT / 'channel/PILOT_LESSONS.md'
        ids = set(re.findall(r'^\|\s*\*{0,2}([A-Z]\d{1,3})\*{0,2}\s*\|', sf.read_text(), re.M)) if sf.exists() else set()
        ids |= {'PL' + n for n in re.findall(r'^\| (\d{1,3}) \|', pl.read_text(), re.M)} if pl.exists() else set()
        _VALID[ROOT] = ids
    return _VALID[ROOT]


def flaw_list(text):
    """Every real flaw id in a text, in the order it is first MENTIONED (review.py and learn.py file a row under the first one named).
    'PILOT_LESSONS 76' / 'PILOT_LESSONS.md row 76' count as PL76; a shape that is not in SCRIPT_FLAWS or PILOT_LESSONS (R13, H264) is not an id."""
    t = _PL_WORDS.sub(lambda m: 'PL' + m.group(1), text or '')
    ok, out = valid_ids(), []
    for m in FLAW_RE.findall(t):
        if m in ok and m not in out: out.append(m)
    return out


def flaw_set(text):
    """flaw_list as a set."""
    return set(flaw_list(text))


def _id_pattern(i):
    """A regex that finds one flaw id in a file: PL76 also as 'PILOT_LESSONS 76' or 'PILOT_LESSONS.md row 76' (how the tools and tests name a lesson row)."""
    if i.startswith('PL'): return re.compile(rf'\b{i}\b|\bPILOT_LESSONS(?:\.md)?(?:\s+rows?)?\s+{i[2:]}\b')
    return re.compile(rf'\b{i}\b')


def _due_of(date_s):
    try: return (datetime.date.fromisoformat(date_s) + datetime.timedelta(days=INBOX_DAYS)).isoformat()
    except ValueError: return (clock.today() + datetime.timedelta(days=INBOX_DAYS)).isoformat()


def _inbox_split():
    """-> (the text above the table, the rows as dicts). Reads the header to find each column by name."""
    pre, rows, cols = [], [], None
    for line in INBOX.read_text().splitlines() if INBOX.exists() else []:
        if cols is None:
            if re.match(r'\|\s*id\s*\|', line, re.I): cols = [_HEAD_TO_KEY.get(c.strip().lower(), c.strip().lower()) for c in line.strip().strip('|').split(' | ')]; continue
            pre.append(line); continue
        if re.match(r'\|[-\s|]+\|\s*$', line) or not re.match(r'\| i\d+ \|', line): continue
        c = [x.strip() for x in line.strip().strip('|').split(' | ')]
        d = {k: '' for k in INBOX_KEYS}
        d.update({k: v for k, v in zip(cols, c)})
        rows.append(d)
    return pre, rows


def _inbox_rows():
    return _inbox_split()[1]


def _inbox_write(pre, rows):
    out = list(pre)
    while out and not out[-1].strip(): out.pop()
    out += ['', '| ' + ' | '.join(INBOX_HEAD) + ' |', '|' + '---|' * len(INBOX_HEAD)]
    for r in rows:
        r = dict(r); r['due'] = r.get('due') or _due_of(r.get('date', ''))
        out.append('| ' + ' | '.join((r.get(k, '') or '').replace('|', '/').replace('\n', ' ') for k in INBOX_KEYS) + ' |')
    INBOX.write_text('\n'.join(out) + '\n')


def _norm(t): return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', t.lower()).split())


def status_kind(st):
    s = (st or '').strip().lower()
    if s in ('', 'open'): return 'open'
    for k in ('check', 'duplicate', 'dropped'):
        if s.startswith(k): return k
    return 'legacy'


def check_id(st):
    m = re.match(r'check:\s*((?:golden|test):\S+)', (st or '').strip(), re.I)
    return m.group(1) if m else None


def check_exists(cid):
    """True when the id names a test file in tests/ or a golden case (golden:SET/CASE) that exists."""
    kind, _, ref = (cid or '').partition(':')
    if kind == 'test': return ref.startswith('tests/') and (ROOT / ref).is_file()
    if kind == 'golden':
        import yaml
        sset, _, case = ref.partition('/'); f = GOLD / f'{sset}.yaml'
        return f.is_file() and any(str(c.get('id')) == case for c in (yaml.safe_load(f.read_text()) or {}).get('cases', []))
    return False


def match_existing(suggestion, flaw='NEW'):
    """-> (row, how) for the row that already holds this lesson, or (None, None). how:
    'words'  the same words (any row): nothing is filed;
    'flaw'   an OPEN row with the same flaw id: nothing is filed;
    'closed' only a closed row has the flaw id: a new row is filed, marked "recurrence of iNNN" (17 Dec 2026: a lesson that comes back after its
             row was closed was silently dropped);
    'near'   only a strong word overlap (similar): a new row is filed, marked "near iNNN", and the near row gets "seen +1" (never dropped on wording alone)."""
    rows = _inbox_rows()
    for r in rows:
        if _norm(r['suggestion']) == _norm(suggestion): return r, 'words'
    ids = flaw_set(flaw)
    if ids:
        hits = [r for r in rows if ids & flaw_set(r['flaw'])]
        op = [r for r in hits if status_kind(r['status']) == 'open']
        if op: return op[0], 'flaw'
        if hits: return hits[-1], 'closed'
    for r in rows:
        if similar(r['suggestion'], suggestion): return r, 'near'
    return None, None


def find_existing(suggestion, flaw='NEW'):
    """The row that holds this lesson so that nothing new is filed (same words, or an open row with the same flaw id) -> row or None."""
    r, how = match_existing(suggestion, flaw)
    return r if how in ('words', 'flaw') else None


def inbox_add(source, agent, suggestion, flaw='NEW', status='open', due=None, seen=''):
    """One new INBOX row (with its due date: filed + 7 days unless `due` is given); None (nothing written) when the lesson is already a row (same words,
    or an open row with the same flaw id). A closed row with the flaw id -> a new row 'recurrence of iNNN'; a word overlap only -> a new row 'near iNNN',
    and the near row's seen column gets 'seen +1, near <new id>' (printed). -> the new id."""
    hit, how = match_existing(suggestion, flaw)
    if how in ('words', 'flaw'): return None
    pre, rows = _inbox_split()
    nxt = f"i{max([int(r['id'][1:]) for r in rows] + [0]) + 1:03d}"
    if (ROOT / 'scripts/ids.py').is_file() and (ROOT / '.git').exists():      # one allocator for every branch (PILOT_LESSONS 224): never the same id on two branches
        import ids
        nxt = f"i{int(ids.claim('INBOX', root=ROOT, floor=[int(nxt[1:]) - 1])[0]):03d}"
    today = clock.today().isoformat()
    mark = {'closed': f"recurrence of {hit['id']}" if hit else '', 'near': f"near {hit['id']}" if hit else ''}.get(how or '', '')
    if how == 'near':
        for r in rows:
            if r['id'] == hit['id']: r['seen'] = ((r['seen'] or '').rstrip('; ') + '; ' if r['seen'] else '') + f'seen +1, near {nxt}'
        print(f"inbox: {nxt} filed; its words are near {hit['id']} (marked seen +1 there): check whether it is the same lesson")
    if how == 'closed': print(f"inbox: {nxt} filed as a recurrence of {hit['id']} (that row is closed; the lesson came back)")
    rows.append(dict(id=nxt, date=today, source=source, agent=agent or '-', suggestion=suggestion.strip(), flaw=flaw,
                     seen='; '.join(x for x in (seen, mark) if x), status=status, due=due or _due_of(today)))
    _inbox_write(pre, rows)
    return nxt


def refresh_cards():
    """Rebuild the lesson cards after the inbox changed, so `cards --check` stays green (17 Dec 2026: learn.py added rows and left the cards stale). -> changed names."""
    outdir = ROOT / 'learning/agents'; changed = []
    for a, text in build_cards().items():
        f = outdir / f'{a}.md'
        if not f.is_file() or f.read_text() != text: outdir.mkdir(parents=True, exist_ok=True); f.write_text(text); changed.append(f.name)
    return changed


RESOLVED = ROOT / 'learning/RESOLVED.md'
DUE_SOON_DAYS = 3


def resolved_dates():
    """learning/RESOLVED.md as {flaw id: the LATEST date a fix was recorded} (lines '- <id> :: <where> :: <date>'; a flaw fixed twice counts its later fix)."""
    out = {}
    for l in (RESOLVED.read_text().splitlines() if RESOLVED.exists() else []):
        parts = [x.strip() for x in l[2:].split('::')] if l.startswith('- ') else []
        if len(parts) >= 3 and re.fullmatch(r'\d{4}-\d\d-\d\d', parts[2]) and FLAW_RE.fullmatch(parts[0].upper()):
            out[parts[0].upper()] = max(out.get(parts[0].upper(), ''), parts[2])
    return out


def duplicate_candidates(rows=None):
    """Open rows whose flaw id has a fix in learning/RESOLVED.md dated on or after the row's own date: probably handled by that fix.
    REPORTED only (inbox, learn.py's queue); a person closes them (inbox dup / close / drop), never this function. -> [(row, flaw id, fix date)]."""
    fixed = resolved_dates(); out = []
    for r in (rows if rows is not None else _inbox_rows()):
        if status_kind(r['status']) != 'open': continue
        for i in sorted(flaw_set(r['flaw'])):
            if i in fixed and fixed[i] >= (r['date'] or '9999'): out.append((r, i, fixed[i])); break
    return out


def due_soon(today=None, days=DUE_SOON_DAYS, rows=None):
    """Open rows not yet overdue whose due date falls within the next `days` days (today included). For the state summary (scripts/state.py reads
    the `inbox --count` line, which now carries this count)."""
    today = today or clock.today(); out = []
    for r in (rows if rows is not None else _inbox_rows()):
        if status_kind(r['status']) != 'open': continue
        try: due = datetime.date.fromisoformat(r['due'] or _due_of(r['date']))
        except ValueError: continue
        if today <= due <= today + datetime.timedelta(days=days): out.append(r)
    return out


def specialists():
    """The specialist agents: the names in evals/levels.yaml (an INBOX row, a retro's --agent and a card are owned by one of these)."""
    import yaml
    return set((yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}) if LEVELS.exists() else set()


def agent_of_text(text, default='-'):
    """The agent a lesson names in front: 'showrunner: never ...' -> 'showrunner'; 'cold-reviewer and scriptwriter: ...' -> 'cold-reviewer'. Only a specialist
    in evals/levels.yaml counts; anything else -> default."""
    m = re.match(r'^\s*\[?([a-z][a-z-]*)\]?(?:\s+and\s+[a-z][a-z-]*)?\s*:', text or '')
    return m.group(1) if m and m.group(1) in specialists() else default


def agent_problems(rows=None):
    """Open rows that no specialist owns: agent '-' or a name that is not in evals/levels.yaml. `cards --check` fails on any (17 Dec 2026: 14 rows sat with agent '-',
    so no lesson card showed them and no agent ever read them). -> lines."""
    team = specialists()
    return [f"{r['id']}: open row with agent {r['agent'] or '-'!r}, which is not a specialist in evals/levels.yaml: give it the agent it is about (edit the agent column)"
            for r in (rows if rows is not None else _inbox_rows()) if status_kind(r['status']) == 'open' and (r['agent'] or '-') not in team]


def inbox_state(today=None):
    """-> (open rows, overdue rows, problem lines). A row is overdue when it is open and today is after its due date."""
    today = today or clock.today(); openr, over, bad = [], [], []
    for r in _inbox_rows():
        k = status_kind(r['status'])
        if k == 'open':
            openr.append(r)
            try:
                if today > datetime.date.fromisoformat(r['due'] or _due_of(r['date'])): over.append(r)
            except ValueError: over.append(r)
        elif k == 'check':
            if not check_id(r['status']) or not check_exists(check_id(r['status'])): bad.append(f"{r['id']}: its check id does not name a test file or a golden case that exists ({r['status'][:60]!r})")
            elif 'without the fix' not in r['status'].lower(): bad.append(f"{r['id']}: a check row must say how it was shown to fail without the fix")
        elif k == 'duplicate':
            if not re.search(r'i\d+', r['status']): bad.append(f"{r['id']}: a duplicate row names the row it copies")
        elif k == 'dropped':
            if 'decided by' not in r['status'].lower(): bad.append(f"{r['id']}: a dropped row gives the reason and who decided")
        else: bad.append(f"{r['id']}: status {r['status'][:40]!r} is not open, check, duplicate or dropped")
    return openr, over, bad


def inbox_edit(rid, status):
    pre, rows = _inbox_split()
    for r in rows:
        if r['id'] == rid: r['status'] = status; r['seen'] = r['seen'] or 'seen'; _inbox_write(pre, rows); return True
    return False


def inbox(count_only=False):
    """Open rows with their due date; an open row past its date is OVERDUE. Exit code 0 always: a date alone must never turn an automatic check red."""
    today = clock.today(); openr, over, bad = inbox_state(today); soon = due_soon(today)
    print(f'inbox: {len(openr)} open, {len(over)} overdue, {len(soon)} due in {DUE_SOON_DAYS} days')
    if count_only: return 0
    over_ids = {r['id'] for r in over}
    for r in sorted(openr, key=lambda x: x['due'] or ''):
        due = r['due'] or _due_of(r['date'])
        print(f"  {r['id']}  due {due} {'OVERDUE ' if r['id'] in over_ids else ''}{r['agent']:16} {r['flaw'][:12]:12} {r['suggestion'][:90]}")
    for b in bad: print('  PROBLEM ' + b)
    for b in agent_problems(): print('  PROBLEM ' + b)
    for r, i, d in duplicate_candidates(): print(f"  CANDIDATE {r['id']}: {i} has a fix in learning/RESOLVED.md dated {d}, on or after this row ({r['date']}): if that fix covers it, `inbox dup` / `inbox close` it; if not, say why in the row")
    if over: print('  An overdue row gets a check (inbox close ... --check ... --failed-without ...), is marked a duplicate, or is dropped with the reason and who decided; never left.')
    return 0


def inbox_cmd(a):
    """inbox close|dup|drop|move ... ; anything else is the listing."""
    def opt(name):
        return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else None
    if len(a) < 2 or a[0] not in ('close', 'dup', 'drop', 'move'): return inbox('--count' in a)
    rid = a[1]
    if not re.fullmatch(r'i\d+', rid) or not any(r['id'] == rid for r in _inbox_rows()): sys.exit(f'evals: no inbox row {rid!r}')
    if a[0] == 'close':
        cid, how = opt('--check'), opt('--failed-without')
        if not cid or not check_exists(cid): sys.exit('evals: --check must name a test file (test:tests/FILE.py) or a golden case (golden:SET/CASE) that exists')
        if not how or len(how.strip()) < 10: sys.exit('evals: --failed-without "how you showed the test fails without the fix" is required (a row is handled only by a check that fails without the fix)')
        inbox_edit(rid, f'check: {cid} (failed without the fix: {how.strip()})')
    elif a[0] == 'dup':
        of = opt('--of')
        if not of or of == rid or not any(r['id'] == of for r in _inbox_rows()): sys.exit('evals: --of must name another existing row')
        inbox_edit(rid, f'duplicate: {of}')
    elif a[0] == 'move':
        due, why, by = opt('--due') or '', (opt('--why') or '').strip(), (opt('--by') or '').strip()
        try: later = datetime.date.fromisoformat(due) > clock.today()
        except ValueError: later = False
        if not later or len(why) < 10 or not by: sys.exit('evals: a move needs --due YYYY-MM-DD (a day after today), --why "..." and --by WHO')
        pre, rows = _inbox_split(); r = next(r for r in rows if r['id'] == rid)
        was = '' if status_kind(r['status']) == 'open' else f"; reopened, it was {re.split(r' [(]|: ', r['status'], maxsplit=1)[0] if status_kind(r['status']) != 'duplicate' else r['status']}"
        r['seen'] = (r['seen'] + '; ' if r['seen'] else '') + f"moved {clock.today().day} {clock.today():%b %Y}: {by}: {why} (due was {r['due']}{was})"
        r['due'], r['status'] = due, 'open'; _inbox_write(pre, rows)
    else:
        why, by = opt('--reason'), opt('--by')
        if not why or not by: sys.exit('evals: dropping a row needs --reason "..." and --by WHO')
        inbox_edit(rid, f'dropped: {why.strip()}; decided by {by.strip()}')
    refresh_cards()
    print(f'{rid}: updated (lesson cards rebuilt)'); return 0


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
    ids = sorted(flaw_set(flaw))
    if not ids: return None
    pats = [_id_pattern(i) for i in ids]
    files = list((ROOT / 'pipeline/qa').glob('*.py')) + list((ROOT / 'scripts').glob('*.py')) + list(GOLD.glob('*.yaml')) + list((ROOT / 'tests').glob('*.py')) + list((ROOT / 'pipeline/qa').glob('*.tsv'))
    hit = set()
    for f in files:
        if f.name in LOOP_FILES: continue          # the loop's own scripts mention ids in their help text; they catch nothing
        t = f.read_text(errors='ignore')
        if any(p.search(t) for p in pats): hit.add(f.name)
    return sorted(hit)


def clip(text, n):
    """Text cut to at most n characters at a word boundary, with '...' when cut (17 Dec 2026: card lines were cut mid-word)."""
    t = ' '.join((text or '').split())
    if len(t) <= n: return t
    cut = t[:n - 3].rstrip()
    if ' ' in cut and not t[n - 3:n - 2].isspace(): cut = cut.rsplit(' ', 1)[0]
    return cut.rstrip(' ,;:(') + '...'


# where a lesson says what is still MISSING ("..., but no test names the lesson", "Not built:", "QUESTION for Albert"): a card keeps that part
_MISSING = re.compile(r'\b(?:but\b|not built|no test|no check|no rule|nothing (?:checks|ties|names)|idea(?: to test)?:|question for albert|not a check|not in force|open until|words only)', re.I)


def clip_keep(text, n=160):
    """clip(), but when the text says what is still missing and that part would be cut, the line keeps it: '<start>... <what is missing>'
    (17 Dec 2026: i057 and i036 read as finished on their cards)."""
    t = ' '.join((text or '').split())
    if len(t) <= n: return t
    m = _MISSING.search(t)
    if not m or m.start() < n - 40: return clip(t, n)
    tail = clip(t[m.start():], max(40, n // 2))
    return clip(t[:m.start()], n - len(tail) - 1) + ' ' + tail


AGENT_FAILURES = ROOT / 'learning/agent_failures.yaml'
CARD_MAX_LINES, CARD_ITEMS, CARD_CLIP, CARD_WORDS = 12, 10, 160, 14


def clip_words(text, n):
    """Text cut to at most n words, with '...' when cut (a pointer line stays short: channel/ONE_RECORD.md)."""
    w = ' '.join((text or '').split()).split(' ')
    return ' '.join(w) if len(w) <= n else ' '.join(w[:n]).rstrip(' ,;:(') + '...'


def _pointer_text(text, n=CARD_WORDS):
    """What a card line says after its id: the part that says what is still missing when there is one, else the start; no bracketed asides, at most n words."""
    t = re.sub(r'\[[^\]]*\]|\([^()]*\)', '', ' '.join((text or '').split()))
    t = re.sub(r'\s+([;:,.])', r'\1', ' '.join(t.split()))
    m = _MISSING.search(t)
    return clip_words(t[m.start():] if m else t, n)


def _card_text(a, rows, ib, failures):
    """One agent's lesson card, at most 12 lines and no clock time (nothing here reads the time of day). Order (17 Dec 2026): the agent's own failures,
    Albert's findings against its stage, its open inbox rows, then rows already caught by a check. When the card is full the caught-by-check rows go
    first; Albert's findings and open rows are cut only after every checked row is gone.
    Each line is a pointer (one record per rule, channel/ONE_RECORD.md, 17 Dec 2026): `<row> <ids> -> <what is still missing, a few words> -> <its check>`;
    the record's wording stays in SCRIPT_FLAWS / PILOT_LESSONS / INBOX and is not copied here."""
    own, albert, opened, checked = [], [], [], []
    for f in failures:
        if f.get('agent') == a: own.append(f"- {f['id']} ({f['date']}) {f['failure']} -> now prevented by: {f['prevented_by']}")
    for r in sorted(rows, key=lambda x: x['date']):
        if r['agent'] == a and int(r['escaped'] or 0) and r['found_by'] == 'Albert':
            c = catchers(r['note']); fid = ', '.join(flaw_list(r['note'])) or 'NEW'
            albert.append(f"- Albert {r['date']} {fid} -> {_pointer_text(r['note'])} -> " + ('no check yet' if not c else 'caught by: ' + ', '.join(c[:3])))
    for r in sorted((r for r in ib if r['agent'] == a), key=lambda x: (x['date'], x['id'])):
        k = status_kind(r['status'])
        if k not in ('open', 'check'): continue
        fid = ', '.join(flaw_list(r['flaw'])) or r['flaw'].split('(')[0].strip() or 'NEW'
        if k == 'check': checked.append(f"- {r['id']} {fid} -> check: {check_id(r['status']) or 'unreadable'}")
        else: opened.append(f"- {r['id']} {fid} -> {_pointer_text(r['suggestion'])} -> no check yet")
    L = [f'# Lesson card: {a} (generated by `python3 scripts/evals.py cards --write`; do not edit by hand)',
         'Read with your row in `channel/AGENT_STANDARDS.md`. Own failures, then Albert\'s findings, then open rows, then rows a check now catches. Each line: id -> what is still missing -> its check; the wording is in the record (`channel/ONE_RECORD.md`).']
    room = CARD_MAX_LINES - len(L)
    first = own + albert + opened; items = first + checked
    if not items: L.append('- No open lessons against this stage.')
    elif len(items) <= room: L += items
    elif len(first) <= room - 1: L += first + checked[:room - 1 - len(first)] + [f'- ... and {len(items) - room + 1} more caught by a check: `evals/INBOX.md`']
    else: L += first[:room - 1] + [f'- ... and {len(items) - room + 1} more (open first): `evals/INBOX.md`, `learning/agent_failures.yaml`']
    return '\n'.join(L[:CARD_MAX_LINES]) + '\n'


def build_cards():
    """-> {agent: card text}. Reads evals/levels.yaml (the agents), evals/gate_log.csv, evals/INBOX.md and learning/agent_failures.yaml."""
    import yaml
    team = sorted((yaml.safe_load(LEVELS.read_text()) or {}).get('agents') or {}) if LEVELS.exists() else []
    failures = (yaml.safe_load(AGENT_FAILURES.read_text()) or {}).get('failures', []) if AGENT_FAILURES.exists() else []
    rows, ib = _rows(), _inbox_rows()
    return {a: _card_text(a, rows, ib, failures) for a in team}


def cards(write=False, check=False):
    outdir = ROOT / 'learning/agents'; fresh = build_cards(); changed = []
    for a, text in fresh.items():
        f = outdir / f'{a}.md'
        if not f.is_file() or f.read_text() != text:
            changed.append(f'{a}.md')
            if write: outdir.mkdir(parents=True, exist_ok=True); f.write_text(text)
    owners = agent_problems()
    for b in owners: print('evals cards: ' + b)
    if check:
        if changed: print('lesson cards differ from a fresh build (' + ', '.join(changed) + '): run python3 scripts/evals.py cards --write'); return 1
        if owners: print(f'{len(owners)} open INBOX row(s) have no specialist, so no lesson card shows them: fix the agent column in evals/INBOX.md'); return 1
        print(f'{len(fresh)} lesson cards are current'); return 0
    print(f'{"wrote" if write else "would write"} {len(changed)} of {len(fresh)} cards in learning/agents/ ({"unchanged cards are not touched" if write else "run with --write"})')
    return 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'run': return run('--quiet' in a)
    if a[0] == 'lessons': return lessons('--write' in a, '--check' in a)
    if a[0] == 'log': return log(a[1:])
    if a[0] == 'scorecard': return scorecard_by_video() if '--by-video' in a else scorecard()
    if a[0] == 'inbox': return inbox_cmd(a[1:]) if len(a) > 1 and a[1] in ('close', 'dup', 'drop', 'move') else inbox('--count' in a)
    if a[0] == 'cards': return cards('--write' in a, '--check' in a)
    print(f'evals: unknown command {a[0]!r}. Commands: run, lessons, log, scorecard, inbox, cards (python3 scripts/evals.py --help)', file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

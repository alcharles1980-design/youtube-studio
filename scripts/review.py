#!/usr/bin/env python3
"""The only way a gate review is launched and saved (setup review, 14 Dec 2026; evals/README.md, pipeline/qa/README.md).

Why: on 14 Dec a cold review was launched without the two tool outputs its prompt needs and its score was counted; reviewers cannot
write files, so every report was retyped by hand (two were saved condensed); later rounds were never logged; the script went through
seven scored rounds against "at most 3 rounds, then Albert decides". These steps are now done by the tool, not remembered.

  python3 scripts/review.py launch KIND content/<folder> [--draft 5d] [--scope full|changed-lines] [--cut FILE] [--attach FILE ...] [--old SPEC] [--relaunch]
      KIND = cold | fact | viewer | pictures | opening | compliance
      Refuses when script.md, claims.yaml or visuals/*.py have uncommitted changes (the reviewer reads the exact commit: a frozen copy of the video's
      text files is exported to /tmp/review/<id>/ and named in the brief; media stays where it is). --scope changed-lines (fact reviews only) counts only
      as a confirmation chained to a passing FULL fact review of the version before; the report's stamp carries a "Scope:" line (post-mortem N10).
      Runs the tools the prompt needs and saves their output in audits/, stamps the version (six lines: Script, Claims, Revision, Claims blob,
      Spoken, Screen sha), counts the scored rounds already saved, picks the report's file name in the one form
      audits/<date>_<kind name>_draft<N>[a-z][_rK].md, writes a launch record (audits/_launch/<name>.json) and prints the complete brief for the
      reviewer. REFUSES when a required input is missing. From the 4th scored round of a gate (cold, viewer, pictures, opening) it REFUSES
      unless Albert's word is on a box of that gate in the one form (**Albert (D Mon YYYY):** "..."), and prints what to ask him.
  python3 scripts/review.py save KIND content/<folder>
      Checks the report the reviewer wrote at the launch record's path: it starts with the six stamp lines as launched, carries the verdict
      line in its one anchored form, does not say its inputs were missing, and nothing else in the tree changed since launch. Then logs the
      round in evals/gate_log.csv, adds the report's "Suggestion:" line to evals/INBOX.md, and prints the gate's standing:
      PASS, FIX FIRST or NEEDS ALBERT. A report that fails a check is moved to audits/_rejected/ and is not counted.
  python3 scripts/review.py status content/<folder>      rounds, newest report and pending launches for every kind
  python3 scripts/review.py --help

The reviewer writes its OWN report (agents cold-reviewer, fact-checker, compliance-officer, qc-inspector have the Write tool): nobody retypes it.
Dates are Albert's day (scripts/clock.py)."""
import hashlib, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import clock, versions  # noqa: E402

def _limit():
    """"At most 3 rounds, then Albert decides" (cold_review_prompt.md, QUALITY_STANDARD gate 4): the number is `max_fix_rounds` in ops/engine.json (post-mortem N9)."""
    try: return int(json.load(open(ROOT / 'ops/engine.json')).get('max_fix_rounds', 3))
    except (OSError, ValueError, TypeError): return 3


LIMIT = _limit()
TIMEOUT = 300
DRAFT = re.compile(r'^\d+[a-z]?$')

# kind -> what the tool needs. section = the status.md heading number where the gate's boxes are (Albert's word lives there).
KINDS = {
    'cold': dict(key='scorecard', name='scorecard', prompt='pipeline/qa/cold_review_prompt.md', agent='cold-reviewer', log_agent='cold-reviewer', section='4',
                 label='4. Script cold review', scored=True, tools=['ai_tells', 'fact_diff'], verdict='Score: NN/100 and, at the start of a line, Fact integrity: PASS or FAIL'),
    'fact': dict(key='fact_review', name='fact_review', prompt='pipeline/qa/fact_review_prompt.md', agent='fact-checker', log_agent='fact-checker', section='4',
                 label='4. Script cold review', scored=False, tools=['ai_tells', 'fact_diff', 'contract_script', 'facts_check'], verdict='Fact integrity: PASS or Fact integrity: FAIL'),
    'viewer': dict(key='value_review', name='value_review', prompt='pipeline/qa/value_review_prompt.md', agent='cold-reviewer', log_agent='cold-reviewer', section='4',
                   label='4. Script cold review', scored=True, tools=[], needs=['brief.md'], verdict='Viewer test: PASS or Viewer test: FIX FIRST'),
    'pictures': dict(key='pictures_review', name='pictures_review', prompt='pipeline/qa/visual_review_prompt.md', agent='cold-reviewer', log_agent='art-director', section='6',
                     label='6. Pictures', scored=True, tools=['contract_render'], needs=['visuals/spec.py'], attach=True, verdict='Pictures review: PASS or Pictures review: FIX FIRST'),
    'opening': dict(key='opening_review', name='opening_review', prompt='pipeline/qa/visual_review_prompt.md', agent='cold-reviewer', log_agent='render-engineer', section='4b',
                    label='4b. Opening', scored=True, tools=['contract_voice', 'pace_opening'], needs=['visuals/hook_page.py'], cut=True, verdict='Opening review: PASS or Opening review: FIX FIRST'),
    'compliance': dict(key='compliance_review', name='compliance_review', prompt='pipeline/qa/compliance_review_prompt.md', agent='compliance-officer', log_agent='compliance-officer', section=None,
                       label='11b. Safety and policy', scored=False, tools=['safety_check'], needs=['metadata.json', 'UPLOAD.md'], verdict='Verdict: CLEAR TO PUBLISH or Verdict: FIX FIRST'),
}
NOT_COUNTED = ('_launch', '_rejected')


def die(msg, code=2):
    print('review: ' + msg, file=sys.stderr); sys.exit(code)


def folder_of(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute():
        p = (pathlib.Path.cwd() / p) if (pathlib.Path.cwd() / p).is_dir() else (ROOT / p if (ROOT / p).is_dir() else ROOT / 'content' / p)
    p = p.resolve()
    if not (p / 'script.md').is_file(): die(f'{arg} is not a video folder (no script.md). Use content/<folder>.')
    return p


def rel(p): return str(pathlib.Path(p).resolve().relative_to(ROOT))


def audits(folder): return folder / 'audits'


def saved_reports(folder, kind):
    """The scored reports already saved for this kind (legacy files included): audits/*<key>*.md, not the launch records or rejected ones."""
    keys = ('value_review', 'viewer_test') if kind == 'viewer' else (KINDS[kind]['key'],)
    a = audits(folder)
    return sorted({p for k in keys for p in a.glob(f'*{k}*.md')}) if a.is_dir() else []


def launch_records(folder):
    d = audits(folder) / '_launch'
    out = []
    for f in sorted(d.glob('*.json')) if d.is_dir() else []:
        try: out.append((f, json.loads(f.read_text())))
        except ValueError: pass
    return sorted(out, key=lambda x: (x[1].get('launched', ''), x[0].name))


def run(cmd, what):
    try: r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired: die(f'{what} did not finish in {TIMEOUT} s: fix it or run it by hand and re-launch')
    return r


# ---------- the tree: what may change while a reviewer works ----------
def snapshot():
    r = versions.git('status', '--porcelain', '-uall', cwd=ROOT)
    if r.returncode: die('git status failed: ' + r.stderr.strip()[:120])
    ent = {}
    for line in r.stdout.splitlines():
        path = line[3:]
        if ' -> ' in path: path = path.split(' -> ')[1]
        path = path.strip('"'); f = ROOT / path
        ent[path] = [line[:2], hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f.is_file() else '-']
    return ent, hashlib.sha256(r.stdout.encode()).hexdigest()[:16]


def section_word(folder, section):
    """-> (date, words, box text) when a box of status.md section `section` carries Albert's word in the one form, else None."""
    if not section: return None
    sys.path.insert(0, str(ROOT / 'scripts')); import engine
    f = folder / 'status.md'
    if not f.is_file(): return None
    sec = None
    for line in f.read_text().splitlines():
        if line.startswith('## '):
            h = re.match(r'## (\d+[a-z]?)\.', line); sec = h.group(1) if h else None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec == section:
            w = engine.albert_word(engine.ASKED.sub('', b.group(2)))
            if w: return w[0], w[1], b.group(2)
    return None


def first_box(folder, section):
    f = folder / 'status.md'; sec = None
    for line in f.read_text().splitlines() if f.is_file() else []:
        if line.startswith('## '):
            h = re.match(r'## (\d+[a-z]?)\.', line); sec = h.group(1) if h else None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec == section: return re.sub(r'[`*]', '', b.group(2))[:60]
    return ''


# ---------- tool outputs ----------
def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text: path.write_text(text)


def old_script_spec(folder, args):
    """What fact_diff compares the script with: --old SPEC, else the script exactly as the previous launch saw it (its Script blob), else the
    revision of the newest earlier review. -> (spec string or None, note). None with a note 'first' means there is no earlier draft."""
    if args.get('old'): return args['old'], 'given with --old'
    recs = [r for _, r in launch_records(folder) if r.get('script_blob') and r.get('script_sha') != versions.sha(folder / 'script.md')]
    if recs:
        blob = recs[-1]['script_blob']
        if versions.git('cat-file', '-e', blob).returncode == 0:
            tmp = audits(folder) / '_launch' / f'old_script_{blob[:10]}.md'
            tmp.parent.mkdir(parents=True, exist_ok=True); tmp.write_text(versions.git('cat-file', 'blob', blob).stdout)
            return str(tmp), f'the script as the previous review ({recs[-1].get("report", "?")}) saw it'
    for kind in ('cold', 'fact', 'viewer'):
        for p in reversed(saved_reports(folder, kind)):
            m = re.search(r'^\W*Revision:\s*([0-9a-f]{6,40})\b', p.read_text(errors='ignore'), re.M | re.I)
            if m and versions.git('cat-file', '-e', f'{m.group(1)}:{rel(folder / "script.md")}').returncode == 0:
                return f'git:{m.group(1)}:{rel(folder / "script.md")}', f'revision {m.group(1)} of the newest earlier review ({p.name})'
    if any(saved_reports(folder, k) for k in ('cold', 'fact', 'viewer')): return None, 'unknown'
    return None, 'first'


def run_tool(tool, folder, draft, date, args):
    """-> (path, note) of the saved output. Dies when a tool cannot run."""
    out = audits(folder) / f'{date}_{ {"ai_tells": "ai_tells", "fact_diff": "fact_diff", "contract_script": "contract_check", "contract_render": "contract_check_render", "contract_voice": "contract_check_voice", "facts_check": "facts_check", "pace_opening": "pace_check_opening", "safety_check": "safety_check"}[tool] }_draft{draft}.txt'
    script = folder / 'script.md'
    if tool == 'ai_tells': r = run([sys.executable, 'pipeline/qa/ai_tells.py', script], 'ai_tells.py'); body = r.stdout
    elif tool == 'fact_diff':
        spec, note = old_script_spec(folder, args)
        if spec is None and note == 'first': body = 'FIRST REVIEW: no earlier draft of this script was reviewed, so there is nothing to compare. (review.py)\n'
        elif spec is None: die('there are earlier reviews of this video but none says which script it read (no Revision: line in git). Give the old script with --old git:<rev>:content/<folder>/script.md or a file path.')
        else:
            r = run([sys.executable, 'pipeline/qa/fact_diff.py', spec, script, '--screens', folder], 'fact_diff.py')
            if r.returncode not in (0, 1) or not r.stdout.strip(): die('fact_diff.py failed: ' + (r.stderr or r.stdout).strip()[-200:])
            body = f'(compared with {note})\n' + r.stdout
    elif tool in ('contract_script', 'contract_render', 'contract_voice'):
        stage = {'contract_script': 'script', 'contract_render': 'render', 'contract_voice': 'voice'}[tool]
        r = run([sys.executable, 'pipeline/qa/contract_check.py', folder, '--stage', stage], 'contract_check.py'); body = r.stdout
        if 'Traceback' in r.stderr or not r.stdout.strip(): die('contract_check.py crashed: ' + r.stderr.strip()[-200:])
    elif tool == 'facts_check':
        f = ROOT / 'pipeline/facts/facts.py'
        if not f.is_file(): return None, 'facts.py not in this repo'
        r = run([sys.executable, f, 'check', folder], 'facts.py check'); body = r.stdout + r.stderr
    elif tool == 'pace_opening':
        cut = pathlib.Path(args['cut']).resolve()
        r = run([sys.executable, 'pipeline/qa/pace_check.py', cut, '--opening'], 'pace_check.py'); body = r.stdout
        if 'Traceback' in r.stderr or not r.stdout.strip(): die('pace_check.py could not read the cut: ' + r.stderr.strip()[-200:])
    elif tool == 'safety_check':
        r = run([sys.executable, 'pipeline/qa/safety_check.py', folder], 'safety_check.py'); body = r.stdout
        if 'Traceback' in r.stderr or not r.stdout.strip(): die('safety_check.py crashed: ' + r.stderr.strip()[-200:])
    else: die('unknown tool ' + tool)
    write_if_changed(out, body)
    return out, ''


# ---------- launch ----------
def parse_flags(a):
    args, pos, i = {'attach': []}, [], 0
    while i < len(a):
        x = a[i]
        if x in ('--draft', '--cut', '--old', '--attach'):
            if i + 1 >= len(a): die(f'{x} needs a value')
            if x == '--attach': args['attach'].append(a[i + 1])
            else: args[x[2:]] = a[i + 1]
            i += 2
        elif x == '--relaunch': args['relaunch'] = True; i += 1
        elif x == '--scope':
            if i + 1 >= len(a) or a[i + 1] not in ('full', 'changed-lines'): die('--scope is full or changed-lines')
            args['scope'] = a[i + 1]; i += 2
        elif x.startswith('--'): die(f'unknown option {x}. See: python3 scripts/review.py --help')
        else: pos.append(x); i += 1
    return args, pos


def derive_draft(folder, args):
    if args.get('draft'):
        if not DRAFT.match(args['draft']): die(f'--draft is the draft number and an optional letter, like 5 or 5d (got {args["draft"]!r})')
        return args['draft']
    now = versions.sha(folder / 'script.md')
    for f, r in reversed(launch_records(folder)):
        if r.get('script_sha') == now and r.get('draft'): return r['draft']
    die('say which draft this is: add --draft 5d (the draft number and a letter, the same label the other reviews of this version use)')


def report_name(folder, kind, draft, date):
    k = KINDS[kind]
    base = f'{date}_{k["name"]}_draft{draft}'
    same = [p for p in audits(folder).glob(f'*{k["name"]}_draft{draft}*.md')] if audits(folder).is_dir() else []
    n = len(same) + 1
    return base + ('' if n == 1 else f'_r{n}') + '.md'


def launch(kind, folder, args):
    k = KINDS[kind]; date = clock.today().isoformat()
    for need in ['script.md'] + k.get('needs', []) + (['claims.yaml'] if kind in ('fact',) else []):
        if not (folder / need).is_file(): die(f'a required input is missing: {rel(folder / need)}. Make it first; a review is not launched without its inputs.')
    if k.get('cut'):
        if not args.get('cut') or not pathlib.Path(args['cut']).is_file(): die('the opening review needs the opening cut: add --cut WORK/opening-test.mp4 (the file Albert would be sent)')
    if k.get('attach'):
        att = [a for a in args['attach'] if pathlib.Path(a).is_file()]
        if not att or len(att) != len(args['attach']): die('the pictures review needs the map and the check stills: add --attach FILE for each (the map, the sheets of stills); every path must exist')
        names = ' '.join(a.lower() for a in att)
        if kind == 'pictures' and not ('hook' in names and 'break' in names):
            die('a pictures review always sees the hook every 0.5 s and both sides of every chapter break (post-mortem N11: the fresh reviews never saw the hook). Make the stills (render_video.py --stills / pipeline/qa/stills_prep.py), name the sheets so that one path holds "hook" and one holds "break", and attach both.')
    dirty = versions.git('status', '--porcelain', '--', str(folder / 'script.md'), str(folder / 'claims.yaml'), str(folder / 'visuals'), cwd=ROOT).stdout.strip()
    dirty = '\n'.join(l for l in dirty.splitlines() if l[3:].endswith(('script.md', 'claims.yaml', '.py')))
    if dirty: die('uncommitted changes in files the reviewer reads (' + ', '.join(l[3:] for l in dirty.splitlines()[:5]) + '). A reviewer reads the exact commit, not a moving file: commit them first (post-mortem N21).')
    draft = derive_draft(folder, args)
    scope = args.get('scope', 'full'); parent = None
    if scope == 'changed-lines':
        if kind != 'fact': die('--scope changed-lines is for fact reviews only')
        fulls = [p for p in saved_reports(folder, 'fact') if versions.verdict('fact_review', p.read_text(errors='ignore'))[0] is True and not re.search(r'^\W*Scope:\s*changed-lines', p.read_text(errors='ignore'), re.I | re.M)]
        if not fulls: die('a changed-lines fact review is only a confirmation of a passing FULL review of the version before, and none is saved. Launch a full one (--scope full).')
        parent = fulls[-1].name
    pending = [(f, r) for f, r in launch_records(folder) if r.get('kind') == kind and r.get('state') == 'launched']
    if pending and not args.get('relaunch'):
        die(f'{kind} review already launched and not saved ({pending[-1][1]["report"]}). Save it (review.py save {kind} ...) or start over with --relaunch.')
    for f, r in pending:
        r['state'] = 'abandoned'; f.write_text(json.dumps(r, indent=2))
    done = saved_reports(folder, kind); rounds_before = len(done)
    word = None
    if k['scored'] and rounds_before >= LIMIT:
        word = section_word(folder, k['section'])
        if not word:
            sc = []
            for p in done:
                m = re.findall(r'^\W*Score:?\W*(\d{2,3})\s*/\s*100', p.read_text(errors='ignore'), re.M | re.I)
                sc.append(m[-1] if m else '?')
            print(f'REFUSED: {rounds_before} scored {kind} rounds are already saved ({", ".join(sc) if kind == "cold" else len(done)}); the rule is "at most {LIMIT} rounds, then Albert decides".', file=sys.stderr)
            print(f'Ask Albert (plain words): "The {k["label"][3:].lower()} of {folder.name} has had {rounds_before} scored rounds (the rule: at most {LIMIT}, then you decide). Shall I run round {rounds_before + 1}, or will you decide with what it has now?"', file=sys.stderr)
            print(f'When he answers, record his exact words on the box: python3 scripts/approve.py record content/{folder.name} --box "{first_box(folder, k["section"])}" --words "<his words>"', file=sys.stderr)
            print('An agent-written [~] reason does not count. Then launch again.', file=sys.stderr); sys.exit(3)
    s1 = versions.stamp_lines(folder)
    extra = [('Scope', 'full' if scope == 'full' else f'changed-lines of {parent}')]
    if kind == 'viewer': extra.append(('Brief sha', versions.brief_sha(folder)))
    tools = {}
    for t in k['tools']:
        p, note = run_tool(t, folder, draft, date, args)
        if p: tools[t] = rel(p)
    s2 = versions.stamp_lines(folder)
    if [v for l, v in s1 if l != 'Revision'] != [v for l, v in s2 if l != 'Revision']: die('the script, ledger or screens changed while the tools ran: nothing is launched. Stop editing, then launch again.')
    # freeze what the reviewer reads: the exact commit's text files (media is not in git and stays where it is)
    rid = f'{folder.name}_{date}_{kind}_{draft}'
    frozen = pathlib.Path('/tmp/review') / rid
    if frozen.exists():
        import shutil; shutil.rmtree(frozen)
    frozen.mkdir(parents=True)
    tar = subprocess.run(['git', 'archive', 'HEAD', rel(folder)], cwd=ROOT, capture_output=True, timeout=120, env=versions.git_env())
    if tar.returncode == 0:
        subprocess.run(['tar', '-x', '-C', str(frozen)], input=tar.stdout, timeout=120)
    else: frozen = None
    report = report_name(folder, kind, draft, date)
    rpath = audits(folder) / report
    ent, h = snapshot()
    blob = versions.git('hash-object', '-w', str(folder / 'script.md')).stdout.strip()
    rec = dict(kind=kind, key=k['key'], video=folder.name, draft=draft, round=rounds_before + 1, scored_rounds_before=rounds_before, report=rel(rpath), prompt=k['prompt'],
               agent=k['agent'], log_agent=k['log_agent'], section=k['label'], stamp=[f'{l}: {v}' for l, v in s1 + extra], scope=scope, parent=parent, frozen=(str(frozen / rel(folder)) if frozen else None), script_sha=versions.sha(folder / 'script.md'), script_blob=blob,
               tools=tools, attach=[str(pathlib.Path(a).resolve()) for a in args['attach']], cut=(str(pathlib.Path(args['cut']).resolve()) if args.get('cut') else None),
               git_status_hash=h, tree=ent, launched=clock.stamp(), state='launched', albert_word=(f'{word[0]} {word[1]}' if word else None))
    recf = audits(folder) / '_launch' / (rpath.stem + '.json'); recf.parent.mkdir(parents=True, exist_ok=True)
    recf.write_text(json.dumps(rec, indent=2))
    print(brief(rec, folder))
    return 0


def brief(rec, folder):
    k = KINDS[rec['kind']]
    L = [f'REVIEW BRIEF: {rec["kind"]} review of {folder.name}, draft {rec["draft"]}, round {rec["round"]} (launched {rec["launched"]})', '',
         f'1. You are a fresh reviewer: read `{rec["prompt"]}` and follow it. You have not seen this video before.',
         '2. The first lines of your report are these stamp lines, exactly, in this order (nothing before them):', '']
    L += ['   ' + s for s in rec['stamp']]
    L += ['', f'   Read the video\'s text files from the FROZEN copy of the exact commit: {rec["frozen"]} (it does not move while you read; media files stay where they are).' if rec.get('frozen') else '   (no frozen copy could be made: read the files in the repo, which are committed)']
    L += ['', '3. Read the tool outputs below. They were run for you; do NOT run the tools yourself (you may have no shell) and do not review without them:']
    L += [f'   - {n}: {p}' for n, p in rec['tools'].items()] or ['   - (this review needs no tool output)']
    for a in rec['attach']: L.append(f'   - attached: {a}')
    if rec['cut']: L.append(f'   - the opening cut: {rec["cut"]}')
    L += ['', f'4. Put your verdict on its own line at the start of a line: {k["verdict"]}. Add "Suggestion: <one idea that would make the next review or the checks better>" as a last line.',
          f'5. Write your full report to {rec["report"]} and change nothing else. `review.py save` rejects the review if any other file changed.',
          '6. If any input above is missing or cannot be read: stop, write the stamp lines and then the line "MISSING INPUTS: <what>", give NO score and NO verdict.',
          '7. Any handoff note you add at the end: six lines, at most 250 words; the detail stays in the report file (post-mortem N24).', '',
          f'Then the showrunner runs: python3 scripts/review.py save {rec["kind"]} content/{folder.name}']
    if rec.get('albert_word'): L += ['', f'(Round {rec["round"]} is allowed by Albert\'s word: {rec["albert_word"]})']
    return '\n'.join(L)


# ---------- save ----------
def count_real(text):
    head = '\n'.join(text.splitlines()[:25])
    m = re.search(r'(\d+)\s*REAL\b', head) or re.search(r'REAL\s*\((\d+)\)', head)
    if m: return int(m.group(1))
    return sum(1 for l in text.splitlines() if re.search(r'\bREAL\b', l) and re.match(r'\s*(?:\d+[.)]|[-*]|\|)', l) and not re.search(r'cosmetic|safe-but-noted', l, re.I))


def reject(rec, rpath, why, folder):
    dest = audits(folder) / '_rejected'; dest.mkdir(exist_ok=True)
    n = dest / rpath.name
    k = 2
    while n.exists(): n = dest / f'{rpath.stem}_{k}{rpath.suffix}'; k += 1
    if rpath.exists(): os.replace(rpath, n)
    recf = audits(folder) / '_launch' / (rpath.stem + '.json')
    rec['state'] = 'rejected'; rec['why'] = why; recf.write_text(json.dumps(rec, indent=2))
    print(f'REJECTED (not counted): {why}', file=sys.stderr)
    print(f'The report was moved to {rel(n)}. Launch again with: python3 scripts/review.py launch {rec["kind"]} content/{folder.name} --draft {rec["draft"]} --relaunch', file=sys.stderr)
    sys.exit(4)


def save(kind, folder, args=None):
    k = KINDS[kind]
    pend = [(f, r) for f, r in launch_records(folder) if r.get('kind') == kind and r.get('state') == 'launched']
    if not pend: die(f'no launched {kind} review waits to be saved for {folder.name}. Launch one: python3 scripts/review.py launch {kind} content/{folder.name} --draft N')
    recf, rec = pend[-1]; rpath = ROOT / rec['report']
    if not rpath.is_file() or not rpath.read_text().strip(): die(f'the reviewer has not written {rec["report"]} yet (or it is empty). Nothing is saved.')
    text = rpath.read_text(errors='replace')
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    want = [s.strip() for s in rec['stamp']]
    if [l.lstrip('﻿') for l in lines[:len(want)]] != want:
        reject(rec, rpath, 'the report does not start with the stamp lines exactly as launched (' + ' | '.join(want[:2]) + ' ...). The reviewer must copy them to the top, nothing before them.', folder)
    if any(re.match(r'^\W*MISSING INPUTS\b', l, re.I) for l in lines) or re.search(r'^\W*Missing inputs\b', '\n'.join(lines[len(want):len(want) + 6]), re.I | re.M):
        reject(rec, rpath, 'the reviewer says its inputs were missing (MISSING INPUTS): a review without its tool outputs is not a review and is not counted.', folder)
    v, vnote = versions.verdict(k['key'], text)
    if v is None: reject(rec, rpath, f'no verdict line in the anchored form ({vnote}). It must say: {k["verdict"]}, at the start of a line.', folder)
    now = versions.stamp_lines(folder)
    if [x for l, x in now if l != 'Revision'] != [s.split(': ', 1)[1] for s in rec['stamp'][:len(now)] if not s.startswith('Revision')]:
        reject(rec, rpath, 'the script, ledger or screens changed after launch: this review read an older version. Launch it again on the current one.', folder)
    cur, _ = snapshot(); old = rec['tree']
    ok_prefix = (rel(audits(folder) / '_launch') + '/', rel(audits(folder) / '_rejected') + '/')
    allowed = {rec['report']} | set(rec['tools'].values())
    for f, r in launch_records(folder):
        if r.get('state') == 'launched': allowed |= {r['report']} | set(r.get('tools', {}).values())
    changed = sorted(p for p in set(cur) | set(old) if cur.get(p) != old.get(p) and p not in allowed and not p.startswith(ok_prefix) and '__pycache__' not in p)
    if changed: reject(rec, rpath, 'something other than the report changed in the tree since launch: ' + ', '.join(changed[:6]) + (' ...' if len(changed) > 6 else '') + '. A reviewer writes its report and nothing else.', folder)
    sc = re.findall(r'^\W*Score:?\W*(\d{2,3}(?:\.\d+)?)\s*/\s*100', text, re.I | re.M)
    score = sc[-1] if sc else ''
    real = count_real(text)
    sug = re.findall(r'^\W*Suggestion:\s*(.+?)\s*$', text, re.I | re.M)
    rnd = rec['round']
    import evals
    evals.log_review(video=folder.name, section=k['label'], agent=k['log_agent'], kind=kind, draft=rec['draft'], round=rnd, score=score,
                     verdict='PASS' if v else 'FIX FIRST', real=real, who=rec['agent'], report=rec['report'], date=clock.today().isoformat())
    added = ''
    if sug:
        s = sug[-1].strip().strip('*')
        if s and not re.match(r'^(none|n/a|-)\.?$', s, re.I):
            idm = re.search(r'\b([A-Z]\d{1,3})\b', s)
            r_ = evals.inbox_add(source=f'{rec["report"]} (Suggestion line)', agent=rec['agent'], suggestion=s, flaw=(idm.group(1) if idm else 'NEW'))
            added = f'INBOX {r_}' if r_ else 'INBOX: already there'
    rec['state'] = 'saved'; rec['saved'] = clock.stamp(); rec['verdict'] = 'PASS' if v else 'FIX FIRST'; rec['score'] = score; rec['real'] = real
    recf.write_text(json.dumps(rec, indent=2))
    standing = 'PASS' if v else ('NEEDS ALBERT' if (k['scored'] and rnd >= LIMIT) else 'FIX FIRST')
    print(f'saved: {rec["report"]}  (round {rnd}, {("score " + score + ", ") if score else ""}{vnote}, {real} REAL; logged in evals/gate_log.csv; {added or "no Suggestion line"})')
    if standing == 'NEEDS ALBERT':
        print(f'STANDING: NEEDS ALBERT. {rnd} scored rounds used and no clear pass: the next step is his word, not another round. Ask him; record it with scripts/approve.py record; then review.py launch.')
    else: print(f'STANDING: {standing}' + (f' (round {rnd} of {LIMIT} before Albert decides)' if standing == 'FIX FIRST' and k['scored'] else ''))
    return 0


def status(folder):
    print(f'review status: {folder.name}')
    for kind, k in KINDS.items():
        done = saved_reports(folder, kind); pend = [r for _, r in launch_records(folder) if r.get('kind') == kind and r.get('state') == 'launched']
        newest = versions.newest(folder, k['key'] if kind != 'viewer' else versions.VIEWER)
        st = ''
        if newest:
            s = versions.review_status(folder, k['key'] if kind != 'viewer' else 'value_review')
            st = f'newest {newest.name}: {s["state"]}, verdict {("PASS" if s["verdict"] else "NOT A PASS") if s["verdict"] is not None else "none"}'
        extra = ''
        if k['scored'] and len(done) >= LIMIT:
            w = section_word(folder, k['section']); extra = f'  [needs Albert before another round; his word: {"recorded " + str(w[0]) if w else "NOT recorded"}]'
        print(f'  {kind:10} {len(done)} saved round(s){"; " + st if st else ""}{"; LAUNCHED, not saved: " + pend[-1]["report"] if pend else ""}{extra}')
    return 0


def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    cmd = a[0]
    if cmd in ('launch', 'save'):
        args, pos = parse_flags(a[1:])
        if len(pos) != 2 or pos[0] not in KINDS: die(f'usage: review.py {cmd} {"|".join(KINDS)} content/<folder>' + (' --draft 5d' if cmd == 'launch' else ''))
        folder = folder_of(pos[1])
        return launch(pos[0], folder, args) if cmd == 'launch' else save(pos[0], folder, args)
    if cmd == 'status':
        if len(a) != 2: die('usage: review.py status content/<folder>')
        return status(folder_of(a[1]))
    die(f'unknown command {cmd!r}. Commands: launch, save, status. See: python3 scripts/review.py --help')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
